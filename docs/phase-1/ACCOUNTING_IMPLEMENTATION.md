# Phase 1.2.2 conservative accounting implementation

**VERIFIED offline.** The Nguyệt MVP still reserves for 32,768 input and 768 output units at the owner-approved rates and books the full amount on settlement. The versioned policy records its assessment in shadow mode. The launcher has no setting that enables reduced booking or request-specific reservations. [Settlement policy](SETTLEMENT_POLICY.md)

## Implementation and file scope

| File | Change |
| --- | --- |
| [Gemini accounting adapter](../../src/providers/gemini_accounting.py) | Captures HTTP status, frame and completion information, native finish/block reasons, model version, service tier and provider response ID. Captures token totals and individual counts with field presence. Keeps the final snapshot separate from pre-finish or incomplete-stream usage. Uses the same endpoint, text body, schema, generation config, transport primitives and cancellation flow. |
| [MVP accounting ledger extension](../../src/budget/mvp_accounting.py) | Records original reservation provenance and versioned full booking in the same SQLite transactions as admission and settlement. Appends an independently versioned shadow assessment with typed outcome, reasons, provider evidence and pricing references. Provides a snapshot for cost reporting. |
| [Settlement evaluator](../../src/budget/settlement.py) | Calculates full, unknown, verified-input, complete-usage and independently reviewed request-level posted-charge decisions as shadow data. Includes an offline preflight interface that accepts a future reviewed count bound tied to a request digest and deployment. |
| [Nguyệt MVP gateway](../../src/cognitive/nguyet_mvp_live.py) | Integrates the accounting-specific adapter and ledger evidence with the existing approval, gateway and budget. Stamps the authorization ID/fingerprint, validity, rates, source URL, currency and ceilings into the original evidence. Serializes per-instance accounting capture and defers monetary admission to the existing SQLite lock and caps. |
| [Nguyệt terminal](../../src/cognitive/nguyet.py) | Extends Gemini `/cost` with reported component estimates, pending and settled exposure, unknown settled liability, unverified posted charges, headroom and remaining attempts. |
| [Offline replay](../../scripts/replay_mvp_accounting.py) and [regressions](../../tests/test_mvp_accounting.py) | Replay the six authorized records without importing raw prompts into the repo. Exercise the API and ledger behavior on synthetic transport and SQLite fixtures. |

Historical evaluation code is fingerprinted by its preparation manifests. The implementation therefore specializes the Nguyệt adapter and accounting layer while reusing the existing gateway, Budget transaction and transport helpers. A wire-parity fixture compares the outbound request with the frozen generic Gemini adapter. Selection, personality, prompts, memory, architecture and generation settings were preserved.

## Transaction and recovery boundaries

- **Reservation** — Existing `Budget.reserve` checks the fixed cap under its write lock. A connection-local SQLite trigger captures original evidence as part of the same insert. A failed reservation creates no accounting row. Immutable fields on tracked reservations include amount, run and calendar scope. Older rows receive no backfill.
- **Booking** — The existing gateway still calls `Budget.reconcile` with missing actual cost. A trigger appends the applied full booking in the same transaction. Tracked rows accept only the full conservative transition. They reject later updates, replacements and deletes. Legacy reservations keep their original behavior.
- **Shadow evidence** — After the gateway has completed or failed, record the provider snapshot and policy result together. Its key is reservation ID plus policy version. An identical replay returns the same assessment and preserves the original write. A conflicting replay is rejected. The live launcher supplies neither a reviewed envelope nor a posted receipt.
- **Recovery** — A crash after admission leaves a pending reservation and its original evidence. A crash after booking can leave a settled hold without shadow evidence. Read both states after restart and keep the liability. A crash after an attempt claim can consume that attempt without transport. None of these recovery states resends work or reclaims quota.
- **Overruns** — The existing confirmed overrun latch still blocks spending. Shadow evidence can flag a reported or reviewed overrun without changing exposure or downgrading an existing latch. No receipt importer or automatic historical adjustment is installed.

The paid ledger was used read-only for integrity verification. The new tables and triggers were exercised in temporary fixture databases. See the [regression report](ACCOUNTING_REGRESSION_REPORT.md) and [simulation](ACCOUNTING_SIMULATION.md).
