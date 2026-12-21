# Nguyệt owner session evaluation

Copy this blank template into the ignored private session directory. Keep exact speech and detailed evidence there. Share aggregated results after the owner reviews the record.

## Session record

| Field | Entry |
| --- | --- |
| Date and timezone, operator, review date | |
| Git commit and working tree status | |
| Approval ID, approval reference and expiry | |
| Model, profile, context target, input/output bounds and thinking level | |
| Conversation directory and launcher arguments | |
| Paid project, key match and model preflight evidence reference | |
| Credit, cap and auto-reload evidence reference | |
| Approved attempts, per-attempt reserve, run/day/month caps | |
| Ledger before/after, including old holds, pending, settled and flags | |
| Requests attempted, dispatched, blocked, cancelled and completed | |
| Provider billing evidence and posted debit status | |
| Held-out cases used | 0 |
| Session evidence status | NOT RUN |

## Per-turn record

Duplicate this section for each attempted message, including failures. Use the event ID to locate private turn data and the request ID to correlate transport and ledger evidence. Use **UNVERIFIED** for missing provider metadata and **NOT RUN** for checks without an observed opportunity.

| Field | Observation |
| --- | --- |
| Turn order, UTC timestamp, selected viewer, actual sender, event ID | |
| Owner's exact input and intent | |
| Request ID, attempt number, model, decision/action and outcome | |
| Actual acknowledged Nguyệt speech verbatim, or silent/interrupted status | |
| Context IDs and selected layers in order, omissions and reasons, estimated input tokens | |
| Relevant history detail retained and other-viewer content absent | |
| Transport first structured chunk, full transport, first presented and completion in seconds | |
| Provider usage for input, output, thinking and cached tokens, with missing fields marked | |
| Reserved USD/VND and settled amount/basis, including any retained ceiling | |
| State before and after, revision, emotion, intention and topic, memory changes if observed | |
| Owner reaction and exact wording supporting the reaction | |
| Software defect, quality observation or undecided | |

## Acceptance decision

| Check | Status and evidence reference |
| --- | --- |
| Actual Gemini launcher and Vietnamese terminal input/output | NOT RUN |
| Same-viewer follow-up and chronological presentation | NOT RUN |
| Two-viewer switching, one-off routing and isolation | NOT RUN |
| `/status`, `/context` and `/cost` | NOT RUN |
| Interrupt while active and continuation after interruption | NOT RUN |
| Safe exit and private records readable after shutdown | NOT RUN |
| Error observed and safely handled, if applicable | NOT RUN |
| Request limits, expiry, exposure and preserved holds | NOT RUN |

**Owner decision** — Leave pending or record accepted, repeat needed, or blocked, with the specific evidence supporting the decision.

**Software defects** — Record observed behavior, expected behavior, minimal reproduction, frequency and private evidence reference.

**Conversation observations** — Record a verbatim example, the owner's preference, an alternative explanation and a development-only follow-up. Keep proposed character changes pending explicit approval.
