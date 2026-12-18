# Remediation report

Status: VERIFIED offline. Implementation checkpoint: `f93111f`; baseline evidence: `199b5ad`. Final validation is in [evidence/verification.json](evidence/verification.json).

Conversation now uses an SQLite presentation timeline instead of separate speaker buckets. Records retain speaker ID/name, role, thread, sequence/time, visibility, acknowledged text and completion. Selection prioritizes mandatory context and recent turns, uses lexical relevance for older turns and restores sequence order before compilation. Legacy viewer rows are backfilled; historical character speech without a trustworthy presentation sequence is excluded.

`estimation.py` defines an injectable provider-aware interface. The shared offline fallback estimates one token per four ASCII characters or two non-ASCII characters, plus framing overhead. Its provider name identifies the instance; it does not imply a calibrated Gemini tokenizer. Compiled role/content JSON is estimated; native schema contributes separately to the conservative dispatch guard.

| Quantity | Meaning / authority |
|---|---|
| `estimated_input_tokens` / estimator name | ESTIMATED offline size; no paid token-count request |
| `selection_budget_tokens` | Selection target; mandatory overflow rejects locally |
| Authorized input/output ceilings | Conservative financial dispatch bounds, including schema bytes in preflight; highest reviewed billable rates used for reservation |
| `last_usage` | Provider-reported usage when available; synthetic mock usage is not paid measurement |

Decision supports up to four memory proposals alongside speech or silence in one inference. The prompt specifies narrow fields, enums, current revision and exact evidence; Gemini receives JSON MIME plus Decision JSON Schema. Local validation remains authoritative. State, validated memory candidates and speech intent commit atomically; presentation remains outside SQLite.

Automatic durable admission is restricted to quoted low-risk preferences with same-message ordinary consent. A model score or proposal cannot grant consent. Private sources cannot become public. Negation, fiction markers, obvious identifiers and sensitive terms block automatic durable admission. Candidates without consent stay outside retrieval, capped at 32 and cleared on restart; both temporary and durable proposals deduplicate by owner/fact. Existing operator `/remember` and `/due` workflows retain their explicit admission checks. Follow-up “yes”, standing consent and broader personal disclosures are not inferred.

A synthetic single-request fixture demonstrates admission from “Hãy nhớ: Mình thích bạc hà”. It proves integration, not semantic extraction quality. The default mock still produces fixed speech. No second extraction call was added.

Idle origin is separate from participant identity. Internal stimuli inherit the active viewer/thread/privacy and eligible conversation, memory and intention. Default autonomy remains disabled; scheduling gates paused, busy and recent activity locally. Silence does not reach the sink; exact repetition is suppressed.

Privacy follows source events and transitive owner tags across derived turns and history pruning. Forget cancels active work, removes affected pending events, deletes dependent rows and invalidates traces, summaries, current self/intention and caches. Private relationship summaries cannot enter public context. Unknown legacy lineage invalidates broadly. This may over-delete partner turns and is logical deletion only; SQLite remnants, provider copies and backups are outside scope.

The modular monolith, provider abstraction, persistent budget controller, SQLite authority and terminal lab remain. Native schema overhead is checked before reservation/dispatch; unknown usage retains full liability on failure/cancellation. No credit purchase, key loading or paid inference occurred. Dataset bytes are unchanged and 36 held-out cases remain unevaluated.

Remaining limits: heuristic token counts, lexical recall, exact repetition, conservative memory consent, one process per character DB, buffered structured response and uncertain final sink chunk after failure. State can remain committed after presentation interruption. Human intelligence/naturalness, actual safety, live schema acceptance, latency and cost feasibility remain NOT RUN / UNVERIFIED.
