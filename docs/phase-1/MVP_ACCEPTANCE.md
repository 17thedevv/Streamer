# Nguyệt text MVP acceptance

**VERIFIED live for the single-viewer Gemini terminal path** on 2026-12-21. The owner completed six turns, exhausted the approved allowance and obtained six presented replies. Full Phase 1.2 live acceptance remains **BLOCKED** on the two-viewer controls, context inspection and interruption checks. Offline acceptance remains **VERIFIED**.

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

## Owner session closeout

**VERIFIED** — The owner approved six attempts with zero automatic retries and a 4,230.144 VND maximum new exposure. The private authorization was issued at 23:37:27 UTC+07 on December 21 with an expiry of 00:07:27 UTC+07 on December 22. The approved run, daily and monthly caps were 8,685.576, 5,581.422 and 8,685.576 VND. Paid project association, prepaid credit, auto-reload, project cap, public rates and authenticated model metadata were checked at activation. [Session guide](LIVE_SESSION_GUIDE.md)

| Check | Result |
| --- | --- |
| Actual Gemini launcher and presentation | **VERIFIED** — The owner's terminal capture shows the `gemini` banner, Vietnamese input and six visible replies. All six turns join to a Gemini request and one acknowledged utterance. First and last dispatch started at 23:43:18 and 23:44:15 UTC+07. |
| Chronology, single-viewer attribution and context continuity | **VERIFIED** — All inputs and utterances belong to the default `local` viewer. The timeline alternates each message and its presented reply. Selected history grows from zero to eight items in chronological order. The sixth turn retained the preceding four exchanges and omitted the oldest exchange at the 3,000-token selection target. No name appears in the owner input, so the final reply cannot verify name recall. |
| Viewer switching and two-viewer isolation | **NOT RUN** — This session contains one viewer. The offline two-viewer evidence still applies. |
| Inspection | **VERIFIED** for `/cost`. The terminal showed 21 shared ledger rows, 8,685.576 VND of exposure and zero remaining attempts. Live `/status` and `/context` command output were **NOT RUN** in the supplied evidence. Private context traces were recorded for all six turns. |
| Interruption and runtime errors | **NOT RUN** for live `/interrupt` and live error recovery. **VERIFIED** — Six requests completed without a retry or a recorded runtime error. A memory proposal on turn three was rejected by admission policy while the reply was presented. No durable memories were added. State revision advanced from 0 to 6. |
| Shutdown and private records | **VERIFIED** — The launcher process had exited when checked. The database was readable and all six utterances were marked presented. The exact exit command and exit code are **UNVERIFIED**. |
| Shared ledger and holds | **VERIFIED** — The approval counter recorded six claims, with six matching request audits and reservations. The 15 original rows, including all four original holds, matched the prelaunch snapshot. No unrelated new reservation, pending row or overrun flag was found. |

The terminal capture is evidence for the observed surface. The private conversation store and joined request evidence verify saved speech, selected context, state changes, usage, latency and ledger exposure. Provider thinking and cache token counts were absent on all six replies and remain **UNVERIFIED**. No case from the held-out set was run.

## Live usage, latency and cost

| Turn | Reported input | Reported output | Selected history | Omitted items | First visible reply (s) | Completion (s) | Reported-token estimate (VND) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1,837 | 103 | 0 | 0 | 1.676 | 1.680 | 48.516 |
| 2 | 2,119 | 109 | 2 | 0 | 1.240 | 1.244 | 54.492 |
| 3 | 2,410 | 230 | 4 | 0 | 1.451 | 1.455 | 77.880 |
| 4 | 2,704 | 115 | 6 | 0 | 1.334 | 1.348 | 65.922 |
| 5 | 2,999 | 109 | 8 | 0 | 1.430 | 1.434 | 70.332 |
| 6 | 3,009 | 120 | 8 | 2 | 1.503 | 1.506 | 72.162 |
| **Total** | **15,078** | **786** | | | | | **389.304** |

**VERIFIED** — Median transport time to first structured chunk was 1.011 s. Median full transport was 1.412 s, median first visible reply was 1.440 s and median completion was 1.444 s. Completion ranged from 1.244 to 1.680 s. The six-turn sample describes this session.

**VERIFIED** — Each request reserved and settled at 705.024 VND with the `conservative_ceiling` basis. New reserved and settled exposure each totaled 4,230.144 VND across the same six requests. Pending exposure after exit was zero. Combined run and monthly exposure were 8,685.576 VND, and daily exposure was 5,581.422 VND. The terminal's 21 entries included the 15 earlier holds and settlements.

**ESTIMATED** — The reported input and output tokens price to USD 0.0064884, or 389.304 VND at the project's 60,000 VND/USD allowance. Per-turn estimates range from 48.516 to 77.880 VND. The calculation uses the full input rate and reported output and excludes unreported thinking. The provider's posted debit remains **UNVERIFIED**. [Gemini standard pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite)

## Phase 1.3 planning estimate

**Recommendation** — Plan up to six Phase 1.3 requests with a **1,100 VND usage allowance**, after the outstanding Phase 1.2 checks and fresh approval. Pricing the actual input counts with the full 768-token output and thinking allowance gives 148.266 to 169.362 VND per request and 962.604 VND over this session. Six requests at the observed maximum price to 1,016.172 VND, rounded up to 1,100 VND for planning. This assumes the same model, rates and comparable inputs. [Gemini standard pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite)

The shared 10,000 VND phase ceiling now leaves **1,314.424 VND** of headroom, enough for **one** 705.024 VND reservation if separately authorized within run, day and month caps. The six-request plan needs **4,230.144 VND** in gateway reservation capacity. The completed owner approval has zero attempts left. [Accounting audit](COST_ACCOUNTING_AUDIT.md) · [Monthly operating scenarios](MONTHLY_OPERATING_COST.md)

[Known issues](KNOWN_ISSUES.md) · [Private evaluation template](SESSION_EVALUATION_TEMPLATE.md) · [Product roadmap](../roadmap/ROADMAP_V2.md)
