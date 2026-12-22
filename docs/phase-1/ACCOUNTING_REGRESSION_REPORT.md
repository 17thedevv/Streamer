# Phase 1.2.2 accounting regression report

**VERIFIED offline.** Local and remote `master` started at `911573c95cd6d7a1494d6ef20f401dedb8fb15e4`. Baseline pytest count was **190**. The implementation adds **38** test results and the full suite passed **228**. The workspace validator passed with 216 cases, 36 held-out cases and zero credential-pattern findings. The mandated tests and validator checked preexisting dataset integrity. No held-out examples were selected for replay or inference.

| Coverage | Evidence |
| --- | --- |
| Clean successful stream | Exact request parity with the frozen Gemini adapter. Complete final counters, explicit zero thinking, cached subset, total and provider identity captured. Full booking persists despite lower reported usage. |
| Partial, repeated and cumulative metadata | Final snapshots use the latest eligible frame and never add cumulative values or fill in missing fields from older frames. A missing terminal frame cannot certify final usage. |
| Fail-closed pricing | Fixtures cover absent counters, null and malformed numeric values, contradictory totals, unpriced tool tokens, uncertain model/tier or conflicting response IDs, and mismatched pricing evidence. |
| Transport and local outcomes | Interrupted and timed-out streams preserve diagnostic partial usage and full liability. Malformed SSE, non-success HTTP, missing finish, safety finish and invalid structured decisions keep the hold. |
| Decisions and posted evidence | Tests exercise full conservative, verified input with retained output, complete usage, unknown liability and separately matched provider charge in shadow. A mismatched receipt is rejected and an overrun is reported. |
| Durable ledger | Tests cover atomic capture and full booking, duplicate shadow reads, conflicting shadow records, blocked mutations, two concurrent connections, pending carryover at restart, restart after booking and retained overrun flags. The existing stop-on-expiry checks ran with the new adapter. |
| Status and preflight | Terminal output gives separate usage, posted, pending, settled, headroom and attempt values. Shadow preflight rejects missing contract, expired and mismatched request evidence. |

The [regression tests](../../tests/test_mvp_accounting.py) use only synthetic credentials, HTTP transports and temporary SQLite databases. The [accounting replay](ACCOUNTING_SIMULATION.md) uses only the previously authorized six-request export. The real paid ledger matched its baseline SHA-256 digest after verification, with 21 settled rows, zero pending rows, no overrun flag, 8,685.576 VND in booked exposure and six consumed attempts. No provider token-count calls or inference were made, and no API credentials were read.

```powershell
python -m pytest -q
python scripts/validate_workspace.py
```

**NOT RUN** — Real-stream evidence capture with the new adapter, provider patch validation and active deployment. **BLOCKED** — Reduced settlements and reservations while the endpoint-specific combined bound is unresolved and until the owner approves financial activation. [Acceptance](ACCOUNTING_ACCEPTANCE.md)
