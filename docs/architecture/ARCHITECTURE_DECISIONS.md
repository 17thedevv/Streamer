# Architecture decisions

1. Retain modular monolith + SQLite. Requirements need a single coordinated local
   state owner; distributed systems would add failure modes without evidence of need.
2. Reuse provider and budget abstractions rather than the benchmark runner as a
   runtime. The latter owns experiment trials, not live conversation state.
3. Keep character semantics in YAML, guarded by a persistent profile fingerprint.
   Configuration changes require an explicit separate character database.
4. Use local lexical/entity (stable viewer ID)/temporal retrieval. No measured
   retrieval limitation yet justifies embeddings or a vector service.
5. Buffer structured JSON before expression. Existing SSE transports plus strict
   decision schemas provide the simplest safe metadata boundary. Native Gemini
   responseMimeType can request JSON, but live structured-stream behavior has not
   been retested in Phase 0.4. Incremental validated speech is deferred.
6. Use UTF-8 byte allocation as a conservative experimental proxy without a new
   tokenizer dependency. It is not an actual token count; mandatory context overflow
   is explicit. Native countTokens can be evaluated later after access authorization.
7. Use FIFO attention and opt-in idle policy. Repetition suppression is exact-match;
   richer topic scoring must be justified with conversational evidence.
8. Require explicit admission for durable facts. Generated interpretations and
   claims are not converted into verified experiences; presented speech has its own
   journal. No donation-derived relationship score exists.
9. Keep phase-specific inference authorization and persistent accounting separate
   from reset/ephemeral conversation. Unknown requests retain full liability.
10. No additional model is called for context assembly, memory admission, scheduling
    or state validation. Human quality evaluation remains required.
