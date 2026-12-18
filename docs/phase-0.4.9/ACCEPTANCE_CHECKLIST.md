# Acceptance checklist

| Gate | Status / evidence |
|---|---|
| Independent baseline and reported 78 tests | VERIFIED; baseline.json and `199b5ad` |
| Existing regressions and required validator | VERIFIED; 96 passed, evidence/workspace.json |
| Chronology under pressure; recent history retained | VERIFIED offline; alternation/sequence/budget regressions |
| Presented versus generated speech | VERIFIED offline; partial/unpresented/recovery tests |
| Estimation, selection, dispatch bounds, actual usage separated | VERIFIED implementation; tokenizer accuracy ESTIMATED |
| Natural conversation carries validated candidates in one inference | VERIFIED synthetic fixture; actual extraction NOT RUN |
| Durable memory requires consent | VERIFIED local policy; low-risk consent/dedup/negative/fiction/sensitive tests |
| Complete prompt and native schema | VERIFIED docs/HTTP fixture; live acceptance NOT RUN |
| Autonomous context retains viewer/thread/privacy | VERIFIED offline; idle and silence/cooldown/repetition tests |
| Protected state | VERIFIED offline; schema, enums, revision/evidence and injection-boundary tests |
| Privacy and deletion | VERIFIED offline; public/private filters, transitive ownership, pruning, queue/cache invalidation |
| Secondary correctness | VERIFIED offline; rollback and existing cancellation/recovery/budget tests |
| No additional paid inference | VERIFIED for review execution; 0 calls, 0 VND |
| 36 held-out cases preserved | VERIFIED; dataset diff empty, manifest valid, evaluated count 0 |
| Updated architecture and incremental commits | VERIFIED; baseline, remediation and documentation/evidence checkpoints in git log |
| Human conversational intelligence/naturalness | NOT RUN / UNVERIFIED |
| Real latency, safety and operating-cost feasibility | NOT RUN / UNVERIFIED |

Readiness: **GO for preparation of the next human-conversation evaluation; STOP before live execution.** Offline acceptance passes. A later live phase requires fresh owner authorization with run/day/month caps and verified billing, credit eligibility/expiry, model availability, usage permissions and thinking/output ceilings. Earlier Phase 0.2 permission is not reused. Begin with a small development-only native-schema smoke check and Vietnamese human conversation. Freeze settings and evaluation criteria before any later held-out use. No intelligence or naturalness feasibility is claimed.
