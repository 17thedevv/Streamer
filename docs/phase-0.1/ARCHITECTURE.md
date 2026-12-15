# Architecture and operational boundaries

```mermaid
flowchart LR
  D[Validated JSONL cases] --> R[Runner / per-model suite]
  P[Shared character and memory] --> R
  R --> B[SQLite cost reservations]
  B --> A[HTTP or mock provider]
  A --> T[Visible stream and usage]
  T --> M[TTFT / sentence / latency / usage]
  T --> C[Cost reconciliation]
  M --> S[SQLite attempts and resume fingerprint]
  S --> E[Blind response packet]
  E --> H[Human ratings and independent safety review]
  S --> X[Raw and aggregate exports]
```

The project uses Python, httpx, Pydantic, YAML, SQLite and pytest. No production
cognitive architecture or vector database is introduced. `src/character` constructs
three prompt variants; `src/providers` normalizes OpenAI-compatible, Anthropic
Messages and Gemini generateContent SSE. Configurable generation parameters pass
through each native format. Seed is included only when explicitly supported.
`response_format`/native schema settings may be configured but compatibility is
not certified without a real model trial.

The suite supplies independent model/API parameters/prices and a common case
list. Trial content/memory is identical across models. Each model reuses its own
real responses in later user turns. Results persist by run/model/case/trial/turn/
attempt. Fingerprints cover source code, cases, prompts, config, price and blind mapping;
changed fingerprints cannot silently resume. Store exports in ignored private
paths. A successful turn resumes without a new call; unresolved failed turns end
their scenario rather than polluting later conversation. Failed-turn resubmission
requires a new run ID and is intentionally not automatic.

The HTTP adapter applies request and whole-stream timeouts, checks HTTP errors,
respects numeric/date Retry-After, ignores reasoning for speech TTFT and detects
an incomplete stream. Retry waits longer than 60 seconds stop the attempt sequence
rather than retrying before the provider's requested time. Retries each reserve
their own maximum cost; no account rotation or consumer endpoint fallback exists.

The budget ledger uses BEGIN IMMEDIATE to serialize reservations across processes.
Run, Bangkok-calendar day and month caps apply to committed charges plus pending
liabilities. Pending requests survive a crash and carry over calendar boundaries;
there is no automatic refund after a timeout. Unknown usage or unreviewed usage
schemas settle at the reservation ceiling. Post-request charges above the ceiling
latch an audit flag that blocks future requests. Already incurred server charges
cannot be prevented retroactively; verified billing ceilings are a prerequisite.

Paid authorization is zero by default. Live execution needs positive owner limits,
`owner_authorized`, `billing_ceiling_verified` and `research_permission_verified`.
Before enabling, check price tier, regional/write/long-context premiums, reasoning
cap semantics, and that the supplied input-token ceiling covers the full request
and provider-rendered overhead. The UTF-8 length check is a conservative local
screen, not an exact tokenizer or a provider-enforced input cap. Use a full known
context ceiling and highest applicable rates where token accounting is uncertain.
Output-limit parameters are set by the runner from its reservation bound. Extra
billable reasoning beyond that cap must be reserved separately. Tool/search calls
are absent from these configs; adding them requires additional billing ceilings.

Monthly operating costs and billable inference authorization are different: the
simulator models fees/deposits/subscriptions/GPU/storage, while the live ledger
controls inference USD liabilities. It does not purchase credits or govern other
applications using the same provider key. Provider-side spend caps are a useful
additional constraint but do not replace per-request reservations.

The separate headless simulator generates synthetic events for empty/one/five
viewer segments, bursts, returning viewers, topics, voluntary donations, offensive
messages, outages, network failures, rate limits and budget exhaustion. Four
schedulers estimate coverage, delay, token counts and cost using fixed synthetic
response lengths. A real-time replay sleeps one second at a time; no two-hour
real-time or live-model session has been completed. Quality remains NOT RUN.
