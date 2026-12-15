# Provider research

Status date: 2026-12-15. Eighteen providers investigated. Matrix prices are representative model/tier examples in USD/M tokens, not whole catalogs. Blank numeric fields mean unavailable or unverified, never free. `VERIFIED` applies to a specific documented fact. Model availability, rate limits, terms and payment acceptance require rechecking before live use.

## OpenRouter

- **pricing_models**: pay_per_token;dedicated_private_routes.
- **representative_models**: Multi-lab catalog; route-specific rates.
- **input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **output_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: Free variants limited; paid routing upstream limits; no quota circumvention.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: VERIFIED: card/crypto offered; Vietnam acceptance UNVERIFIED.
- **credit_expiration**: UNVERIFIED.
- **streaming**: VERIFIED: documented unified API.
- **structured_output**: VERIFIED: model-dependent feature documented.
- **commercial_usage**: UNVERIFIED.
- **automated_bot_usage**: UNVERIFIED.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED: router AND selected upstream must be checked.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: 5.5% card purchase fee, $0.80 minimum; minimum credit principal UNVERIFIED; no single model price..

Sources: [OR-P](https://openrouter.ai/docs/faq), [OR-T](https://openrouter.ai/terms).

## NanoGPT

- **pricing_models**: pay_per_token;fixed_api_subscription.
- **representative_models**: GLM/DeepSeek/Kimi/Qwen; closed models often PAYG.
- **input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **output_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: 12.
- **quotas_fair_use**: VERIFIED: Pro 60M input/week, some models 2x; cached counts fully; exclusions.
- **rate_limits**: UNVERIFIED numeric; published generous is not a quota.
- **minimum_deposit_usd**: 1 first card / 5 later; crypto from 0.10.
- **vietnam_payment_methods**: VERIFIED: card/Apple Pay/Google Pay/crypto offered; Vietnam acceptance UNVERIFIED.
- **credit_expiration**: UNVERIFIED.
- **streaming**: UNVERIFIED.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: VERIFIED conditional PAYG; subscription prohibited commercial.
- **automated_bot_usage**: VERIFIED conditional PAYG; subscription public service prohibited.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: No standard DPA; business personal-data restrictions; upstream settings still matter.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: .

Sources: [N-P](https://nano-gpt.com/pricing), [N-T](https://nano-gpt.com/legal/terms-of-service).

## AwanLLM

- **pricing_models**: fixed_api_subscription.
- **representative_models**: Llama 3.1 8B/70B; RP derivatives.
- **input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **output_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: 5.
- **quotas_fair_use**: Core small 5000/day; medium 3000/day; large 10/day; unlimited tokens is not requests.
- **rate_limits**: Core 20 RPM; Plus 50; Pro 100; Max 200.
- **minimum_deposit_usd**: Subscription upfront $5; additional deposit UNVERIFIED.
- **vietnam_payment_methods**: VERIFIED: PayPal only; Vietnam acceptance UNVERIFIED.
- **credit_expiration**: UNVERIFIED.
- **streaming**: UNVERIFIED.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: UNVERIFIED.
- **automated_bot_usage**: UNVERIFIED.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: Provider estimates 50 tps small / 20 tps large single request; NOT RUN TTFT.
- **caveats**: .

Sources: [A-P](https://www.awanllm.com/pricing), [A-M](https://www.awanllm.com/models), [A-T](https://www.awanllm.com/terms).

## Infermatic

- **pricing_models**: fixed_api_subscription;enterprise_quote.
- **representative_models**: Plan-specific 10/14/18 models; premium credits.
- **input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **output_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: 9.
- **quotas_fair_use**: Personal plans limited; continuous automation/apps for others require Enterprise.
- **rate_limits**: Essential 12 RPM / 1 concurrent; Standard 15/1; Plus 18/2; Pro 24/3.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: VERIFIED: cards in terms; local acceptance UNVERIFIED.
- **credit_expiration**: Included monthly credits reset; purchased retained subject inactivity and active eligible plan.
- **streaming**: UNVERIFIED.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: VERIFIED: output commercial right conditional; public bots require Enterprise.
- **automated_bot_usage**: VERIFIED: individual plans restricted; Enterprise permitted subject terms.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: Pricing claims no prompt/output logs; independent verification NOT RUN.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: .

Sources: [I-P](https://infermatic.ai/pricing/), [I-T](https://infermatic.ai/terms-and-conditions/).

## DeepSeek

- **pricing_models**: pay_per_token.
- **representative_models**: deepseek-flash / deepseek-v4-pro.
- **input_usd_per_million**: 0.3.
- **output_usd_per_million**: 1.2.
- **cached_input_usd_per_million**: 0.006.
- **cache_write_usd_per_million**: No separate automatic-prefix write surcharge in pricing table.
- **reasoning_billing**: VERIFIED: generated tokens billed; disable thinking for no-reasoning scenario.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: Flash concurrency 2500; Pro 500 in current pricing table; not a universal RPM promise.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: UNVERIFIED.
- **streaming**: VERIFIED: API docs.
- **structured_output**: VERIFIED: JSON output; strict schema equivalence UNVERIFIED.
- **commercial_usage**: VERIFIED conditional: Open Platform API/downstream use; apply end-user policies.
- **automated_bot_usage**: VERIFIED conditional: API integration; no prohibited activities.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: Peak prices shown; off-peak half. Alias updated Dec 14. Data/checkout/Vietnam scope require confirmation..

Sources: [D-P](https://api-docs.deepseek.com/quick_start/pricing/), [D-C](https://api-docs.deepseek.com/guides/kv_cache/), [D-T](https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html), [D-U](https://cdn.deepseek.com/policies/en-US/deepseek-terms-of-use.html), [D-H](https://api-docs.deepseek.com/guides/thinking_mode/).

## Google Gemini API

- **pricing_models**: pay_per_token;provisioned_enterprise.
- **representative_models**: Gemini 2.5 Flash-Lite; 3.5 Flash-Lite; 4 Carbon.
- **input_usd_per_million**: 0.1.
- **output_usd_per_million**: 0.4.
- **cached_input_usd_per_million**: 0.01.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: VERIFIED: output includes thinking.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: UNVERIFIED.
- **streaming**: VERIFIED: native streaming API.
- **structured_output**: UNVERIFIED current model schema details; not exercised.
- **commercial_usage**: VERIFIED conditional: professional/business API terms; under-18 likely-access restriction.
- **automated_bot_usage**: VERIFIED conditional: documented API clients; age/region policies apply.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: Free content used for improvement/human review; paid no improvement use; abuse retention not fully reviewed.
- **regional_availability**: VERIFIED: Vietnam listed; audience locations/age require separate check.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: Flash-Lite cache rates verified; minimum/prefix conditions not established here, so discounted scenarios not calculated..

Sources: [G-P](https://aistudio.google.com/docs/pricing), [G-T](https://aistudio.google.com/docs/terms), [G-C](https://aistudio.google.com/docs/caching), [G-R](https://aistudio.google.com/docs/available-regions).

## OpenAI API

- **pricing_models**: pay_per_token;reserved_enterprise.
- **representative_models**: gpt-6-luna; terra/sol/astra quality anchors.
- **input_usd_per_million**: 0.1.
- **output_usd_per_million**: 0.5.
- **cached_input_usd_per_million**: 0.01.
- **cache_write_usd_per_million**: 0.125.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: 5.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: VERIFIED: 1 year for ordinary non-Japan prepaid.
- **streaming**: VERIFIED: chat completions.
- **structured_output**: UNVERIFIED current model schema details.
- **commercial_usage**: VERIFIED conditional: Services Agreement customer applications.
- **automated_bot_usage**: VERIFIED conditional: documented API integration.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: 30m write premium and 1024-token prefix; >272K tier excluded; regional premiums excluded; subscription is separate..

Sources: [O-P](https://developers.openai.com/api/docs/models/gpt-6-luna), [O-C](https://developers.openai.com/api/docs/guides/prompt-caching), [O-T](https://openai.com/policies/services-agreement/), [O-B](https://help.openai.com/en/articles/8264644-setting-up-and-managing-prepaid-api-billing).

## Anthropic API

- **pricing_models**: pay_per_token;enterprise_commitment.
- **representative_models**: claude-haiku-5-5; Sonnet/Opus quality anchors.
- **input_usd_per_million**: 0.1.
- **output_usd_per_million**: 0.5.
- **cached_input_usd_per_million**: 0.01.
- **cache_write_usd_per_million**: 0.125.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: 5.
- **vietnam_payment_methods**: VERIFIED: major cards; actual Vietnam card acceptance UNVERIFIED.
- **credit_expiration**: UNVERIFIED.
- **streaming**: VERIFIED: native Messages streaming.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: VERIFIED conditional: commercial terms A.1 customer products.
- **automated_bot_usage**: VERIFIED conditional: API products/end users.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: Model/feature/arrangement-specific; standard content exception rules; not universal ZDR.
- **regional_availability**: VERIFIED: Vietnam supported subject location/entity controls.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: Haiku >100K rates 5x; thinking default on; omit sampling controls; 512 minimum cache prefix; seed unsupported..

Sources: [H-P](https://platform.claude.com/docs/en/about-claude/pricing), [H-M](https://platform.claude.com/docs/en/models/haiku-5-5/overview), [H-T](https://www.anthropic.com/legal/commercial-terms), [H-R](https://www.anthropic.com/legal/supported-regions), [H-D](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention).

## Mistral AI

- **pricing_models**: pay_per_token;dedicated_quote.
- **representative_models**: Mistral Small 4 / Large 4; Ministral 3.
- **input_usd_per_million**: 0.15.
- **output_usd_per_million**: 0.6.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: UNVERIFIED.
- **streaming**: UNVERIFIED current wire details; OpenAI-compatible adapter available.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: VERIFIED conditional: commercial terms customer offerings; additional infrastructure terms apply.
- **automated_bot_usage**: VERIFIED conditional customer offerings; full extra terms not reviewed.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: Small 4 cache rate conflicted between search index and rendered table; discounted caching excluded. Vibe plans not API allowances..

Sources: [M-P](https://docs.mistral.ai/inference/pricing), [M-T](https://legal.mistral.ai/terms/commercial-terms-of-service/).

## Groq

- **pricing_models**: pay_per_token;enterprise_quote.
- **representative_models**: openai/gpt-oss-20b / 120b.
- **input_usd_per_million**: 0.17.
- **output_usd_per_million**: 0.36.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: VERIFIED: developer listed 1000 RPM / 250K TPM for GPT OSS; account limits can differ.
- **minimum_deposit_usd**: 0 upfront on documented postpaid Developer plan; payment method required.
- **vietnam_payment_methods**: VERIFIED: Visa/MasterCard/AmEx/Discover, US/SEPA bank; Vietnam acceptance UNVERIFIED.
- **credit_expiration**: UNVERIFIED.
- **streaming**: VERIFIED: OpenAI compatibility documented.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: UNVERIFIED.
- **automated_bot_usage**: UNVERIFIED.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: Advertised 20B 1000 tps / 120B 500 tps; not Vietnam P95 TTFT.
- **caveats**: gpt-oss license must be independently pinned; do not carry older Llama prices into current enterprise catalog..

Sources: [Q-P](https://console.groq.com/docs/models), [Q-B](https://console.groq.com/docs/billing-faqs), [Q-T](https://console.groq.com/docs/legal).

## Cerebras

- **pricing_models**: pay_per_token;dedicated_enterprise.
- **representative_models**: GPT OSS 120B; Qwen3.8 27B; Inkling 2 Small.
- **input_usd_per_million**: 0.35.
- **output_usd_per_million**: 0.75.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: VERIFIED: Developer intended evaluation/experimentation; production Enterprise.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: VERIFIED: $5 promotional credit expires 30 days; paid credit terms UNVERIFIED.
- **streaming**: UNVERIFIED.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: UNVERIFIED production terms; Developer expressly not intended production.
- **automated_bot_usage**: UNVERIFIED.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: Advertised 120B ~3000 tps; NOT RUN TTFT; enterprise capacity quote.
- **caveats**: .

Sources: [C-P](https://www.cerebras.ai/pricing), [C-T](https://www.cerebras.ai/terms-of-use).

## Together AI

- **pricing_models**: pay_per_token;dedicated_endpoints;hourly_gpu.
- **representative_models**: Qwen3.8 Flash; MiniMax; DeepSeek; GLM.
- **input_usd_per_million**: 0.15.
- **output_usd_per_million**: 0.47.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: UNVERIFIED.
- **streaming**: UNVERIFIED.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: VERIFIED conditional API grant and model terms; standalone resale restricted.
- **automated_bot_usage**: VERIFIED conditional API; rate/load limits.
- **benchmark_permission**: BLOCKED: terms prohibit competitive analysis or benchmarking without exception.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: VERIFIED: privacy settings allow no prompt storage / no training; other retention not verified.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: Research economics only; excluded from executable shortlist until written exception..

Sources: [T-P](https://www.together.ai/pricing), [T-T](https://www.together.ai/terms-of-service).

## Fireworks AI

- **pricing_models**: pay_per_token;reserved_throughput;dedicated.
- **representative_models**: GLM 5.3 Flash; DeepSeek; MiniMax; Kimi.
- **input_usd_per_million**: 0.15.
- **output_usd_per_million**: 0.5.
- **cached_input_usd_per_million**: 0.03.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: Reserved throughput commitment; Spot can 429; Flex slower; per-model modes.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: UNVERIFIED.
- **streaming**: UNVERIFIED current endpoint behavior; no live call.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: UNVERIFIED.
- **automated_bot_usage**: UNVERIFIED.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: 100+ tps Fast claim; reserved-throughput 99.9% terms advertised, not shared-serverless guarantee.
- **caveats**: .

Sources: [W-P](https://fireworks.ai/pricing), [W-T](https://fireworks.ai/terms-of-service).

## SiliconFlow

- **pricing_models**: pay_per_token;dedicated_quote.
- **representative_models**: DeepSeek V4.1 Flash 1017; Qwen3.8; GLM.
- **input_usd_per_million**: 0.15.
- **output_usd_per_million**: 0.6.
- **cached_input_usd_per_million**: 0.003.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: UNVERIFIED.
- **streaming**: UNVERIFIED.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: UNVERIFIED.
- **automated_bot_usage**: UNVERIFIED.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: International .com USD only. Terms, payment, region and retention unverified; no claims imported from .cn..

Sources: [S-P](https://www.siliconflow.com/pricing), [S-T](https://www.siliconflow.com/terms-of-service).

## DeepInfra

- **pricing_models**: pay_per_token;dedicated_gpu.
- **representative_models**: DeepSeek V4.1 Flash 1214; Qwen; Llama.
- **input_usd_per_million**: 0.2.
- **output_usd_per_million**: 0.6.
- **cached_input_usd_per_million**: 0.006.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: UNVERIFIED.
- **streaming**: UNVERIFIED.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: VERIFIED conditional infrastructure terms; exact hosted-model/service order scope requires review.
- **automated_bot_usage**: UNVERIFIED.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: Hosted-model zero-retention commitment in terms; third-party routes have exceptions.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: Use undiscounted rates for sustainability; current promo not assumed permanent. Dedicated GPUs billed by minute..

Sources: [DI-P](https://deepinfra.com/pricing), [DI-T](https://deepinfra.com/terms).

## Hyperbolic

- **pricing_models**: pay_per_token;dedicated;hourly_gpu.
- **representative_models**: GLM 5.3 Flash; DeepSeek; MiMo; Qwen3.8.
- **input_usd_per_million**: 0.08.
- **output_usd_per_million**: 0.28.
- **cached_input_usd_per_million**: 0.016.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: VERIFIED: output rate includes reasoning.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: UNVERIFIED: no Vietnam transaction attempted.
- **credit_expiration**: UNVERIFIED.
- **streaming**: VERIFIED: SSE Chat Completions.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: UNVERIFIED: public production marketing conflicts with personal/internal-business API grant.
- **automated_bot_usage**: VERIFIED: API applications/evaluation documented; public commercial scope unresolved.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: Use current hyperbolic.ai; older .xyz URLs failed. Written clarification needed for public monetized service..

Sources: [HY-P](https://www.hyperbolic.ai/inference), [HY-T](https://www.hyperbolic.ai/terms).

## Featherless AI

- **pricing_models**: pay_per_token;interactive_subscription;dedicated.
- **representative_models**: 50K+ open-model catalog; GLM/DeepSeek/Qwen.
- **input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **output_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: 25.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: 5.
- **vietnam_payment_methods**: VERIFIED: payment card/Stripe; Vietnam acceptance UNVERIFIED.
- **credit_expiration**: VERIFIED: PAYG credits never expire.
- **streaming**: UNVERIFIED.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: VERIFIED PAYG production advertised subject exact model licenses; Chat prohibited.
- **automated_bot_usage**: VERIFIED PAYG background automation; Chat prohibited.
- **benchmark_permission**: VERIFIED Chat benchmarking prohibited; PAYG scope still subject terms/model license.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: VERIFIED documentation claims prompts/completions never stored; independent check NOT RUN.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: Only successful PAYG requests billed per pricing page; include failed network uncertainty until billing reconciled..

Sources: [F-P](https://featherless.ai/pricing), [F-T](https://featherless.ai/terms).

## Runpod

- **pricing_models**: hourly_gpu;serverless_compute.
- **representative_models**: RTX A5000 24GB; A40/H100; user-selected model.
- **input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **output_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cached_input_usd_per_million**: UNVERIFIED/not applicable to this pricing unit.
- **cache_write_usd_per_million**: UNVERIFIED.
- **reasoning_billing**: UNVERIFIED: verify usage schema/model.
- **subscription_usd**: UNVERIFIED/not offered in reviewed pages.
- **quotas_fair_use**: UNVERIFIED/account/model specific.
- **rate_limits**: UNVERIFIED/account/model specific.
- **minimum_deposit_usd**: UNVERIFIED.
- **vietnam_payment_methods**: VERIFIED: Stripe/Crypto.com offered; Vietnam acceptance UNVERIFIED.
- **credit_expiration**: UNVERIFIED.
- **streaming**: UNVERIFIED.
- **structured_output**: UNVERIFIED/model specific.
- **commercial_usage**: UNVERIFIED exact service order/model license; no blanket model right.
- **automated_bot_usage**: UNVERIFIED deployment-specific; documented inference compute differs from website bots.
- **benchmark_permission**: UNVERIFIED.
- **model_licensing**: UNVERIFIED: exact model/revision license required.
- **data_retention**: UNVERIFIED.
- **regional_availability**: UNVERIFIED for Vietnam account.
- **reliability_latency**: NOT RUN: no measured P95 or SLA verified.
- **caveats**: VERIFIED A5000 $0.27/h compute only; tokens not priced by Runpod for self-hosted pod; storage/cold starts/ops extra..

Sources: [R-P](https://www.runpod.io/pricing), [R-T](https://www.runpod.io/legal/terms-of-service).

## Limits and next verification

No provider achieved a live reliability finding. Published tokens/second is a throughput claim, not streaming TTFT, first spoken sentence, or Vietnam network P95. No payment was attempted, and no claim is made that an advertised international card will clear with the owner’s bank. Unknown minimum deposits, fees, VAT and credit expiry remain pre-spend blockers. Emerging/changed offerings (Hyperbolic Flux, Featherless PAYG, newer low-cost model generations) were investigated rather than assuming historical subscription prices.
