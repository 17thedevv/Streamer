# Livestream grounding audit — Phase 0.5.2.6

Status: **VERIFIED** offline architecture inspection. Character improvement: **NOT RUN**.
Scope: preparation only; no credential access, paid inference, Stage 2, prior unblinding,
hold release, personality edits or production integration.

## Baseline evidence and its limits

Owner review: all four Stage 1 greetings were generic; both cold-start pilot responses
were unnatural and inappropriate for a livestream. These are qualitative owner findings,
not numerical scores. Both pilot sessions used B, empty history, no pragmatic guidance
and no situational frame. No ongoing segment was represented. The earlier inspection
and the owner's supplied phase brief establish this baseline; this preparation does not
open private responses or the unblinding map. No causal improvement has been established.

## Architecture inspection

| Projection | VERIFIED implementation | Consequence / limitation |
| --- | --- | --- |
| SituationFrame | `src/cognitive/pragmatics.py`: kind unspecified/simulated_livestream/fictional, description <=180 characters; unknown fields rejected | Host, remote viewer and segment fit in semantic description; no typed role/activity fields. No new awareness subsystem is needed for this preparation. |
| Identity / Self Model | `context.build`: frozen profile identity, personality, style, interests, values and boundaries are mandatory system data; current_self contains emotion and revision | AI identity is explicit; host role is absent unless a frame supplies it. State.topic is not directly projected; this phase does not change that. |
| Social Model | `Store.social`: viewer ID/name and evidence-backed relationship summary; a fresh viewer has "No closeness inferred" | Visibility controls privacy, not host/viewer role. A remote chat participant need not be a known friend. |
| Runtime environment | `framing`: text interaction, sensors false, external_broadcast_verified false, physical location/activity unknown | These are the available runtime facts. A simulated stream cannot certify real broadcasting or sensory experience. |
| Active intention | Nonempty State.intention is mandatory priority 75; empty state uses optional "respond or remain silent" | Seeding changes meaning, selection obligation and ordering; it is not a perfectly isolated semantic intervention. |
| Conversation history | Viewer events and acknowledged presented character speech; latest/relevant turns compete for remaining context | Initial history is genuinely empty. Continuity requires actual subsequent turns, not invented conversation. |
| Autonomy Engine | `Runtime.heartbeat`: explicit profile autonomy, idle interval, participant and queue/inference gates | Frozen V2 has autonomy=false; this preparation schedules no worker or heartbeat. Seeding an intention does not enable autonomous calls. |
| Decision / authority | Strict Decision with speak/listen/wait, bounded speech, optional revision/event-bound proposal and memory candidates | Role framing grants no state, identity, budget or memory authority. Proposals are not consent. |
| Expression | Runtime validates complete structured output, commits under revision lock, presents speech with acknowledgement; exact-repeat suppression | Correct JSON and presentation do not establish naturalness. Whole-response validation affects usable speech latency. |

## Confirmed gaps versus hypotheses

**VERIFIED:** old B had no host/remote-chat/segment frame. Privacy=true did not express
a livestream role. Empty history supplied no ongoing topic; stored topic itself was not
model-visible. Frames require pragmatic guidance. Identity and current emotion alone
do not explicitly describe the intended host situation.

**UNVERIFIED:** this omission caused generic language; structured output encourages
assistant habits; a frame or seeded intention will improve Vietnamese delivery.
The model can still infer a stream from a viewer's words. No claim that the model
was incapable of that inference follows from the missing frame.

The new controls hold guidance constant across L0/L1/L2. They are not a clean
repetition of old B, because that pilot lacked guidance. See
[context design](LIVESTREAM_CONTEXT_DESIGN.md), [expression audit](SPOKEN_EXPRESSION_AUDIT.md)
and [diagnostic plan](LIVESTREAM_DIAGNOSTIC_PLAN.md).

**VERIFIED software limitation:** a separate L1 three-turn runtime fixture retained both
prior character lines and the immediately preceding viewer message, but dropped the
oldest viewer message at turn three (`selection_budget`). All mandatory layers remained.
The fixture is deliberately short test output, not model speech. A successful cycle and
first-turn headroom do not prove complete contextual continuity; selected character
speech can outlive the viewer line that prompted it. This phase records the existing
selection behavior without changing the compiler, frozen budgets or architecture.

## Evidence boundary

Reproducible synthetic compiled inputs and source fingerprints are in
[livestream-preparation/manifest.json](livestream-preparation/manifest.json).
These are not real Gemini request captures. The preparation reads no held-out cases;
the required existing regression suite/validator perform their existing dataset integrity
checks without supplying held-out text to this experiment or changing any dataset.
Mock regression results are software evidence only. Existing architecture, original
evaluation artifacts, profiles, corpus, guidance, generation settings and cost holds are preserved.
