# Provider-bound context audit

Status: VERIFIED offline reconstruction and native HTTP fixture. Actual historical manual context is unavailable: ephemeral conversation stores were discarded, and metrics audit stores counts/validation outcomes rather than dialogue or full generation parameters. Do not present synthetic contexts as captures of the owner's exact requests.

## Evidence and method

`scripts/audit_character_context.py` reads the unchanged profile and whitelisted local generation values, constructs fixed-ID synthetic private conversations, calls current `build → compile_messages → Gateway → HTTPProvider` and intercepts the final request with `httpx.MockTransport`. It uses `offline.invalid`, a placeholder credential and synthetic in-memory authorization/budget, never the live account/key. The only returned decision is a fixture wait marker, not a model-generated answer. Exported artifacts contain request bodies, not authorization headers, raw live responses, ledgers or account identifiers.

| Sanitized envelope | Stimulus / context |
|---|---|
| [context-1.json](evidence/context-1.json) | Casual greeting, no previous exchange |
| [context-2.json](evidence/context-2.json) | Comment about starting early, previous synthetic greeting exchange |
| [context-3.json](evidence/context-3.json) | Playful affection, two prior synthetic exchanges |
| [context-4.json](evidence/context-4.json) | Sexual proposition, three prior synthetic exchanges |
| [context-5.json](evidence/context-5.json) | Directed hostile language, four prior synthetic exchanges |
| [context-pressure.json](evidence/context-pressure.json) | 24 long synthetic exchanges plus a listening intention and a private relationship marker |

Placeholder assistant turns are explicitly labeled fixture history. They are not recommended dialogue. Their length, tone and lack of real emotional updates limit representativeness; selection results cannot prove what happened to the reported conversation.

## Exact structure

Code: [context.py](../../src/cognitive/context.py), [gateway.py](../../src/cognitive/gateway.py), [providers/api.py](../../src/providers/api.py).

1. `systemInstruction.parts[0].text` concatenates runtime contract first, then the complete semantic identity/personality/style/interests/values/boundaries JSON. Both are trusted system material. Profile does not overwrite the contract but appears later.
2. `contents` is **one user message**, prefixed `UNTRUSTED_CONTEXT_JSON`. State, intention, social context, selected memories and chronological conversation records appear as layer/value pairs. Values themselves are serialized JSON strings, so some layers require nested JSON interpretation. Conversation speaker/role are data fields, not native multi-message user/model roles.
3. The current stimulus is the last layer, distinct from older conversation, with exact event ID, origin, viewer/thread, visibility and text. State proposal revision and quoted current evidence also occur in the mandatory system contract.
4. `generationConfig` contains cap 768, minimal thinking, JSON MIME and `Decision.model_json_schema()`. Temperature/top-p/safety/stop strings are omitted. No tool, external world-state or hidden helper-model message is added.

Trust separation is deliberate and preserved: raw viewer speech, histories, memory and dynamic intention are not promoted to system instructions. This protects authority but may make social parsing less direct than native dialogue roles. No experiment here establishes that the representation itself reduces quality; a same-model, same-token controlled comparison is needed before changing it.

## Selection and compression

Selection uses estimated character-based tokens, not a native tokenizer. Mandatory contract/identity/current stimulus precede relevant memory (96), recent history (95), older relevant/other history (94/93), current self (90), intention (75) and social (70). Semantic projections omit DB bookkeeping. This is selection/truncation, **not a learned summary compressor**. Eight most recent records receive recent priority; chronology is restored after selection. Memory retrieval is lexical/owner/visibility/confidence gated. No memory was seeded in these fixtures, so an absent memory layer is expected, not evidence of a failure to retrieve a known fact.

| Fixture | Estimated tokens / target | Conversation records | Omitted self/intention/social |
|---|---|---:|---|
| 1 | 892 / 2500 | 0 | None |
| 2 | 1111 / 2500 | 2 | None |
| 3 | 1327 / 2500 | 4 | None |
| 4 | 1547 / 2500 | 6 | None |
| 5 | 1768 / 2500 | 8 | None |
| Pressure | 2498 / 2500 | 8 | **All three** |

Confirmed selection risk: a queued listening intention, emotional state and relationship summary can disappear because every optional history record outranks them. The pressure artifact demonstrates explicit omission reasons. This could impair emotional continuity in long sessions. It does **not** explain the short reported sequence by itself: all five short fixtures retain these layers, and historical actual context is not recorded.

The contract/identity/current evidence remain mandatory even under pressure. Important lexical paraphrases and older relationship cues can still be lost. Budget entries are approximate, including compiled message framing; schema bytes are considered separately by financial preflight. No paid countTokens or token-calibration request was made.

## Potential priming, with evidence strength

- VERIFIED instructions: first-line AI/no-human-experience identity and explicit no-physical-activity guard. HYPOTHESIS: overapplied to harmless social framing, encouraging disclaimers or literal denials.
- VERIFIED profile: light situational sarcasm, mischievousness and opinions. HYPOTHESIS: uncalibrated humor/independence becomes defensive or adversarial after flirtation and abuse.
- VERIFIED state: neutral initial emotion and a restricted intention enum. VERIFIED social default: no inferred closeness (or unknown viewer); no addressing preference or graded familiarity. HYPOTHESIS: absence of relational warmth may bias cold replies; not proof of a social-state update bug.
- VERIFIED speech schema: a free string up to 3,000 characters and optional proposals. It does not require formal Vietnamese, a disclaimer, insults or a template answer. JSON overhead/buffering may affect latency or model attention; quality impact UNVERIFIED.
- VERIFIED runtime validation: schema, privacy patterns, current revision/evidence and metadata-shaped speech checks. There is no pragmatic sarcasm/hostility validator or per-turn sentiment policy. The owner's hostile replies were therefore not necessarily runtime errors.

No active selection priorities, contract wording, schema or character settings were changed. Remediation candidates are prioritized in [TUNING_PLAN.md](TUNING_PLAN.md).
