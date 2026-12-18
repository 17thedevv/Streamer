# Phase 0.5.1 cost report

Authorized cumulative maximum: **5,000 VND**. Configured cumulative/run/day/month cap: $0.08 = **4,800 VND** at 60,000 VND/USD. This conversion is an authorization allowance with margin, not a verified spot exchange rate or an invoice rate. Same phase run identity and fixed ignored `artifacts/private/phase051/budget.sqlite` survive restarts, changing conversation directory, reset and ephemeral mode.

Observed preflight credit: **210,275 VND**, Gemini prepaid; **expires September 1, 2027**; auto-reload disabled. Paid project/key association verified via masked suffix. Unrelated GCP credits are excluded. No top-up, purchase or new subscription was performed. The authenticated [billing UI](https://aistudio.google.com/billing) warns costs may lag over 24 hours. Exact current debit/remaining account credit after this smoke is **UNVERIFIED**; do not subtract estimates and label the result a measured balance.

Measured usage: **16,934 input tokens and 1,418 output tokens**, 9 requests. No separate thinking-token count was reported; minimal thinking was configured. Missing thinking counters are not presented as a measured zero. Standard output pricing includes thinking; input/candidate metadata normalization reuses the previously tested native adapter. No explicit cache, grounding, batch or tools.

At [official Standard rates](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite#pricing), calculated list-price cost is **$0.0086252** (ESTIMATED billing cost from MEASURED usage). Conservative VND allowance: **517.512 VND**. Remaining authorized allowance: **4,482.488 VND**; configured ledger headroom: **4,282.488 VND**. Reserved liability $0; no overrun flag. Exact posted VND debit and taxes/FX reconciliation remain UNVERIFIED.

Each dispatch reserves up to $0.0117504 = 705.024 VND before network I/O, using input/schema/framing bounds and combined visible/thinking output cap. Unknown failed/cancelled calls settle at their full ceiling; known verified usage reconciles at reviewed rates. No automatic retry. Offline failure/cancellation/restart tests verify accounting. Additional owner requests consume the same allowance; do not delete/copy/reset the paid ledger. A launch after local authorization expiry is blocked for refreshed verification.

This phase makes no monthly cost-feasibility claim. [smoke-metrics.json](smoke-metrics.json) contains metrics and accounting only; raw responses and the ledger are not committed.
