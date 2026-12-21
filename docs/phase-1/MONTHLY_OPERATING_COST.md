# Monthly Gemini operating cost for 60 livestream hours

**ESTIMATED.** At the observed six-turn mix, two generated replies per minute would price the reported token components alone to **467,164.80 VND/month** at the project's conservative conversion. A 140,000 VND budget can support a selectively responding host at lower cadence with similar input lengths. Production usage, posted costs and acceptable reply cadence remain **UNVERIFIED**. [Owner session evidence](MVP_ACCEPTANCE.md#live-usage-latency-and-cost)

## Inputs and calculation

- 60 hours across the month gives 3,600 minutes and 2,333.33 VND/hour at the 140,000 VND target. Cadence means requests sent to Gemini. A busy chat may have more incoming messages than paid replies. The repository's reference workload uses two requests per minute. [Product budget target](../architecture/REQUIREMENTS.md) · [Reference workload](../../configs/benchmarks/workload.yaml)
- Gemini 3.5 Flash-Lite Standard costs USD 0.30 per million input and USD 2.50 per million output and thinking tokens. Use 60,000 VND/USD for compatibility with the current ledger allowance. A separate 26,000 VND/USD sensitivity reuses the repository's illustrative planning conversion. Account currency and posted FX remain **UNVERIFIED**. [Gemini standard pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite)
- The six-session sample averaged 2,513 input and 131 output tokens per request. Input ranged from 1,837 to 3,009 and output from 103 to 230. Averages below reproduce the exact total of all six calls. The longer rows model more eligible history or longer replies within a conversation. They are scenarios, including inputs above the current offline context target, and give no basis to expand that target. [Session measurements](MVP_ACCEPTANCE.md#live-usage-latency-and-cost)
- The reported-component scenario prices input plus candidate output. Unreported thinking remains unknown. The full-output scenario substitutes 768 total output and thinking units, conditional on that cap applying to the deployed endpoint. Both value input at the full rate, give no cache discount and assume zero automatic retries, no billable tools or explicit cache creation and no extra failed attempts. They cover LLM token usage rather than voice, avatars, infrastructure, taxes or credit movements. [Accounting audit](COST_ACCOUNTING_AUDIT.md#usage-metadata-and-billed-units)

```text
monthly requests = 60 hours × 60 minutes/hour × generated requests/minute
per-request VND = (input × 0.30 + output units × 2.50) / 1,000,000 × 60,000
monthly VND = monthly requests × per-request VND
maximum whole requests = floor(140,000 / per-request VND)
```

## Cadence with the observed mix

| Requests/minute | Requests/month | Reported components (VND) | Full output allowance (VND) | Current unreduced ledger policy (VND of exposure) |
| ---: | ---: | ---: | ---: | ---: |
| 0.20 | 720 | 46,716.48 | 115,512.48 | 507,617.28 |
| 0.25 | 900 | 58,395.60 | 144,390.60 | 634,521.60 |
| 0.50 | 1,800 | 116,791.20 | 288,781.20 | 1,269,043.20 |
| 1.00 | 3,600 | 233,582.40 | 577,562.40 | 2,538,086.40 |
| 2.00 | 7,200 | 467,164.80 | 1,155,124.80 | 5,076,172.80 |

At 64.884 VND per request for reported components, 140,000 VND covers 2,157 whole requests, approximately 0.599/minute, before unreported thinking. At 160.434 VND per request with the full output allowance, the budget covers **872** requests, approximately **0.242/minute** or one every 4.13 minutes. If each reservation continues to settle at 705.024 VND, a 140,000 VND exposure cap would cover 198 requests, or 3.3/hour. That is a hypothetical operating cap. The actual owner ledger still has its separate 10,000 VND phase ceiling.

## Longer conversation sensitivity

| Input / candidate output per request | VND/request, components / full allowance | VND/month at 0.20/min, components / full allowance | VND/month at 0.50/min, components / full allowance | Whole requests under 140,000 VND, full allowance |
| --- | ---: | ---: | ---: | ---: |
| Observed 2,513 / 131 | 64.884 / 160.434 | 46,716.48 / 115,512.48 | 116,791.20 / 288,781.20 | 872 |
| Longer 4,000 / 200 | 102.00 / 187.20 | 73,440.00 / 134,784.00 | 183,600.00 / 336,960.00 | 747 |
| Long 8,000 / 350 | 196.50 / 259.20 | 141,480.00 / 186,624.00 | 353,700.00 / 466,560.00 | 540 |
| Stress 16,000 / 500 | 363.00 / 403.20 | 261,360.00 / 290,304.00 | 653,400.00 / 725,760.00 | 347 |

At 26,000 VND/USD, two requests per minute still cost 202,438.08 VND for the observed reported components or 500,554.08 VND with the full output allowance. At 60,000 VND/USD, that cadence would need a unit cost of 19.444 VND to fit. The observed input alone averaged 45.234 VND. These calculations assume standard uncached input pricing. A cache discount would require measured eligible hits and a complete cost comparison.

At one request every five minutes, the full-output observed scenario leaves 24,487.52 VND below the target. An illustrative 5% of extra attempts retained at the current 705.024 VND reservation adds 25,380.86 VND of exposure, bringing the combined figure to 140,893.34 VND. This is ledger sensitivity to uncertain outcomes. Actual failed-call charges depend on the observed provider outcome. [Failure accounting rules](BUDGET_RECONCILIATION_DESIGN.md#settlement-rules-to-review)

## Operating conclusion

**ESTIMATED** — A practical validation target is up to **720 paid replies/month** at the observed mix, with a slower cadence for materially longer inputs or any unpriced failure exposure. Validate whether a selective response roughly every five minutes still feels acceptable to the owner and viewers. During bursts, use existing admission and queue controls while maintaining viewer scope and chronological context for accepted turns. Verify a representative multi-viewer workload before using the 140,000 VND target as a production commitment.

**BLOCKED** for an operating commitment. Posted debit remains unverified. At 8,685.576 VND already retained, the phase can fit one additional full reservation under fresh authorization and matching calendar limits. The observed 50,000 VND provider project cap also sits below the planning budget. Any future operating assessment needs a funded project and reviewed limits as well as measured usage. A narrower reviewed reservation or prospective reconciliation may reduce capacity consumed, while realized provider spend depends on token usage, billed thinking, valid cache savings and response cadence. [Budget design](BUDGET_RECONCILIATION_DESIGN.md)
