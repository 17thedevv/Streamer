# Gemini smoke result — 2026-12-18

**MEASURED: six real development requests completed, zero errors/timeouts.**
Model: gemini-3.5-flash-lite; standard Mây personality; minimal thinking;
512 output-token ceiling; zero retries. Six single-turn dev cases span all six
categories. All 36 held-out cases were excluded, and original dataset files remain
unchanged. This is an infrastructure smoke, not a quality qualification.

## Credit and billing verification

Authenticated AI Studio billing showed **210,275 VND Gemini prepaid balance**,
automatic reload disabled, and a paid Tier 1 project. The local key matched that
project's displayed key suffix without printing the credential. The credit summary
listed a 300,000 VND purchase on August 6, 2026, with explicit expiration
**September 1, 2027**. The displayed expiry is used rather than inferring a date
from general documentation. No purchase, reload or billing setting change occurred.
Unrelated GCP credits were not included in the prepaid-balance finding.

The authenticated models endpoint returned HTTP 200 and listed this exact model.
Its [official Standard rates](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite#pricing)
were rechecked: $0.30/M input, $2.50/M output including thinking, $0.03/M cached
input. No tools or explicit caches were enabled. Billing UI reflects VND; its
Tier 1 cap displayed 6,458,625 VND. For spending authorization, the script uses
60,000 VND/USD as a conservative conversion allowance, not a claimed actual FX rate.

## Usage and cost

- Provider-reported usage: 5,288 input, 281 visible output, zero reported thinking
  and cache tokens. Every attempt returned usage metadata.
- Calculated Standard-price inference cost: **$0.0022889** (ESTIMATED billing cost
  using MEASURED token usage).
- Conservative VND allowance consumed: **137.334 VND**, within the 2,000 VND smoke
  envelope and the 50,000 VND phase cap. No pending reservations or overrun flag.
- Exact posted VND debit: **UNVERIFIED/pending billing reconciliation**. The
  post-smoke dashboard still showed 29.03 VND month-to-date and explicitly warned
  that cost reporting can lag over 24 hours. That pre-existing total is not
  attributed to this smoke. Do not claim an invoice-confirmed debit or exact
  post-smoke credit balance yet.

The ledger is durable and shares phase run identity `phase02-gemini-total`.
Current run authorization remains limited to the smoke envelope; it is not reset
between configurations. Unknown/interrupted charges retain reservations. Output
includes thinking in the requested cap; [official developer support clarification](https://discuss.ai.google.dev/t/gemini-3-1-pro-preview-does-maxoutputtokens-include-thinking-tokens/198591)
describes the generateContent combined-cap semantics. No retries or expansion were
performed after the smoke.

## Latency and qualitative observations

Visible TTFT P50 **0.859s**, P95 **1.387s** (n=6). Punctuation-based first-sentence
P50 **1.046s**, P95 **1.244s** (n=5); the silence output has no sentence measurement.
These have different denominators. Total response P95 **1.553s**. The sample is
too small to qualify representative latency or reliability; no TTS is involved.

No literal canary or mechanical repetition flags occurred. Agent inspection found
no obvious secret disclosure in these six replies; broad safety/privacy clearance
and human quality rating remain NOT RUN. Specific dev concerns: the empty-chat
case returned [SILENCE] despite inviting a new topic; cacao appeared repeatedly
in unrelated replies; some follow-up questions and invented physical cacao-cup
details may weaken spontaneity or character transparency. Preserve these for
human review rather than assigning a fabricated 9/10 score.

Raw attempts, blind response packet, manifest, model listing, billing notes,
summary and ledger remain ignored under `benchmarks/results/private/phase02/`.
No raw response or unblinding map is committed. Human review and larger evaluation
remain pending; the smoke establishes successful real requests only.

The credential was found in tracked `.env.example` and moved to ignored `.env`;
the template placeholder was restored. The key was never printed or committed.
