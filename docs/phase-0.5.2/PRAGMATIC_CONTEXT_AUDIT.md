# Pragmatic context audit

Status: VERIFIED source/compiled/native fixture inspection. The owner's earlier qualitative concerns motivate hypotheses, but their exact historical manual request payloads were not preserved. New examples are sanitized synthetic contexts and placeholder character slots, not recovered live dialogue or expected replies.

Baseline metrics were independently read: cultural dev exact sets 107/107, precision/recall 1.0 and 0/21 negative false positives **after fixes on that same AI-labeled development set**. Those figures do not establish generalization, source-verified cultural accuracy or improved conversation. The cultural seed remains 100 active AI-editorial records plus four inactive items, without external verification; no corpus expansion occurred.

## Capability/evidence audit

| Capability | Existing evidence available | Confirmed gap / unresolved hypothesis |
|---|---|---|
| Intent and implied meaning | Current stimulus last; chronological, presented history; V2 social/voice descriptions | No requirement to weigh plausible implied meanings before literal correction. Whether Gemini benefits from the new wording is UNVERIFIED. |
| Teasing, sarcasm and profanity | Literal text, prior turns, social summary, culture meanings/cautions | Lexical matches cannot establish target/familiarity/intent. New guidance makes that uncertainty explicit without classifying intent locally. |
| Emotional disclosure/listening | Mandatory current emotion, nonempty intention, private social context; V2 listening policy | Emotional state is not independently verified viewer psychology. No diagnosis or extra emotion-analysis request should be inferred from these fields. |
| Social awareness | Stable IDs, privacy-filtered relationship summary and profile addressing guidance | No automatic durable pronoun/familiarity extractor; an absent or stale summary is not evidence of closeness. |
| Situational framing | Strong no-invented-experience instruction, utterance/history and origin/thread | No explicit distinction between operator simulation and external fact. An over-literal defensive reply is a hypothesis; new attributed frame data addresses the structural gap. |
| Cultural ambiguity | Multiple meanings, optional budgeted layer, reviewed public sources | Confirmed missing cue-context path for a currently matched short term; fixed locally, without turning hits into intent labels. |
| Judgment/clarification | speak/listen/wait and free speech string | No schema condition measures social appropriateness. Existing validation is authority/privacy/shape protection, not pragmatic intelligence. |

## Actual provider-bound inspection

The evidence tool calls the unchanged Gateway/native HTTP adapter through `httpx.MockTransport` at `offline.invalid`, with a placeholder key and synthetic in-memory budget. No live key/authorization file is read. The intercepted bodies show `systemInstruction`, one untrusted context JSON user message, and the unchanged generationConfig/Decision JSON Schema. They are actual offline wire construction, not source-template excerpts.

[compiled-A.json](pragmatic-evidence/compiled-A.json), [compiled-B.json](pragmatic-evidence/compiled-B.json), [compiled-C.json](pragmatic-evidence/compiled-C.json), [compiled-D.json](pragmatic-evidence/compiled-D.json) use the same early-chat/streaming social frame. D adds trusted pragmatic guidance after contract/identity and a mandatory data frame. Facts, assumptions and unknowns have separate labels; cultural records remain separate reference data. Viewer/history/frame text is not promoted to system authority.

The sample estimates are A 1133, B 1894, C 1894 and D 2218 tokens. C legitimately adds no culture for this query; enabled retrieval need not find something. All preserve the prior viewer/placeholder pair, self/intention/social and current stimulus, without omissions. D's minimum is 1987, versus C's 1663. Across the 20 contrast contexts the extra required guidance/frame estimate is 321–324. These are heuristic allocations, not actual model tokens or price measurements.

All 100 original development scenarios were also compiled under all four configurations, with layer/omission comparisons in [development-context-comparison.json](pragmatic-evidence/development-context-comparison.json). No character replies were generated. Long/tight-context regressions preserve the existing mandatory continuity and newest eligible conversation, with explicit overflow where a minimum cannot fit. Additional guidance still consumes optional capacity; it cannot guarantee every old turn survives.

## Instruction tensions and unnecessary material

The current contract appropriately prevents fake experience, but could be overapplied to harmless social shorthand. V2 appropriately permits irony and opinions, but wording alone cannot ensure proportionate teasing or disagreement. Culture metadata supports interpretations, not the true meaning of a specific viewer's utterance. The enhanced guidance directly addresses these tensions rather than replacing identity or relaxing safety.

History still includes reference IDs, timestamps and nested JSON framing; some of that may be unnecessary to the model. There is no controlled evidence here that removing it improves dialogue, so serialization/role representation and token priorities were not redesigned. The frame avoids duplicating cultural meanings, whole social records or an intent taxonomy. No fixed response, numerical personality simulation or private reasoning trace is inserted.

Unresolved: literal-versus-implied judgment, respectful refusal, warmth, consistent addressing, clarification frequency, emotional continuity and advice restraint must be tested in real matched conversations. Mock/native fixture success and additional tests cannot demonstrate that the 156-test character speaks better than the earlier 105-test implementation.
