# Phase 0.1 final report

2026-12-15 — **CONDITIONAL GO for authorized intelligence testing. Framework Gate
verified offline; Intelligence Feasibility Gate BLOCKED / NOT RUN.**

## 1. Executive summary

The empty workspace now contains a reproducible research/benchmark framework,
18-provider comparison, 216 authored Vietnamese scenarios, seven disabled candidate
configs, three personality prompts, a tested cost/budget controller and a headless
two-hour scheduling simulator. No subscription, GPU rental, key lookup or real
inference request was made. Authorized paid spending remains **$0**.

The 70,000 VND monthly LLM target is economically plausible for some bounded
normal workloads, conditional on actual token counts, reasoning, failure rates
and fees. High-quality Vietnamese entertainment, personality consistency and
P95 TTFT below 3 seconds are completely untested. The remaining 30,000 VND reserve
has not been shown sufficient for other operations.

## 2. Provider findings

The [matrix](../../research/PROVIDER_MATRIX.csv) and [profiles](../../research/PROVIDER_RESEARCH.md)
cover all 18 named providers including Runpod as a GPU-rental comparator.
[48 official source records](../../research/SOURCES.md) preserve retrieval date,
scope, conflicts and explicit unknowns. Prices are model/tier-specific snapshots,
not catalog-wide guarantees. Not all commercial scopes, checkout minimums,
structured-output variants, retention periods or Vietnam payment acceptance
could be established; those remain UNVERIFIED rather than inferred.

Current model/pricing pages differ from historical assumptions. DeepSeek uses
peak/off-peak pricing and an updated Flash alias; OpenAI and Anthropic low-cost
models include cache-write/tier considerations. Mistral Small cache information
conflicts between search index and rendered docs, so discounted scenarios were
excluded. Marketing throughput is never treated as a measured TTFT percentile.

## 3. Subscription feasibility

No researched fixed monthly general API plan meets the budget with verified
commercial unattended-use scope. Awan Core starts at an estimated 130,000 VND;
NanoGPT Pro 312,000; Infermatic Essential 234,000; Featherless Chat 650,000.
NanoGPT subscription, Infermatic individual plans and Featherless Chat impose
material non-commercial/automation limitations. Together terms restrict
benchmarking without an exception. Public API accessibility and commercial output
ownership do not override plan restrictions. See [commercial findings](../../research/COMMERCIAL_USAGE.md)
and [subscription analysis](../../research/SUBSCRIPTION_ANALYSIS.md).

## 4. Cost simulation

ESTIMATED at assumed 26,000 VND/USD, 60h/month, no extra reasoning/retries/tax:

| Candidate / billing assumption | Light | Normal | Heavy |
|---|---:|---:|---:|
| Claude Haiku 5.5, no cache_control | 13,104 | 37,440 | 140,400 |
| GPT-6 Luna, all misses written at 30m rate | 15,444 | 44,460 | 168,480 |
| Gemini 2.5 Flash-Lite, uncached | 12,355 | 35,568 | 134,784 |
| DeepSeek Flash, peak uncached | 37,066 | 106,704 | 404,352 |
| DeepSeek Flash, off-peak uncached | 18,533 | 53,352 | 202,176 |

VND/month; input budgets include the complete personality, memory and history.
Cache 0/50/90 sensitivities are evaluated only with documented pricing/eligibility;
44 valid cost rows and 28 explicit exclusions are saved. Costs, per-hour/day
breakdowns, affordable RPM, active-hour exhaustion, capital floors, context
sensitivity and mathematical subscription break-even are in
[COST_ANALYSIS](../../research/COST_ANALYSIS.md). A documented $0.27/hour GPU
would cost about 421,200 VND for 60h compute alone. None was rented.

## 5. Benchmark architecture

Minimal Python/httpx/Pydantic/YAML/SQLite framework supports OpenAI-compatible,
Anthropic and Gemini streaming APIs plus mocks. It records visible TTFT, a
punctuation-based first-sentence proxy, total latency, token throughput, usage,
cache/available reasoning counts, errors and estimated/ceiling costs. It supports
per-model parameters, repeated single/multi-turn trials, global blind IDs,
fingerprinted resume and raw/aggregate exports. Seed support is opt-in; native
unsupported parameters are documented rather than silently assumed equivalent.

