> Current update: real six-case smoke completed. See [SMOKE_RESULT.md](SMOKE_RESULT.md). Earlier NOT RUN/missing-key statements below are the preparation snapshot; human review and broader evaluation remain pending.

# Gemini cost and credit report

2026-12-18. **Actual phase API consumption: 0 VND.** Purchases: none. Authorized
maximum: 50,000 VND. Reported existing balance: approximately 210,000 VND,
UNVERIFIED. Actual eligibility, expiration date and account billing rates: BLOCKED
pending account access. No claim is made about the actual remaining balance;
160,000 VND is only arithmetic if the reported balance is eligible and the whole
allowance is eventually used without other charges.

Published [Standard pricing](https://aistudio.google.com/docs/pricing), USD per
million text tokens, retrieved 2026-12-18:

| Model | Input | Output including thinking | Cache read | Qualification |
|---|---:|---:|---:|---|
| Gemini 3.1 Pro Preview | 2.00 | 12.00 | 0.20 | <=200K input; higher rates beyond threshold |
| Gemini 3.6 Flash | 0.75 | 3.75 | 0.075 | Through Dec 31, 2026; Jan 1 rates double |
| Gemini 3.5 Flash-Lite | 0.30 | 2.50 | 0.03 | Current Standard text rate |
| Gemini 3.8 Flash | UNVERIFIED | UNVERIFIED | UNVERIFIED | Catalog/model page discovered; price must be fetched before calls |

Explicit cache storage also bills by token-hour; no explicit cache is created
in this phase. Plan uncached reservations. Read discounts require measured
eligible reuse. Price changes and preview aliases must be checked again on run day.

ESTIMATED normal monthly workload: 60 hours, 2 requests/minute, 1,500 **total**
input tokens/request, 100 visible output tokens, zero thinking/cache/retries.
At the **assumed**, unverified 26,000 VND/USD planning rate:

| Model | VND/month | Against 140K target |
|---|---:|---|
| Pro Preview | 786,240 | Exceeds |
| 3.6 Flash at December promotion | 280,800 | Exceeds; January doubles |
| 3.5 Flash-Lite | 131,040 | Narrow estimated margin |

These estimates do not rank conversational quality. For Flash-Lite, 100 extra
thinking tokens/request add 46,800 VND/month; 5% fully billed retries bring the
baseline to 137,592 VND before tax/FX spread. Full prompt, memory and history may
exceed 1,500 input tokens. Reducing frequency, context or output can affect
entertainment and continuity, so test those trade-offs instead of selecting the
cheapest model. TTS, hardware, electricity and other services are excluded.

The staged VND envelope is in `benchmarks/phase02/evaluation_plan.yaml` and sums
to 50,000. All new execution limits remain zero pending credit/rate/FX verification.
Use conservative worst-case token reservations including thinking, billed failures,
and applicable surcharges. Report separately provider-reported usage, calculated
list-price cost, conservative reserved liabilities and actual billing charges.
Only billing records can establish the actual debit against the owner's credit.
