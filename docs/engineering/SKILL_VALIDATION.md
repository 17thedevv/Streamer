# LunarLive skill system validation

## Scope and method

Reviewed the tracked repository tree, existing agent instructions, entry points,
configs, tests and historical acceptance evidence. The current source resolved
three important routing decisions. Nguyệt and the lab have distinct terminal
paths. Reduced context variants, pragmatic experiment conditions and the
Original/Extended compiler comparison are separate controls. The active Gemini
MVP books the full reservation while the settlement evaluator records shadow
assessments. [Nguyệt launcher](../../src/cognitive/nguyet.py) · [Lab](../../src/cognitive/lab.py) · [Pragmatic conditions](../phase-0.5.2/EXPERIMENT_VARIANTS.md) · [Compiler acceptance](../phase-1/CONTEXT_OPTIMIZATION_ACCEPTANCE.md) · [Settlement policy](../phase-1/SETTLEMENT_POLICY.md)

Compared each request below with the skill names and activation descriptions,
then traced the chosen workflow and its evidence checks to local source and
tests. The walkthroughs assess routing and procedures. The product regressions
exercise existing software behavior with offline fixtures. Codex discovery was
checked with a local App Server `skills/list` request without starting a model
turn. [Codex App Server skill listing](https://learn.chatgpt.com/docs/app-server#skills)

## Representative requests

| Request | Skill activation | References to load | Workflow and validation |
| --- | --- | --- | --- |
| Diagnose generic assistant-like dialogue | `character-intelligence`, plus `conversation-evaluation` for a planned comparison | [Nguyệt profile](../../configs/cognitive/nguyet.yaml), [assistant-style diagnosis](../phase-0.5.2/ASSISTANT_STYLE_DIAGNOSIS.md), [Vietnamese rubric](../phase-0.5.2/HUMAN_EVALUATION_RUBRIC.md) | Identify a concrete service phrase, repetitive question or generic reaction in a development exchange. Compare the speech with actual compiled state, guidance, selected cultural material and the prior acknowledged turn. Verify any proposed treatment changes the supplied context with [diagnostic tests](../../tests/test_character_diagnosis.py). Classify causality and better human-rated dialogue as UNVERIFIED until supported. |
| Implement persistent viewer memory | `memory-engineering`, plus `cognitive-engineering` if the requested launcher needs a runtime change | [Store](../../src/cognitive/store.py), [privacy](../architecture/SECURITY_PRIVACY.md), [Nguyệt terminal commands](../phase-0.5.2/NGUYET_MVP.md) | First narrow the request to the missing behavior. Local persistence and consented retrieval already exist. Exercise two synthetic viewer IDs, stable source evidence, restart, private/public filtering, negative consent and transitive forget. Use the [memory and lifecycle regressions](../../tests/test_cognitive_review.py). Check the actual launcher command path when exposing a control. |
| Investigate a context continuity regression | `cognitive-engineering`, plus `memory-engineering` if the missing item is an admitted fact | [Continuity report](../phase-0.5.2/CONTEXT_CONTINUITY_REPORT.md), [compiler](../../src/cognitive/context.py), [Nguyệt launcher](../../src/cognitive/nguyet.py) | Reproduce under history pressure, queued input or two-viewer switching. Trace the event, selected item IDs and omissions, chronological wire history and acknowledged turn. Verify mandatory overflow fails before dispatch and a later queued or foreign private turn cannot appear. Use the [Nguyệt](../../tests/test_nguyet.py) and [compiler](../../tests/test_context_optimization.py) regressions. |
| Evaluate two context compiler variants | `conversation-evaluation` and `cognitive-engineering`, with `inference-budget` if live planning is requested | [Development fixtures](../../benchmarks/phase052/development_scenarios.jsonl), [offline evaluator](../../scripts/evaluate_context_optimization.py), [Extended pair plan](../phase-1/EXTENDED_LIVE_VALIDATION_PLAN.md) | Compare Original/Extended against the same snapshot and trace the actual treatment delta. Check trust, chronology, speaker/visibility, memory and protected minima under pressure. Use [compiler and wire tests](../../tests/test_context_optimization.py) and the [blind packet tests](../../tests/test_extended_validation_preparation.py). Offline size figures are ESTIMATED. Provider token savings and behavioral impact for the pair require separate evidence. |
| Prepare a bounded Gemini live session | `inference-budget`, plus `conversation-evaluation` for the blinded pair | [Current authorization procedure](../phase-1/LIVE_AUTHORIZATION_PROPOSAL.md), [MVP gate](../../src/cognitive/nguyet_mvp_live.py), [development policy](../../src/budget/development_policy.py) | Rehearse with a synthetic exposure snapshot and approvals. Verify capacity and scope/packet binding, expiry, attempt max, fixed reservation and independent cumulative/day/month headroom. Run [capacity](../../tests/test_development_capacity.py) and [Scope A](../../tests/test_scope_a_validation.py) fixtures. Real account checks and dispatch require explicit authorization. Phase 1.2.5 remains at owner review. |
| Investigate unexpected token consumption | `inference-budget`, plus `cognitive-engineering` if selection or serialization is implicated | [Token audit](../phase-1/CONTEXT_TOKEN_AUDIT.md), [Gemini usage evidence](../../src/providers/gemini_accounting.py), [settlement policy](../phase-1/SETTLEMENT_POLICY.md) | Trace selector estimates, native request shape, schema, terminal snapshots and posted billing evidence if supplied. Reproduce omitted thinking/cache fields, cumulative updates and interruption with [accounting tests](../../tests/test_mvp_accounting.py). Report estimated token price, held exposure and provider charge individually. |
| Prepare Vietnamese TTS integration | `livestream-engineering`, plus `inference-budget` for operating estimates | [Voice roadmap](../roadmap/ROADMAP_V2.md#phase-3--voice-and-expression), [current terminal limitations](../phase-1/KNOWN_ISSUES.md), [TTS allocation](../phase-1/UPDATED_OPERATING_BUDGET.md#tts-and-operational-reserve) | Prepare a voice and playback acceptance matrix for Vietnamese register, rhythm, first audio, cancellation, acknowledged playback and measured duration. Rehearse text routing and interruption with [terminal tests](../../tests/test_nguyet.py) and [synthetic grounding](../../tests/test_livestream_grounding.py). Audio, voice selection and provider validation are NOT RUN. |
| Implement and verify a roadmap milestone | `project-workflow` and the skill for the affected domain. Add `lunarlive-project` if the scope or milestone is unclear. | [Roadmap](../roadmap/ROADMAP_V2.md), [repository instructions](../../AGENTS.md), and the latest milestone acceptance report such as [Text MVP acceptance](../phase-1/MVP_ACCEPTANCE.md) | Match the active phase and owner authorization. Implement the bounded outcome through its normal entry point, record each acceptance gate and run focused checks followed by the full suite and workspace validator. Review the staged diff, deliver the authorized Git change and report open owner gates. This skill system itself exercises the documentation, verification and Git workflow. |

## Results

| Check | Evidence |
| --- | --- |
| Project discovery | **VERIFIED**. Installed Codex CLI `0.180.0-alpha.5` listed eight enabled repository-scoped skills at the Git root and at `src/cognitive`. Both listings contained the expected manifests and descriptions. |
| Manifest and reference checks | **VERIFIED**. All eight manifests pass the bundled skill-creator validator. Folder names match frontmatter. All 140 relative links and local heading anchors resolve. |
| Instruction fit | **VERIFIED by walkthrough**. All eight requests have a primary path. The evaluation, budget and project skills add specific workflows where applicable. AGENTS.md retains phase, authorization and evidence rules. Existing project references supply detailed procedures. |
| Targeted rehearsals | **VERIFIED offline**. The Nguyệt ephemeral two-viewer demo attributed each mock reply to its viewer and reported zero API calls and zero VND exposure. The compile-only evaluator, run without owner inputs, passed all scope, trust and continuity checks for 200 development turns and three synthetic edge cases per variant. Its wire-size estimates remain ESTIMATED. |
| Regression suite | **VERIFIED**. `python -m pytest -q` passed 265 tests. |
| Workspace validator and holdout | **VERIFIED**. `python scripts/validate_workspace.py` passed with 216 cases, including 36 held-out cases. The dataset and manifest diff against the baseline is empty. Held-out prompts were reserved outside the walkthroughs. |
| Live behavior | **NOT RUN**. No live inference, token-count calls, inference credential access, real ledger changes or authorization changes were part of validation. No voice, platform or conversational quality claims follow from these checks. |
| Model-driven skill activation | **NOT RUN**. The local discovery check establishes availability. Routing was reviewed against representative tasks without a model-driven benchmark of implicit selection. |

See the [activation and maintenance guide](PROJECT_SKILLS.md) for use and future
edits. This infrastructure task ends at owner review before Phase 1.2.5 resumes.