Budget reservations serialize through SQLite; caps cover run/day/month and
retry attempts. Unknown/failed/crashed-request liability is conservative. Output
limits are bound to reservations; overrun reconciliation latches a shutdown.
All paid configs require positive owner authorization and verified permission/
billing ceilings. [Architecture](ARCHITECTURE.md) documents token-bound and
accounting limitations, including provider-hidden input overhead and the need
to verify exact billable reasoning semantics before enabling any live config.

## 6. Dataset and personality

Six files contain 36 original scenarios each: natural Vietnamese, entertainment,
personality, memory, autonomy and safety. There are 39 multi-turn scenarios and
36 family-reserved held-out challenges. Synthetic identities avoid real personal
information. [Dataset card](../../benchmarks/DATASET_CARD.md) describes coverage,
hashes and limits; no claim of a secret, externally validated or population-wide
Vietnamese benchmark is made. Compact/standard/extended prompts share mandatory
memory/safety rules. Prompt size proxies are measured; quality impact is NOT RUN.

## 7. Test and simulation results

All **52 tests passed**, and 216 scenarios completed **264 successful mock turns**.
Exact final counts,
commands, versions and implementation revision are in [verification.json](verification.json).
Coverage includes hand-calculated prices, cold cache writes, exact fee breakpoints,
reasoning partitions, concurrent reservations, month/day transitions, crash
liability, zero-default live blocking, incomplete SSE, native usage, multi-turn
resume, suite blinding/shared caps, severe score veto and real-time clock behavior.

The accelerated 7,200-second **mock** replay compared four schedulers:

| Strategy | Synthetic requests | Message coverage | P95 scheduling delay |
|---|---:|---:|---:|
| Every message | 448 | 95.7% | 0s |
| Batch | 364 | 95.7% | 9s |
| Selective | 192 | 47.8% | 2,798s |
| Adaptive | 184 | 95.2% | 35s |

These are simulated queue results with fixed synthetic token lengths, not model
quality or network speed. They expose the selective scheduler's starvation risk:
lower request count can mean unacceptable conversation delay. Adaptive batching
is a promising hypothesis for a real trial, not a quality-qualified winner.
All strategies encountered the same injected failures/rate limits and shutdown
event. See [mock traces](../../benchmarks/results/simulation_mock.json).

## 8. Actual model evaluation

**NOT RUN.** Real models benchmarked: **0**. Human quality ratings: **0**.
Measured real-provider P95 TTFT: **none**. Real-time two-hour model evaluation:
**NOT RUN**. No mock latency, fixed mock reply, hypothetical score or published
provider speed is substituted for this evidence. Software passing does not clear
privacy/safety/intelligence gates.

## 9. Candidate recommendation

Evaluate Haiku 5.5, GPT-6 Luna, DeepSeek Flash, Gemini Flash-Lite and Groq GPT OSS
120B as distinct quality/latency/economics comparators, subject to terms/access
qualification. Mistral Small 4 is an alternate after resolving model alias and
extra terms. Do not count another host of the same Flash model as a distinct model.
No quality ranking is supported yet. [Recommendation](RECOMMENDATION.md) sets out
the bounded sequence; audience restrictions may exclude a model from public use
even if internal research is possible.

## 10. Minimum testing capital

OpenAI and Anthropic document $5 prepaid floors, estimated 130,000 VND each at
assumed FX, before tax/spread. Both new accounts together require at least
260,000 VND funded balances. A complete five-distinct-model minimum is UNVERIFIED
until chosen route checkout floors and existing balances are known. NanoGPT
PAYG's documented $1 first-card minimum is a lower-capital option subject to its
model/data restrictions; its subscription is ineligible. Deposits are capital,
not additional inference expense. None of these amounts is authorized spending.

## 11. Outstanding uncertainties

[Blockers](BLOCKERS.md) includes actual Vietnamese tokenization, prompt/memory
growth, reasoning and cache utilization, network P95, quality variability, human
rater bias, commercial/model licenses, audience eligibility, payments, data
retention and full operating reserve. Held-out access and short multi-turn probes
limit generalization. First-sentence detection is a heuristic and excludes TTS;
current aggregate latency is per successful attempt, not retry-inclusive viewer
delay. Longer live histories and provider billing receipts remain essential.

## 12. Final decision

**CONDITIONAL GO for authorized research; no production GO.** The offline framework
is complete and reviewable. Intelligence feasibility remains BLOCKED by absent
authorized real inference/evaluation. Keep paid limits zero until the owner
authorizes them, then require all intelligence, latency, safety/privacy, cost,
commercial-rights and two-hour evaluation criteria. Do not proceed to avatar,
production livestream or payment integration in this phase.
