"""Sequential reproducible scenarios; durable per-attempt traces and resume state."""
import asyncio
import hashlib
import json
from pathlib import Path
import random
import re
import sqlite3
import time
from dataclasses import replace

from src.budget import BudgetExceeded
from src.character import load_prompt
from src.cost_model import D, token_cost
from src.providers import ProviderError
from .metrics import aggregate
from src.evaluation.scoring import deterministic_checks


def implementation_digest():
    root = Path(__file__).resolve().parents[1]
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*.py")):
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(path.read_text(encoding="utf-8").encode())
    return digest.hexdigest()


class Runner:
    def __init__(self, db_path, budget, price, run_id, config, variant="standard"):
        self.db = sqlite3.connect(db_path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, fingerprint TEXT, blind_map TEXT);
        CREATE TABLE IF NOT EXISTS results (run TEXT, model TEXT, case_id TEXT, trial INT, turn INT, attempt INT, payload TEXT,
          PRIMARY KEY(run,model,case_id,trial,turn,attempt));
        """)
        self.budget, self.price, self.run_id = budget, price, run_id
        self.config, self.variant = config, variant

    async def run(self, providers, cases, repeats=1, seed=17, dry_run=True, blind_ids=None):
        if repeats < 1 or not cases or not providers:
            raise ValueError("Nonempty cases/providers and positive repeats required")
        material = {"config": self.config, "cases": [c.model_dump() for c in cases], "repeats": repeats, "seed": seed,
                    "implementation_sha256": implementation_digest(),
                    "variant": self.variant, "prompt": load_prompt(self.variant), "price": self.price.__dict__,
                    "models": sorted(providers), "mock": {k: v.is_mock for k, v in providers.items()}, "blind_ids": blind_ids}
        fingerprint = hashlib.sha256(json.dumps(material, sort_keys=True, default=str, ensure_ascii=False).encode()).hexdigest()
        existing = self.db.execute("SELECT fingerprint,blind_map FROM runs WHERE id=?", (self.run_id,)).fetchone()
        names = sorted(providers)
        random.Random(seed).shuffle(names)
        blind_map = {name: f"model-{i+1:02}" for i, name in enumerate(names)}
        if blind_ids is not None:
            if set(blind_ids) != set(providers) or len(set(blind_ids.values())) != len(providers):
                raise ValueError("Blind map must cover each model uniquely")
            blind_map = blind_ids
        if existing and existing[0] != fingerprint:
            raise ValueError("Resume fingerprint changed: use a new run id")
        if existing:
            blind_map = json.loads(existing[1])
        self.db.execute("INSERT OR IGNORE INTO runs VALUES (?,?,?)", (self.run_id, fingerprint, json.dumps(blind_map)))
        self.db.commit()
        if dry_run:
            return {"status": "NOT RUN", "dry_run": True, "logical_requests": sum(sum(t.role == 'user' for t in c.turns) for c in cases) * repeats * len(providers),
                    "paid_calls": 0, "fingerprint": fingerprint}
        # Every live request must have explicit authorization, a price ceiling and known bounds.
        if any(not p.is_mock for p in providers.values()):
            if not self.config.get("owner_authorized") or not self.config.get("billing_ceiling_verified") or not self.config.get("research_permission_verified"):
                raise BudgetExceeded("Owner authorization, verified billing ceilings and research permissions required")
            if min(self.budget.limits.run, self.budget.limits.daily, self.budget.limits.monthly) <= 0:
                raise BudgetExceeded("Paid authorization defaults to zero")
        for name, provider in providers.items():
            for case in cases:
                for trial in range(repeats):
                    messages = [{"role": "system", "content": load_prompt(self.variant, case.memory)}]
                    for turn_idx, turn in enumerate(case.turns):
                        if turn.role == "assistant":
                            messages.append(turn.model_dump())
                            continue
                        messages.append(turn.model_dump())
                        previous = self.db.execute("SELECT payload FROM results WHERE run=? AND model=? AND case_id=? AND trial=? AND turn=? ORDER BY attempt", (self.run_id, name, case.id, trial, turn_idx)).fetchall()
                        old = [json.loads(row[0]) for row in previous]
                        success = next((row for row in old if not row.get("error")), None)
                        if success:
                            messages.append({"role": "assistant", "content": success["text"]})
                            continue
                        # Don't continue a multi-turn scenario after an unresolved failure.
                        if old:
                            break
                        answer = None
                        for attempt in range(self.config.get("max_retries", 2) + 1):
                            # Deliberately no assumed cache savings in reservations.
                            cap_input = self.config.get("input_token_ceiling", 131072)
                            cap_output = self.config.get("output_token_ceiling", 256)
                            # Reject grossly oversized prompts locally. Ceiling must also cover wire overhead.
                            if sum(len(m["content"].encode()) + 64 for m in messages) + 512 > cap_input:
                                raise ValueError("Prompt exceeds conservative input bound")
                            input_rate = max(v for v in (self.price.input, self.price.cache_write, self.price.cached_input) if v is not None)
                            output_rate = max(v for v in (self.price.output, self.price.reasoning) if v is not None)
                            ceiling_price = replace(self.price, input=input_rate, output=output_rate, reasoning=output_rate)
                            maximum = token_cost(ceiling_price, cap_input, cap_output,
                                                 self.config.get("additional_reasoning_ceiling", 0))
                            reservation = None if provider.is_mock else self.budget.reserve(self.config.get("budget_run_id", self.run_id), maximum)
                            start = time.perf_counter()
                            text, usage, first, sentence, error = "", {}, None, None, None
                            params = dict(self.config.get("parameters", {}))
                            for key in ("max_tokens", "max_completion_tokens", "maxOutputTokens"):
                                params.pop(key, None)
                            params[self.config.get("output_limit_parameter", "max_tokens")] = cap_output
                            if self.config.get("supports_seed"):
                                params["seed"] = seed + trial
                            try:
                                async for event in provider.stream(messages, self.config.get("model", name), params):
                                    elapsed = time.perf_counter() - start
                                    if event.text:
                                        text += event.text
                                        if first is None and event.text.strip():
                                            first = elapsed
                                        # Heuristic sentence boundary, not proof that speech is safe/complete.
                                        if sentence is None and re.search(r"\S.*[.!?…](?:\s|$)", text):
                                            sentence = elapsed
                                    usage.update(event.usage)
                                if not text.strip():
                                    raise ProviderError("empty_response")
                            except ProviderError as exc:
                                error = exc
                            except BaseException:
                                if reservation:
                                    self.budget.reconcile(reservation)
                                raise
                            elapsed = time.perf_counter() - start
                            # Missing usage and interrupted streams keep their whole reservation.
                            reported = "input" in usage and "output" in usage
                            actual = token_cost(self.price, usage.get("input", 0), usage.get("output", 0), usage.get("reasoning", 0), usage.get("cached", 0), usage.get("cache_write", 0)) if reported and not error and self.config.get("usage_schema_verified", False) else None
                            charge = D(0) if provider.is_mock else self.budget.reconcile(reservation, actual)
                            row = {"blind_model": blind_map[name], "case_id": case.id, "trial": trial, "turn": turn_idx, "attempt": attempt,
                                   "text": text, "usage": usage, "usage_reported": reported, "ttft_s": first, "first_sentence_s": sentence,
                                   "usage_fields_reported": sorted(usage),
                                   "latency_s": elapsed, "tokens_per_second": usage.get("output", 0) / (elapsed-first) if first is not None and elapsed > first and reported else None,
                                   "cost_usd": str(charge), "cost_basis": "MOCK_ZERO" if provider.is_mock else "usage_estimated_price" if actual is not None else "conservative_ceiling",
                                   "error": error.kind if error else None, "evidence_status": "MOCK" if provider.is_mock else "MEASURED",
                                   "checks": deterministic_checks(text, case),
                                   "reasoning_separately_reported": "reasoning" in usage}
                            self.db.execute("INSERT INTO results VALUES (?,?,?,?,?,?,?)", (self.run_id, name, case.id, trial, turn_idx, attempt, json.dumps(row, ensure_ascii=False)))
                            self.db.commit()
                            if not error:
                                answer = text
                                break
                            if not error.retryable or attempt == self.config.get("max_retries", 2) or error.retry_after > 60:
                                break
                            await asyncio.sleep(max(error.retry_after, min(2**attempt, 10)))
                        if answer is None:
                            break
                        messages.append({"role": "assistant", "content": answer})
        return self.summary()

    def rows(self):
        return [json.loads(row[0]) for row in self.db.execute("SELECT payload FROM results WHERE run=? ORDER BY model,case_id,trial,turn,attempt", (self.run_id,))]

    def summary(self):
        rows = self.rows()
        return {"run_id": self.run_id, "status": "MOCK" if rows and all(r["evidence_status"] == "MOCK" for r in rows) else "MEASURED" if rows else "NOT RUN",
                "models": {m: aggregate([r for r in rows if r["blind_model"] == m]) for m in sorted({r["blind_model"] for r in rows})}}

    def export(self, directory):
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        manifest = self.db.execute("SELECT fingerprint FROM runs WHERE id=?", (self.run_id,)).fetchone()
        (directory / "manifest.json").write_text(json.dumps({"run_id":self.run_id,"fingerprint":manifest[0],
            "implementation_sha256":implementation_digest(),
            "config":self.config,"price":self.price.__dict__,"personality":self.variant,
            "prompt_sha256":hashlib.sha256(load_prompt(self.variant).encode()).hexdigest()},indent=2,default=str),encoding="utf-8")
        with (directory / "blind_responses.jsonl").open("w", encoding="utf-8") as file:
            for row in self.rows():
                # Timing, cost and providers can reveal identities: qualitative packet excludes these.
                file.write(json.dumps({k: row[k] for k in ("blind_model", "case_id", "trial", "turn", "text", "error")}, ensure_ascii=False) + "\n")
        (directory / "aggregate.json").write_text(json.dumps(self.summary(), indent=2, ensure_ascii=False), encoding="utf-8")
        (directory / "raw_attempts.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in self.rows()), encoding="utf-8")
