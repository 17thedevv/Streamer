# Updated LunarLive operating budget

The owner has set a **300,000 VND/month** planning budget for **60 livestream hours**, up from 200,000 VND. This is a product plan. Paid development remains governed by its own approval, shared ledger and phase limits. [Development authorization](LIVE_AUTHORIZATION_PROPOSAL.md)

| Allocation | VND/month | VND per livestream hour |
| --- | ---: | ---: |
| LLM | 230,000 | 3,833.33 |
| Vietnamese TTS | 50,000 | 833.33 |
| Operational reserve | 20,000 | 333.33 |
| **Total** | **300,000** | **5,000.00** |

At a planning average of two meaningful replies per minute, about **7,200 replies** consume **31.944 VND/reply** of LLM budget and **6.944 VND/reply** of TTS budget. These are averages. A strong long reply, appropriate silence, initiative and warmer pacing can matter more than the target rate.

## LLM sensitivity at 7,200 replies

| Input assumption and thinking scenario | At 26,000 VND/USD | At 60,000 VND/USD |
| --- | ---: | ---: |
| Owner-observed mean 2,513 input, 131 candidate output, reported components only | 202,438.08 | 467,164.80 |
| Owner-observed mean plus 50 thinking tokens | 225,838.08 | 521,164.80 |
| Extended 2,331.78 estimated wire units and 131 output, reported components only | 192,260.76 | 443,678.69 |
| Extended plus 50 thinking tokens | 215,660.76 | 497,678.69 |
| Extended plus 100 thinking tokens | 239,060.76 | 551,678.69 |

**ESTIMATED** — Standard Gemini 3.5 Flash-Lite pricing is USD 0.30 per million input and USD 2.50 per million candidate output plus thinking. The table prices input at the full rate, without any assumed cache discount, and treats Extended wire units as a scenario. The owner sample did not report thinking, and the 26,000 rate is a planning sensitivity. The 60,000 rate is the conservative ledger conversion. Taxes, failures, verified FX and provider posted cost remain unverified. [Public Gemini pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) · [Prior sensitivities](OPTIMIZED_COST_MODEL.md)

At 26,000 VND/USD the original observed mix fits with about 59 additional thinking tokens per reply before other costs. The Extended sensitivity fits with about 81. At 60,000 VND/USD, both exceed the allocation even before thinking. The update makes the lower-FX case plausible. It does not establish production feasibility. A rate of one reply per minute roughly halves these per-turn model projections. Measured sustained output, quality and provider billing should drive later decisions.

## TTS and operational reserve

**NOT RUN** — No voice provider is selected or enabled. At 7,200 replies, five, eight or 12 seconds of audio per reply would mean 10, 16 or 24 voiced hours per month. The TTS allowance corresponds to 5,000, 3,125 or about 2,083 VND per voiced hour respectively. Phase 3 should measure Vietnamese intelligibility, voice identity, actual audio duration and first-audio latency against provider pricing. The operational reserve remains available for future measured operating variance. It does not fund the proposed live development requests.
