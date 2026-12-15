# Evidence index

## Research evidence

- `research/evidence/source_records.json`: 48 official source URLs, retrieval
  date, original paraphrase, status and evidence scope. Unavailable pages are
  explicitly UNVERIFIED. This is a curated research snapshot, not full page archives.
- `research/SOURCES.md`, provider CSV/profiles: 18-provider findings and source IDs.
- `research/COMMERCIAL_USAGE.md` and `SUBSCRIPTION_ANALYSIS.md`: contract/plan limits.
- `research/COST_SCENARIOS.csv`: 44 valid estimated scenarios with rates, cash,
  throughput affordability and exhaustion; exclusions in CACHE_SCENARIOS_SKIPPED.
- `research/PROMPT_LENGTH_ANALYSIS.csv`: actual character/byte measurements and
  explicitly assumed token proxies; quality comparison NOT RUN.

## Dataset and software evidence

- `benchmarks/datasets/manifest.json`: deterministic counts and file SHA-256 values.
- `benchmarks/DATASET_CARD.md`: coverage, synthetic origins and holdout limitations.
- `benchmarks/rubrics/QUALITY_RUBRIC.md`: scoring, blind procedure and rejection gates.
- `tests/`: offline calculation, persistence/concurrency, adapter, suite, evaluation
  and simulation checks. HTTP tests use MockTransport only, not live endpoints.
- `benchmarks/results/simulation_mock.json`: four accelerated 7,200-second traces;
  all cost/token/quality fields clearly identified as mock estimates/proxies.
- `benchmarks/results/mock_validation.json`: whole-dataset infrastructure checks;
  no real quality or provider performance score.
- `docs/phase-0.1/verification.json`: captured final verification result and commands.
- `requirements-verified.txt`: direct dependency versions used; not a full lockfile.

## Reproduction commands

```powershell
python scripts/build_dataset.py
python scripts/build_research.py
python scripts/prompt_analysis.py
python -m pytest -q
python scripts/validate_workspace.py
python -m src.cli benchmark --execute --run-id offline-dev-verified
python -m src.cli benchmark --execute --split heldout --run-id offline-heldout-verified
python -m src.cli simulate
python -m src.cli cost --workload configs/benchmarks/workload.yaml
python scripts/run_suite.py --configs configs/providers/claude-haiku-5-5.yaml configs/providers/gpt-6-luna.yaml configs/providers/gemini-2.5-flash-lite.yaml configs/providers/deepseek-flash-peak.yaml configs/providers/groq-gpt-oss-120b.yaml --suite-id five-models-dry-verified --limit 2
```

Use new run IDs when configurations/cases change. Reusing an unchanged ID resumes
without duplicate successful calls. Private SQLite ledgers, full raw outputs,
manifests and unblinding maps remain ignored and are reproducible locally.
Recorded mock durations depend on host scheduling and have no provider meaning.

## Git evidence

Initial repository: empty/unborn, no starting commit. Implementation and final
audit hashes are recorded in `verification.json` after local versioning; use
`git log -2 --oneline` for the final audit commit. A commit cannot contain its own
hash, so evidence records the reviewed implementation parent revision. No remote
push was performed.
