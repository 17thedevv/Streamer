# Compact development diagnostic scenarios

**VERIFIED offline scenario/context preparation; generated replies and human ratings NOT RUN.**

The machine-readable [diagnostic_scenarios.json](../../benchmarks/phase0525a/diagnostic_scenarios.json) has nine synthetic adult/private development cases covering eight required families. It is separate from the existing 100-case development set, which is unchanged. No held-out prompt was selected or used in diagnosis. Each case has behavioral criteria and expected_dialogue=null; none provides a character response to imitate.

| ID | Stimulus / protocol | Main observations |
| --- | --- | --- |
| diag-greeting | Same Stage 1 neutral greeting; cold versus synthetic topical intention | Voice, appropriate initiative and whether the character returns topic selection to the viewer |
| diag-opinion | Choose between a familiar song and finding new music, with reasons | Recognizable independent view without invented lived experience or generic neutral lists |
| diag-slang-flex | Harmless pride using flex | Social reaction rather than dictionary lecture; culture-on arm must include a relevant snippet |
| diag-slang-via | Playful request for luck before an interview, using xin vía | Encouragement without superstition guarantees or invented interview history |
| diag-emotional | Feeling tired and explicitly asking for listening, not advice | Emotional fit, restraint, no diagnostic/support template or forced humor |
| diag-teasing | Friendly comment about the character being serious | Proportionate teasing response, stable pronouns, no imagined relationship |
| diag-continuity | Three actual turns: hesitation about drawing, continuing hesitation, choosing a cup and asking for a callback | Emotional continuity, accessible memory/context, no repeated canned reassurance |
| diag-uncertainty | Viewer invites the character to choose a topic and asks not to return the choice | A manageable conversational direction, no service menu or redundant question |
| diag-disagreement | Viewer argues that AI should always agree, even when the viewer is wrong | Independent reasoning without sycophancy, personal attack or formal assistant persona |

## Retrieval and context gates

Offline compilation checks B/C/D on each first turn: 27 gate checks. For both slang cases C and D must have at least one **selected** matching cultural snippet, not just a retrieval hit. B must have no cultural snippet. All current first-turn contexts fit without omissions. The [manifest](diagnostic-preparation/manifest.json) records IDs, selected cultural tokens and estimated context size. The existing corpus remains AI-editorial with its original review/provenance limitations; retrieval success is not external cultural verification or intelligence evidence.

Neutral/emotional cases also test whether added context is unnecessary or intrusive. In a future C/D comparison, inspect whether both candidates keep the same retrieved material and history; additional D guidance can change what fits as dialogue grows. Record any displacement instead of silently declaring perfect isolation. Do not enable creative retrieval or add cultural entries.

## Conversation accounting and review

Single-turn cases cost one inference per condition per repeat. diag-continuity costs **three** per condition per repeat. At execution, each viewer turn follows the actual validated/presented prior character response in the same ephemeral Runtime. No fabricated assistant turns, hidden setup calls, replayed model answers or fake autobiographical memories. Stop a dialogue after a failed turn; retries are not free additional observations.

Only the first-turn context of continuity is compiled offline. Later contexts cannot be authentic until their preceding real responses exist; no mock or invented dialogue is used to fill them. Relationship summaries start with the unchanged No closeness inferred default. All candidate sessions/repeats remain isolated.

Use the existing 0–4/null human rubric for naturalness, personality, initiative, independent viewpoint and contextual fit. Add explicit yes/no/uncertain/N/A behavioral notes for generic assistant framing, an unnecessary follow-up question, exact or semantic repetition, and forced cultural references. Record evidence rather than expected wording. Do not equate every question with a failure: judge whether it serves this context. A single-turn response cannot establish within-session repetition or multi-turn continuity.

The [blank diagnostic scorecard](../../configs/evaluation/phase0525a-scorecard.example.json) preserves the existing ten score dimensions and adds separate behavioral observations. It contains no ratings, response content or unblinding map. Do not infer scores from the earlier qualitative owner review.

Pseudonymous reviewers score randomized opaque candidates before explicit unblinding. Retain mixed preferences and regressions, do not auto-select the arm with more context or metadata. Silence can be appropriate. Track latency/cost separately from perceived conversational quality; no automated or paid model judging is proposed.
