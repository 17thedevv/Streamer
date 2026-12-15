# Cost analysis

All results ESTIMATED, not invoices. Run `python scripts/build_research.py`. Price/source snapshot: 2026-12-15. FX is a planning assumption of 26,000 VND/USD, not a retrieved exchange quote. Monthly LLM cap 70,000 VND = $2.6923; operating reserve 30,000 VND is separate. 2h/day × 30 days = 60h. No reasoning, retries, payment fees or taxes in baseline unless a row says otherwise. Input is the ENTIRE billed prompt, including personality, memory and history.

| Model | Light VND/mo | Normal VND/mo | Heavy VND/mo |
|---|---:|---:|---:|
| claude-haiku-5-5 | 13,104 | 37,440 | 140,400 |
| gpt-6-luna | 15,444 | 44,460 | 168,480 |
| gemini-2.5-flash-lite | 12,355 | 35,568 | 134,784 |
| deepseek-flash-peak | 37,066 | 106,704 | 404,352 |
| deepseek-flash-offpeak | 18,533 | 53,352 | 202,176 |
| groq-gpt-oss-120b | 36,204 | 105,955 | 410,530 |
| mistral-small-4 | 18,533 | 53,352 | 202,176 |
| deepinfra-flash-base | 23,213 | 67,392 | 258,336 |

## Formula and billing partitions

`N = hours/day × days × 60 × RPM`. Per-success cost is `(uncached × input + cached × cache_read + writes × cache_write + visible_output × output + reasoning × reasoning_rate)/1e6`, plus `retry_overhead × failed_attempt_cost`. Cached/write partitions are disjoint. Reasoning is normalized out of providers that include it in total completion; it is never added twice. Failed billing fractions are explicit inputs and default to conservative full billing. An aborted request can still bill.

Monthly usage adds subscription, active+idle GPU hours, and explicit cache token-hours. Payment fee uses max(percentage, minimum) for one modeled monthly top-up. Initial cash is max(usage, minimum deposit)+purchase fee; deposits are assets, not additional token expense. Unknown deposit rows show only a lower bound, never a verified capital requirement. Each CSV includes per-inference USD, per-hour/day/month VND, initial cash, affordable RPM and exhaustion in active stream hours. Convert active hours to days using configured hours/day; this is not wall-clock expiry.

## Cache eligibility and writes

DeepSeek automatic-prefix pricing supports conditional 0/50/90% sensitivities, never guaranteed hits. Haiku uses 512 minimum cached tokens and a modeled 5% write fraction on discounted runs to allow cold/rebuilt prefixes; 0% assumes no cache_control. GPT-6 Luna uses a 1,024-token minimum and pessimistically bills all non-hit tokens at its 30-minute write rate; a 50% prefix of a 1,500-token request is ineligible. Cache misses may therefore cost more than ordinary input. Gemini Flash-Lite cache prices are documented, but its exact eligibility was not established, so 50/90% rows are omitted. Groq/Mistral unknown/conflicting cache rates and DeepInfra eligibility are likewise omitted. `CACHE_SCENARIOS_SKIPPED.csv` records every exclusion. Explicit cache storage is modeled separately; implicit cache storage fees are not invented.

## Sensitivity and break-even

| Normal workload input tokens | Haiku no-cache VND/mo | Gemini no-cache VND/mo | DeepSeek peak no-cache VND/mo |
|---|---:|---:|---:|
| 1500 | 37,440 | 35,568 | 106,704 |
| 3000 | 65,520 | 63,648 | 190,944 |
| 6000 | 121,680 | 119,808 | 359,424 |
| 12000 | 234,000 | 232,128 | 696,384 |

Every additional 1,000 uncached input tokens/request at 2 RPM adds 18,720 VND/month at $0.10/M. 100 extra reasoning tokens/request at $0.50/M add 9,360 VND/month. At 5% fully billed retry overhead, baseline variable spend grows 5%; cache misses can make retry overhead worse than 5% of a cached success. USD/VND at 24,500 or 28,000 rescales costs by 0.9423 or 1.0769. These are sensitivity assumptions, not market quotes.

At a hypothetical identical quality/per-request cost of $0.0002, $5/$9/$12/$25 flat plans break even at 25,000/45,000/60,000/125,000 requests/month (6.94/12.50/16.67/34.72 RPM over 60h), before fair-use and legal restrictions. These compare spend only: the plans do not offer identical models. Even $5/month exceeds the $2.69 LLM budget.

A Runpod A5000 at documented $0.27/h costs 421,200 VND for 60h compute alone. An always-on 720h endpoint would cost 5,054,400 VND at the same illustrative rate. Maximum affordable compute is $0.04487/hour for 60h before storage. No GPU was rented; no assertion is made that this GPU runs a quality-qualified model. Dedicated endpoints need quotes/cold-start and minimum-capacity validation and cannot be assumed cheaper.

## Capital and operating reserve

OpenAI and Anthropic each document a $5 prepaid floor: 130,000 VND each at planning FX, before taxes/bank spread. Testing both requires at least 260,000 VND of funded balances, even if token consumption is much smaller. NanoGPT PAYG first card minimum is $1 (26,000 VND) and can serve as a low-capital research route only after model and data restrictions are checked; its $12 subscription is ineligible. Groq documented postpaid onboarding has no deposit floor, but billing-method validation and commercial terms remain unresolved. A five-distinct-model minimum capital total is UNVERIFIED until remaining checkout minimums are known. Do not confuse capital requirement with authorized spending: this phase authorized $0.

The 30,000 VND reserve has not been validated for TTS, electricity, hardware, tax, network or payment spread. Those are excluded from LLM estimates and no end-to-end 100,000 VND feasibility claim is justified. Prompt length, generation/reasoning caps, failure billing and cache TTL need measured replay before a sustainable recommendation.
