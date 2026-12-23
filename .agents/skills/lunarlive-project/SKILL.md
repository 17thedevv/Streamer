---
name: lunarlive-project
description: Orient work in LunarLive when asked about product goals, architecture boundaries, repository navigation, roadmap status, or the next owner decision.
---

# LunarLive project

Use this skill for orientation, status and scope questions. For a focused change,
use the domain skill that owns the change.

## Find the current path

- Start with [AGENTS.md](../../../AGENTS.md) for scope and the [V2 product roadmap](../../../docs/roadmap/ROADMAP_V2.md) for the current milestone, product priorities and decision sequence. Find the newest relevant acceptance report and compare its scope with recent Git history and the checked-out implementation.
- Use the [README](../../../README.md) for local launch and verification commands, and [module ownership](../../../docs/architecture/MODULE_BOUNDARIES.md) for the cognitive components. Nguyệt's product path is the [terminal launcher](../../../src/cognitive/nguyet.py). The [Cognitive Lab](../../../src/cognitive/lab.py) exposes controls for research. [Benchmark, score, simulate and cost](../../../src/cli.py) are separate CLI workflows.
- Follow the path in use through `configs/`, `src/` and the matching `tests/`. Use `docs/phase-*/` for dated evidence, `benchmarks/` for evaluation and `research/` for provenance of cost and provider assumptions. Use the [activation guide](../../../docs/engineering/PROJECT_SKILLS.md) to choose the implementation workflow.
- Prioritize a recognizable Vietnamese voice, continuity, appropriate initiative and feasible latency and cost. Preserve the LLM's semantic role and the application's authority over state and execution. Ground status in what an operator can run locally and what the owner has accepted.

## Validate and complete

Give the applicable entry point, latest milestone evidence, open gate and owner
decision with source links. Report implementation, offline validation and owner
acceptance individually. Check for stale phase reports, especially when an old
blocked gate or a lab default differs from the current Nguyệt path. For edits,
run the repository-wide checks in AGENTS.md.
