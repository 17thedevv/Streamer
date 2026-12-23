# Nguyệt's local MVP

Open a private terminal session from the repository root.

```powershell
python -m src.cognitive.nguyet --ephemeral
```

Type in the terminal as a viewer in a simulated livestream. `/viewer an` makes An the current viewer.
`/say binh tin nhắn` sends one message as Bình, then input continues as An. `/status` shows context size
and omissions. `/cost` shows ledger exposure. `/interrupt` stops the active response. `/exit` closes
the session. Remove `--ephemeral` to resume Nguyệt's own private local history. Mock mode is the default.

Run the two-viewer rehearsal using the same terminal entry point.

```powershell
python -m src.cognitive.nguyet --ephemeral --script configs/cognitive/nguyet-demo.txt
```

The operator sees both viewer labels and their responses. Each message is private, and the context
compiler selects that viewer's history. The mock's repeated line appears once for each viewer because
repeat suppression applies within a viewer's conversation. The run should display zero API requests.

## Local product controls

- Use `/memory` to inspect the selected viewer's durable memories at the operator terminal. After the viewer says an eligible preference and consents, use `/remember <exact preference>` to save it privately. The store checks the viewer's journal and refuses unsupported, sensitive, fictional or revoked claims. Same-inference consent checks still apply to model proposals.
- Use `/forget ID` to remove the viewer's conversation and derived records. Say a corrected preference again before admitting it. Reopen the same private `--directory` with the same viewer ID to rehearse continuity across launches.
- Use `/public on` in mock mode to share new turns in the simulated audience thread. `/public off` switches new turns back to private. Prior private turns and memories stay private. Use `/pause` and `/resume` to hold and drain queued input, and `/interrupt` to cancel active inference or audio.
- Use `--local-config configs/cognitive/nguyet-local.yaml` for a reproducible mock preset. `--culture` supplies reviewed reference data when a cue matches and `--autonomy` enables at most one eligible idle stimulus per viewer activity. Use `--voice mock` for a WAV cue or `--voice windows-vi` with an installed Vietnamese system voice. An audio segment enters history after playback acknowledgment.

These controls are documented against the current [local integration evidence](../engineering/MARATHON_STATUS.md).
The historical live approval example below remains subject to the current
[development capacity and scope procedure](../phase-1/LIVE_AUTHORIZATION_PROPOSAL.md).

The same terminal can use Gemini once the owner authorizes a new bounded MVP session.

```powershell
python -m src.cognitive.nguyet --provider gemini --ephemeral --authorization artifacts/private/nguyet-mvp-approval.json
```

Use the [disabled example](../../configs/cognitive/nguyet-live-authorization.example.json) to prepare
the local approval. Record the exact approval ID, expiry with timezone, maximum requests, verified
Gemini pricing, and run/day/month limits. `combined_run_vnd` includes earlier reservations in the
shared phase ledger and remains within the 10,000 VND phase cap. Confirm the project, credit and
model before enabling the file. The launcher reads the local key only after validating the approval.
Attempts remain counted across restarts. The ledger retains full token reservations because billing
is reconciled separately. A stopped request can still be charged.

**VERIFIED offline:** Nguyệt's terminal identity and private context, a three-turn mock dialogue,
viewer switching with isolated history and response attribution, disabled authorization rejection,
persistent request limits and budget rejection before dispatch.
**MEASURED separately:** the [continuity pilot](NGUYET_CONTINUITY.md) and the three single-turn
development cases. The owner found continuity acceptable and wants to improve the response quality
later. A subsequent owner session delivered six single-viewer replies through the MVP terminal.
Current live acceptance and human-rated quality for the local integration remain **NOT RUN**.
[Historical live acceptance](../phase-1/MVP_ACCEPTANCE.md)
