> Current update: real six-case smoke completed. See [SMOKE_RESULT.md](SMOKE_RESULT.md). Earlier NOT RUN/missing-key statements below are the preparation snapshot; human review and broader evaluation remain pending.

# Phase 0.2-A evidence index

Date: 2026-12-18, Asia/Bangkok. Parent Phase 0.1: `288d23e`.

## Official research sources

All retrieved on the date above. VERIFIED means observed public documentation;
account eligibility and measured behavior remain separate.

| Source | Evidence scope |
|---|---|
| [Model catalog](https://aistudio.google.com/docs/models) | Current names, legacy access/alias changes; owner-project listing NOT RUN |
| [Pro Preview](https://aistudio.google.com/docs/models/gemini-3.1-pro-preview) | Model ID, thinking/caching/schema support |
| [3.6 Flash](https://aistudio.google.com/docs/models/gemini-3.6-flash) | Previous-generation Flash still offered |
| [3.8 Flash](https://aistudio.google.com/docs/models/gemini-3.8-flash) | Newer Flash candidate; local pricing unverified |
| [3.5 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) | Model ID and documented capabilities |
| [Pricing](https://aistudio.google.com/docs/pricing) | Standard rates, thinking billing, cache read/storage; time-limited Flash promotion |
| [Billing](https://aistudio.google.com/docs/billing) | Prepaid expiry, trial exclusions, account-level billing; not proof of owner's credit |
| [Additional terms](https://aistudio.google.com/docs/terms) | Professional/business API client scope, audience/region and data restrictions |
| [Thinking](https://aistudio.google.com/docs/thinking) | Model-dependent thinking controls; verify exact generation cap semantics before execution |
| [Caching](https://aistudio.google.com/docs/caching) | Prefix reuse and model-dependent caching behavior; no guaranteed hit rate |

## Local evidence

- `benchmarks/phase02/subset_manifest.json`: 24 dev IDs, six categories and original
  dataset hashes; no held-out case selected.
- `benchmarks/phase02/MODEL_COMPARISON.csv`: discovery/economics matrix with all
  measured fields NOT RUN.
- `benchmarks/phase02/evaluation_plan.yaml`: 50K VND stage caps and paired ablations.
- `configs/phase02/`: three candidate templates, no key values, zero executable
  budgets and unverified billing/research flags. Owner authorization recorded.
- `tests/test_gemini_phase02.py`: native request/stream/usage/EOF and subset checks.
- Existing provider, runner, budget, evaluation and simulation tests retained.
- `benchmarks/phase02/TRANSCRIPT_STATUS.json`: zero real transcripts, explicit blocker.
- `docs/phase-0.2/verification.json`: captured check results and run status.

Commands: `python scripts/prepare_gemini_phase02.py`, `python -m pytest -q`,
`python scripts/validate_workspace.py`. All are offline. The native HTTP adapter
tests use httpx.MockTransport with synthetic credentials; no real request is made.

Credential check inspected only environment-presence booleans and .env existence.
No Gemini/Google key, application credential path or local .env was present.
Smoke inference, account model listing, billing proof, live-model sessions and
anonymized real transcript exports are BLOCKED/NOT RUN. Software mocks and the
prior headless simulator do not establish real Gemini intelligence.
