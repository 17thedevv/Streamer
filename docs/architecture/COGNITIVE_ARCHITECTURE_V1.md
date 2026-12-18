# Cognitive Architecture V1.0

Implemented as a local modular monolith under `src/cognitive`, layered on the
existing provider and budget modules. Start with `python -m src.cognitive.lab`.
Ordinary terminal text becomes a private viewer event; `/help` lists operator
inspection, memory, pause/resume, reset and simulation controls. The default
provider is a deterministic mock. Its output is infrastructure evidence only.

Phase 0.4.9 reviewed this implementation and corrected conversation order, memory
consent, schema, idle participant continuity and derived-content privacy. Current
evidence and readiness are in [the review](../phase-0.4.9/IMPLEMENTATION_REVIEW.md);
the older architecture evidence directory records historical checkpoints.

```mermaid
flowchart LR
  Lab[Terminal / synthetic viewers] --> Journal[Observe and journal]
  Journal --> Queue[Bounded FIFO attention queue]
  Queue --> Context[Context IR / purpose / privacy / allocation]
  Context --> Gateway[Inference gateway and budget guard]
  Gateway --> Validate[Strict decision and revision validator]
  Validate --> Commit[Atomic state / candidate / speech intent]
  Commit --> Expression[Acknowledged terminal expression]
  Expression --> Learn[Presented speech journal]
  Learn --> SQLite[SQLite authoritative state and eligible memory]
  SQLite --> Context
```

The LLM performs language, reasoning, creativity and expression selection. Local
code owns protected identity, state, events, memory eligibility, retrieval,
attention, budget and presentation records. No psychological simulation,
distributed components, embeddings, vector databases or model judge is introduced.

The runtime buffers the structured response and validates it before presentation.
Streaming transport is supported, but unvalidated JSON is never printed. This
deliberately adds validation latency; incremental structured speech is not proven
safe or reliable. Model quality and A/B/C/D improvements remain NOT RUN.

Use `--ephemeral` for an in-memory conversation database. Paid accounting, when
freshly authorized, always persists separately. Live Gemini is integrated through
the existing native adapter, but Phase 0.4 paid execution is BLOCKED pending new
authorization and billing/credit/permission/ceiling checks. Historical Phase 0.2
permission and credit are not reused.

See REQUIREMENTS, MODULE_BOUNDARIES, DATA_CONTRACTS, COGNITIVE_LOOP,
SECURITY_PRIVACY, IMPLEMENTATION_ROADMAP, ACCEPTANCE_CRITERIA,
ARCHITECTURE_DECISIONS and evidence/verification.json for details.
