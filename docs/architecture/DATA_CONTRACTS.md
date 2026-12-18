# Data contracts

Pydantic contracts forbid unknown fields and freeze instantiated objects. The
Store revalidates admitted memory; mutation revalidates the complete State.

- Profile: operator-owned semantic identity, personality, style, interests, values,
  boundaries and initial scheduling/context settings. Its hash pins a persistent DB.
- Event: stable idempotency key, viewer ID, display name, text, kind, thread,
  visibility, timestamp and viewer/internal origin. Origin does not replace the
  participant. A viewer message is an observed message containing a
  claim, not proof that its claim is true. Donation is only an event, never closeness.
- State: revision, bounded emotion, intention, topic and paused flag. Every state
  mutation advances revision. Snapshot is authoritative; journal is lightweight.
- Memory: kind (working/episodic/semantic/social/prospective), fact, owner, evidence,
  provenance, confidence, importance, visibility, consent, timestamp and optional due time.
  Generated speech, presented speech and LLM interpretations are distinct provenance
  types but cannot be admitted as observed factual memories. Their utterance journal
  remains inspectable. Working conversational context also comes from recent events.
- Decision: speak/listen/wait, speech, optional Proposal and up to four optional
  MemoryProposals in the same inference. MemoryProposal has quoted fact, exact
  current-event evidence, kind, viewer_claim provenance, confidence, importance,
  visibility and consent_required=true. Model output cannot grant consent.
  Temporary candidates are deduplicated, capped and cleared on restart; retrieval
  excludes them. Proposal contains only
  current revision, exact stimulus evidence, enum emotion and an enum intention.
  No identity, permission, model, spending or arbitrary state update is representable.
- Context IR: ordered Items tagged by layer, trust, priority and mandatory status;
  inspector includes estimated_input_tokens, estimator, selection_budget_tokens,
  selected items and explicit omissions. DB rows are semantically projected.
- Utterance: generated text, sink-acknowledged presented prefix, event/viewer link
  and generating/presenting/presented/interrupted status. Recovery interrupts any
  in-flight record and never automatically replays it.
- Timeline: speaker ID/name, role, thread, sequence/time, visibility, acknowledged
  text and complete flag. Select recent/relevant records, then compile in order.
  Dependencies carry source-event and transitive owner lineage. Relationship
  summaries have private-by-default visibility and declared sources.

Context variants A/B/C/D retain the mandatory runtime contract, identity and
stimulus. B adds recent conversation, C adds retrieved memory, D adds current self,
social context and intention. This is an experiment implementation, not a finding
of better cognition. Profile and runtime contract are trusted; viewer content,
memories and model-derived state/intention remain data, never promoted to system
instructions. Provider-specific wire translation belongs to the existing adapter.

Phase 0.5.2.2: D now reserves current self, privacy-filtered essential social data
and any nonempty intention before optional content. IR exposes minimum_required_tokens;
overflow includes required layers and aborts before dispatch. Original reference.yaml
remains default; may-v2.yaml is an opt-in semantic profile with a separate DB fingerprint.
CulturalSnippet is bounded public reference data (id/content/source/as_of/visibility),
not personal memory. build(cultural=...) is an empty-by-default optional data seam,
at most four entries; no retrieval engine is implemented.

Phase 0.5.2.3: src/culture now implements reviewed Record/Meaning schema 1.0,
independent JSONL releases, manifest/reviewer/hash checks and lexical retrieval.
CulturalSnippet adds reactive/creative mode; optional context allocation defaults
to 200 estimated tokens, capped at 300, with cultural-budget/total-budget omission
diagnostics. The lab supplies validated reactive candidates by default; --culture-off
and opt-in creative/scoping flags support controlled experiments. Knowledge is
always reference data, never personality, consent, personal memory or runtime fact.

Phase 0.5.2.4 adds opt-in PragmaticGuidance (version + bounded operator text) and
SituationFrame (unspecified/simulated_livestream/fictional + bounded description).
The latter is attributed data; sensors/broadcast verification are code-provided,
not caller-settable world facts. No default layer is added. Enabled guidance/frame
join the required context minimum; overflow fails before dispatch. Decision, Profile,
memory consent and provider generation schemas remain unchanged.
