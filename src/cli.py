import argparse
import asyncio
import json
import os
from pathlib import Path
import yaml

from src.benchmark.runner import Runner
from src.benchmark.schema import Case
from src.budget import Budget, Limits
from src.cost_model import D, Price, Workload, estimate
from src.providers import MockProvider, HTTPProvider
from src.simulation.engine import simulate
from src.evaluation.scoring import evaluate_ratings


def load_price(data):
    return Price(**{k: D(v) if v is not None and k != 'cache_minimum_tokens' else v for k,v in data.items()})


def main():
    parser = argparse.ArgumentParser(description="Phase 0.1 research; no paid calls by default")
    commands = parser.add_subparsers(dest="command", required=True)
    bench = commands.add_parser("benchmark")
    bench.add_argument("--config", default="configs/benchmarks/mock.yaml")
    bench.add_argument("--run-id", default="mock-smoke")
    bench.add_argument("--execute", action="store_true", help="Execute mock; live requires owner-authorized config and positive limits")
    bench.add_argument("--split", choices=["dev", "heldout"], default="dev")
    bench.add_argument("--limit", type=int)
    sim = commands.add_parser("simulate")
    sim.add_argument("--real-time", action="store_true")
    sim.add_argument("--duration", type=int, default=7200)
    sim.add_argument("--strategy", choices=["all", "every_message", "batch", "selective", "adaptive"], default="all")
    sim.add_argument("--output", default="benchmarks/results/simulation_mock.json")
    score = commands.add_parser("score")
    score.add_argument("ratings", help="JSONL human/LLM rating rows")
    cost = commands.add_parser("cost")
    cost.add_argument("--config", default="configs/models/candidates.yaml")
    cost.add_argument("--workload", help="YAML workload settings; omitted values use normal scenario")
    args = parser.parse_args()
    if args.command == "benchmark":
        config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
        cases = [Case.model_validate_json(line) for path in sorted(Path("benchmarks/datasets").glob("*.jsonl")) for line in path.read_text(encoding="utf-8").splitlines() if line]
        cases = [c for c in cases if c.split == args.split][:args.limit]
        if not cases:
            raise ValueError("No benchmark cases selected")
        price = load_price(config["price"])
        private = Path("benchmarks/results/private")
        private.mkdir(parents=True, exist_ok=True)
        limits = Limits(**{k: D(v) for k,v in config.get("limits_usd", {}).items()})
        budget = Budget(private / "budget.sqlite", limits)
        is_mock = config.get("provider", "mock") == "mock"
        if is_mock or not args.execute:
            provider = MockProvider()
            if not is_mock:
                # Dry runs must fingerprint live identity without reading a credential.
                provider.is_mock = False
        else:
            if not config.get("owner_authorized") or not config.get("billing_ceiling_verified") or not config.get("research_permission_verified") or min(limits.run, limits.daily, limits.monthly) <= 0:
                raise ValueError("Live execution requires explicit owner authorization, verified ceilings and positive limits")
            key = os.environ.get(config["key_env"])
            if not key:
                raise ValueError("Required credential not configured; key value is never logged")
            provider = HTTPProvider(config["adapter"], config["base_url"], key, config.get("timeout_seconds", 30))
        runner = Runner(private / "runs.sqlite", budget, price, args.run_id, config, config.get("personality", "standard"))
        result = asyncio.run(runner.run({config["model"]: provider}, cases, config.get("repeats", 1), config.get("seed", 17), not args.execute))
        if args.execute:
            runner.export(private / args.run_id)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "simulate":
        if args.real_time and args.strategy == "all":
            raise ValueError("Choose one strategy for a two-hour real-time replay")
        strategies = ["every_message", "batch", "selective", "adaptive"] if args.strategy == "all" else [args.strategy]
        result = [asyncio.run(simulate(s, Price(D('.1'), D('.5')), args.duration, realtime=args.real_time)) for s in strategies]
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
        print(json.dumps([{k:v for k,v in row.items() if k != 'trace'} for row in result], indent=2))
    elif args.command == "score":
        rows = [json.loads(line) for line in Path(args.ratings).read_text(encoding="utf-8").splitlines() if line]
        print(json.dumps(evaluate_ratings(rows), indent=2))
    else:
        config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
        work_data = yaml.safe_load(Path(args.workload).read_text(encoding="utf-8")) if args.workload else {}
        decimal_fields = {"hours_per_day", "rpm", "cached_ratio", "cache_write_ratio", "retry_overhead", "failed_input_billed_fraction", "failed_output_billed_fraction", "cache_storage_hours", "gpu_idle_hours", "usd_vnd", "budget_vnd"}
        work = Workload(**{k:D(v) if k in decimal_fields else v for k,v in work_data.items()})
        print(json.dumps({m["id"]: estimate(load_price(m["price"]), work) for m in config["models"]}, indent=2, default=str))


if __name__ == "__main__":
    main()
