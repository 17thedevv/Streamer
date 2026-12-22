# Phase 1.2.2 accounting acceptance

**VERIFIED offline** for the implementation and shadow policy. **BLOCKED** for activation of reduced live settlement or reservation. The owner should review the endpoint guarantee and evidence criteria before approving financial changes. Full Phase 1.2 live acceptance is also **BLOCKED** on separate terminal controls. [Phase 1.2 report](MVP_ACCEPTANCE.md)

| Requirement | Result |
| --- | --- |
| Reliable usage evidence | **VERIFIED offline** — Terminal and partial snapshots, counters, finish reasons, identity and pricing provenance are captured in synthetic Gemini streams. Fresh live evidence capture is **NOT RUN**. |
| Settlement decisions | **VERIFIED offline** — Full conservative booking remains the sole live path. Verified-input, complete-usage and matched posted-charge outcomes are exercised as shadow assessments. Unknown liabilities retain exposure. |
| Historical preservation | **VERIFIED** — The paid ledger remained byte-for-byte unchanged throughout this milestone. The six prior claims remain consumed and prior holds were neither reconciled nor released. |
| Recovery and concurrency | **VERIFIED offline** — Originals and active bookings are atomic. Identical evaluation replay is idempotent, conflicting replays are rejected, pending and settled holds survive restart, and the existing overrun latch remains effective. |
| Reservation behavior | **VERIFIED offline** — The current amount and admission checks are preserved. Offline future count evidence has no route to dispatch or money changes. Provider count and generation calls were **NOT RUN**. |
| Operator status | **VERIFIED offline** — Gemini `/cost` separates reported cost estimates, pending reservations, retained exposure, unknown settled liabilities, posted charge status, monetary headroom and remaining authorized attempts. |
| Evidence replay | **VERIFIED offline** — The six authorized requests replayed with actual, strict shadow and conditional input-refined amounts. Current phase headroom remains 1,314.424 VND. [Simulation](ACCOUNTING_SIMULATION.md) |

## Open approval gates

1. Obtain authoritative evidence for combined output and thinking at the exact Gemini 3.5 Flash-Lite Standard streaming endpoint and settings. The current generic and related-endpoint material is insufficient for a lower financial bound. [Provider finding](SETTLEMENT_POLICY.md#activation-decision)
2. Review terminal usage and provider identity requirements, verified pricing provenance, and the treatment of failed/interrupted calls and confirmed overruns before activating any new financial behavior. Provider-posted charges for the six earlier responses are still **UNVERIFIED**.
3. For future request-specific admission, independently establish full request count coverage and a valid conservative bound. Count calls and further inference require separate approval. Keep the existing phase budget and durable attempt limits.

No live financial behavior was enabled during this milestone. [Implementation](ACCOUNTING_IMPLEMENTATION.md) · [Regression report](ACCOUNTING_REGRESSION_REPORT.md)
