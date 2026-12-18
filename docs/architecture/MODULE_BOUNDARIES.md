# Module ownership

| Logical responsibility | Owner | Allowed mutations |
|---|---|---|
| Self Model | contracts.Profile / State | Operator config; validated enum/narrow state proposals only |
| Memory System | Store.propose_memory/admit/retrieve | Same-inference candidates; local ordinary consent or operator admission with evidence |
| Social Model | Store.viewers / relationship | Stable ID and redacted display name; explicit operator summary |
| Conversation Model | Events, timeline, utterances, dependencies and queue | Stable speakers and chronological acknowledged text; transitive owner lineage |
| Autonomy Engine | Runtime.heartbeat / cycle | Enqueue opt-in idle intention, cooldown and repetition choice |
| Dynamic Context | context.py + estimation.py | Semantic projection, injectable estimate, recent selection and chronological compiler |
| Cultural reference | src/culture + knowledge/culture | Read-only runtime lookup of reviewed public releases; explicit maintainer-only publication, no personal-memory writes |
| Cognitive Runtime | runtime.py | Single worker; mutation coordination and cancellation |
| Inference Gateway | gateway.py | Exclusive dispatch, ceiling reservation and settlement |
| Decision/State Validator | contracts + Runtime.validate | Schema, authority, evidence, domain and revision checks |
| Expression Runtime | Runtime.cycle + sink | Generated candidate and acknowledged presentation separately |
| Persistence | store.py | SQLite transactions, retention and recovery |
| Budget | src/budget + gateway | Durable run/day/month liabilities, no credit purchase |
| Observability | Store.trace + context inspector + budget reports | Bounded traces without raw system prompts in traces |
| Terminal Lab | lab.py | Operator commands, event submission, private/local inspection |

Only the worker executes cognitive cycles. External code should submit events,
not call cycle concurrently. SQLite and asyncio mutation boundaries are designed
for one lab process per character database, not concurrent independent runtimes.
Do not launch multiple lab processes against one character file. The budget ledger
still serializes reservations across connections through its existing transactions.
