# Remaining Phase 1.2 live technical acceptance

**VERIFIED offline.** The original owner run verified six replies to one default viewer and cost/ledger integrity in the historical launcher. Live verification of the current accounting changes and outstanding two-viewer controls is **NOT RUN**. [MVP closeout](MVP_ACCEPTANCE.md) · [Accounting acceptance](ACCOUNTING_ACCEPTANCE.md)

| Check | Offline evidence | Evidence still needed live |
| --- | --- | --- |
| `/viewer` and `/say` | Existing rehearsal and regression exercise a selected viewer and one-off switch. | Present replies to both viewers. Capture the active and selected labels during the one-off switch, and compare with the request's viewer ID. |
| Chronology and isolation | Synthetic context checks keep turn order, attribution and viewer scope. | Return to the first viewer and verify selected history is their earlier exchange, in order, with the second viewer's private detail excluded. |
| `/status` and `/context` | Tests cover status attribution and context entries, omissions and estimates. | Capture the terminal commands on the two-viewer provider path. Compare with the joined request's context evidence. |
| `/interrupt` | Controlled in-flight fixture shows cancellation, no retry and full hold. | Observe cancellation of an actual in-flight request before its speech is presented. A reply that wins the race leaves this check **NOT RUN**. |
| `/cost` and financial integrity | Old live run exhausted six durable attempts. The new cost categories, expiry, overrun and restart handling are verified in fixtures. | Verify current cost output, claim/reservation counts, preserved prior holds and new provider evidence. The check must account for cancelled and unverified liabilities. |
| Clean shutdown and recovery | Fixture verifies `/exit`, cancelled work and reopened private records. Prior live DB remained readable after process exit. | Capture the actual exit and code. Reopen the conversation store read-only or restart the same approved launcher without sending text, and verify persisted rows, remaining attempts and no replay. |

## Scope B · Up to four attempts in 20 minutes

1. After the Scope A report and owner feedback, refresh billing and ledger checks and wait for explicit Scope B authorization. Start the original launcher with the Scope B command and a private persistent directory. Before sending text, capture the Gemini banner, `/status` and `/cost`. Select viewer An with `/viewer an`. [Scope B launch](LIVE_AUTHORIZATION_PROPOSAL.md#scopes-b-and-c)
2. Attempt 1 gives An a distinct fictional topic or detail. Wait for the response, then inspect `/context`.
3. Attempt 2 uses `/say binh <message>` with a different private detail. Verify the reply is attributed to Bình while An remains selected. Inspect `/status` and `/context` and compare with An's previous selection.
4. Attempt 3 is an ordinary follow-up from the selected An. Check earlier An evidence is present and Bình's is absent in the same-viewer context. Inspect `/cost` and record the timeline.
5. Attempt 4 is the upper allowance for a deliberate interrupt. Stage the input to send `/interrupt` as soon as the request is in flight. Record whether cancellation reached the active request or the response had already completed. Capture the durable reservation and attempt count after the outcome. If the attempt misses the interrupt window, keep it recorded and stop.
6. Use `/exit` and record the exit code. Inspect the existing private conversation and ledger using read-only tools. Command-only checks and reopening require no paid attempt. Do not fabricate a provider error or add attempts to force coverage.

Stop on wrong-viewer context or presentation, unexpected provider or storage errors, expiry, budget exhaustion, integrity anomalies or the approved attempt limit. Save the terminal capture, viewer scopes, exact selected/omitted counter evidence, audit outcomes and ledger snapshot privately. Full Phase 1.2 acceptance stays open until the outstanding live checks are evidenced. [Proposal B](LIVE_AUTHORIZATION_PROPOSAL.md) · [Evidence sheet](SESSION_EVALUATION_TEMPLATE.md)

## Rehearsal now

```powershell
python -m src.cognitive.nguyet --ephemeral --script configs/cognitive/nguyet-demo.txt
```

The offline rehearsal was rerun with zero API requests and zero reservations. Use it to learn the command sequence. It supplies no live provider evidence.

The [integrated local rehearsal](../engineering/MARATHON_STATUS.md) separately
exercises persistent memory, mock public routing, pause/resume and playback.
For the approved Scope B or C launch, use the default text path and the existing
scope procedure. Local presets, simulated public mode, culture, voice and
idle autonomy are available only in mock mode.
