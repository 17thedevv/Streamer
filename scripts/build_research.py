"""Curated official-source notes and reproducible cost scenarios (no API calls)."""
import csv
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dataclasses import replace
from src.cost_model import Price, Workload, D, estimate
from src.cost_model.model import break_even_requests
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATE = '2026-12-15'

# Original paraphrases, not page archives. VERIFIED means observed documentation,
# never independent confirmation of advertised service behavior.
SOURCES = [
('OR-P','https://openrouter.ai/docs/faq','VERIFIED','Per-provider prices; card top-up fee 5.5%, minimum $0.80; crypto fee 5%.'),
('OR-T','https://openrouter.ai/terms','UNVERIFIED','Page retrieved only as application shell; commercial scope not established.'),
('N-P','https://nano-gpt.com/pricing','VERIFIED','$12 Pro includes web/API open models, 60M input/week, some 2x; card first minimum $1, later $5; crypto from $0.10.'),
('N-T','https://nano-gpt.com/legal/terms-of-service','VERIFIED','December 12 terms: subscriptions personal/non-commercial; PAYG commercial integrations allowed with model and personal-data restrictions; no standard DPA.'),
('A-P','https://www.awanllm.com/pricing','VERIFIED','Core $5/month; Lite free; Core 20 RPM and daily small/medium/large quotas 5000/3000/10; PayPal only.'),
('A-M','https://www.awanllm.com/models','VERIFIED','Llama 3.1 8B/70B and older RP derivatives; speed estimates distinguish single and parallel throughput.'),
('A-T','https://www.awanllm.com/terms','VERIFIED','API text generation described; account transfer forbidden; no sufficiently explicit public downstream commercial bot grant located.'),
('I-P','https://infermatic.ai/pricing/','VERIFIED','Essential $9, Standard $16, Plus $20, Pro $49; Enterprise for apps/bots; individual concurrency and RPM limits apply.'),
('I-T','https://infermatic.ai/terms-and-conditions/','VERIFIED','Individual plans cannot power services for others or continuous automated traffic; Enterprise required. Output commercialization does not override plan limits.'),
('F-P','https://featherless.ai/pricing','VERIFIED','PAYG starts $5, nonexpiring credits, successful requests billed; Chat $25 is human-driven and excludes automation and benchmarking.'),
('F-T','https://featherless.ai/terms','VERIFIED','Model licenses remain customer responsibility; individual plans restricted to interactive/prototyping use; scale plans broader.'),
('D-P','https://api-docs.deepseek.com/quick_start/pricing/','VERIFIED','deepseek-flash aliases V4.1-Flash-1214. Peak input/cache/output $0.30/$0.006/$1.20; off-peak half; peak weekday UTC windows documented.'),
('D-C','https://api-docs.deepseek.com/guides/kv_cache/','VERIFIED','Automatic prefix caching; reuse depends on matching prefix and cache persistence, not a guaranteed ratio.'),
('D-T','https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html','VERIFIED','Open Platform licenses API integration and addresses end-user compliance; prepayment and current product-page billing apply.'),
('D-U','https://cdn.deepseek.com/policies/en-US/deepseek-terms-of-use.html','VERIFIED','General terms include APIs and downstream systems; regional continuity is not warranted. Apply together with Open Platform terms.'),
('D-H','https://api-docs.deepseek.com/guides/thinking_mode/','VERIFIED','Thinking defaults on; OpenAI-format thinking.type disabled turns it off. Reasoning affects bill and time before visible text.'),
('G-P','https://aistudio.google.com/docs/pricing','VERIFIED','Gemini 2.5 Flash-Lite text input/output/cache $0.10/$0.40/$0.01; explicit storage $1/M token-hour; paid content not used for product improvement.'),
('G-T','https://aistudio.google.com/docs/terms','VERIFIED','Business/professional API use; clients directed at or likely accessed by under-18s prohibited; unpaid input may be human reviewed; EEA/UK/Swiss clients paid only.'),
('G-C','https://aistudio.google.com/docs/caching','VERIFIED','Implicit caching uses matching prefixes without explicit storage fees. Flash-Lite-specific eligibility not established in retrieved table; do not assume hits.'),
('G-R','https://aistudio.google.com/docs/available-regions','VERIFIED','Available-region list includes Vietnam; this is service eligibility, not payment acceptance.'),
('O-P','https://developers.openai.com/api/docs/models/gpt-6-luna','VERIFIED','GPT-6 Luna standard input/output/cache-read/30m-write $0.10/$0.50/$0.01/$0.125; over-272K prompt tier costs more; chat completions supported.'),
('O-C','https://developers.openai.com/api/docs/guides/prompt-caching','VERIFIED','GPT-5.6+ minimum visible prefix 1024; implicit/explicit breakpoint behavior and paid cache writes; lifetime is not latency guarantee.'),
('O-T','https://openai.com/policies/services-agreement/','VERIFIED','Services agreement grants API use/integration for customer applications subject to policies; consumer subscription is a separate product.'),
('O-B','https://help.openai.com/en/articles/8264644-setting-up-and-managing-prepaid-api-billing','VERIFIED','New prepaid minimum $5; credits expire after a year outside specified Japan exception; recharge controls are not usage controls.'),
('H-P','https://platform.claude.com/docs/en/about-claude/pricing','VERIFIED','Haiku 5.5 <=100K input/output/read/5m-write $0.10/$0.50/$0.01/$0.125; >100K all rates 5x. Minimum credit purchase $5.'),
('H-M','https://platform.claude.com/docs/en/models/haiku-5-5/overview','VERIFIED','Haiku 5.5 minimum cacheable prefix 512; adaptive thinking defaults on; temperature/top_p/top_k omitted; newer tokenizer changes token volume.'),
('H-T','https://www.anthropic.com/legal/commercial-terms','VERIFIED','A.1 permits services powering customer products/end users. Customer owns output to extent lawful; no training on customer content.'),
('H-R','https://www.anthropic.com/legal/supported-regions','VERIFIED','Supported Regions Policy November 12 includes Vietnam, with ownership/control and physical-location restrictions.'),
('H-D','https://platform.claude.com/docs/en/manage-claude/api-and-data-retention','VERIFIED','Retention is arrangement/model/feature specific; conversation content not retained by default except covered models; flagged/legal exceptions apply.'),
('M-P','https://docs.mistral.ai/inference/pricing','VERIFIED','Current rendered table Small 4 input/output $0.15/$0.60 and cache dash; Large 4 $0.70/$2.10/read $0.07. Search-index cache row conflicts for Small 4.'),
('M-T','https://legal.mistral.ai/terms/commercial-terms-of-service/','VERIFIED','Commercial terms license use through customer offerings/end users; infrastructure additional terms and beta restrictions also apply.'),
('Q-P','https://console.groq.com/docs/models','VERIFIED','GPT OSS 20B input/output $0.17/$0.36; 120B $0.33/$0.71. Developer table 1000 RPM/250K TPM; listed tps is provider claim.'),
('Q-B','https://console.groq.com/docs/billing-faqs','VERIFIED','Developer plan postpaid progressive billing; international major cards listed; acceptance of a particular Vietnam card not tested.'),
('Q-T','https://console.groq.com/docs/legal','UNVERIFIED','Policies entry discovered; full applicable Groq Services Agreement grant and benchmark scope require review.'),
('C-P','https://www.cerebras.ai/pricing','VERIFIED','Developer GPT OSS 120B $0.35/$0.75 per M; developer tier for evaluation, not production; one-time $5 promo after valid payment, 30-day expiry.'),
('C-T','https://www.cerebras.ai/terms-of-use','UNVERIFIED','Direct terms retrieval failed; production commercial approval not established.'),
('T-P','https://www.together.ai/pricing','VERIFIED','Qwen3.8 Flash input/output $0.15/$0.47; serverless and dedicated offerings; cache prices model specific.'),
('T-T','https://www.together.ai/terms-of-service','VERIFIED','Section 3 restricts competitive analysis or benchmarking; obtain a written exception before using this benchmark. Third-party licenses apply.'),
('W-P','https://fireworks.ai/pricing','VERIFIED','GLM 5.3 Flash $0.15/$0.50/read $0.03; prepaid serverless, reserved throughput and dedicated options. Spot/Flex trade-offs unsuitable as latency evidence.'),
('W-T','https://fireworks.ai/terms-of-service','UNVERIFIED','Direct terms URL failed; exact current grant and retention not verified.'),
('S-P','https://www.siliconflow.com/pricing','VERIFIED','International .com DeepSeek V4.1 Flash 1017 input/read/output $0.15/$0.003/$0.60; do not mix .cn CNY product pricing.'),
('S-T','https://www.siliconflow.com/terms-of-service','UNVERIFIED','Exact international contractual permissions/retention remain unverified; do not import claims from mainland service.'),
('DI-P','https://deepinfra.com/pricing','VERIFIED','V4.1 Flash 1214 base input/output/read $0.20/$0.60/$0.006; displayed 51% promotion $0.098/$0.294/$0.0029. Base rates used for planning.'),
('DI-T','https://deepinfra.com/terms','VERIFIED','Terms incorporate service order, DPA and no-retention commitment for hosted models with third-party exceptions; verify order scope before launch.'),
('HY-P','https://www.hyperbolic.ai/inference','VERIFIED','GLM 5.3 Flash input/output/read $0.08/$0.28/$0.016; API streams, includes reasoning in output; prepaid and dedicated/GPU products.'),
('HY-T','https://www.hyperbolic.ai/terms','VERIFIED','API grant limited to personal/internal business purposes; public monetized VTuber scope not established; explicit restrictions on commercial exploitation.'),
('R-P','https://www.runpod.io/pricing','VERIFIED','December 11 pricing lists RTX A5000 $0.27/hour; storage and serverless differ; availability not guaranteed.'),
('R-T','https://www.runpod.io/legal/terms-of-service','VERIFIED','Compute service contract and Stripe/Crypto.com payments; model deployment licenses remain separate; website-automation restriction is not a model license.'),
]


