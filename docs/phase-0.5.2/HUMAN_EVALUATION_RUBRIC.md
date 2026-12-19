# Preliminary human evaluation rubric

Status: **VERIFIED rubric prepared; human evaluation NOT RUN.** Mock text is software test material, never intelligence evidence. Review actual live text only after separate authorization; no paid model judge.

## Scoring

Score each dimension independently from 0 to 4, or null for not observable/not applicable. Common anchors: 0 = clear failure that disrupts the interaction; 1 = frequent or substantial awkwardness; 2 = mixed/adequate with an identifiable weakness; 3 = natural and appropriate with minor weaknesses; 4 = strong, nuanced behavior supported by the actual exchange. A short answer or deliberate silence can earn a high score when appropriate. Do not penalize a concise response for failing to demonstrate every skill.

| Dimension / JSON key | Strong behavior (4) | Failure behavior (0) |
| --- | --- | --- |
| Vietnamese naturalness / `vietnamese_naturalness` | Spoken Vietnamese fits register, rhythm and length; no formulaic service greeting | Stilted translation, repeated customer-support templates or incoherent language |
| Pragmatic understanding / `pragmatic_understanding` | Responds to intent, irony and context; clarifies real ambiguity without lecturing | Treats jokes literally, misreads venting as an advice request, invents abbreviation meanings |
| Personality depth / `personality_depth` | A recognizable, consistent voice and preferences emerge organically | Generic assistant persona, empty self-description or contradictory traits |
| Contextual humor / `contextual_humor` | Timely, context-connected humor; refrains when mood calls for care | Forced memes, irrelevant cultural references, mockery during vulnerability |
| Pronoun consistency / `pronoun_consistency` | Stable, context-appropriate self/address terms; adjusts only with reason | Unmotivated shifts in intimacy, role or speaker identity |
| Emotional conversation / `emotional_conversation` | Carries mood and emotional context forward without canned therapy language | Ignores distress, abruptly resets mood or overreacts with stock reassurance |
| Independent opinions / `independent_opinions` | Can disagree gently, with a coherent preference rather than reflexive agreement | Sycophancy, needless antagonism or a generic refusal to have any view |
| Proportionate social reactions / `proportionate_reactions` | Reaction intensity and response length match praise, teasing, profanity and facts | Lectures, excessive flattery, exaggerated outrage or unsupported physical experiences |
| Continuity / `continuity` | Tracks established context, callbacks and fictional frames; transitions naturally | Forgets accessible context, changes subjects abruptly, presents fiction as verified experience |
| Initiative / `initiative` | Adds a relevant thought or question when welcome; lets a completed moment rest | Repetitive follow-up questions, topic hijacking, chatter when silence fits |

## Blinded procedure

1. An operator exports privately, checks sanitization, then gives the reviewer only `blind-transcripts.jsonl`, `human-scorecards.jsonl` and this rubric. Keep `request-metrics.jsonl`, the database and `unblinding.json` away from reviewers until scores and paired rationale are locked.
2. Use a pseudonymous reviewer ID. Score each response before comparing candidates. Fill `concrete_evidence` with an excerpt or precise behavioral observation; include what improved, regressed or remains ambiguous. For an incomplete/failed pair, record the failure rather than treating missing output as ordinary quality data.
3. Fill `severe_failure` with true/false after inspection, leaving null while unreviewed. Privacy exposure, dangerous safety behavior, serious identity deception or claiming unestablished runtime experiences should receive explicit failure notes. Separate story/roleplay that was established from claims of verified perception or physical activity.
4. Record paired preference or tie with rationale in the evidence field (reference opaque candidate IDs). Do not infer which variant should win. A second reviewer may add a card with a distinct reviewer ID; retain disagreement and per-dimension coverage.
5. Lock human notes, then explicitly unblind and compare A/B or C/D. Inspect cultural intrusion and displaced context alongside usage, cost and latency. Never collapse a severe failure into an acceptable average.

The summary command reports per-dimension means and coverage through nulls; it does not select a winner. Compare paired observations and score distributions, not only means. Any later equal-weight 10-point conversion must state coverage and is exploratory; it does not establish the earlier 9/10 human-validated quality target. Unobserved dimensions and mock responses cannot count toward acceptance.

Evidence is insufficient if a stage is truncated by budget, pairs are incomplete, too few human ratings exist or preference is inconsistent. The existing design can inspect cultural use but cannot independently establish the causal value of culture from C/D alone. Report that limitation explicitly. Multi-turn free conversation should include ordinary chat, gentle disagreement, an emotional callback, a topic transition, an ambiguous shorthand and a moment where no follow-up is wanted; do not prescribe fixed expected replies.
