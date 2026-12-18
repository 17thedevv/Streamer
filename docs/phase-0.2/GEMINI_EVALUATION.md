> Current update: real six-case smoke completed. See [SMOKE_RESULT.md](SMOKE_RESULT.md). Earlier NOT RUN/missing-key statements below are the preparation snapshot; human review and broader evaluation remain pending.

# Phase 0.2-A Gemini intelligence evaluation

2026-12-18, Asia/Bangkok. Base revision: `288d23e`.

**BLOCKED for real inference; offline preparation VERIFIED.** Neither
GEMINI_API_KEY nor GOOGLE_API_KEY is set; GOOGLE_APPLICATION_CREDENTIALS and a
local .env are also absent. Only presence booleans were inspected. No credentials
were printed, no account was accessed, and no paid inference was attempted.
The owner's authorization is 50,000 VND for this phase; it has not been consumed.
The approximately 210,000 VND credit balance is owner-reported and UNVERIFIED.

## Current discovery and terms

The [official model catalog](https://aistudio.google.com/docs/models) lists
Pro, Flash and Flash-Lite candidates. See
[MODEL_COMPARISON.csv](../../benchmarks/phase02/MODEL_COMPARISON.csv) for documented
prices and explicit NOT RUN performance fields. Catalog listing does not prove
access for the owner's project. Gemini 3.8 Flash is documented as the newest Flash;
3.6 Flash remains a previous-generation comparator. Gemini 2.5 Flash-Lite access
is restricted to prior active users, so Phase 0.1's cheap candidate cannot be
assumed available. The 2.5 Pro and Flash names may redirect to replacements; do
not interpret their responses as measurements of the original model.

[Gemini API terms](https://aistudio.google.com/docs/terms) permit professional/
business API clients subject to policies, regions and audience requirements.
Automated API integration is within this documented client scope; no unrestricted
commercial permission is inferred. Clients directed toward or likely accessed by
under-18s are restricted. Internal synthetic adult evaluation does not settle
public VTuber audience eligibility. Paid and unpaid data handling differ; use the
verified intended project/tier rather than assuming an API key implies paid privacy.

[Billing documentation](https://aistudio.google.com/docs/billing) distinguishes
API prepay, postpay and trial balances. Purchased prepaid credits expire after
12 months, but this does not establish the owner's actual purchase date or the
terms of a promotional credit. Cloud's $300 free trial excludes Gemini API usage
under the current billing guide. Before paid calls, verify the exact project,
credit product, remaining eligible balance, expiration, currency, applicable SKU,
taxes and any fallback payment behavior in the account. Do not buy or reload credit.

[Caching documentation](https://aistudio.google.com/docs/caching) describes
matching-prefix implicit caching and model-dependent explicit caches. Cache-read
discounts are not guaranteed hit rates; explicit caches can add storage fees.
[Thinking documentation](https://aistudio.google.com/docs/thinking) describes
model-dependent controls; thinking consumes billable output tokens. Use only the
specific model's supported budget/level controls. Exact generation-cap semantics
and account usage must be checked before setting billing ceilings as verified.

## Implementation and offline verification

The existing native generateContent SSE adapter was retained and tested. New tests
verify the x-goog-api-key header, native system instruction, user/model history,
maxOutputTokens, thought exclusion from visible text, final cumulative usage
replacement rather than summation, separate thinking billing, and abrupt-EOF errors.
Existing tests cover latency ordering, zero-default authorization, reservations,
concurrency, retries, reconciliation and shutdown. **55 tests passed.** Workspace
validation passed. These are software results using synthetic HTTP transports,
not Gemini quality or network performance.

TTFT measures first non-whitespace visible text from request start, excluding
thought parts. First usable sentence currently uses a punctuation heuristic and
requires human speakability review; it is recorded separately. Neither measures
TTS. P95 over successful attempts must be accompanied by errors/timeouts and
retry-inclusive user delay; small smoke samples cannot establish P95 <3 seconds.

## Staged evaluation ready for access

`python scripts/prepare_gemini_phase02.py` recreates a deterministic 24-case dev
subset, four per category, including multi-turn probes where available. Dataset
hashes are recorded; the 36 held-out cases are untouched. Preparation does not
invoke providers. Configs under `configs/phase02/` record owner authorization but
keep execution limits at zero and billing/permission flags false until verification.
They are templates, not approval to bypass the credit prerequisites.

1. Verify account credit/rates, list project-visible models using the documented
   models endpoint, and confirm native counting/cap semantics. No paid generation
   until these checks succeed. Use one durable phase ledger and a shared
   `budget_run_id=phase02-gemini-total` across every model/variant/stage.
2. Smoke: at most six dev probes covering colloquial speech, humor, disagreement,
   memory, silence and injection. Cap at 2,000 VND; retries default to zero.
3. Balanced 24-case subset across qualified Pro/Flash/Flash-Lite comparators, one
   initial trial, up to 8,000 VND. Review naturalness and failures before expansion.
4. Paired ablations on promising models: compact/standard/extended prompts;
   lowest and next supported thinking setting; no/scenario/scenario-plus-eight
   synthetic distractor memories. Change one factor at a time, repeat important
   cases three times, up to 15,000 VND. Do not automatically run a full factorial.
5. Multi-turn and headless event replay, up to 10,000 VND: empty chat, quiet
   listener, five viewers, bursts, callbacks, offensive messages and voluntary
   synthetic donation events. Check continuity and willingness to remain silent.
6. Freeze one configuration after human dev review; only then unlock all 36
   held-out cases under a 10,000 VND allowance. Hold back 5,000 VND for unexpected
   billed failures, FX/tax uncertainty and reconciliation. Stage balances are
   ceilings, not spending targets. Total ceilings sum to 50,000 VND.

Convert the VND cap with verified applicable conversion/tax treatment and round
the USD authorization down. Apply equal or lower daily/monthly caps and a durable
phase total; changing run IDs must never restore the phase allowance. Unknown
usage retains its full reservation. Never reset the ledger to regain allowance.

## Results and recommendation

Real smoke, model listing for the account, benchmark, ablations, multi-turn model
conversations, real-model livestream replay and human review: **NOT RUN**.
Real transcripts: **0**. Quality, P95, spoken-sentence delay and safety: **NOT RUN**.
No intelligence feasibility claim is supported.

Recommendation: proceed to the staged comparison after key and billing access are
available. Verify Gemini 3.8 Flash pricing first as the newer Flash candidate;
retain Pro as a quality anchor and Flash-Lite as an economics comparator. No model
is selected as the quality winner. Initial configuration: standard Mây prompt,
scenario memory only, 512 total output ceiling, 30-second timeout, one trial and
zero automatic retries; native thinking setting remains pending model verification.
Keep sampling settings consistent when supported and assess unsolicited questions,
support-chat phrasing and repetitive catchphrases directly with human raters.