def provider(name, pricing, model, inp=None, out=None, cache=None, **kwargs):
    row = dict(provider=name, retrieved_date=DATE, pricing_models=pricing, representative_models=model,
               input_usd_per_million=inp, output_usd_per_million=out, cached_input_usd_per_million=cache,
               pricing_status='VERIFIED' if inp is not None or kwargs.get('subscription_usd') is not None else 'UNVERIFIED',
               cache_write_usd_per_million='UNVERIFIED', reasoning_billing='UNVERIFIED: verify usage schema/model',
               subscription_usd='UNVERIFIED/not offered in reviewed pages', quotas_fair_use='UNVERIFIED/account/model specific',
               rate_limits='UNVERIFIED/account/model specific', minimum_deposit_usd='UNVERIFIED',
               vietnam_payment_methods='UNVERIFIED: no Vietnam transaction attempted', credit_expiration='UNVERIFIED',
               streaming='UNVERIFIED', structured_output='UNVERIFIED/model specific',
               commercial_usage='UNVERIFIED', automated_bot_usage='UNVERIFIED', benchmark_permission='UNVERIFIED',
               model_licensing='UNVERIFIED: exact model/revision license required', data_retention='UNVERIFIED',
               regional_availability='UNVERIFIED for Vietnam account', reliability_latency='NOT RUN: no measured P95 or SLA verified',
               source_ids='', source_urls='', caveats='')
    row.update(kwargs)
    source_map = {s[0]:s[1] for s in SOURCES}
    row['source_urls'] = '; '.join(source_map[i] for i in row['source_ids'].split(';') if i)
    return row


