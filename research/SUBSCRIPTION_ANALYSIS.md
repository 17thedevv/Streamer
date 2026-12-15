# Subscription and dedicated-inference analysis

Status: ESTIMATED economics using VERIFIED plan descriptions retrieved 2026-12-15.
FX: assumed 26,000 VND/USD. LLM budget $2.69/month; total budget $3.85/month.

| Product | Monthly USD / modeled VND | What is included / restricted | Decision |
|---|---:|---|---|
| AwanLLM Core | $5 / 130,000 | 20 RPM; 5K small, 3K medium, 10 large requests/day; “unlimited tokens” within quotas; personal positioning | Over entire budget; commercial scope UNVERIFIED |
| NanoGPT Pro | $12 / 312,000 | 60M input/week; selected models 2x; cached input counts fully; closed models/tools often extra | Subscription explicitly personal/non-commercial; reject for public monetized use |
| Infermatic Essential | $9 / 234,000 | 10 models, 1 concurrent, 12 RPM; personal projects | Public bots/continuous automation require Enterprise; reject |
| Infermatic Standard / Plus / Pro | $16/$20/$49 | Plan catalogs, concurrency, premium credits and fair use; Enterprise handles apps/bots | Not a verified $15 unlimited production API; quote required |
| Featherless Chat | $25 / 650,000 | 32K context, 4 concurrent units, human-driven chat; excludes automation and benchmarking | Reject for phase benchmark and VTuber |
| Featherless PAYG | From $5 balance | Per-model token billing; production/background automation advertised | General API option, not flat unlimited subscription; terms/licenses still apply |
| Cerebras Developer | PAYG, not flat | One-time $5 promotional credit, 30-day expiry; development/evaluation tier | Promo not recurring budget; production uses Enterprise |
| Mistral Vibe / consumer chat plans | Separate product | Consumer/coding/agent entitlements do not prove arbitrary API credits | Not counted as a general API subscription |
| ChatGPT / Claude consumer plans | Separate product | No consumer endpoint, cookie reuse or coding-agent quota repurposing | Not a basis for unattended inference economics |

Primary evidence: [Awan pricing](https://www.awanllm.com/pricing),
[NanoGPT pricing](https://nano-gpt.com/pricing) and [subscription terms](https://nano-gpt.com/legal/terms-of-service),
[Infermatic pricing](https://infermatic.ai/pricing/) and [fair use](https://infermatic.ai/terms-and-conditions/),
[Featherless pricing](https://featherless.ai/pricing),
[Cerebras tiers](https://www.cerebras.ai/pricing),
[Mistral plans](https://mistral.ai/pricing/).

No researched fixed-price general API plan fits 70,000 VND/month with verified
commercial unattended-use scope. Free tiers are conditional experiments rather
than a guaranteed 60-hour production entitlement. A quota fitting average RPM does
not establish available throughput, quality, burst capacity or permission.

For identical hypothetical per-request cost $0.0002, fixed subscriptions $5/$9/$12/$25
break even at 25K/45K/60K/125K requests/month, before overage and licenses. The
normal scenario is 7,200 requests/month. These are mathematical comparisons, not
claims that the subscriptions offer an identical model or quality.

[Runpod's $0.27/hour A5000](https://www.runpod.io/pricing) costs an estimated
421,200 VND at 60 active hours; persistent storage, boot time and idle periods add
cost. [Together](https://www.together.ai/pricing), [Fireworks](https://fireworks.ai/pricing),
[DeepInfra](https://deepinfra.com/pricing) and [Hyperbolic](https://www.hyperbolic.ai/inference)
also expose dedicated/compute options. No quote, capacity reservation or rental was
requested. Dedicated pricing, minimum GPU count, shutdown/storage billing, region,
and cold-start latency remain UNVERIFIED. The budget allows at most $0.04487/hour
of compute for 60 hours, excluding all extras.
