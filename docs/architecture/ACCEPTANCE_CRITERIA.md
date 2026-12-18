# Acceptance criteria and limitations

Offline foundation gate: configurable protected character, revisioned snapshots,
event idempotency, stable viewer identities, explicit memory consent/provenance,
privacy-aware lexical/due retrieval, complete logical viewer deletion, eight-layer
Context IR with mandatory overflow, bounded queue and one inference/expression,
validated metadata boundary, recovery without replay, opt-in heartbeat, terminal
inspection, ephemeral conversation and existing budget integration.

Status: IMPLEMENTED with offline verification recorded in evidence/verification.json.
Required checks are python -m pytest -q and python scripts/validate_workspace.py.
The scripted terminal demo must exit successfully without a rejected cycle. Original
dataset hashes must match Phase 0.2; no held-out case is supplied to the cognitive lab.

Live/quality gate: BLOCKED/NOT RUN. Requires fresh bounded Phase 0.4 authorization,
current credit/rates/permissions/model availability, live structured-response checks,
same-model A/B/C/D comparisons and independent Vietnamese human review. Historical
Phase 0.2 smoke timings do not describe this buffered cognitive runtime. Current
monthly targets are feasibility estimates only.

Known limits explicitly retained:

- UTF-8 allocation proxy may reject a 1,500 target though a real tokenizer could
  fit the content; no mandatory text is silently dropped to manufacture success.
- Fixed mock speech verifies flow and exact repetition suppression only. It is
  deliberately not a substitute for a character the owner can judge in real conversation.
- Viewers do not automatically generate permanent memory. Operator admission,
  relationship summary edits and prospective due items are initially manual.
- State proposal and utterance journal writes are each atomic; the complete LLM,
  state update and presentation cycle cannot be one database transaction. A crash
  can preserve state while leaving an expression interrupted; no speech is replayed.
- Only one runtime process per character database is supported. Process-level
  multiwriter coordination, external sinks and actual TTS are out of scope.
- Semantically equivalent repetition, complex attention priorities and paraphrase
  retrieval are not solved. Schema validation is not comprehensive semantic safety.
- Logical deletion does not purge external backups or guarantee forensic erasure.