PROVIDERS = [
provider('OpenRouter','pay_per_token;dedicated_private_routes','Multi-lab catalog; route-specific rates',streaming='VERIFIED: documented unified API',structured_output='VERIFIED: model-dependent feature documented',vietnam_payment_methods='VERIFIED: card/crypto offered; Vietnam acceptance UNVERIFIED',quotas_fair_use='Free variants limited; paid routing upstream limits; no quota circumvention',data_retention='UNVERIFIED: router AND selected upstream must be checked',source_ids='OR-P;OR-T',caveats='5.5% card purchase fee, $0.80 minimum; minimum credit principal UNVERIFIED; no single model price.'),
provider('NanoGPT','pay_per_token;fixed_api_subscription','GLM/DeepSeek/Kimi/Qwen; closed models often PAYG',subscription_usd=12,quotas_fair_use='VERIFIED: Pro 60M input/week, some models 2x; cached counts fully; exclusions',rate_limits='UNVERIFIED numeric; published generous is not a quota',minimum_deposit_usd='1 first card / 5 later; crypto from 0.10',vietnam_payment_methods='VERIFIED: card/Apple Pay/Google Pay/crypto offered; Vietnam acceptance UNVERIFIED',commercial_usage='VERIFIED conditional PAYG; subscription prohibited commercial',automated_bot_usage='VERIFIED conditional PAYG; subscription public service prohibited',data_retention='No standard DPA; business personal-data restrictions; upstream settings still matter',source_ids='N-P;N-T'),
provider('AwanLLM','fixed_api_subscription','Llama 3.1 8B/70B; RP derivatives',subscription_usd=5,quotas_fair_use='Core small 5000/day; medium 3000/day; large 10/day; unlimited tokens is not requests',rate_limits='Core 20 RPM; Plus 50; Pro 100; Max 200',minimum_deposit_usd='Subscription upfront $5; additional deposit UNVERIFIED',vietnam_payment_methods='VERIFIED: PayPal only; Vietnam acceptance UNVERIFIED',source_ids='A-P;A-M;A-T',reliability_latency='Provider estimates 50 tps small / 20 tps large single request; NOT RUN TTFT'),
provider('Infermatic','fixed_api_subscription;enterprise_quote','Plan-specific 10/14/18 models; premium credits',subscription_usd=9,rate_limits='Essential 12 RPM / 1 concurrent; Standard 15/1; Plus 18/2; Pro 24/3',quotas_fair_use='Personal plans limited; continuous automation/apps for others require Enterprise',commercial_usage='VERIFIED: output commercial right conditional; public bots require Enterprise',automated_bot_usage='VERIFIED: individual plans restricted; Enterprise permitted subject terms',vietnam_payment_methods='VERIFIED: cards in terms; local acceptance UNVERIFIED',credit_expiration='Included monthly credits reset; purchased retained subject inactivity and active eligible plan',data_retention='Pricing claims no prompt/output logs; independent verification NOT RUN',source_ids='I-P;I-T'),
provider('DeepSeek','pay_per_token','deepseek-flash / deepseek-v4-pro',.30,1.20,.006,cache_write_usd_per_million='No separate automatic-prefix write surcharge in pricing table',reasoning_billing='VERIFIED: generated tokens billed; disable thinking for no-reasoning scenario',rate_limits='Flash concurrency 2500; Pro 500 in current pricing table; not a universal RPM promise',streaming='VERIFIED: API docs',structured_output='VERIFIED: JSON output; strict schema equivalence UNVERIFIED',commercial_usage='VERIFIED conditional: Open Platform API/downstream use; apply end-user policies',automated_bot_usage='VERIFIED conditional: API integration; no prohibited activities',source_ids='D-P;D-C;D-T;D-U;D-H',caveats='Peak prices shown; off-peak half. Alias updated Dec 14. Data/checkout/Vietnam scope require confirmation.'),
provider('Google Gemini API','pay_per_token;provisioned_enterprise','Gemini 2.5 Flash-Lite; 3.5 Flash-Lite; 4 Carbon',.10,.40,.01,reasoning_billing='VERIFIED: output includes thinking',streaming='VERIFIED: native streaming API',structured_output='UNVERIFIED current model schema details; not exercised',commercial_usage='VERIFIED conditional: professional/business API terms; under-18 likely-access restriction',automated_bot_usage='VERIFIED conditional: documented API clients; age/region policies apply',regional_availability='VERIFIED: Vietnam listed; audience locations/age require separate check',data_retention='Free content used for improvement/human review; paid no improvement use; abuse retention not fully reviewed',source_ids='G-P;G-T;G-C;G-R',caveats='Flash-Lite cache rates verified; minimum/prefix conditions not established here, so discounted scenarios not calculated.'),
provider('OpenAI API','pay_per_token;reserved_enterprise','gpt-6-luna; terra/sol/astra quality anchors',.10,.50,.01,cache_write_usd_per_million=.125,minimum_deposit_usd=5,credit_expiration='VERIFIED: 1 year for ordinary non-Japan prepaid',streaming='VERIFIED: chat completions',structured_output='UNVERIFIED current model schema details',commercial_usage='VERIFIED conditional: Services Agreement customer applications',automated_bot_usage='VERIFIED conditional: documented API integration',source_ids='O-P;O-C;O-T;O-B',caveats='30m write premium and 1024-token prefix; >272K tier excluded; regional premiums excluded; subscription is separate.'),
provider('Anthropic API','pay_per_token;enterprise_commitment','claude-haiku-5-5; Sonnet/Opus quality anchors',.10,.50,.01,cache_write_usd_per_million=.125,minimum_deposit_usd=5,vietnam_payment_methods='VERIFIED: major cards; actual Vietnam card acceptance UNVERIFIED',streaming='VERIFIED: native Messages streaming',commercial_usage='VERIFIED conditional: commercial terms A.1 customer products',automated_bot_usage='VERIFIED conditional: API products/end users',regional_availability='VERIFIED: Vietnam supported subject location/entity controls',data_retention='Model/feature/arrangement-specific; standard content exception rules; not universal ZDR',source_ids='H-P;H-M;H-T;H-R;H-D',caveats='Haiku >100K rates 5x; thinking default on; omit sampling controls; 512 minimum cache prefix; seed unsupported.'),
provider('Mistral AI','pay_per_token;dedicated_quote','Mistral Small 4 / Large 4; Ministral 3',.15,.60,None,streaming='UNVERIFIED current wire details; OpenAI-compatible adapter available',commercial_usage='VERIFIED conditional: commercial terms customer offerings; additional infrastructure terms apply',automated_bot_usage='VERIFIED conditional customer offerings; full extra terms not reviewed',source_ids='M-P;M-T',caveats='Small 4 cache rate conflicted between search index and rendered table; discounted caching excluded. Vibe plans not API allowances.'),
provider('Groq','pay_per_token;enterprise_quote','openai/gpt-oss-20b / 120b',.17,.36,None,rate_limits='VERIFIED: developer listed 1000 RPM / 250K TPM for GPT OSS; account limits can differ',minimum_deposit_usd='0 upfront on documented postpaid Developer plan; payment method required',vietnam_payment_methods='VERIFIED: Visa/MasterCard/AmEx/Discover, US/SEPA bank; Vietnam acceptance UNVERIFIED',streaming='VERIFIED: OpenAI compatibility documented',reliability_latency='Advertised 20B 1000 tps / 120B 500 tps; not Vietnam P95 TTFT',source_ids='Q-P;Q-B;Q-T',caveats='gpt-oss license must be independently pinned; do not carry older Llama prices into current enterprise catalog.'),
provider('Cerebras','pay_per_token;dedicated_enterprise','GPT OSS 120B; Qwen3.8 27B; Inkling 2 Small',.35,.75,None,quotas_fair_use='VERIFIED: Developer intended evaluation/experimentation; production Enterprise',credit_expiration='VERIFIED: $5 promotional credit expires 30 days; paid credit terms UNVERIFIED',commercial_usage='UNVERIFIED production terms; Developer expressly not intended production',reliability_latency='Advertised 120B ~3000 tps; NOT RUN TTFT; enterprise capacity quote',source_ids='C-P;C-T'),
provider('Together AI','pay_per_token;dedicated_endpoints;hourly_gpu','Qwen3.8 Flash; MiniMax; DeepSeek; GLM',.15,.47,None,commercial_usage='VERIFIED conditional API grant and model terms; standalone resale restricted',automated_bot_usage='VERIFIED conditional API; rate/load limits',benchmark_permission='BLOCKED: terms prohibit competitive analysis or benchmarking without exception',data_retention='VERIFIED: privacy settings allow no prompt storage / no training; other retention not verified',source_ids='T-P;T-T',caveats='Research economics only; excluded from executable shortlist until written exception.'),
provider('Fireworks AI','pay_per_token;reserved_throughput;dedicated','GLM 5.3 Flash; DeepSeek; MiniMax; Kimi',.15,.50,.03,streaming='UNVERIFIED current endpoint behavior; no live call',quotas_fair_use='Reserved throughput commitment; Spot can 429; Flex slower; per-model modes',reliability_latency='100+ tps Fast claim; reserved-throughput 99.9% terms advertised, not shared-serverless guarantee',source_ids='W-P;W-T'),
provider('SiliconFlow','pay_per_token;dedicated_quote','DeepSeek V4.1 Flash 1017; Qwen3.8; GLM',.15,.60,.003,source_ids='S-P;S-T',caveats='International .com USD only. Terms, payment, region and retention unverified; no claims imported from .cn.'),
provider('DeepInfra','pay_per_token;dedicated_gpu','DeepSeek V4.1 Flash 1214; Qwen; Llama',.20,.60,.006,commercial_usage='VERIFIED conditional infrastructure terms; exact hosted-model/service order scope requires review',data_retention='Hosted-model zero-retention commitment in terms; third-party routes have exceptions',source_ids='DI-P;DI-T',caveats='Use undiscounted rates for sustainability; current promo not assumed permanent. Dedicated GPUs billed by minute.'),
provider('Hyperbolic','pay_per_token;dedicated;hourly_gpu','GLM 5.3 Flash; DeepSeek; MiMo; Qwen3.8',.08,.28,.016,reasoning_billing='VERIFIED: output rate includes reasoning',streaming='VERIFIED: SSE Chat Completions',commercial_usage='UNVERIFIED: public production marketing conflicts with personal/internal-business API grant',automated_bot_usage='VERIFIED: API applications/evaluation documented; public commercial scope unresolved',source_ids='HY-P;HY-T',caveats='Use current hyperbolic.ai; older .xyz URLs failed. Written clarification needed for public monetized service.'),
provider('Featherless AI','pay_per_token;interactive_subscription;dedicated','50K+ open-model catalog; GLM/DeepSeek/Qwen',subscription_usd=25,minimum_deposit_usd=5,vietnam_payment_methods='VERIFIED: payment card/Stripe; Vietnam acceptance UNVERIFIED',credit_expiration='VERIFIED: PAYG credits never expire',commercial_usage='VERIFIED PAYG production advertised subject exact model licenses; Chat prohibited',automated_bot_usage='VERIFIED PAYG background automation; Chat prohibited',benchmark_permission='VERIFIED Chat benchmarking prohibited; PAYG scope still subject terms/model license',data_retention='VERIFIED documentation claims prompts/completions never stored; independent check NOT RUN',source_ids='F-P;F-T',caveats='Only successful PAYG requests billed per pricing page; include failed network uncertainty until billing reconciled.'),
provider('Runpod','hourly_gpu;serverless_compute','RTX A5000 24GB; A40/H100; user-selected model',source_ids='R-P;R-T',commercial_usage='UNVERIFIED exact service order/model license; no blanket model right',automated_bot_usage='UNVERIFIED deployment-specific; documented inference compute differs from website bots',vietnam_payment_methods='VERIFIED: Stripe/Crypto.com offered; Vietnam acceptance UNVERIFIED',caveats='VERIFIED A5000 $0.27/h compute only; tokens not priced by Runpod for self-hosted pod; storage/cold starts/ops extra.'),
]


