---
name: conversation-evaluation
description: Design or review LunarLive development evaluations, held-out gates, controlled A/B runs, blinded human scoring, owner sessions, transcript defects, and behavioral regressions.
---

# Conversation evaluation

Use this skill for experiment design, evidence collection and acceptance of
conversation behavior. Add the domain skill that owns a suspected cause.

## Select the evidence path

- For development and final benchmark separation, use the [dataset card](../../../benchmarks/DATASET_CARD.md), [development scenarios](../../../benchmarks/phase052/development_scenarios.jsonl), [benchmark runner](../../../src/benchmark/runner.py) and [scoring](../../../src/evaluation/scoring.py). Keep held-out cases and their families out of prompt selection, debugging and exploratory runs. Freeze code, configuration and criteria before any separately authorized final evaluation.
- For an Nguyệt compiler comparison, use the [context acceptance report](../../../docs/phase-1/CONTEXT_OPTIMIZATION_ACCEPTANCE.md) and [Extended pair plan](../../../docs/phase-1/EXTENDED_LIVE_VALIDATION_PLAN.md). Keep Original/Extended separate from the lab's reduced context A/B/C/D and the pragmatic experiment conditions. Use the [experiment guide](../../../docs/phase-0.5.2/EXPERIMENT_EXECUTION_GUIDE.md) and [staged runner](../../../src/evaluation/live_runner.py) for pragmatic evaluations.
- For owner dialogue, use the [interactive plan](../../../docs/phase-1/INTERACTIVE_CHARACTER_EVALUATION_PLAN.md) and [session template](../../../docs/phase-1/SESSION_EVALUATION_TEMPLATE.md). Follow `inference-budget` for any live preparation or execution.

## Run the comparison

1. Define a behavioral hypothesis, observable defect, comparison unit and acceptance rule. Match scenario, eligible starting history, viewer/state, model, settings and schema unless one is the treatment. Freeze fingerprints and inspect actual compiled treatment deltas. An inactive treatment cannot support a causal claim.
2. Isolate session state across arms and balance or randomize order. Keep arm labels, prompt/config manifests, raw responses, request metrics and mapping private. Give reviewers sanitized chronological presented speech and neutral IDs. Lock independent scores and paired rationale before unblinding. Use rubric dimensions, mark unobservable items and record failed or incomplete pairs. Preserve severe privacy and safety vetoes. [Vietnamese rubric](../../../docs/phase-0.5.2/HUMAN_EVALUATION_RUBRIC.md) · [Benchmark rubric](../../../benchmarks/rubrics/QUALITY_RUBRIC.md)
3. In an interactive session, let the owner lead and capture examples of naturalness, continuity, emotional response, initiative and silence. Correlate privately with omissions, validation, delivery and provider timing. Classify defects by turn and layer, reproduce the earliest supported divergence, and compare paired differences, variation and coverage before choosing a follow-up.

## Validate and complete

Rehearse isolation, failure handling and blinding with
[comparison preparation](../../../tests/test_extended_validation_preparation.py)
or [staged evaluation tests](../../../tests/test_live_evaluation.py).
Run AGENTS.md checks after changes. Report sample, conditions, failures,
observed effects and remaining uncertainty. Offline compilation, mock responses
and passing tests establish software behavior. Conversational quality requires
actual output and qualified human judgment under the stated conditions.
