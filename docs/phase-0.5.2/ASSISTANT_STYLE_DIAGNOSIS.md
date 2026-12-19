# Phase 0.5.2.5-A — Assistant-style convergence audit

**VERIFIED offline inspection; zero additional inference and no credential access.** Baseline owner feedback and live metadata are summarized in [STAGE1_REVIEW_ANALYSIS.md](STAGE1_REVIEW_ANALYSIS.md). The owner found all four cold-start greetings generic and insufficiently characterful. No numeric human scores or general intelligence conclusion follow from those four samples.

## Structural audit

| Contributor | Confirmed implementation | Causal interpretation |
| --- | --- | --- |
| Core identity projection | context.py:60–63 projects identity, personality, style, interests, values and boundaries into mandatory system context. No Stage 1 omissions. | UNVERIFIED that model attention to these traits is sufficient; absence of profile is not supported. |
| Runtime contract | context.py:7–30 combines privacy/truth boundaries, strict JSON, proposal/memory rules and peer-conversation instructions. It already discourages service offers and formulaic questions. | UNVERIFIED that procedural instructions crowd out expressive choices. Token length alone is not an attention measure. |
| Personality descriptions | Original/V2 differ; V2 includes pronouns, independent views, humor, listening and boundaries. | UNVERIFIED whether descriptions elicit distinctive behavior on discriminating situations. They did not yield owner-approved greetings in this sample. |
| Conversational objectives | The compiler projects a generic fallback intention when State.intention is empty. Profile interests are static interests, not a selected active topic. | Plausible UNVERIFIED reason for handing topic selection back to the viewer. |
| Initial self/emotion | State starts revision 0, emotion bình thản, paused false; current_self includes emotion/revision. | No evidence that calm emotion itself causes generic replies; keep it identical in both experimental arms. |
| Topic initialization/projection | State.topic exists and Store.mutate accepts it. The context compiler does not project it into any message. Runtime uses it only in optional creative retrieval, disabled in the frozen configuration. | VERIFIED projection gap for a topic-only manipulation; UNVERIFIED contribution to previous live behavior. |
| Intention initialization | State.intention is a free string up to 160 characters and becomes active_intention. Nonempty intention is mandatory. Model Proposal.intention is instead a limited enum. | An operator can seed a synthetic topical intention without changing contracts. Subsequent model proposals can replace it; do not assume persistence. |
| Autonomy | Profile autonomy=false; Stage 1 scheduled no heartbeat. Viewer-triggered replies may still take initiative. | Disabled idle inference is not a prohibition on offering a topic inside a reply. Enabling autonomy is not a supported fix. |
| Social defaults | Store.observe creates relationship summary No closeness inferred. No pre-established relationship or history is fabricated. | Warmth/continuity has little established context; inventing closeness would invalidate the comparison. |
| Structured Decision | action, speech, proposal and memory_proposals are schema constrained. Gateway requests JSON; Runtime validates before presentation. | UNVERIFIED schema/expression tradeoff. Technical validity does not assess naturalness. |
| Output constraints | Decision speech is at most 3,000 characters; wire maxOutputTokens=768 includes structured output and documented thinking. All four Decisions parsed successfully. | No recorded context truncation; original finishReason/raw envelopes were not retained, so do not assert a model-side termination cause. |
| Common generation | Same requested gemini-3.5-flash-lite, minimal thinking, timeout 30; temperature/topP omitted. | Neither omitted sampling value is known to be zero. Model/thinking effects have not been isolated. |

## Most informative distinction

The architecture has nonempty **profile.interests**, but no separate current_interests field. It stores a topic that is not directly visible to the model. Thus three notions must remain distinct: static personality interests, stored topic, and the active_intention text actually supplied to inference.

Offline comparisons confirm that changing only stored topic leaves compiled messages identical when revision is matched. A synthetic topical intention does change the model-visible data. This provides a concrete state hypothesis without adding a cognitive mechanism. It does not show that state seeding improves naturalness; that remains **NOT RUN**.

B/C had no selected cultural context in the greeting. Reconstructed normalized messages were identical, so that comparison had no active cultural treatment. D added guidance/framing, but its observed greeting was still judged generic. The shared greeting → acknowledgment → topic-question pattern is a behavioral observation, not proof of a single internal model cause.

## Evidence and boundaries

- [Offline preparer](../../scripts/prepare_character_diagnosis.py) uses the existing Store, context compiler and cultural engine; no provider/Gateway is instantiated and no authorization/key file is read. It refuses execution flags.
- [Cold-start artifacts](diagnostic-preparation/cold-start-contexts.json) and [diffs](diagnostic-preparation/cold-vs-seeded.diff) contain synthetic inputs, never original live responses or private histories. They are not recovered live request bodies.
- [Manifest](diagnostic-preparation/manifest.json) freezes source hashes, model/generation settings, scenario gates and estimated liabilities. Only development diagnostic data and public source/configuration files enter preparation.
- Existing regression/workspace checks are integrity/software validation, not use of held-out prompts as diagnostic scenarios. The diagnostic preparer never opens benchmarks/datasets/*.jsonl; the existing 100-case development set and all 36 held-out cases remain unchanged.

No profile, runtime prompt, corpus, pragmatic guidance, generation configuration or cognitive architecture has been modified. No paid judge or new agent is introduced. Next comparisons are specified in [DIAGNOSTIC_EXECUTION_PLAN.md](DIAGNOSTIC_EXECUTION_PLAN.md); none is authorized by this preparation.

## Generation hypotheses: potential controlled comparisons, not configuration changes

| Possible factor | Future contrast | Controls and limitations |
| --- | --- | --- |
| Thinking | Frozen minimal versus one independently verified supported higher level on the same model | Same state/profile/messages and 768 output ceiling. More thinking can reduce remaining speech capacity or cause truncation; inspect completion and usage rather than calling this a pure intelligence test. Missing thinking metadata remains unknown. |
| Sampling | Current omitted sampling versus one explicit model-supported setting, if justified | Vary only one supported parameter at a time; do not simultaneously change temperature/topP. The omitted server defaults are unverified, not zero. Unsupported/ignored settings would not be a valid treatment. |
| Output capacity | Current ceiling versus one separately approved ceiling | This changes maximum liability and structured-metadata/speech capacity. A longer output or fewer invalid Decisions is not automatically more natural. No new value is selected now. |
| Model | Frozen requested model versus one freshly verified Gemini candidate only after state/context evidence | Same scenario/profile/context-selection policy where supported. Tokenizers, server defaults and implementation differ, so request equality is not perfect experimental isolation. Reprice at the highest candidate rates before authorization; do not reuse the current per-request cost ceiling. |

A possible screening template is two fixed development scenarios × two conditions × three paired repeats = 12 future requests per factor. This is not selected, funded, included in the 42-request conditional ladder or authorized. Freeze a separate fingerprint and exact settings only if earlier evidence justifies the comparison. No model, thinking level, sampling or output limit has been changed in this phase.