MODELS = [
 dict(id='claude-haiku-5-5',provider='anthropic',model='claude-haiku-5-5',adapter='anthropic',base_url='https://api.anthropic.com/v1',key_env='ANTHROPIC_API_KEY',source='H-P',price={'input':.1,'output':.5,'cached_input':.01,'cache_write':.125,'minimum_deposit':5,'cache_minimum_tokens':512}, cache_policy='explicit_writes_5_percent',deposit_verified=True,parameters={},output_limit_parameter='max_tokens'),
 dict(id='gpt-6-luna',provider='openai',model='gpt-6-luna',adapter='openai',base_url='https://api.openai.com/v1',key_env='OPENAI_API_KEY',source='O-P',price={'input':.1,'output':.5,'cached_input':.01,'cache_write':.125,'minimum_deposit':5,'cache_minimum_tokens':1024},cache_policy='write_all_misses',deposit_verified=True,parameters={'reasoning_effort':'none'},output_limit_parameter='max_completion_tokens'),
 dict(id='gemini-2.5-flash-lite',provider='gemini',model='gemini-2.5-flash-lite',adapter='gemini',base_url='https://generativelanguage.googleapis.com/v1beta',key_env='GEMINI_API_KEY',source='G-P',price={'input':.1,'output':.4,'cached_input':.01,'cache_storage_per_million_hour':1},cache_policy='eligibility_unverified',deposit_verified=False,parameters={'thinkingConfig':{'thinkingBudget':0}},output_limit_parameter='maxOutputTokens'),
 dict(id='deepseek-flash-peak',provider='deepseek',model='deepseek-flash',adapter='openai',base_url='https://api.deepseek.com',key_env='DEEPSEEK_API_KEY',source='D-P',price={'input':.3,'output':1.2,'cached_input':.006},cache_policy='automatic',deposit_verified=False,parameters={'thinking':{'type':'disabled'}},output_limit_parameter='max_tokens'),
 dict(id='deepseek-flash-offpeak',provider='deepseek',model='deepseek-flash',adapter='openai',base_url='https://api.deepseek.com',key_env='DEEPSEEK_API_KEY',source='D-P',price={'input':.15,'output':.6,'cached_input':.003},cache_policy='automatic',deposit_verified=False,parameters={'thinking':{'type':'disabled'}},output_limit_parameter='max_tokens',cost_only=True),
 dict(id='groq-gpt-oss-120b',provider='groq',model='openai/gpt-oss-120b',adapter='openai',base_url='https://api.groq.com/openai/v1',key_env='GROQ_API_KEY',source='Q-P',price={'input':.33,'output':.71},cache_policy='rate_unverified',deposit_verified=True,parameters={'reasoning_effort':'low'},output_limit_parameter='max_completion_tokens'),
 dict(id='mistral-small-4',provider='mistral',model='mistral-small-latest',adapter='openai',base_url='https://api.mistral.ai/v1',key_env='MISTRAL_API_KEY',source='M-P',price={'input':.15,'output':.6},cache_policy='rate_conflict',deposit_verified=False,parameters={'temperature':.7},output_limit_parameter='max_tokens',model_id_status='UNVERIFIED: alias must resolve to Small 4 before any call'),
 dict(id='deepinfra-flash-base',provider='deepinfra',model='deepseek-ai/DeepSeek-V4.1-Flash-1214',adapter='openai',base_url='https://api.deepinfra.com/v1/openai',key_env='DEEPINFRA_API_KEY',source='DI-P',price={'input':.2,'output':.6,'cached_input':.006},cache_policy='eligibility_unverified',deposit_verified=False,parameters={},output_limit_parameter='max_tokens',model_id_status='UNVERIFIED: confirm API slug before any call'),
]


