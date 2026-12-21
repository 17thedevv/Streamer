# Bounded owner Gemini session

The owner session on 2026-12-21 used all six authorized attempts. Further live execution is **BLOCKED** pending fresh owner authorization. The historical proposal below used `gemini-3.5-flash-lite` with the existing Nguyệt profile and generation settings. For viewer-routing checks, use two fictional viewer IDs and a fresh private conversation database. Verify current headroom and agree on a timezone-aware expiry before activation. [Owner session results](MVP_ACCEPTANCE.md)

## Preflight verified on 2026-12-21

- **VERIFIED** — Standard paid Gemini 3.5 Flash-Lite costs USD 0.30 per million input tokens and USD 2.50 per million output tokens including thinking. The launcher uses text input, structured output, `thinkingLevel: minimal` and `maxOutputTokens: 768`. It uses an offline request-size guard and reserves for 32,768 input and 768 output/thinking tokens. No grounding tools or explicit cache creation are enabled. [Standard pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) · [Model capabilities](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) · [Thinking and output limits](https://aistudio.google.com/docs/thinking#token-limits)
- **VERIFIED** — The local launcher's configured key matched the masked suffix of a Paid Tier 1 project in AI Studio. The prepaid billing display showed 210,275 VND and auto-reload off. The project display showed approximately 760 VND against a 50,000 VND monthly project cap. The provider cap has a reporting delay, so the launcher enforces the smaller local reservation caps. No billing settings were changed. Refresh the same project and available prepaid credit at activation. [API keys](https://aistudio.google.com/docs/api-key) · [Billing plans and caps](https://aistudio.google.com/docs/billing#project-spend-caps)
- **VERIFIED** — A read-only authenticated `GET /v1beta/models/gemini-3.5-flash-lite` returned HTTP 200 and advertised `generateContent`. It used no prompt and performed no inference. The actual `streamGenerateContent` path is **NOT RUN** for this MVP. [Model metadata endpoint](https://aistudio.google.com/api-reference/models)
- **VERIFIED** — Read-only query of `artifacts/private/phase0525/evaluation.sqlite` at UTC+07 showed 4,455.432 VND committed to the phase run and month, 1,351.278 VND on the day, 15 settled entries and no pending entries or overrun flag. Four original holds account for 2,820.096 VND. Eleven later reservations account for 1,635.336 VND. Phase headroom under 10,000 VND was 5,544.568 VND. These are local exposures. Posted debit remains **UNVERIFIED**.

## Exact approval proposal

| Limit | Proposed value |
| --- | ---: |
| Maximum attempts across restarts | 6 |
| Maximum new reservation per attempt | USD 0.0117504 / 705.024 VND |
| Maximum new session exposure | USD 0.0705024 / 4,230.144 VND |
| `combined_run_vnd` including prior holds | 8,685.576 VND |
| `daily_vnd` including observed daily exposure | 5,581.422 VND |
| `monthly_vnd` including observed monthly exposure | 8,685.576 VND |
| Phase ceiling and remaining headroom if all six settle | 10,000 VND / 1,314.424 VND |

**ESTIMATED** — Each attempt reserves `(32768 × 0.30 + 768 × 2.50) / 1,000,000` USD, converted at the repository's conservative 60,000 VND/USD allowance. These are reservation ceilings under the stated rates and token assumptions. The ledger checks run/day/month limits in UTC+07. Refresh the ledger before activation and pause if the fixed caps cannot cover the planned run. Keep all settled and pending entries in the shared ledger. A failed or cancelled dispatch retains the full reservation. An attempt can consume quota even if a later guard blocks transport. Automatic retries are disabled.

## Activate only after owner approval

1. Confirm the exact scope, caps and expiry above. Recheck the same paid project, available prepaid credit, auto-reload off, model listing and current ledger headroom. Keep other live runners idle during the session.
2. Create a private copy of the [disabled example](../../configs/cognitive/nguyet-live-authorization.example.json). Use a fresh approval filename and ID, record the owner's authorization and verified prerequisite flags, and set `valid_until` with timezone. Enter the newly authorized attempt count and caps and the verified current input and output rates. Open a fresh directory per conversation. Keep the key in the configured environment or ignored `.env`.
3. Copy the [session evaluation template](SESSION_EVALUATION_TEMPLATE.md) into the ignored session directory before launch. Use an interactive terminal with both stdin and stdout attached. Keep it visible to the owner only.

The completed owner session used this command. For a new run, substitute its approved file and private conversation directory.

```powershell
python -m src.cognitive.nguyet --provider gemini `
  --authorization artifacts/private/phase12/nguyet-mvp-approval.json `
  --directory artifacts/private/phase12/owner-session-01
```

## Rehearse the acceptance flow

1. Check the `gemini` startup banner, `/help`, `/status` and `/cost`. Confirm six attempts are available before sending text.
2. `/viewer an`, then greet Nguyệt in Vietnamese and mention a fictional detail you can refer to later. Wait for the reply and inspect `/context`.
3. `/say binh` followed by a different message with a different fictional detail. Verify the reply says `Nguyệt → binh`. `/status` should still show An selected and should label the last context as Bình's. Check that Bình's context excluded An's turns.
4. Follow up as An using the earlier detail. Switch to `/viewer binh` and continue Bình's conversation. Check reply labels, chronological same-viewer history, omissions and `/cost`. Treat a silent decision as its observed outcome.
5. Use one additional viewer message to test `/interrupt` while inference is active. Verify that it stops locally and that the reserve or settled ceiling is retained. If the reply beats the interrupt, record the missed window. Use the sixth attempt for the next natural turn after interruption or for another deliberate cancellation check, within the same approval.
6. `/exit` before expiry. Stop on unexpected provider errors, wrong-viewer context, missing bounds, unexpected ledger activity or exhaustion. Count each attempted turn, including errors and aborts. Record actual provider failures for review before approving another session.

## Capture and review

Persistent mode stores the viewer journal, generated and presented text, timeline and traces in the chosen directory's `cognitive.sqlite`. Inspect `utterances.presented` with its status for actual acknowledged speech. The `nguyet_turn` traces contain event and request IDs, selected context layers and items, omissions and before/after state. Join the event to `events.id`, `timeline.event` and expression traces. Join the trace request ID to `request_audit.id` and `reservations.id` in the shared ledger. Use the approval ID to select this session's requests. Some locally rejected inputs have no request ID. A cancelled request may lack final usage.

Record the owner's feedback and the final `/cost` snapshot before sharing an aggregate result. Keep dialogue, prompts, private database files, approval JSON and detailed notes in the ignored directory. Use read-only inspection of both SQLite files after exit and retain the original ledger. Compare later provider billing separately.
