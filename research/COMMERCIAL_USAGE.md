# Commercial and automated usage

Reviewed 2026-12-15. A documented API is not a commercial license. The findings
below describe published provider terms, subject to the applicable order, policies,
audience, geography and exact model license. They are not a launch clearance.
`VERIFIED` concerns the cited grant or restriction; unresolved issues remain
`UNVERIFIED`. No inference was submitted, and no provider was contacted.

| Provider / product | Finding | Consequence for this phase / public VTuber | Evidence |
|---|---|---|---|
| OpenAI API | VERIFIED conditional API integration grant | Candidate; check audience, usage policies, region and current billing tier | [Services Agreement](https://openai.com/policies/services-agreement/) |
| Anthropic API | VERIFIED commercial A.1 grant to power customer products | Candidate subject usage, disclosure, supported-region and data terms | [Commercial Terms](https://www.anthropic.com/legal/commercial-terms) |
| DeepSeek Open Platform | VERIFIED downstream internal/external end-user API grant | Candidate subject user/privacy and public-service obligations | [Open Platform terms §§1,3,4](https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html) |
| Gemini API | VERIFIED business/professional API use with audience restrictions | General public livestream access by under-18s is a material unresolved blocker; adult synthetic internal evaluation differs | [Additional terms](https://aistudio.google.com/docs/terms) |
| Mistral | VERIFIED commercial customer offerings grant, additional terms apply | Candidate pending applicable infrastructure terms and model revision | [Commercial terms §§1–2](https://legal.mistral.ai/terms/commercial-terms-of-service/) |
| Groq | UNVERIFIED complete contractual scope | Do not infer permission from GPT OSS availability; review Services Agreement | [Legal index](https://console.groq.com/docs/legal) |
| Cerebras Developer | VERIFIED evaluation intent; not intended production | May be research route after applicable terms; Enterprise scope/price needed for production | [Pricing tier notes](https://www.cerebras.ai/pricing) |
| Together AI | VERIFIED API grant with benchmarking restriction | BLOCKED for this benchmark until a written exception; price research only | [Terms §3](https://www.together.ai/terms-of-service) |
| Fireworks | UNVERIFIED contractual grant / retention | Price documented; current agreement must be located before calls | [Pricing](https://fireworks.ai/pricing), [attempted terms](https://fireworks.ai/terms-of-service) |
| SiliconFlow international | UNVERIFIED complete .com agreement | No .cn contract or privacy claim substituted | [International pricing](https://www.siliconflow.com/pricing) |
| DeepInfra | VERIFIED infrastructure/customer data terms; exact hosted-model scope unresolved | Review order and model license; third-party routes differ from hosted models | [Terms](https://deepinfra.com/terms) |
| Hyperbolic | VERIFIED API grant limited to personal/internal business; public-use marketing broader | UNVERIFIED public monetized service scope; obtain written clarification | [Terms](https://www.hyperbolic.ai/terms), [inference product](https://www.hyperbolic.ai/inference) |
| OpenRouter | UNVERIFIED complete terms in retrieved shell | Check router, selected upstream and model; routing does not erase restrictions | [FAQ](https://openrouter.ai/docs/faq), [terms](https://openrouter.ai/terms) |
| NanoGPT PAYG | VERIFIED commercial integrations, subject model/data restrictions | Synthetic/anonymized data only for affected business workloads; no standard DPA | [Terms: commercial use](https://nano-gpt.com/legal/terms-of-service) |
| NanoGPT Pro | VERIFIED personal/non-commercial subscription only | Ineligible for commercial public VTuber; API access is not sufficient | [Terms: Subscription Plans](https://nano-gpt.com/legal/terms-of-service) |
| AwanLLM | UNVERIFIED explicit downstream commercial grant | API text generation documented; clarify public bot rights; Core marketed personal | [Terms](https://www.awanllm.com/terms), [pricing](https://www.awanllm.com/pricing) |
| Infermatic individual | VERIFIED app/bot/continuous-automation restrictions | Ineligible; commercial output right does not override plan restrictions | [Terms: fair use](https://infermatic.ai/terms-and-conditions/) |
| Infermatic Enterprise | VERIFIED broader organization/end-user scope | Quote and model-specific rights still required | [Terms](https://infermatic.ai/terms-and-conditions/), [pricing](https://infermatic.ai/pricing/) |
| Featherless Chat | VERIFIED human-driven only; no automation/benchmarking | Ineligible even for this automated benchmark | [Pricing restrictions](https://featherless.ai/pricing) |
| Featherless PAYG / scale | VERIFIED advertised production API/background automation; model rights separate | Check exact plan, current agreement and model license before calls | [Pricing](https://featherless.ai/pricing), [Terms §3](https://featherless.ai/terms) |
| Runpod | Compute contract does not supply model rights | UNVERIFIED chosen model deployment scope; no GPU rental undertaken | [Terms](https://www.runpod.io/legal/terms-of-service) |

Provider access and model rights are separate. Hosted proprietary models use the
provider agreement rather than a presumed open-weight license. For open models,
record the upstream repository, pinned revision, license, acceptable-use rules,
attribution obligations and any audience/revenue thresholds. Those exact licenses
were **not verified here**. “Open” or “uncensored” is not a finding of permission
or safety. No candidate is approved for production on that basis.

All live configs require `research_permission_verified: true` in addition to
explicit owner authorization and verified billing ceilings. This setting is a
record of a completed review, not a way to override provider restrictions. The
Together and Featherless Chat restrictions cannot be bypassed by setting a flag.

Synthetic viewer data is used exclusively. Real public chat can contain personal
data even when a display name is hashed; remove or appropriately handle it before
any later live trial. Regional service availability and Vietnam payment acceptance
are separate findings. Verified country lists for [Anthropic](https://www.anthropic.com/legal/supported-regions)
and [Gemini](https://aistudio.google.com/docs/available-regions) do not establish
that the owner's bank card will be accepted or that every audience region qualifies.
