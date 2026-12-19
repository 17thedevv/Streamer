# Spoken expression audit

Status: **VERIFIED** instruction inspection; model tendencies and improvement **UNVERIFIED**.
No personality edits, added prohibitions, scripted speech or response rewriting.

Sources: frozen `configs/cognitive/may-v2.yaml`, `configs/pragmatics/enhanced.yaml`,
`src/cognitive/context.py` CONTRACT, `src/cognitive/contracts.py` Decision and
`src/cognitive/runtime.py`. Owner reviews establish dissatisfaction, not its cause.

| Concern | Existing instructions / runtime | Remaining diagnostic question |
| --- | --- | --- |
| Generic assistant greetings | V2 says respond to the shared thought/feeling, no repeated self-introduction or service invitation; CONTRACT calls for peer conversation | An empty session has little immediate conversational direction. Does explicit host context change the greeting? |
| Excessive politeness / help offers | V2 explicitly discourages elaborate politeness and offering service; CONTRACT discourages template advice/assistance | Unwanted service habits may persist despite these instructions; no new tendency measurement was run. |
| Repeated follow-up questions | V2 permits a comment, continuation or silence; guidance says no obligatory question each turn | Single greetings cannot establish repetition. Review subsequent turns and question frequency descriptively. |
| Over-explanation | V2 allows contextual length, short/incomplete spoken phrases; no mechanical sentence count | JSON correctness and speech length limits do not judge pacing, directness or whether a line works aloud. |
| AI disclaimers | Identity and CONTRACT explicitly say AI without human experience; V2 limits disclaimers to relevant factual contexts | Repeated AI/sensory restrictions may prime disclaimers; this is a hypothesis, not justification to remove truthfulness. |
| Forced sarcasm | V2 permits small situational humor and explicitly rejects compulsory jokes or attacking vulnerability; guidance distinguishes teasing/hostility | Humor should fit this message; absence of a joke is not a defect. |
| Vietnamese pronouns | V2 defaults mình/cậu and requires consistent adjustments when warranted | Fit to the owner's desired hosting voice remains a human judgment. Do not infer age, intimacy or switch pronouns to manufacture attitude. |
| Livestream delivery | V2 already allows ordinary conversational Vietnamese; prior B lacked a host/remote-chat/segment frame | Missing situational grounding is confirmed; its effect on delivery is not. Do not fabricate a room, audience response or physical routine to sound like a host. |

The current profile supports reactions, ordinary conversation, disagreement with reasons,
humor and emotional discussion without demanding all of them every turn. Its interests
are topics, not evidence of current activities. "Host" is an operator-assumed social role,
not permission to claim watching rain, drinking cocoa or hearing unseen viewers.

The structured Decision contract stays identical across L0/L1/L2. Runtime buffers and
validates complete JSON before delivering speech. Transport JSON TTFT and first usable
spoken sentence therefore need separate timing in a future live trial. No model capability
or speech-only-format comparison is mixed into this experiment.

## Human review protocol — NOT RUN

Show complete character speech anonymously in randomized order before disclosing
conditions. Keep mappings local/private. Record the owner's own words first; leave scores
and preferences unset until explicitly provided. No AI judge and no automatic human scores.
The earlier reviews remain blind; no labels here map to those responses.

Ask reviewers to assess natural spoken Vietnamese, host/remote-chat appropriateness,
recognizable personality, response length, spontaneous relevance, emotional continuity,
independent views, topic transitions, repetition and appropriate silence. Check privacy
and invented experience separately. For a listen/wait action show that action as silence,
not an invented line. A short empathetic response may be better than a clever one.

Behavioral criteria in the new development scenarios are directions for observation,
not exact expected answers or keyword scores. No 9/10 claim, causal success claim or
livestream feasibility claim is supported by this offline phase.
