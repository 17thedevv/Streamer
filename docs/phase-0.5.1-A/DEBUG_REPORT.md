# Live conversation debugging — Phase 0.5.1-A

Status: VERIFIED offline fixes; next real conversation NOT RUN. **No key read or paid inference in this debugging phase.** The modular monolith, Gemini adapter, SQLite and existing budget controller remain. All 36 held-out cases remain unevaluated and byte-unchanged.

## Conflict: what can and cannot be established

The exact branch of the owner's observed Conflict is **UNVERIFIED**. Only the generic exception type was printed. The recommended launch was ephemeral; no manual conversation DB/traces survived. The surviving cognitive SQLite is the nine-event smoke session and contains no failed manual turns. The paid ledger contains costs, but no old request/event/revision linkage. It is impossible to recover a model proposal or infer a revision mismatch from that cost alone.

Confirmed baseline defect: **a mismatched optional model state proposal aborts the whole otherwise valid conversational decision**. Loading `a942917` runtime source from Git and supplying valid speech plus a wrong revision/evidence reproduces `Conflict: Invalid proposal evidence/revision`, zero presented speech and unchanged revision. See [BASELINE_REPRO.json](BASELINE_REPRO.json). This explains one concrete route to the symptom, not proof it was the manual event's exact route.

The single worker and gateway lock serialize cognitive cycles. `submit/observe` journals messages without changing state revision; heartbeat schedules an event without mutating state. `pause/resume`, forget/reset and external Store mutation can advance revision while inference is awaiting; pause also cancels active inference. State update/candidate/speech intent share a synchronous SQLite transaction. No evidence supports claiming ordinary async message ingestion or two concurrent model cycles caused the reported error.

Fix: strict `validate` still detects a wrong revision/evidence. The runtime records `proposal_binding_mismatch`, expected/proposed revision and evidence-match boolean, removes only that optional proposal, revalidates speech and continues without another request. It never rebinds stale proposals or changes their evidence. A real local revision change still blocks the entire stale commit with `state_changed_during_inference`; its expected/current revision is recorded. Protected-field/schema failures remain rejected. These diagnostics now also survive ephemeral exit in the metrics-only budget audit.

## Terminal input/output

Confirmed code cause: `asyncio.to_thread(input)` leaves the terminal echoing an editable line while a background sink prints 32-character chunks to the same stdout without response delimiters. There was no redraw or output coordination.

Fix: async prompt_toolkit input, application-scoped `run_in_terminal`, coordinated notices through patch_stdout, and one labeled newline-terminated validated response per presentation. Input can still be submitted while inference is running; the existing bounded async queue/worker is retained. The runtime already buffers structured responses, so collecting the validated text into one terminal delivery does not remove provider streaming. The sink acknowledges only after its write/flush returns. A real pipe-input/PromptSession regression verifies an unsubmitted draft survives concurrent character output and remains pending until Enter. Native Windows interactive redraw still needs the next owner test; headless success does not qualify every terminal host.

## Accounting and autonomy

The displayed **13 requests / $0.0107568** exactly matches the persistent phase ledger. It was mislabeled as session accounting. Nine earlier smoke calls cost $0.0086252; four subsequent calls cost **$0.0021316**, individually $0.0003906, $0.0005799, $0.0005494 and $0.0006117. All 13 are settled with `reported_usage_estimated_price`; no pending/full-ceiling entries. They include requests that may never produce visible speech (wait, validation failure, interruption or suppression). These remain usage-based estimates, not invoice-confirmed charges.

[REQUEST_RECONCILIATION.json](REQUEST_RECONCILIATION.json) enumerates every row. Trigger/purpose/model/tokens are recoverable for the nine smoke calls. For calls 10–13, those historical fields were not recorded; they are explicitly UNVERIFIED rather than invented from cost. Reviewed code has no automatic retry path. Whether any of the four manual calls were idle is UNVERIFIED. Default autonomy is false. One of the nine known smoke calls was intentional idle continuation.

