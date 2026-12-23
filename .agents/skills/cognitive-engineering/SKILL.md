---
name: cognitive-engineering
description: Develop or debug LunarLive cognitive runtime, Self Model, Dynamic Context, social state, attention, intention, autonomy, structured decisions, or expression.
---

# Cognitive engineering

Use this skill for turn processing, state transitions, context selection and
delivery. Add `memory-engineering` for eligibility or data lifecycle changes and
`conversation-evaluation` for behavioral comparisons. Use
[retrieval-engineering](../retrieval-engineering/SKILL.md) to diagnose an opted-in
search result before the compiler receives it.

## Workflow

1. Reproduce through the affected entry point. [Nguyệt](../../../src/cognitive/nguyet.py) queues terminal input before journaling each processed turn, attributes replies and suppresses repeats per viewer. [Cognitive Lab](../../../src/cognitive/lab.py) exercises broader runtime controls. Read the [loop](../../../docs/architecture/COGNITIVE_LOOP.md) and [contracts](../../../docs/architecture/DATA_CONTRACTS.md) for the invariants involved.
2. Trace event origin, viewer, thread and visibility through queue admission, the state revision, selected and omitted Context IR, the actual compiled messages, the validated decision and acknowledged expression. Inspect [runtime](../../../src/cognitive/runtime.py), [compiler](../../../src/cognitive/context.py) and [store](../../../src/cognitive/store.py) at the first divergence. For a compact compiler treatment, locate its [experiment entry point](../../../src/cognitive/context_experiment.py) separately from the default.
3. Keep identity operator-owned. The Self Model combines the profile with bounded mutable state, and the social layer supplies filtered viewer information. Preserve mandatory layers and the trust boundary, order acknowledged turns chronologically and bind proposals to the current stimulus and revision. Let the LLM interpret intent, choose `speak`, `listen` or `wait`, and propose narrow state updates. Keep scheduling, validation, atomic commit and sink acknowledgment local. Test idle initiative through its opt-in policy, active participant and cooldown.
4. Check common failure points. Later queued messages can contaminate an earlier prompt, stored fields may be absent from compiled context, history pressure can displace essential layers, stale decisions can race a state change, and interrupted speech can differ from generated speech. Fail explicitly on mandatory context overflow and preserve request and presentation attribution.
5. When repairing recovery, check the event receipt after transcript pruning, profile and database ownership on reopen, and emotion/intention across viewer, thread and visibility changes. Fault both the primary storage write and its reporting path. A trace failure cannot own worker liveness.

## Validate and complete

Replay with an ephemeral mock and check actual messages and committed state.
Select the relevant [runtime](../../../tests/test_cognitive_runtime.py),
[hardening](../../../tests/test_cognitive_hardening.py),
[Nguyệt](../../../tests/test_nguyet.py), or
[context optimization](../../../tests/test_context_optimization.py) regressions,
then run AGENTS.md checks. A fix is ready when the normal entry point preserves
scope, order, trust, stale-state handling and acknowledged output under the
relevant failure conditions. Behavioral improvement requires separate evidence.
