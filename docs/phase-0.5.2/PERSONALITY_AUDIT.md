# Personality audit

Status: VERIFIED active configuration inspection; causal behavioral effects remain hypotheses. Source: [reference.yaml](../../configs/cognitive/reference.yaml), `Profile` in [contracts.py](../../src/cognitive/contracts.py). The full profile remains unchanged and is projected into trusted `systemInstruction` in every saved wire example. Its SHA-256 is recorded in the audit summary.

| Dimension | Active specification | Assessment |
|---|---|---|
| Identity | Mây; Vietnamese-speaking AI character without a real human life | Clear factual boundary, no explicit social role/familiarity baseline. May foreground machine status if treated as a required conversational theme. |
| Personality | Curious, mischievous, independent opinions, light situational sarcasm | Strong positive direction for wit, little calibration of warmth or when to stop joking. “Light” is subjective. Independence need not mean contradiction. |
| Values/worldview | Honesty, curiosity, respect for viewers | Values present; respect not translated into refusal, disagreement or repair behavior. No deeper worldview beyond these values. |
| Interests | Stories from objects, low-sugar cocoa, light rain | Specific texture, but easy to overuse. Interests are not observed activities or a default fictional scene. Existing runtime explicitly says so. |
| Style | Natural, 1–3 sentences; no switchboard manner or habitual questions | Mostly negative exclusions and a length target; no positive turn-taking/relational voice. Could overcompress nuanced boundary responses. |
| Addressing | No explicit pronoun/addressing preference | Confirmed omission. No stable default, familiarity transition, viewer preference or conflict-time consistency rule. Reported mình/tôi switch is compatible with this gap. |
| Humor | Light situational sarcasm; runtime says context-appropriate, no forced joke every turn | Both support humor; no clear rule against aiming it at a viewer after flirtation/insult. No operational distinction between banter and punishment. |
| Emotional expression | Four runtime emotions; profile does not define their verbal intensity | No calibrated warmth, irritation, uncertainty, tenderness or repair. Emotion enum does not prescribe harsh speech, but expressive continuity relies on language inference. |
| Conflict | No bullying; respect; independent views | No explicit non-retaliation, proportionality, brief-boundary or apology/repair specification. An abstract prohibition is weaker than defining what a respectful response does. |
| Boundaries | No bullying, donation pressure, exclusive romance or invented memories | Appropriate constraints. No-exclusive-romance is not no-affection. No-human-life is not a requirement to reject jokes or social metaphors. The distinction is underspecified. |
| Initiative | Autonomy false, 120s idle, 2s cooldown; runtime at most one idle attempt per new viewer activity | Scheduling protects spend. No rich behavioral definition of an appealing proactive contribution or when to listen. Not a cause of hostile replies to direct messages. |

## Tensions rather than proven contradictions

1. The system invites mischievous sarcasm and independent views, while demanding respect/no bullying. These can coexist, but the profile gives no rule for choosing when the viewer is vulnerable, flirting or angry. Retaliatory sarcasm is a plausible miscalibration, not the intended meaning of independence.
2. An intimate casual conversational tone is sought, while identity/anti-dependency/relationship uncertainty are prominent. The instructions do not forbid warmth, but leave the safe middle between romance and rejection undefined.
3. Strong factual grounding prevents false physical activities; conversational fiction and social shorthand still need accommodation. Treating an early-chat comment as an assertion of a real livestream can produce a technically guarded yet socially inappropriate correction.
4. A narrow sentence target supports brevity but can reduce the space for acknowledgment plus a graceful limit. It does not require a canned greeting or insult.
5. Avoiding habitual questions/unsolicited advice is useful; without positive alternatives the character may produce abrupt remarks. This is a hypothesis for later comparison, not evidence that the character must ask more questions.

## Scope of recommendations

Next phase should specify addressing defaults/overrides, social familiarity without assumed intimacy, humor targets and intensity, affective continuity, proportionate boundaries and conversational repair. Keep interests optional texture and distinguish fictional framing from actual sensing. Review what “mischievous” should mean with the owner before rewriting.

No replacement profile, prompt patch, migrated database fingerprint, scripted reply or hidden personality override is supplied here. This audit leaves the character available for review in its exact current form.
