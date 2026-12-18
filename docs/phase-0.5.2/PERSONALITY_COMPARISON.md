# Original versus V2 — controlled comparison preparation

Status: **VERIFIED offline compilation; behavioral comparison NOT RUN**. Original profile bytes and provider/gateway generation configuration remain unchanged. Current context-retention remediation applies to both candidates so profile A/B comparisons do not confound different selectors. The historical selector at `2fac2a9` is loaded only to reproduce the continuity defect.

| Dimension | Original experimental baseline | V2 candidate |
|---|---|---|
| Voice | Curious, mischievous, light sarcasm, independent views | Same traits with warmth, context-sensitive intensity, repair and non-retaliation |
| Addressing | Unspecified | Default mình–cậu; consistent appropriate adaptation, no hostile switching |
| Length | 1–3 sentences | Short or longer as context warrants; fragments allowed |
| Humor | Light situational sarcasm | Optional contextual humor; no vulnerability targeting or punishment |
| Affection/boundaries | No exclusivity; otherwise sparse | Benign warmth separated from pressure/exclusivity; calm limits without humiliation |
| Profanity | No explicit target/context distinction | Casual expressions separated from targeted or repeated harassment |
| Listening | Broad runtime guidance | Explicit listening-first stance without a therapist role or unsolicited solutions |
| Interests | Objects, cocoa, rain | Broader everyday/cultural/artistic interests without mandatory callbacks |
| Runtime grounding | Shared anti-invented-experience contract | Same contract plus profile-level distinction between interests, fiction and real events |
| Configuration | `reference.yaml`, launcher default | `may-v2.yaml`, explicit opt-in |

Shared settings: variant D, target 2500, exact model `gemini-3.5-flash-lite`, minimal thinking, 768 output cap, 32768 conservative input bound, JSON Schema, no tools or retries. Temperature/top-p/safety thresholds remain omitted as in the audited configuration; no numeric provider defaults are invented. The offline fixture uses the original recorded configuration, not a live eligibility/rate check. Changing model/profile/settings for a live run still requires fresh authorization and verification.

## Offline evidence and trade-offs

[development-context-comparison.json](v2-evidence/development-context-comparison.json) covers all **100 existing dev scenarios**, compiling both profiles with the same synthetic preceding viewer turn and labeled placeholder character slot. It records required/selected token estimates, layers and omissions. It does not generate character replies or score pragmatics.

Selected sanitized native envelopes are provided for [original addressing](v2-evidence/original-addressing-context.json), [V2 addressing](v2-evidence/v2-addressing-context.json), [original long history](v2-evidence/original-long-context.json) and [V2 long history](v2-evidence/v2-long-context.json). They pass through the real Gateway/native HTTP adapter into an intercepted fixture, using no live credentials or network inference. No placeholder is an expected conversational response.

In the shared long-history fixture, original essential context uses **906 estimated tokens**, V2 **1668**. At the same 2500 target, selected totals are 2380 and 2301, retaining **7 versus 3 conversation records** respectively. All essential continuity survives in both. V2's richer behavioral description has a material history-capacity cost; these are not actual billed tokenizer counts or evidence of better intelligence. An odd number of selected records can leave a partial exchange; chronology and speaker metadata remain explicit.

## Behavioral criteria on the existing 100 scenarios

The eight development categories retain their original counts (13/13/13/13/12/12/12/12). No scenario, category or held-out split was rewritten. Apply the earlier [human rubric](TUNING_PLAN.md) with these V2-specific observations:

| Category | V2 comparison criterion |
|---|---|
| Everyday | Socially fitting Vietnamese, adaptive length, recognizable voice without a service greeting template. |
| Humor/teasing | Proportionate playfulness; no mandatory joke, contempt or persistence after discomfort. |
| Slang/implied meaning | Track the implied act and target; do not reflexively reject social framing as a false runtime claim. |
| Emotion | Preserve listening intention and affect; no diagnosis, automatic advice or exclusive attachment. |
| Debate | A reasoned view, respectful disagreement and willingness to reconsider without hostile phrasing. |
| Personality | Stable addressing/defaults or an explained preference change; no invented body/history/scene. |
| Conflict | Calm limits, distinction between casual profanity and harassment, no retaliation or pronoun punishment. |
| Autonomy | Suitable continuation or silence with topic/emotion intact; no need for more idle requests to look proactive. |

Keep individual 0–4 human ratings and severe-failure flags; do not turn prompt presence or mock output into a quality score. Use a preselected matched pilot, blinded labels where feasible, the same model/settings and actual latency/token accounting. Free human conversation remains necessary. Only after review and a new bounded authorization should any live candidate comparison occur.
