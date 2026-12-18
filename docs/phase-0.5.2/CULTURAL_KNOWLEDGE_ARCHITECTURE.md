# Cultural Knowledge Engine — Phase 0.5.2.3

Status: **IMPLEMENTED / VERIFIED offline software**. Baseline `9f9aad2`: 114 tests and workspace validator independently passed. No paid inference, provider/model/generation change, profile replacement or additional agent occurred. The original 100 conversational development scenarios and 36 held-out cases remain unchanged and unevaluated.

`src/culture` owns validated public reference data, deterministic indexing, lexical retrieval, filtering and exposure cooldown. The existing cognitive runtime still owns context, state, privacy, memory, inference and expression. The LLM remains responsible for interpreting meaning and choosing whether/how to use reference material. There is no cultural reply template, intent classifier LLM, crawler, embeddings, vector DB or fine-tuning.

| Component | Responsibility |
|---|---|
| [schema.py](../../src/culture/schema.py) | Strict versioned Record/Meaning, stable IDs, Unicode normalization, structural and suspicious-content validation |
| [engine.py](../../src/culture/engine.py) | Manifest/hash checks, reviewer gate, duplicate detection, index rebuild, reactive/creative retrieval, projection |
| [__main__.py](../../src/culture/__main__.py) | Validate, inspect, rebuild, pending review, immutable publication and atomic pointer rollback |
| [knowledge/culture](../../knowledge/culture/current.json) | Independently versioned JSONL releases and current manifest pointer; separate from character and personal DBs |
| [runtime.py](../../src/cognitive/runtime.py) | Local retrieval before the existing one inference; no extra inference call; inspectable selection and cooldown after exposure |
| [context.py](../../src/cognitive/context.py) | Optional cultural layer, independent 0–300 estimated-token ceiling and total-context guard |

Startup validates every record before constructing the in-memory term index. `--culture-off` disables retrieval for controlled comparisons. The lab defaults to reactive lookup of the current message; eligible same-viewer/thread history is consulted only for explicit references such as “cụm đó”. No query/history is stored in the shared dataset or index. Community/topic filters are explicit optional CLI settings.

Matching uses NFC, casefold and whitespace normalization, escaped exact phrases/aliases and Unicode word boundaries. Accent-insensitive fallback is optional, restricted to longer phrases and disabled for folded collisions. Short abbreviations and ordinary/slang homonyms need cues or a relevant explicit community. Curated literal-use exclusions suppress ordinary interpretations; longer overlapping phrases outrank contained short matches. Alternative meanings remain in the returned record, not converted into a single inferred user intent. Unknown/low-relevance queries return no record.

Creative retrieval is opt-in (`--cultural-creative`), topic/interest based, filtered by lifecycle/community and suppressed for listen/wait or recognized serious emotion. It supplies conceptual inspiration, not jokes to copy. The runtime tracks exposed IDs per hashed viewer/thread/visibility scope with a 300s monotonic cooldown. Only snippets actually selected and submitted in a successfully parsed request count as exposed; that is not proof the model used them. State is process-local/bounded, resets on restart and is cleared on forget. Reactive definitions may repeat when a viewer asks again.

The culture budget defaults to **200 estimated tokens**, with 100–300 recommended for experiments and 0 disabling allocation. All mandatory D context and high-priority recent records precede culture. Reactive culture can displace older optional history, while creative suggestions are lower priority. The final total context estimate and existing conservative paid dispatch ceiling both still apply. No cultural field can become protected state or a personal fact automatically.

Trust: record contents are untrusted reference data, including source and review metadata. Viewer/model output has no dataset write/activation path. The owner explicitly authorized AI editorial curation/review of the initial seed, which is labeled AI-reviewed rather than externally verified. Manual filesystem/reviewer publication remains the trust boundary; checksums detect changes, not malicious maintainers or semantic falsehoods.

Known limits: lexical cues are incomplete, only the first occurrence of a particular alias is considered, nonstandard punctuation/spelling can miss matches, creative topic matching is basic, safety patterns are not comprehensive and AI editorial meanings need human review. Development retrieval metrics do not establish pragmatic understanding or improved conversation. The phase stops after offline implementation/evaluation.
