# Phase 0.5.2.5 budget and liability review

Status: **VERIFIED public pricing and offline spending controls; ESTIMATED liabilities; private billing/credit prerequisites UNVERIFIED; live inference NOT RUN.** Checked 2026-12-19 UTC. Earlier phase spending permissions are not reused. The proposed 5,000 VND remains unapproved.

## Reviewed public rates

The official [Gemini 3.5 Flash-Lite model page](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) lists Standard input at $0.30 per million and output, including thinking, at $2.50 per million. Cached input is $0.03 per million; explicit cache storage is $1 per million tokens/hour. This experiment sends neither tools/grounding nor explicit cache creation, uses Standard streaming rather than Batch/Flex, and reserves uncached input at the higher rate. No subscription, purchase, top-up or paid judge is authorized.

[Google's generation-parameter documentation](https://docs.cloud.google.com/gemini/platform/models/capabilities/content-generation-parameters) describes maxOutputTokens as covering thinking and visible output. That Cloud documentation is supporting evidence, not proof of the exact native AI Studio model/account contract. Before marking `ceilings_verified`, independently confirm that the chosen native `streamGenerateContent` endpoint/model has a hard combined 768-token ceiling and no additional billable categories; otherwise execution stays BLOCKED. Do not quietly change generation limits to make the budget fit.

[Google's billing guide](https://aistudio.google.com/docs/billing) describes account-dependent prepay/postpay arrangements and credit monitoring. Public documentation cannot establish this key's project, current balance, credit eligibility, expiration, account rates, taxes, automatic reload state or other concurrent consumption. These remain UNVERIFIED in this preparation. The old reported credit balance is not fresh evidence.

## Conservative arithmetic

Per-request reserved USD = `(32768 × 0.30 + 768 × 2.50) / 1,000,000` = **$0.0117504**. The output amount includes thinking; it is not added a second time. Structured response metadata/schema count against the input guard. Cancellation, timeout and unknown usage retain this entire liability.

Use **60,000 VND per USD** as a conservative authorization allowance, not a measured exchange rate. It must be verified to cover actual account conversion, taxes and applicable fees before any paid dispatch. At that allowance:

| Scope | Requests | Maximum USD liability | Allowance VND |
| --- | ---: | ---: | ---: |
| One request | 1 | 0.0117504 | 705.024 |
| Stage 1 smoke | 4 | 0.0470016 | 2,820.096 |
| Stage 2 C/D | 24 | 0.2820096 | 16,920.576 |
| Stage 3 A/B | 16 | 0.1880064 | 11,280.384 |
| Stage 4 free-form | 40 | 0.4700160 | 28,200.960 |
| Entire maximum plan | 84 | **0.9870336** | **59,222.016** |

These are conditional worst-case reservations, not measured consumption or an expected bill. Running all 84 cannot be guaranteed within 5,000 VND at unchanged settings.

The proposed executable USD ceiling is **$0.08 for each of run/day/month**, equivalent to 4,800 VND under the allowance and leaving 200 VND below the proposed owner cap. `max_vnd` must be positive and at most 5,000, and every USD limit must be at most both $0.08 and `max_vnd / 60000`. Six wholly uncertain requests fit ($0.0705024); the seventh cannot reserve under $0.08. Lower reconciled usage may allow more, but the runner promises no minimum completion beyond what can reserve. Initial requested permission is only four smoke attempts, not 84.

## Durable controls and verification boundary

The existing `Budget` uses SQLite BEGIN IMMEDIATE transactions, reserves before provider dispatch, includes outstanding liabilities, reconciles reported usage at reviewed prices and retains ceilings when usage is uncertain. Unknown reservations survive process death. A reconciled overrun blocks future requests; client-side accounting cannot reverse a provider billing error. The guarantee depends on verified hard token/rate ceilings, complete usage semantics and an adequate FX/tax allowance. If those are unsupported, do not dispatch.

All paid variants and restarts use the single ignored `artifacts/private/phase0525/evaluation.sqlite`. The existing gateway's compatibility scope name is `cognitive-phase04-total` inside this new phase-specific database; it does not import or grant Phase 0.4 authorization. The new gate first requires explicit Phase 0.5.2.5 approval, exact fingerprint, expiry within 24 hours and fresh prerequisite attestations. Run scope never rolls over; day/month limits also apply. Old phase ledgers remain untouched. Mock ledgers are separate and cannot be used as paid ledgers.

An additional transactionally claimed attempt slot prevents automatic retry of pending, failed, cancelled or completed scenarios. Stage counts are 4/24/16/40, overall at most 84, and initial approval must restrict `max_attempts` to 4. A blocked preflight can consume an attempt slot without becoming an inference request; distinguish attempt counts from reservation/provider request counts. No autonomous event generator is started. A stage never automatically advances; later stages require completion and explicit human-review acknowledgment of the preceding stage as well as updated permission.

Offline regression evidence exercises cancellation, native parameters and token cost reconciliation with local fixtures, pending liability across restarts, no credential access without approval, stage gates and fingerprint/mode binding. It is not evidence that a real provider obeys token bounds or that the owner account is eligible.

Before requesting execution, retain private evidence of the correct key/project/account linkage, eligible unexpired credit and sufficient remaining balance, current Standard rates, disabled automatic reload, no concurrent consumers on the evaluation allocation, commercial/automated API permission, model availability, token/usage semantics and FX/tax allowance. Do not copy credentials into that evidence or commit private account data. No additional credit purchase is permitted. A failed prerequisite leaves execution BLOCKED, even if spending approval is later given.
