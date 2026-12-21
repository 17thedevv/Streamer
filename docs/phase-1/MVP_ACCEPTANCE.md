# Nguyệt text MVP acceptance

**VERIFIED offline** on Windows with Python 3.13.3. **NOT RUN** through the actual Gemini launcher. Paid execution is **BLOCKED** on fresh owner authorization. The earlier Gemini continuity and single-turn pilots used dedicated evaluation runners.

## Baseline and verification

- **VERIFIED** — The clean checkout and remote `master` both started at `9ee109e29a984dc6553db31fed993e5303bbe55b`. Baseline `python -m pytest -q` passed 187 tests.
- **VERIFIED** — Acceptance revision `python -m pytest -q` passed 190 tests, including the frozen-evidence reproducibility checks. `python scripts/validate_workspace.py` checked dataset hashes and returned `VERIFIED_OFFLINE` for 216 cases, including all 36 held-out cases, with zero credential-pattern findings. No held-out inference was performed.
- **VERIFIED** — The existing rehearsal completed with zero API requests and 0 VND reserved. The wire-level fixture observed turns in the order An, Bình, An. The mock displayed one correctly attributed reply per viewer and suppressed the repeat on An's third turn. Final `/status` showed An's context at 2,302 of 3,000 estimated tokens with zero omissions.

```powershell
python -m src.cognitive.nguyet --ephemeral --script configs/cognitive/nguyet-demo.txt
```

## Offline operator checks

| Check | Status and evidence |
| --- | --- |
| Launcher and setting | **VERIFIED** — `src.cognitive.nguyet` loads the Nguyệt profile, existing pragmatic guidance and an operator-supplied simulated livestream frame. Runtime variant D compiles the frame separately from the stimulus. Autonomy is disabled. |
| Viewer isolation and attribution | **VERIFIED** — `/viewer` selects the default speaker. `/say` assigns one turn and preserves the default. Each submitted event is private. Compiled dialogue and repeat suppression stay within that viewer's conversation. Presentation uses the active event's viewer even if a different viewer is selected. Bounded character state is shared across turns. |
| Chronology and persistence | **VERIFIED** — The worker journals a turn when it starts, so queued messages cannot appear as earlier history. Presented replies enter the SQLite timeline after acknowledgement. Reopening restores the presented conversation with viewer labels intact. `--ephemeral` uses memory for conversation data. The paid ledger always uses its fixed shared path. |
| Inspection | **VERIFIED** — `/status` identifies the selected viewer, active viewer, queue size and last compiled context's viewer. `/context` reports selected item IDs and layers, omitted IDs and reasons, and estimated token use. `/cost` shows existing ledger exposure and attempts left in Gemini mode. |
| Cancellation and shutdown | **VERIFIED** — A controllable provider fixture exercised `/interrupt` and `/exit` while a response was in flight. Interrupted inference produced no speech and did not retry. Exit stopped active work and discarded unprocessed input. Reopening preserved acknowledged speech. Shared gateway tests confirm cancellation retains the full reservation. |
| Error recovery | **VERIFIED** — Interaction continued after a malformed structured decision, and the next valid reply was stored and presented. Interactive exit status reflects any turn error. A disabled Gemini approval was rejected before key access. |
| Budget gates | **VERIFIED** — The same approval could not regain an attempt on restart. Existing reservations blocked dispatch under a smaller combined cap. Ledger tests cover transactional reservations across connections, day/month caps, carryover and the overrun latch. Missing or expired authorization blocks dispatch, including expiry after reservation. |
| Private measurement | **VERIFIED** — Started turns record selected context and before/after state with the request ID. Stored utterances distinguish generated speech from acknowledged speech. Request audits and runtime traces carry available usage, timing and outcome. The private review template defines owner feedback and stop conditions. |

## Live acceptance criteria

The owner should use the actual launcher in an interactive terminal. Confirm usable Vietnamese text input and presentation, correct `/viewer` and `/say` routing, coherent same-viewer follow-up, private context isolation, usable cost/context inspection and safe interruption and exit. Record cancellation as **NOT RUN** if output completed before the command reached the worker. Record each check with a private evidence reference and an owner decision. Keep observed defects distinct from feedback about the character.

**VERIFIED preflight, 2026-12-21** — Public pricing, paid project association, available prepaid credit, auto-reload off, project cap and authenticated model metadata were checked. The shared ledger held 4,455.432 VND across 15 entries, with no pending rows or overrun flag. **ESTIMATED** cumulative exposure after the proposed run is at most 8,685.576 VND under the reviewed reservation assumptions. Current provider generation, real launcher latency, posted debit and conversational quality are **NOT RUN** or **UNVERIFIED**. [Live session guide](LIVE_SESSION_GUIDE.md)

[Known issues](KNOWN_ISSUES.md) · [Private evaluation template](SESSION_EVALUATION_TEMPLATE.md) · [Product roadmap](../roadmap/ROADMAP_V2.md)
