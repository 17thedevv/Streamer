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
later. A paid conversation through this MVP launcher is **NOT RUN**. The local MVP is limited to
text interaction in the terminal.
