# Data contracts

Pydantic contracts forbid unknown fields and freeze instantiated objects. The
Store revalidates admitted memory; mutation revalidates the complete State.

- Profile: operator-owned semantic identity, personality, style, interests, values,
  boundaries and initial scheduling/context settings. Its hash pins a persistent DB.
- Event: stable idempotency key, viewer ID, display name, text, kind, thread,
  visibility and timestamp. A viewer message is an observed message containing a
  claim, not proof that its claim is true. Donation is only an event, never closeness.
- State: revision, bounded emotion, intention, topic and paused flag. Every state
  mutation advances revision. Snapshot is authoritative; journal is lightweight.
- Memory: kind (working/episodic/semantic/social/prospective), fact, owner, evidence,
  provenance, confidence, visibility, consent, timestamp and optional due time.
  Generated speech, presented speech and LLM interpretations are distinct provenance
  types but cannot be admitted as observed factual memories. Their utterance journal
  remains inspectable. Working conversational context also comes from recent events.
- Decision: speak/listen/wait, speech and optional Proposal. Proposal contains only
  current revision, exact stimulus evidence, enum emotion and an enum intention.
  No identity, permission, model, spending or arbitrary state update is representable.
- Context IR: ordered Items tagged by layer, trust, priority and mandatory status;
  inspector includes target/proxy size, selected items and explicit omissions.
- Utterance: generated text, sink-acknowledged presented prefix, event/viewer link
  and generating/presenting/presented/interrupted status. Recovery interrupts any
  in-flight record and never automatically replays it.

Context variants A/B/C/D retain the mandatory runtime contract, identity and
stimulus. B adds recent conversation, C adds retrieved memory, D adds current self,
social context and intention. This is an experiment implementation, not a finding
of better cognition. Profile and runtime contract are trusted; viewer content,
memories and model-derived state/intention remain data, never promoted to system
instructions. Provider-specific wire translation belongs to the existing adapter.
