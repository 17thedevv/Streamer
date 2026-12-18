# Milestones, evidence and remaining work

| Milestone | Current status | Independent software evidence | Limits / next evidence |
|---|---|---|---|
| 0.4.1 Self/state/persistence | IMPLEMENTED, VERIFIED offline | test_revision_restart_and_protected_identity | One process per character DB |
| 0.4.2 Conversation/social | IMPLEMENTED, VERIFIED offline | idempotency/viewer separation; public-thread tests | Operator summaries; no inferred emotional closeness |
| 0.4.3 Memory | IMPLEMENTED, VERIFIED offline | Five-type admission/retrieval/deletion tests | Lexical retrieval only; prospective retrieval not guaranteed delivery |
| 0.4.4 Context | IMPLEMENTED, VERIFIED offline | Mandatory overflow, trust/privacy, A/B/C/D and size experiment | Offline estimates, not calibrated tokenizer counts |
| 0.4.5 Mock runtime | IMPLEMENTED, VERIFIED offline | Queue/cancel/repetition/partial-expression tests | Deterministic mock has no intelligence evidence |
| 0.4.6 Gemini lab | Adapter/software integration IMPLEMENTED; real execution BLOCKED | Existing native Gemini tests and new zero-dispatch guard | Fresh Phase 0.4 paid authorization and billing validation required |
| 0.4.7 Autonomy | Basic policy IMPLEMENTED; VERIFIED offline | Disabled heartbeat/idle queue and silence tests | No empirical quality/topic-generation validation |
| 0.4.8 Hardening | Initial integration VERIFIED offline | Regression suite, script demo, privacy/recovery and ledger checks | Not production security or conversational qualification |

Foundation commit: e8b4166. Integrated mock/terminal checkpoint: 7c8329c. The
final hardening commit is visible in git log; evidence/verification.json records
the tested code digest and checks. No Phase 0.4 paid calls or held-out inference.

Next: owner-authorized dev-only Gemini conversations and paired A/B/C/D human
review with the same model/settings. Compare Vietnamese naturalness, context,
personality, memory accuracy, emotional appropriateness, creativity, latency and
cost. Preserve the 36 held-out cases for a later frozen final evaluation. Do not
claim improvements from architecture alone or expand to excluded product features.

Phase 0.4.9 remediation is complete offline; current test evidence, limitations
and explicit readiness decision supersede earlier software status:
[implementation review](../phase-0.4.9/IMPLEMENTATION_REVIEW.md).
