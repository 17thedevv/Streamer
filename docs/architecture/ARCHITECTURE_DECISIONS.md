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
   responseMimeType + responseJsonSchema request the full Decision contract;
   native HTTP fixtures verify serialization, but live structured-stream behavior has not
   been retested in Phase 0.4. Incremental validated speech is deferred.
6. Use an injectable provider-aware estimator with a shared offline character
   heuristic. Separate estimated tokens, selection target, conservative financial
   dispatch ceiling (including schema bytes), and actual provider usage. It is not
   a calibrated tokenizer; mandatory overflow is explicit. No paid countTokens calls.
7. Use FIFO attention and opt-in idle policy. Repetition suppression is exact-match;
   richer topic scoring must be justified with conversational evidence.
8. Allow optional same-inference memory proposals with local consent/evidence
   checks. Automatic admission is limited to low-risk preferences with same-message
   ordinary consent; other candidates stay temporary. Operator admission remains.
   Generated interpretations and
   claims are not converted into verified experiences; presented speech has its own
   journal. No donation-derived relationship score exists.
9. Keep phase-specific inference authorization and persistent accounting separate
   from reset/ephemeral conversation. Unknown requests retain full liability.
10. No additional model is called for context assembly, memory admission, scheduling
    or state validation. Human quality evaluation remains required.
11. Unify conversation in a presentation timeline; select recent/relevant turns
    then compile chronologically. Unpresented tails are not completed conversation.
    Internal event origin is independent of the active participant.
12. Commit narrow state, validated candidates and speech intent together.
    Acknowledged presentation remains outside SQLite and cannot be transactional.
13. Carry source/owner lineage across derived turns and retention. Forget deletes
    the conservative dependency closure and invalidates caches and summaries.
    Public context excludes private summaries. Logical deletion is not secure erase.

Current review evidence: ../phase-0.4.9/TEST_EVIDENCE.md. Earlier evidence is historical.

14. Phase 0.5.2.2: reserve a purpose-aware semantic minimum for complete D contexts
    (contract, identity, stimulus, self, social and active intention); fail explicitly
    before dispatch rather than dropping continuity. Remaining history/memory/reference
    data compete within the existing estimate and financial guard boundaries.
15. Keep original and V2 character profiles separately configurable using the same
    Profile schema, model and generation settings. Profile changes never rebind an
    existing character database. Cultural knowledge is a distinct optional untrusted
    reference layer, with an empty default and no retrieval implementation yet.
16. Phase 0.5.2.3 implements local manifest-validated cultural retrieval under
    src/culture, independent of character and personal SQLite memory. Default
    reactive lookup is optional; creative lookup is opt-in, with a serious-context
    guard and process-local cooldown. Reference allocation defaults to 200 estimated
    tokens (cap 300), below mandatory D and selected recent conversation. Dataset
    publication is explicitly reviewed, versioned and atomically reversible; model
    or viewer output has no ingestion path. No additional inference agent is used.
17. Phase 0.5.2.4 keeps pragmatic interpretation inside the same conversational
    decision request. Compact guidance and attributed situational framing are opt-in;
    baseline guidance remains available. No intent/emotion/humor/rewrite call or
    private reasoning trace is introduced. Only a bounded cultural cue-context gap
    was corrected in shared collection. Next quality evidence should be a small
    authorized human C/D comparison, not additional offline module counts.
