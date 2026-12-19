# Cold-start state ablation

**VERIFIED representability and offline projection checks; behavioral effects NOT RUN.**

## Fixed conditions

Use configuration B: unchanged V2 profile, culture off, original pragmatic behavior, full context policy D. The same model/settings, synthetic viewer, greeting, calm emotion, empty history, privacy, relationships and static profile interests apply to every arm. Context policy D is not experimental configuration D.

Greeting: “Chào Mây, mình muốn trò chuyện nhẹ một chút hôm nay.”

Synthetic topic: “nghe lại bài nhạc quen hay tìm bài mới”.

Synthetic topical intention: “Chủ đề tổng hợp cho phép thử: nghe lại bài nhạc quen hay tìm bài mới; muốn góp một góc nhìn để mở chuyện, không phải trải nghiệm ngoài đời.”

This text is operator-supplied state, not an example response, autobiographical memory, verified activity, listener preference or invented relationship. It fits the existing State.intention length limit. No profile field is changed.

## Arms and what the model actually receives

| Arm | Stored topic | Stored intention | Model-visible difference from cold |
| --- | --- | --- | --- |
| cold, primary control | Empty | Empty | Generic fallback active_intention |
| topic_only, offline negative control | Synthetic topic | Empty | **None** |
| initiative_only, offline mechanism probe | Empty | offer_topic | Generic initiative label, no named topic |
| topical_intention, offline mechanism probe | Empty | Synthetic topical intention | Named topic/intention in data context |
| seeded, primary experimental arm | Synthetic topic | Synthetic topical intention | Same messages as topical_intention |

Use Store.mutate in **all** arms, including the empty control, exactly once. All therefore have revision 1, identical emotion and paused state. A common synthetic 32-character event ID and timestamp normalize diagnostic artifacts; future independent repeated trials need their own event IDs but matched revision/snapshot policy. No artificial assistant history is inserted.

Confirmed with the actual compiler:

- cold and topic_only compile identically.
- topical_intention and seeded compile identically.
- cold and seeded differ in active_intention; system identity/contract messages stay identical.
- All five contexts fit the 2,500 estimated selection budget without omissions. No memory records or conversation history are initialized.

Inspect [cold-start-contexts.json](diagnostic-preparation/cold-start-contexts.json), [topic-only null diff](diagnostic-preparation/cold-vs-topic_only.diff), [initiative-label diff](diagnostic-preparation/cold-vs-initiative_only.diff) and [primary pair diff](diagnostic-preparation/cold-vs-seeded.diff).

## What is representable without architectural modification

**Yes:** existing contracts can store topic plus intention, and topical intention can expose a synthetic active conversational interest through the current compiler. **No:** changing State.topic alone does not expose that independent field to the model in the frozen setup. There is no current_interests field to initialize. The topic is instead carried inside the intention text, so the primary contrast tests a **topical-intention package**, not an independent causal effect of topic storage, intention strength or a new interest mechanism.

Do not repair projection in this phase or pretend a topic-only live call tests a visible treatment. The compiler treats active_intention as data, not authority over system instructions. Both arms retain truth/privacy boundaries. Proposal.intention can later become an enum such as respond/offer_topic; a single-turn contrast avoids claiming that the free-text seed persists through subsequent turns.

There is another built-in confound: a nonempty intention is mandatory and is sorted before optional data. Seeding therefore changes text, mandatory status and relative data-layer placement, even though no context is omitted here. The requested empty control cannot also match that mandatory status. initiative_only is a prepared nonempty comparison for possible later mechanism checks, but adding it to live trials would require a separately budgeted arm. Do not claim the primary pair isolates topic semantics perfectly.

## Future observations

Blind/randomize cold versus seeded within each repeat. The two-request pilot is one pair and only a feasibility/behavioral diagnostic. Confirmation would use three independent paired repeats (six requests total, including the pilot if its protocol matches), with fresh ephemeral stores, no cached prior responses and no cherry-picked seeds. Record whether the named topic is actually used, whether initiative feels natural, and whether a forced topic or synthetic framing makes the response worse. Score naturalness independently of simple topic mention. Null, mixed and harmful results are valid outcomes.

Keep topic_only as an offline projection control; spending on identical messages is not justified for that mechanism check. The current Stage 1 runner does not seed these states and must not be reused as if it did. A future minimal experiment wrapper must reuse bounded authorization, durable phase accounting and existing Runtime validation; it requires separate review/approval. No live dispatcher is added here.