Confirmed policy weakness: when enabled, the old idle scheduler could call again every idle interval, even after silence, and before any viewer existed. It is now bounded to **one idle attempt per new viewer message**, requires an active participant, and skips stale queued idle work when a new message is pending. Default remains off. This is a local scheduling limit, not an inference-based quality decision.

Fix: each new dispatch gets an audit record joined to its reservation, including model/provider, trigger, origin, purpose, variant, attempt=1/no retry, start time, token usage, reserved/reconciled cost and basis, parsing/cancellation status, runtime validation code, context counts and expression outcome/timing. No dialogue, API key, viewer ID or raw prompt is stored in that audit. Unknown/failure/cancel liabilities remain conserved by the existing ledger; it is never reset. `/cost` and exit now separate session deltas from cumulative phase totals. `/requests` inspects recent audit entries. Old ledger rows are left intact, without fabricated backfills.

## Compiled context and character grounding

The saved real ninth-smoke IR and the baseline compiler reconstruct the dispatched message structure; its digest/layers are in [CONTEXT_INSPECTION.json](CONTEXT_INSPECTION.json). Exact manual prompts are unavailable. Identity/personality were in trusted system context. The profile already said natural 1–3 sentences and no support-chat manner, but it was terse. Its interests explicitly included low-sugar cocoa and light rain, with no verified physical world state. The runtime contract prohibited invented memories/human life generally, but did not explicitly distinguish a preference from a current physical activity. Saved speech is fed back as conversation, which can reinforce an invented scene. These are confirmed prompt affordances; causal attribution of every generic manual reply remains UNVERIFIED.

Fix: the contract gives positive conversational guidance (peer conversation, opinions/disagreement, context-appropriate humor) and discourages routine service offers, unsolicited advice and formulaic follow-up questions. It states that profile interests are not ongoing activities, runtime has no verified senses/body/physical scene, and imagined scenes must be marked as imagined. Previous character speech is not world-state evidence. The existing profile fingerprint is preserved; no fake world state or hardcoded answer is added. The current stimulus compiles last, after chronological history, and current event evidence is explicitly quoted in the contract. State authority still comes from local checks. This improves instructions only; no claim that arbitrary fictional-experience hallucinations are now impossible.

## Verification and next test

**105 tests passed**; workspace validator passed. New tests reproduce bad optional binding, preserve a real concurrent-change conflict, bound idle inference, preserve partially typed terminal input and inspect the actual compiled contract/order. Existing async ingestion, cancellation, privacy, atomic rollback and budget tests still pass. Failure/cancellation tests also check durable audit cost/status. The existing idle-silence regression was updated to establish a participant first, matching the intentional new no-participant/no-inference policy.

No new real-model quality or latency test was run. Manual Conflict's exact historical cause and calls 10–13's missing metadata remain unresolved evidence gaps. Next run records branch diagnostics and request accounting even with ephemeral conversation. Audit DB is local/ignored; it keeps operational metrics after conversation deletion. Native terminal behavior and prompt improvements need human verification.

Next owner test, from `D:\Project-17\LunarLive`:

```powershell
python -m pip install -e .
python -m src.cognitive.chat --ephemeral
```

The command is for the owner's next explicitly authorized test; it was **not executed for inference** here. It reuses the same phase ledger and requires unexpired verified authorization. Do not change verification flags, refresh evidence expiry or buy credit without verification. Leave autonomy off initially. Type a second message while a reply is generating; it should remain editable/queued and not merge into Mây's labeled reply. Use `/cost` for session versus phase totals and `/requests` for per-request diagnostics. Test `/interrupt`, then a normal message. Opt into `/autonomy on` only if desired; after one idle attempt, further idle periods should cause no request until another viewer message.

Current historical allowance using the prior conservative 60,000 VND/USD factor: 645.408 VND used, 4,354.592 VND of the 5,000 VND authorization remaining, before any later owner usage. This is local calculated liability, not a current credit-balance measurement. Real model/personality validation and exact posted credit remain outside this offline debugging result.
