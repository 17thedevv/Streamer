# Requirements and traceability

| Owner requirement | Implementation | Evidence / qualification |
|---|---|---|
| Configurable identity/personality/values/style | Profile + YAML, immutable configuration fingerprint | Foundation tests; changed profile requires separate DB |
| Current self and validated changes | State, Proposal, revision compare-and-set | Protected fields, enum/domain, evidence and stale-revision rejection |
| Five memory types | Memory.kind + explicit admission and lexical/due retrieval | Parameterized tests for all types |
| Provenance/confidence/visibility/consent | Memory fields and event evidence | No automatic promotion of generated assumptions |
| Viewer/social/thread history | Stable IDs, names, operator summary, thread-tagged events | Same names do not merge identities; public thread filters |
| Pending interactions | Bounded in-process FIFO queue | Cancellation/overflow tests; restart never redispatches pending work |
| Autonomy | Opt-in heartbeat, idle/cooldown policy, speak/listen/wait, exact-repeat suppression | Mock only; no heartbeat inference by default |
| Context IR and eight layers | Item/build/compile_messages | Mandatory overflow fails explicitly; included/omitted inspector |
| Input targets 1500/2500/4000 | --context-target and allocation experiments | Offline estimated-token targets, NOT calibrated tokenizer measurements |
| Async loop with one inference/expression | One worker and gateway lock | Queue remains receivable while inference is active |
| Generated versus presented | Utterance fields and sink acknowledgments | Partial expression and restart tests |
| Persistence/deletion | SQLite journal, versioned state, viewer-scoped forget | Deletes raw events, speech, memory, summaries and derived traces/state |
| Provider-independent runtime | Generic streaming interface and native Gemini adapter | Mock default; live guards tested without network |
| Budgets | Existing Budget reserve/reconcile/limits + gateway | Unknown usage charged at ceiling; phase-specific identity |
| Terminal lab | Ordinary conversation and operator commands | Scripted ephemeral integration check |
| A/B/C/D evaluation | --variant A/B/C/D with same provider/settings | Context comparison software only; human quality NOT RUN |

Complete product target 200,000 VND/month and LLM allocation 140,000 VND/60h are
ESTIMATED feasibility targets. No new quality, cost, latency or safety qualification
is asserted from architecture tests. The 36 held-out cases are not used here.

Phase 0.4.9 adds ordinary consent-based low-risk memory proposals, chronological
presented history, idle participant continuity and transitive deletion provenance.
See [review findings](../phase-0.4.9/FINDINGS.md) for current evidence and limits.
