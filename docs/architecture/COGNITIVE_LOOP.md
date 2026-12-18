# Cognitive loop and failure handling

Observe → Update → Attend → Intend → Contextualize → Reason → Validate → Express → Learn.

Observe accepts bounded events, sanitizes obvious sensitive patterns, journals
idempotently and updates viewer identity. Queue overflow returns false without a
partial event admission. Attention initially uses FIFO; joins, donation notices
and interruption markers do not automatically call a model. Pause or heartbeat
usually ends locally. Opt-in idle events explicitly invite topic continuation or
silence. Complex salience scoring is deferred until queue evidence justifies it.
Internal idle origin preserves the active viewer, thread and visibility; eligible
history, lexical memory and intention remain available.

One worker reads the queue. It snapshots revision, builds purpose-based Context IR,
requests a decision through the exclusive gateway and validates the full buffered
JSON. It rejects invalid schema, protected fields, stale revision, wrong evidence,
non-speech decisions containing speech, obvious sensitive output and metadata-shaped
speech. Exact consecutive repetition is suppressed. Semantic safety still relies
on model behavior and human evaluation; this validator is not a full safety classifier.
Validated state, memory admission and speech intent commit in one revision-checked
SQLite transaction. Failure rolls them back together. A later sink interruption
can still leave committed state and partial expression.

Presentation emits validated speech in small acknowledged chunks, with a 10-second
timeout per sink operation. The presented prefix is stored only after acknowledgment.
Interrupted/uncertain expression is recorded, never automatically retried. A sink
that displays content before raising can have an uncertain last chunk; do not treat
the persisted prefix as proof that no other bytes were seen.

Learn journals presented speech as presented speech, not an independently verified
experience. Optional same-inference memory proposals require local evidence and
consent checks. Quoted low-risk preferences may use same-message ordinary consent;
other candidates stay temporary and outside durable retrieval. Operator admission
remains explicit. No second LLM request is required.
Prospective memory is retrieved when due; it is not an autonomous delivery guarantee.
Pending promises are represented as prospective records rather than claimed completions.

Events remain receivable during both inference and expression. Paused pending
events stay queued until resume (bounded capacity still applies). Pause sets the state
before cancellation to prevent the next queued event from racing into inference.
Forget pauses/cancels first, removes affected queued events and persistent records,
clears derived context/intention and restores the prior pause mode. Restart recovers
committed state, marks in-flight speech interrupted and does not redispatch uncertain
events. No generic HTTP retry loop exists in this runtime.
