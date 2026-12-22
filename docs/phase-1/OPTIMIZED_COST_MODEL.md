# Optimized context cost model for 60 livestream hours

**ESTIMATED.** The target is 140,000 VND for 3,600 minutes of livestreaming. At two replies per minute the budget permits **19.444 VND per reply**. At four replies per minute it permits **9.722 VND**. A 15–19 VND reply would cost 108,000–136,800 VND at two replies per minute. The same unit price costs 216,000–273,600 VND at four. [Product budget](../architecture/REQUIREMENTS.md)

The model prices Standard input at USD 0.30 per million, verified cached input at USD 0.03 and output plus thinking at USD 2.50. It uses 131 observed candidate-output tokens per response for every variant. Historical input uses 2,513 reported tokens. Experimental input uses the dev **full-wire estimate**, 2,227.03 for Compact or Standard and 2,331.78 for Extended. Wire units are a planning sensitivity and have no demonstrated one-to-one correspondence with Gemini tokens. No output schema savings, cached credit, retry overhead, other platform fees or thinking charges are included in the first table. Missing thinking usage remains unknown. The currency cases use the repository's 26,000 planning rate and 60,000 conservative allowance. [Gemini Standard pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) · [Prior cost assumptions](MONTHLY_OPERATING_COST.md)

## Monthly VND for reported components or estimated comparable input

| Inputs and FX | 0.5/min (1,800) | 1/min (3,600) | 2/min (7,200) | 4/min (14,400) |
| --- | ---: | ---: | ---: | ---: |
| Owner observed, 26,000 VND/USD | 50,609.52 | 101,219.04 | 202,438.08 | 404,876.16 |
| Compact or Standard, 26,000 | 46,594.50 | 93,189.00 | 186,378.00 | 372,756.01 |
| Extended, 26,000 | 48,065.19 | 96,130.38 | 192,260.76 | 384,521.53 |
| Owner observed, 60,000 | 116,791.20 | 233,582.40 | 467,164.80 | 934,329.60 |
| Compact or Standard, 60,000 | 107,525.77 | 215,051.54 | 430,103.09 | 860,206.18 |
| Extended, 60,000 | 110,919.67 | 221,839.34 | 443,678.69 | 887,357.38 |

## Sensitivity at two replies per minute

| Scenario | VND/month at 26,000 FX | VND/month at 60,000 FX |
| --- | ---: | ---: |
| Owner input with 50 thinking tokens per call | 225,838.08 | 521,164.80 |
| Extended with 50 thinking tokens | 215,660.76 | 497,678.69 |
| Extended with 150 thinking tokens | 262,460.76 | 605,678.69 |
| Extended with 50% of input tokens cached and 50 thinking tokens | 156,732.02 | 361,689.28 |
| Growth to 4,000 input and 50 thinking tokens | 309,348.00 | 713,880.00 |

Each 50 thinking tokens adds 3.25 VND per reply at the 26,000 rate, or 7.50 VND at the 60,000 rate. At the observed 131 candidate tokens, output alone costs **19.65 VND** at 60,000 before any billable input or thinking. At 26,000, 15–19 VND would allow about **831–1,344 fully priced input tokens** with the same output and no additional thinking, below the approximately 2,227–2,332 full-wire estimates. At 26,000 with 50 thinking tokens, Extended needs roughly 64% of input tokens cached to reach the two-reply budget, assuming the estimated input and no cache storage charges. The historical requests provide no verified cache share.

**Conclusion** — With the tested identity and context constraints, Standard no-cache pricing exceeds 15–19 VND per reply and 140,000 VND at two replies/minute. A tighter context or reliable cache could change the arithmetic. The required savings and conversational quality after stronger cuts remain unverified. At roughly 0.5 reply/minute the Extended projection fits with 50 thinking tokens, including at the conservative FX rate. At that rate 150 thinking tokens would exceed the budget. The owner still needs to judge if this cadence suits a livestream.

The active gateway continues to reserve **705.024 VND per paid attempt** under the prior configuration. The phase ceiling, current headroom and provider posted debit are separate from these commercial projections. [Accounting acceptance](ACCOUNTING_ACCEPTANCE.md) · [Cache feasibility](CACHE_FEASIBILITY.md)
