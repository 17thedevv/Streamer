# LunarLive

Nguyệt is the first livestream character. Open her local mock session from the repository root:

```powershell
python -m src.cognitive.nguyet --ephemeral
```

Use `/help` for context, cost and session controls. See [Nguyệt's local MVP](docs/phase-0.5.2/NGUYET_MVP.md).
Run the two-viewer rehearsal with `python -m src.cognitive.nguyet --ephemeral --script configs/cognitive/nguyet-demo.txt`.

Run the integrated local rehearsal with memory, shared chat and cultural
reference using the local preset.

```powershell
python -m src.cognitive.nguyet --ephemeral --local-config configs/cognitive/nguyet-local.yaml --script configs/cognitive/nguyet-local-demo.txt
```

The same launcher supports `--autonomy` for mock idle initiative and
`--voice windows-vi` for playback using an installed Vietnamese Windows voice.
`--voice mock` exercises that playback boundary with a synthetic cue. All are
opt-in mock modes. [Local features, readiness and acceptance](docs/engineering/MARATHON_STATUS.md)

Use `/state` to inspect the active scope and `/correct ID <new preference>`
after a viewer provides a new consented statement. The `--grounded-memory`
experiment tests callback retrieval. Use `--character path/to/profile.yaml`
with mock and a fresh session to load an alternative profile.
[Deep engineering evidence](docs/engineering/DEEP_MARATHON_STATUS.md)

Nguyệt's mock terminal also offers opt-in CPU embedding retrieval with
`--retrieval hybrid` or `--retrieval semantic`. See the
[installation, local demo and benchmarks](docs/retrieval/INTEGRATION_GUIDE.md).

Phase 0.4 now provides a local Cognitive Lab (mock by default):

```powershell
python -m src.cognitive.lab
python -m src.cognitive.lab --ephemeral --script configs/cognitive/demo.txt
python -m src.cognitive.lab --ephemeral --variant C --context-target 4000
```

Type Vietnamese normally; `/help` lists viewer simulation, memory, context, state,
trace, pause/resume/reset and cost controls. Default records are private and stored
under ignored `artifacts/private/cognitive`. The deterministic mock validates
infrastructure; it is not evidence of conversational intelligence. Fresh Phase 0.4
spending authorization is required for live Gemini. See
[Cognitive Architecture V1](docs/architecture/COGNITIVE_ARCHITECTURE_V1.md).

Vietnamese AI VTuber intelligence research, cost modeling and offline evaluation. Paid API calls
require a bounded approval. Nguyệt's development pilots record live responses and timings for
review. Broader quality and production readiness are open.

Start with [the final report](docs/phase-0.1/FINAL_REPORT.md),
[acceptance gates](docs/phase-0.1/ACCEPTANCE_CHECKLIST.md),
[provider matrix](research/PROVIDER_MATRIX.csv) and [cost analysis](research/COST_ANALYSIS.md).
Current evidence supports a **CONDITIONAL GO for authorized intelligence testing**;
production feasibility remains BLOCKED. Nothing in this phase implements avatars,
livestream platform integration, payment collection or a production UI.

## Setup and offline checks

Python 3.11+; commands below run from the repository root. A virtual environment is
recommended. Exact direct versions used are in `requirements-verified.txt`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/validate_workspace.py
```

With dependencies already available:

```powershell
python -m src.cli benchmark --limit 5
python -m src.cli benchmark --execute --run-id mock-dev
python -m src.cli benchmark --execute --split heldout --run-id mock-heldout
python -m src.cli simulate
python -m src.cli cost --workload configs/benchmarks/workload.yaml
```

The first benchmark command is dry-run. `--execute` uses the mock configuration
unless a different config is selected. Mock calls cost zero and do not establish
model quality, provider speed or real speech performance. Local ledgers and raw
responses are ignored under `benchmarks/results/private/`. Do not share the
unblinding map or raw config manifests with qualitative raters.

Rebuild deterministic artifacts:

```powershell
python scripts/build_dataset.py
python scripts/build_research.py
python scripts/prompt_analysis.py
```

Research regeneration uses the curated documented snapshot; it does **not** fetch
current prices. Recheck official sources and update evidence before changing live
pricing. `COST_SCENARIOS.csv` has 44 estimated valid scenarios and a separate file
records 28 skipped cache scenarios. Initial cash on unknown-deposit rows is only
a usage-cost lower bound. Costs exclude TTS, electricity, hardware and taxes.

## Cross-model comparisons

Seven disabled candidate configs are in `configs/providers/`. Dry runs need no
credentials. Example for five distinct models, no network inference:

```powershell
python scripts/run_suite.py --configs configs/providers/claude-haiku-5-5.yaml configs/providers/gpt-6-luna.yaml configs/providers/gemini-2.5-flash-lite.yaml configs/providers/deepseek-flash-peak.yaml configs/providers/groq-gpt-oss-120b.yaml --suite-id five-models-dry --limit 5
```

The suite applies per-model native parameters/prices, shared scenario inputs,
stable shuffled blind IDs, repeated trials, a shared run budget, and persistent
resume fingerprints. Defaults use three trials. See [rubrics](benchmarks/rubrics/QUALITY_RUBRIC.md)
for JSONL rating input and `python -m src.cli score path/to/ratings.jsonl`.
Human and optional LLM judge scores remain separate; severe safety/privacy flags
reject regardless of weighted quality.

## Live execution prerequisites

The owner must first authorize concrete USD run/day/month inference limits. Current
flags are all false and budgets all zero. After permission, verify API model IDs,
provider benchmarking/commercial terms, country/audience constraints, exact tier,
cache-write and reasoning cap semantics. Configure `owner_authorized`,
`research_permission_verified`, `billing_ceiling_verified`, and the three budget
limits; retain conservative reconciliation unless `usage_schema_verified` is
supported by the actual provider usage contract. For suite runs supply the shared
limits through `--budget-config`; per-model config limits cannot raise that cap.

Keys are read only from named environment variables; `.env` is not automatically
loaded. `.env.example` contains placeholders. Never place keys in YAML, CLI
arguments, Git or shared exports. Together benchmarking and Featherless Chat
automation restrictions cannot be overridden by project flags.

`--execute` with a live config is the explicit execution switch; dry-run remains
the default. No such live call was made in this phase. Interrupted calls retain
their reservation unless auditable usage justifies reconciliation. A leftover
pending reservation or overrun flag requires manual billing review; deleting the
ledger to regain budget would defeat the control.

## Two-hour simulator

```powershell
python -m src.cli simulate --strategy adaptive --real-time --duration 7200 --output benchmarks/results/private/realtime.json
```

This supports a real-time **mock scheduling replay**, sleeping in one-second
increments so Ctrl+C remains responsive. The normal command accelerates all four
strategies across 7,200 simulated seconds. Neither mode measures actual LLM quality
or TTS. The real-time two-hour mode was not run; the intelligence gate requires a
later representative authorized real-model session.
