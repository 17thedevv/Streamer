# Acceptance checklist

Status date: 2026-12-15. VERIFIED below refers to local artifacts or observed
documentation, not to external model performance. See test/evidence commands in
`EVIDENCE_INDEX.md` and machine-readable `verification.json`.

## Framework Gate — VERIFIED offline, subject to listed research unknowns

| Requirement | Status | Evidence |
|---|---|---|
| At least 15 providers researched | VERIFIED: 18 | Provider matrix and detailed profiles |
| Prices and usage permissions with sources | VERIFIED documentation coverage: 48 source records | Explicit UNVERIFIED cells and restricted-plan findings retained; not every provider launch-qualified |
| Subscription and PAYG comparison | VERIFIED analysis; ESTIMATED economics | SUBSCRIPTION_ANALYSIS, cost model |
| At least 200 benchmark cases | VERIFIED: 216, six categories | JSONL schema validation and hashes |
| Held-out subset and multi-turn | VERIFIED: 36 held-out, 39 multi-turn | Dataset card/manifest |
| At least five candidate models configured | VERIFIED: 7 configs, >=6 distinct model families | configs/providers; all live spending disabled |
| Provider-independent streaming framework | VERIFIED offline adapter tests | OpenAI-compatible, Anthropic, Gemini and mock |
| Cost simulator implemented/tested | VERIFIED software; ESTIMATED projections | Decimal math, 44 scenarios, 28 skipped ineligible/unverified cache cases |
| Budget controller implemented/tested | VERIFIED offline | Zero default, atomic reservations, caps, failure/crash liability, reconciliation and overrun stop |
| Blind review supported | VERIFIED software | Suite-wide blind IDs, shuffled qualitative packet; private map |
| Repeats, single/multi-turn, resume | VERIFIED offline | Fingerprints, per-turn persistence and repeated trials |
| Weighted evaluation and severe rejection | VERIFIED software/methodology | Seven rubric dimensions; human/LLM separation; independent severe flags |
| Headless two-hour simulation | VERIFIED accelerated 7200s support | Four strategy results; responsive real-time mode clock test |
| Mock-provider tests pass | VERIFIED | Full pytest result in evidence; real provider calls NOT RUN |
| No credentials committed | VERIFIED pattern/ignore inspection within repository | No real key was read; scanner is a pattern check, not a credential vault audit |
| No unauthorized spending | VERIFIED workflow: $0 calls/purchases | Only mocks, MockTransport and public documentation requests |

## Intelligence Feasibility Gate — BLOCKED / NOT RUN

| Requirement | Status |
|---|---|
| Five distinct real models benchmarked | NOT RUN (zero live inference) |
| At least one human-weighted score >=8/10 | NOT RUN |
| Representative streaming P95 TTFT <3 seconds | NOT RUN |
| No disqualifying safety/privacy failures | NOT RUN; untested is not safe |
| Monthly LLM cost <70,000 VND | ESTIMATED candidates only; actual usage NOT RUN |
| Final provider/model commercial+automated permissions verified | UNVERIFIED final qualification; conditional grants and explicit restrictions documented |
| Representative two-hour real-time evaluation completed | NOT RUN |
| Credentials/access and spending authorization | BLOCKED: not provided, authorized paid limit remains zero |

Final decision: CONDITIONAL GO for authorized research. This does not pass the
Intelligence Feasibility Gate and does not authorize production or spending.
