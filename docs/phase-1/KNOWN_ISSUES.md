# Nguyệt MVP issues and evaluation questions

## Concrete defects verified offline

| Issue at `9ee109e` | Evidence and disposition |
| --- | --- |
| A later queued message could precede an earlier same-viewer stimulus in the earlier prompt. | **VERIFIED, fixed** — Input was journaled on receipt while the context compiler read all available same-viewer history. The Nguyệt worker now journals each terminal message when it starts that turn. The regression queues two inputs before processing and checks both contexts. Pending input is discarded on exit. |
| `/status` mixed a selected viewer's label with a different viewer's context statistics. | **VERIFIED, fixed** — Immediately after `/say binh` while An remained selected, the statistics came from Bình's turn. `/status` now labels both viewers, and `/context` exposes selection and omission metadata. |
| A message beyond the event schema's length limit could close the launcher. | **VERIFIED, fixed** — Input validation now reports the length rejection and continues in interactive mode. A script with invalid input exits nonzero. |
| Expiry was checked before the durable claim and was not rechecked after reservation. | **VERIFIED, fixed** — The claim checks expiry after acquiring its ledger lock. The MVP provider checks again before starting transport. A reservation already created when expiry intervenes remains in the ledger. |
| State changes or a partial/failed attempt could not be correlated reliably with the compiled context and request. | **VERIFIED, fixed** — A private turn trace now links the event to context item IDs, before/after state and request ID when assigned. Existing utterances and request audits hold presentation and transport evidence. |

## Verified limits of the current terminal

- **VERIFIED** — The terminal displays a complete validated response at once. `/interrupt` targets the active response, and queued turns remain eligible until exit. Cancellation after dispatch can incur charges. A fast response may finish before the command arrives.
- **VERIFIED** — The terminal simulates private viewers on one operator console. The prompt partitions dialogue, social context and memory by viewer. The character's bounded emotion, intention and revision remain shared. Review whether cross-viewer carryover feels appropriate during owner testing.
- **VERIFIED** — The SQLite conversation store is designed for one launcher per directory. On reopening, incomplete utterances are marked interrupted and only acknowledged text enters the conversation history. Each persistent session file holds private dialogue. The paid ledger is shared even when conversation storage is ephemeral.
- **VERIFIED** — Context estimates and the request-size guard operate offline. The launcher kept the full reservation for all six live turns despite lower reported token usage. The provider omitted thinking and cache counts, and the posted debit remains **UNVERIFIED**. [Live cost comparison](MVP_ACCEPTANCE.md#live-usage-latency-and-cost)

## Conversational quality hypotheses

| Question | What to record privately | Evidence status |
| --- | --- | --- |
| Does Nguyệt sound like an informal Vietnamese livestream host? | Verbatim speech, address terms, any unnecessary service phrasing or repetitive questions, and the owner's reaction. | **UNVERIFIED** in this launcher |
| Does she return to a viewer's topic naturally after a switch? | Selected history and omissions, which detail the response used and any wrong attribution. Check software routing separately from the model's interpretation. | **UNVERIFIED** in this launcher |
| Is silence, tone or initiative appropriate for each turn? | Stimulus, decision, visible delivery and owner preference. Capture the strongest example before proposing prompt or decoding changes. | **UNVERIFIED** in this launcher |
| Does response timing support an easy terminal exchange? | Compare observed transport and presentation times with the owner's experience, including empty or cancelled turns if observed. | **VERIFIED** latency for six completed live replies. Owner timing judgement is **UNVERIFIED**. |

The owner previously found thread continuity acceptable in a dedicated three-turn pilot and identified response quality as future work. Mock replies provide software evidence. [Prior continuity and single-turn pilots](../phase-0.5.2/NGUYET_CONTINUITY.md)
