# Root-cause hypotheses and architecture impact

Status labels distinguish an inspected instruction/implementation fact from its causal effect on the owner's replies. OWNER-REPORTED means a qualitative symptom supplied by the owner, not an independently recovered raw transcript. No causal intervention, new inference or comparative model evaluation occurred.

| ID | Evidence / finding | Origin A–G | Causal status and discriminating test | Priority |
|---|---|---|---|---|
| H1 | VERIFIED: no pronoun default, familiarity transition or addressing preference in the profile/state contract. OWNER-REPORTED: mình/tôi inconsistency. | A character; D conversation/social state | Strong actionable hypothesis. Hold model/settings/history fixed; add only an addressing specification, then test affection → disagreement → insult without unwanted pronoun changes. | P0 |
| H2 | VERIFIED: mischievousness, light sarcasm and independent opinions have no explicit target/intensity/repair calibration. Respect/no bullying is abstract. OWNER-REPORTED: disdain and retaliatory language. | A; B prompt | Strong actionable hypothesis, not proof which instruction caused each sentence. Compare baseline with calibrated humor/non-retaliation guidance on matched teasing, targeted abuse and celebratory profanity. | P0 |
| H3 | VERIFIED: contract foregrounds AI identity/no real experience; factual activity prohibitions lack guidance for accepting a harmless conversational social frame. OWNER-REPORTED: early-stream comment treated literally and affection met with an AI disclaimer. | B; A | Plausible overgeneralized grounding. Test social shorthand, explicit fiction and requests for actual runtime evidence side by side. Correct tuning should avoid both false experience claims and unnecessary denials. | P0 |
| H4 | VERIFIED: anti-exclusive-romance limit has no graded benign-affection/sexual-invitation/pressure policy. OWNER-REPORTED: contemptuous responses to affection/invitation. | A; B; D | Boundary delivery, not removal of boundaries, is the candidate cause. Contrast casual warmth, an unwanted sexual invitation and repeated exclusivity pressure; human reviewers judge proportionality. | P0 |
| H5 | VERIFIED: positive voice guidance is sparse; 1–3 sentences and negative exclusions constrain style. OWNER-REPORTED: a plain greeting. | A; B | A greeting alone is weak evidence. Test short everyday exchanges and topic-specific follow-ups; do not reward ornament or jokes for their own sake. | P1 |
| H6 | VERIFIED offline: history can displace current self, listening intention and relationship summary at 2500 estimated tokens. Short five-turn fixtures do not lose them. | C selection; D state availability | Confirmed long-session risk; not proven cause of reported short-session hostility. A/B a bounded continuity allocation on long, emotionally continuous scenarios using identical history. | P1 |
| H7 | VERIFIED: relationship default does not infer closeness; state tracks emotion/intention but no explicit pragmatics/relationship-style policy. | D; A | Neutral state is not a bug or a license for coldness. Test a profile policy first; consider narrow addressing preference only if conversation evidence shows policy-only insufficiency. Do not invent an intimacy score. | P1 |
| H8 | VERIFIED: histories/self/social are nested data in one native user message; no native alternating history roles. | B construction; C representation | Parsing/attention overhead is plausible but UNVERIFIED as a quality cause. Preserve trust separation; compare semantically equivalent encodings only after profile tuning, with token accounting. | P2 |
| H9 | VERIFIED current configuration: minimal thinking; temperature/top-p omitted. Five retained token counts 64–124 are below current 768 cap; exact historical settings/finish reasons absent. | E generation | No evidence that cap or sampling caused contempt. Later controlled minimal-versus-reviewed-thinking comparison can test pragmatic reliability. Do not raise temperature to try to fix hostility. | P2 |
| H10 | VERIFIED: JSON schema limits shape, state enums, optional candidates and speech length; not conversational wording. | F structured output | No support for blaming JSON for the specific insults. Overhead/attention effects remain UNVERIFIED. Keep validated metadata/expression separation; no unvalidated free-text replacement. | P2 |
| H11 | Repetition and absent initiative are concerns, not demonstrated by five reported replies. Default autonomy is off and any enabled idle action is locally limited. | A/B/D; scheduling | Evaluate initiative separately from spending frequency. Silence can be appropriate; more inference is not evidence of better conversation. | P2 |
| H12 | Underlying model may have pragmatic limits. Only one active model and no controlled profile/configuration comparisons are available. | G model limitations | **UNVERIFIED**. No ranking, replacement recommendation or claim of model incapability follows. First test A–F explanations within the same model. | Deferred |

## Confirmed versus rejected explanations

Confirmed implementation facts: trusted profile is included; optional continuity layers can be dropped under pressure; no addressing or proportional conflict specification; no runtime semantic insult detector; the tested short contexts retain their history and state. Current native wire omits explicit sampling and safety thresholds. These are direct artifact/code observations.

Not supported as established causes: a hidden system instruction telling Mây to insult; recent history universally missing; a profanity keyword filter generating hostile speech; the token cap forcing those particular responses; autonomy causing the five message-triggered audit entries; JSON requiring an AI disclaimer; Gemini inherently unable to understand Vietnamese. These remain absent or unproven, not facts inferred from a weak sample.

The no-bullying/ respect constraints already oppose retaliation. Failure to follow them is a behavioral defect in the reported sample, but does not identify whether ambiguous competing instructions, generation variance or a model limitation dominated. A calibrated policy and counterfactual human review are needed to discriminate those explanations.

## Relevant code paths

- [reference.yaml](../../configs/cognitive/reference.yaml): entire active semantic profile.
- [context.py](../../src/cognitive/context.py), `CONTRACT`, `build`, `compile_messages`: instruction placement, priority and serialization.
- [store.py](../../src/cognitive/store.py), `social`, `retrieve`, `conversation`: neutral relationship defaults, lexical retrieval, presentation history.
- [contracts.py](../../src/cognitive/contracts.py), `Profile`, `State`, `Proposal`, `Decision`: absent addressing policy and bounded state/output shape.
- [gateway.py](../../src/cognitive/gateway.py), `reason`: generation fields, complete JSON validation, audit and reservation.
- [runtime.py](../../src/cognitive/runtime.py), `validate`, `cycle`, `heartbeat`: local authority checks, expression and idle policy.
- [providers/api.py](../../src/providers/api.py), `HTTPProvider.stream`: exact native envelope and finish/usage handling.

No production or cognitive architecture change is recommended on the present evidence. Address A/B policy gaps first, then C/D continuity allocation if it improves controlled long-session outcomes.
