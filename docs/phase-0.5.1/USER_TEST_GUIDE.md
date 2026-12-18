# Talk to Mây

From PowerShell in `D:\Project-17\LunarLive`, launch the verified real model with session-only conversation/memory:

```powershell
python -m src.cognitive.chat --ephemeral
```

Type Vietnamese normally. You can joke, disagree, change topics or share how you feel. The launcher uses the existing configurable Mây profile and full context D. No technical command is needed for ordinary conversation. It loads the existing local key without displaying it. Avoid real sensitive disclosures during development.

Local verified evidence is in ignored `artifacts/private/phase051/authorization.json`, currently valid until **2026-12-20 00:00 +07:00**. Expired/missing/unverified evidence blocks live dispatch. Recheck account credit, auto-reload, pricing/model and ceilings before refreshing this file; the example template is intentionally unverified. Do not mark checks true without evidence or reset the paid ledger. The shared cap includes the completed smoke and future owner conversation in this phase.

| Action | Command |
|---|---|
| See optional controls | `/help` |
| Stop current generation/expression | `/interrupt` |
| Pause/resume all processing | `/pause` / `/resume` |
| Enable/disable idle continuation | `/autonomy on` / `/autonomy off` (default off) |
| Inspect state/context/memory/cost | `/state` / `/context` / `/memory` / `/cost` |
| Delete local viewer records and derived context | `/forget local` |
| Exit safely, cancelling current work | `/exit` or Ctrl+C |

Autonomy on waits for idle scheduling (reference profile: 120 seconds), and can consume the same budget; `/tick` observes that policy rather than forcing a request. `/interrupt` stops the active request but pending messages remain queued. `/pause` also prevents pending work until resume. Cancellation may still be billable and retains liability if usage is unknown.

With `--ephemeral`, all conversation/memory disappears on exit while paid accounting persists. Omit `--ephemeral` to store conversation locally under ignored `artifacts/private/phase051/conversation`; use `/forget local` for logical deletion. Same-message “Hãy nhớ giúp mình: Mình thích ...” can grant consent for a low-risk preference; a model proposal alone cannot. Inspect `/memory` rather than assuming a spoken acknowledgment proves storage.

Model remains configurable via `--model NAME` only if reviewed and allowed in local authorization. Character configuration is `configs/cognitive/reference.yaml`; changed profile fingerprints require another conversation DB/directory. Optional debug commands show metadata explicitly; ordinary dialogue prints only validated speech. Account balance is not a real-time `/cost` measurement.

For a free terminal check use `python -m src.cognitive.lab --ephemeral` (deterministic mock, no intelligence evidence). No avatar/TTS/OBS or platform integration is included.
