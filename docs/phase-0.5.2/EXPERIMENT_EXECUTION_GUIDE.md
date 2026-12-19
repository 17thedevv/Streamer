# Phase 0.5.2.5 execution guide

Status: **VERIFIED offline workflow; paid commands NOT RUN / NOT AUTHORIZED.** Run from repository root. This guide does not grant spending permission.

## Offline preparation

```powershell
python -m src.evaluation.live_runner plan
python -m src.evaluation.live_runner run --stage smoke --mock-session preparation
python -m src.evaluation.live_runner export --mock-session preparation
python -m src.evaluation.live_runner scores --mock-session preparation
python -m pytest -q
python scripts/validate_workspace.py
```

The default provider is mock, even if a Gemini key exists locally. These commands do not load a key or invoke HTTP inference. Each mock session label gets a separate ignored ledger. After source changes, use a new mock session label; an existing fingerprint-bound ledger refuses changed sources. A repeat completed smoke invocation skips existing attempts rather than duplicating them.

The public plan contains development scenario selection and configuration/source fingerprints. Local packets, scorecards, ledgers and unblinding maps are under ignored `artifacts/private/phase0525/`. Do not commit them. There are no fabricated live results in the public preparation evidence.

## Stop for owner approval

Propose Stage 1 only: four attempts, one per A/B/C/D; conditional maximum $0.0470016 / 2,820.096 allowance VND. Proposed phase cap is 5,000 VND, enforced through at most $0.08 run/day/month under the verified conservative allowance. This does not guarantee the full 84-request plan fits. See [EVALUATION_BUDGET.md](EVALUATION_BUDGET.md).

Before any execution, verify the private prerequisites listed in the budget document. The owner must explicitly authorize this phase and stage. If authorization or any prerequisite is missing, stop. Do not set flags based on the presence of an API key or a historic credit balance.

## Only after separate explicit approval and prerequisite verification

Copy the non-authorizing example to an ignored local file:

```powershell
New-Item -ItemType Directory -Force artifacts/private/phase0525 | Out-Null
Copy-Item configs/evaluation/phase0525-authorization.example.json artifacts/private/phase0525/authorization.json
```

After approval, the operator records `owner_authorized: true`, the exact current plan fingerprint, `allowed_stages: ["smoke"]`, `max_attempts: 4`, `max_vnd: 5000`, all three `limits_usd` as `0.08`, and a UTC ISO `valid_until` within 24 hours. Set each prerequisite flag true only with fresh evidence: pricing, credit eligibility/expiry, auto-reload disabled, billing, permissions, model availability, hard ceilings, normalized usage and FX/tax allowance. No API key belongs in this file. Keep the existing local key mechanism.

The exact proposed first live command is:

```powershell
python -m src.evaluation.live_runner run --stage smoke --execute --authorization artifacts/private/phase0525/authorization.json
```

This sends at most four requests and stops. It never purchases credit. It does not enable the later stages. Failed or uncertain attempts are not retried automatically; inspect private diagnostics and preserve reservations. Ctrl+C cancels active work; an unclean kill can leave pending full liabilities, which must remain counted. Export after a failure or interruption:

```powershell
python -m src.evaluation.live_runner export --live
python -m src.evaluation.live_runner scores --live
```

Inspect `evaluation.sqlite` and operator-only `exports/request-metrics.jsonl` for all attempts and costs. The latter includes configuration labels and must stay out of the blinded review. `blind-transcripts.jsonl` has opaque candidate IDs and `human-scorecards.jsonl` starts with null scores. Check privacy manually before sharing even the blinded files: pattern redaction does not guarantee anonymization. Keep `unblinding.json` private. Add pseudonymous reviewer scores and behavioral evidence using the rubric; re-export preserves existing cards and response IDs.

After locking human ratings, an explicit operator command can show configuration aggregates:

```powershell
python -m src.evaluation.live_runner scores --live --unblind
```

## Conditional later stages

Each stage requires new owner stage permission, successful completion and human review of its predecessor, unchanged fingerprints and sufficient remaining phase budget. Do not increase the phase USD ceiling or delete the ledger. Update the same authorization file between invocations, not during a run; any mid-run change stops further dispatch. A new expiry still requires fresh prerequisite checks.

- C/D: add `cd` to `allowed_stages`, `smoke` to `reviewed_stages`; cumulative attempt cap at most 28. Command: `python -m src.evaluation.live_runner run --stage cd --execute --authorization artifacts/private/phase0525/authorization.json`.
- A/B: add `ab` and reviewed `cd`; cumulative attempt cap at most 44. Use the same command with `--stage ab`.
- Free-form: add `free` and reviewed `ab`; cumulative attempt cap at most 84. Explicitly select the human-approved variant, for example `--stage free --variant B`. B is an example, not a recommendation. The free-form stage has at most 40 requests shared across variants and invocations. Each invocation has an isolated in-memory session; within it, prior turns persist. `/interrupt`, `/cost`, `/exit` are local commands, not inference requests. There is no autonomous heartbeat.

The unchanged ceilings can block these stages far short of completion. Incomplete pairs are marked and cannot establish a winner. Do not change prompts, profiles, corpus, pragmatic guidance, model or token limits to bypass a stop. Report insufficient evidence.

After authorized execution and human review, produce `PRELIMINARY_LIVE_RESULTS.md` with sanitized reviewed excerpts, per-dimension human coverage, paired rationale, reported versus estimated tokens, sample sizes and empirical latency distributions, conservative versus usage-based costs, failures and limitations. Keep raw live packets and maps local. Only then recommend a development direction; the current preparation chooses no winning configuration and makes no intelligence feasibility claim.
