# Separate bounded development authorization proposals

**BLOCKED.** Read-only ledger snapshot on 2026-12-22 at 18:50 UTC+07 showed **8,685.576 VND** held across 21 settled rows, zero pending, zero overrun flags and zero current-day exposure. Month exposure was 8,685.576 VND. The previous approval expired at 00:07:27 UTC+07 with six of six claims consumed. The launcher enforces a 10,000 VND phase and authorization ceiling, leaving **1,314.424 VND** of run headroom. Existing holds and the exhausted approval were preserved. No active approval was created.

## Pricing and proposed amounts

Public Standard Gemini pricing was rechecked at USD 0.30 per million input and USD 2.50 per million candidate output and thinking. Owner usage averaged 2,513 input and 131 candidate-output tokens. At the ledger allowance of 60,000 VND/USD that prices reported components to **64.884 VND per comparable reply**. Thinking and cache counts were absent. No Extended reduction is assumed. A sensitivity using the observed input and the full 768 output allowance prices to 160.434 VND per request. This remains an estimate because the exact combined streaming bound is unresolved. Current policy books the entire **705.024 VND** reservation for every dispatched or uncertain attempt. [Public pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) · [Owner data](MVP_ACCEPTANCE.md#live-usage-latency-and-cost) · [Accounting policy](SETTLEMENT_POLICY.md)

| Scope | Max attempts | Expected reported-component estimate (VND) | Sensitivity with full output allowance (VND) | Required new headroom and max reservation exposure (VND) | Gap against current headroom (VND) | Validity from activation |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| A — Original vs Extended | 2 | 129.768 | 320.868 | 1,410.048 | 95.624 | 15 min |
| B — Remaining live terminal acceptance | 4 | 259.536 | 641.736 | 2,820.096 | 1,505.672 | 20 min |
| C — Owner interactive evaluation | 8 | 519.072 | 1,283.472 | 5,640.192 | 4,325.768 | 30 min |

A failed, interrupted or unpriced request may still retain its full reservation. The usage estimates are planning figures. Exact provider debit remains **UNVERIFIED**. The LLM operating envelope of 230,000 VND is outside these development approvals.

## Exact caps for review

All amounts below are local ledger ceilings in VND. The standalone columns assume the current snapshot, one scope only, within the displayed month and a day with zero existing exposure. If the phases are run in A → B → C order in the same UTC+07 day and month and every preceding reservation settles fully, use the sequential columns as the required caps. Use actual inspected day/month exposure when scheduling. The run balance follows all prior holds across calendar boundaries.

| Scope | Standalone combined run | Standalone daily | Standalone monthly | Sequential combined run | Sequential daily | Sequential monthly |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 10,095.624 | 1,410.048 | 10,095.624 | 10,095.624 | 1,410.048 | 10,095.624 |
| B | 11,505.672 | 2,820.096 | 11,505.672 | 12,915.720 | 4,230.144 | 12,915.720 |
| C | 14,325.768 | 5,640.192 | 14,325.768 | 18,555.912 | 9,870.336 | 18,555.912 |

Each standalone combined cap already exceeds the current application limit. These figures state the minimum capacity needed for review. They are not enablement values for today's approval schema. An operator must never edit liabilities, reuse the exhausted approval or rely on a later calendar window to free cumulative run headroom.

## Approval procedure and stops

1. Review the scope, order and exact attempt/time caps. Decide separately whether to change development capacity through reviewed code and policy. Reconciliation may only free capacity under its own independent evidence and approval requirements. Reduced settlement is disabled.
2. Before issuing any fresh approval, recheck ledger, tier, pricing, available prepaid credit, auto-reload, model permissions and project caps. The last documented authenticated billing state is historical. No API credentials, account preflight request or provider calls were used in this preparation. [Prior billing review](COST_ACCOUNTING_AUDIT.md#independent-billing-evidence)
3. For an explicitly approved scope, record one unique approval ID and an absolute timezone-aware expiry in ISO 8601 at activation, computed from the verified local issuance time plus the validity in the table. No current approval expiry has been set for A, B or C. Schedule within a single local day or refresh the day and month accounting before activation. Retain no automatic retries and preserve the shared ledger and immutable attempt count. One approval covers one scope.
4. Stop on any cap or expiry, unknown billing/model identity, unexpected provider error, ledger anomaly, wrong-viewer data or owner stop. For A, stop on snapshot or envelope mismatch or first-arm failure and keep an incomplete comparison unscored. For B, a completed reply before the interrupt arrives leaves that check pending. For C, stop when the owner has enough evidence or when the 30-minute window or eight attempts end.