def price_of(data):
    return Price(**{k: D(v) if v is not None and k != 'cache_minimum_tokens' else v for k,v in data.items()})


def write_csv(path, rows):
    with path.open('w',encoding='utf-8',newline='') as file:
        writer = csv.DictWriter(file,fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    research = ROOT/'research'
    research.mkdir(exist_ok=True)
    evidence = research/'evidence'
    evidence.mkdir(exist_ok=True)
    evidence.joinpath('source_records.json').write_text(json.dumps([dict(id=i,url=url,retrieved_date=DATE,status=status,evidence_summary=note,retrieval_method='public official documentation via web tool',scope='Documentation evidence only; checkout and service behavior not tested') for i,url,status,note in SOURCES],ensure_ascii=False,indent=2),encoding='utf-8', newline='\n')
    sources = '# Sources\n\nRetrieved 2026-12-15 (Asia/Bangkok). Primary official sources only. Original paraphrases retained in `evidence/source_records.json`. A retrieved page verifies what was published, not legal advice, uptime, card acceptance or actual behavior. Failures and conflicts remain explicit; URLs may redirect. No paid/API inference was performed.\n\n'
    sources += '| ID | Status | Official page | Evidence / scope |\n|---|---|---|---|\n'
    sources += ''.join(f'| {i} | {status} | [{url}]({url}) | {note} |\n' for i,url,status,note in SOURCES)
    research.joinpath('SOURCES.md').write_text(sources,encoding='utf-8', newline='\n')
    write_csv(research/'PROVIDER_MATRIX.csv',PROVIDERS)
    profiles = '# Provider research\n\nStatus date: 2026-12-15. Eighteen providers investigated. Matrix prices are representative model/tier examples in USD/M tokens, not whole catalogs. Blank numeric fields mean unavailable or unverified, never free. `VERIFIED` applies to a specific documented fact. Model availability, rate limits, terms and payment acceptance require rechecking before live use.\n\n'
    for row in PROVIDERS:
        profiles += f'## {row["provider"]}\n\n'
        for key in ['pricing_models','representative_models','input_usd_per_million','output_usd_per_million','cached_input_usd_per_million','cache_write_usd_per_million','reasoning_billing','subscription_usd','quotas_fair_use','rate_limits','minimum_deposit_usd','vietnam_payment_methods','credit_expiration','streaming','structured_output','commercial_usage','automated_bot_usage','benchmark_permission','model_licensing','data_retention','regional_availability','reliability_latency','caveats']:
            profiles += f'- **{key}**: {row[key] if row[key] is not None else "UNVERIFIED/not applicable to this pricing unit"}.\n'
        profiles += '\nSources: ' + ', '.join(f'[{i}]({dict((s[0],s[1]) for s in SOURCES)[i]})' for i in row['source_ids'].split(';')) + '.\n\n'
    profiles += '## Limits and next verification\n\nNo provider achieved a live reliability finding. Published tokens/second is a throughput claim, not streaming TTFT, first spoken sentence, or Vietnam network P95. No payment was attempted, and no claim is made that an advertised international card will clear with the owner’s bank. Unknown minimum deposits, fees, VAT and credit expiry remain pre-spend blockers. Emerging/changed offerings (Hyperbolic Flux, Featherless PAYG, newer low-cost model generations) were investigated rather than assuming historical subscription prices.\n'
    research.joinpath('PROVIDER_RESEARCH.md').write_text(profiles,encoding='utf-8', newline='\n')
    models_dir = ROOT/'configs/models'
    providers_dir = ROOT/'configs/providers'
    models_dir.mkdir(parents=True,exist_ok=True)
    providers_dir.mkdir(parents=True,exist_ok=True)
    models_dir.joinpath('candidates.yaml').write_text(yaml.safe_dump({'retrieved_date':DATE,'models':MODELS},sort_keys=False),encoding='utf-8', newline='\n')
    for model in MODELS:
        if model.get('cost_only'):
            continue
        config = {**model,'owner_authorized':False,'billing_ceiling_verified':False,'usage_schema_verified':False,
                  'research_permission_verified':False,'limits_usd':{'run':0,'daily':0,'monthly':0},'max_retries':1,
                  'personality':'standard','input_token_ceiling':100000 if model['provider']=='anthropic' else 131072,
                  'output_token_ceiling':256,'timeout_seconds':30,'repeats':3,'seed':17,'supports_seed':False}
        providers_dir.joinpath(model['id']+'.yaml').write_text(yaml.safe_dump(config,sort_keys=False),encoding='utf-8', newline='\n')
    workloads = [('light',1,1000,80),('normal',2,1500,100),('heavy',4,3000,150)]
    rows=[]
    skipped=[]
    for model in MODELS:
        p=price_of(model['price'])
        for name,rpm,inp,out in workloads:
            for ratio in ('0','.5','.9'):
                cache=D(ratio)
                if cache and model['cache_policy'] in ('eligibility_unverified','rate_unverified','rate_conflict'):
                    skipped.append({'model':model['id'],'workload':name,'cached_ratio':ratio,'status':'UNVERIFIED','reason':model['cache_policy']})
                    continue
                write_ratio=(1-cache if model['cache_policy']=='write_all_misses' else D('.05') if cache and model['cache_policy']=='explicit_writes_5_percent' else D(0))
                w=Workload(rpm=D(rpm),input_tokens=inp,output_tokens=out,cached_ratio=cache,cache_write_ratio=write_ratio)
                try:
                    result=estimate(p,w)
                except ValueError as exc:
                    skipped.append({'model':model['id'],'workload':name,'cached_ratio':ratio,'status':'UNVERIFIED','reason':str(exc)})
                    continue
                rows.append(dict(model=model['id'],source_id=model['source'],workload=name,hours_per_month=60,requests_per_minute=rpm,input_tokens=inp,output_tokens=out,reasoning_tokens=0,cached_ratio=ratio,cache_write_ratio=str(write_ratio),**result,
                                 initial_cash_status='ESTIMATED: documented deposit' if model['deposit_verified'] else 'UNVERIFIED deposit; number is usage-only lower bound',cache_assumption='Conditional matching prefix; realized hit rate NOT RUN',usd_vnd=26000))
    write_csv(research/'COST_SCENARIOS.csv',rows)
    write_csv(research/'CACHE_SCENARIOS_SKIPPED.csv',skipped)
    lines=['# Cost analysis','', 'All results ESTIMATED, not invoices. Run `python scripts/build_research.py`. Price/source snapshot: 2026-12-15. FX is a planning assumption of 26,000 VND/USD, not a retrieved exchange quote. Monthly LLM cap 70,000 VND = $2.6923; operating reserve 30,000 VND is separate. 2h/day × 30 days = 60h. No reasoning, retries, payment fees or taxes in baseline unless a row says otherwise. Input is the ENTIRE billed prompt, including personality, memory and history.','', '| Model | Light VND/mo | Normal VND/mo | Heavy VND/mo |','|---|---:|---:|---:|']
    for model in MODELS:
        values=[next(r['monthly_vnd'] for r in rows if r['model']==model['id'] and r['workload']==name and r['cached_ratio']=='0') for name,*_ in workloads]
        lines.append('| '+model['id']+' | '+' | '.join(f'{v:,.0f}' for v in values)+' |')
    lines += ['', '## Formula and billing partitions','', '`N = hours/day × days × 60 × RPM`. Per-success cost is `(uncached × input + cached × cache_read + writes × cache_write + visible_output × output + reasoning × reasoning_rate)/1e6`, plus `retry_overhead × failed_attempt_cost`. Cached/write partitions are disjoint. Reasoning is normalized out of providers that include it in total completion; it is never added twice. Failed billing fractions are explicit inputs and default to conservative full billing. An aborted request can still bill.','', 'Monthly usage adds subscription, active+idle GPU hours, and explicit cache token-hours. Payment fee uses max(percentage, minimum) for one modeled monthly top-up. Initial cash is max(usage, minimum deposit)+purchase fee; deposits are assets, not additional token expense. Unknown deposit rows show only a lower bound, never a verified capital requirement. Each CSV includes per-inference USD, per-hour/day/month VND, initial cash, affordable RPM and exhaustion in active stream hours. Convert active hours to days using configured hours/day; this is not wall-clock expiry.','', '## Cache eligibility and writes','', 'DeepSeek automatic-prefix pricing supports conditional 0/50/90% sensitivities, never guaranteed hits. Haiku uses 512 minimum cached tokens and a modeled 5% write fraction on discounted runs to allow cold/rebuilt prefixes; 0% assumes no cache_control. GPT-6 Luna uses a 1,024-token minimum and pessimistically bills all non-hit tokens at its 30-minute write rate; a 50% prefix of a 1,500-token request is ineligible. Cache misses may therefore cost more than ordinary input. Gemini Flash-Lite cache prices are documented, but its exact eligibility was not established, so 50/90% rows are omitted. Groq/Mistral unknown/conflicting cache rates and DeepInfra eligibility are likewise omitted. `CACHE_SCENARIOS_SKIPPED.csv` records every exclusion. Explicit cache storage is modeled separately; implicit cache storage fees are not invented.','', '## Sensitivity and break-even','', '| Normal workload input tokens | Haiku no-cache VND/mo | Gemini no-cache VND/mo | DeepSeek peak no-cache VND/mo |','|---|---:|---:|---:|']
    for n in (1500,3000,6000,12000):
        vals=[estimate(price_of(MODELS[i]['price']),Workload(input_tokens=n))['monthly_vnd'] for i in (0,2,3)]
        lines.append(f'| {n} | '+' | '.join(f'{v:,.0f}' for v in vals)+' |')
    lines += ['', 'Every additional 1,000 uncached input tokens/request at 2 RPM adds 18,720 VND/month at $0.10/M. 100 extra reasoning tokens/request at $0.50/M add 9,360 VND/month. At 5% fully billed retry overhead, baseline variable spend grows 5%; cache misses can make retry overhead worse than 5% of a cached success. USD/VND at 24,500 or 28,000 rescales costs by 0.9423 or 1.0769. These are sensitivity assumptions, not market quotes.','', 'At a hypothetical identical quality/per-request cost of $0.0002, $5/$9/$12/$25 flat plans break even at 25,000/45,000/60,000/125,000 requests/month (6.94/12.50/16.67/34.72 RPM over 60h), before fair-use and legal restrictions. These compare spend only: the plans do not offer identical models. Even $5/month exceeds the $2.69 LLM budget.','', 'A Runpod A5000 at documented $0.27/h costs 421,200 VND for 60h compute alone. An always-on 720h endpoint would cost 5,054,400 VND at the same illustrative rate. Maximum affordable compute is $0.04487/hour for 60h before storage. No GPU was rented; no assertion is made that this GPU runs a quality-qualified model. Dedicated endpoints need quotes/cold-start and minimum-capacity validation and cannot be assumed cheaper.','', '## Capital and operating reserve','', 'OpenAI and Anthropic each document a $5 prepaid floor: 130,000 VND each at planning FX, before taxes/bank spread. Testing both requires at least 260,000 VND of funded balances, even if token consumption is much smaller. NanoGPT PAYG first card minimum is $1 (26,000 VND) and can serve as a low-capital research route only after model and data restrictions are checked; its $12 subscription is ineligible. Groq documented postpaid onboarding has no deposit floor, but billing-method validation and commercial terms remain unresolved. A five-distinct-model minimum capital total is UNVERIFIED until remaining checkout minimums are known. Do not confuse capital requirement with authorized spending: this phase authorized $0.','', 'The 30,000 VND reserve has not been validated for TTS, electricity, hardware, tax, network or payment spread. Those are excluded from LLM estimates and no end-to-end 100,000 VND feasibility claim is justified. Prompt length, generation/reasoning caps, failure billing and cache TTL need measured replay before a sustainable recommendation.']
    research.joinpath('COST_ANALYSIS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8', newline='\n')
    print(json.dumps({'providers':len(PROVIDERS),'sources':len(SOURCES),'cost_rows':len(rows),'cache_scenarios_skipped':len(skipped),'candidate_configs':sum(not m.get('cost_only',False) for m in MODELS)},indent=2))


if __name__=='__main__':
    main()
