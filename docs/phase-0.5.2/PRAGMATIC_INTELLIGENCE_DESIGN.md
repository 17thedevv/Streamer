# Pragmatic guidance — Phase 0.5.2.4

Status: **IMPLEMENTED / VERIFIED offline wiring; conversational benefit UNVERIFIED**. Baseline `a8c4b1d` was independently verified with 147 tests and workspace validation. Final suite: 156 tests. No live credentials were read, no paid request was dispatched and no model, generation configuration, original/V2 profile or cultural record was changed.

The new [enhanced.yaml](../../configs/pragmatics/enhanced.yaml) is an independently selectable operator-owned guidance variant. Default remains the existing runtime contract, with no new pragmatic/frame layers. It is not a new agent, classifier, emotional simulator or mandatory model request. [PragmaticGuidance/SituationFrame](../../src/cognitive/pragmatics.py) define small strict configurations; [context.build](../../src/cognitive/context.py) collects them only when enabled; [Runtime](../../src/cognitive/runtime.py) uses the same single Gateway decision request.

Guidance asks the model to consider conversational/social/affective evidence, plausible implications, sincere/ironic praise, teasing versus targeted hostility, casual profanity versus abuse and listening versus advice. It calls for proportionate responses, clarification only when consequential, independent views without confrontation and no forced joke/question/advice. Cultural matches are evidence, not intent labels. It requests the existing Decision, not explanations of hidden reasoning. No private chain-of-thought field, logging channel, rewrite or extra inference was added.

The file contains 730 characters of semantic guidance, not scripted responses. Combined guidance and framing add **321–324 estimated mandatory tokens** in the prepared contrasts. It is opt-in, not a large unconditional addition. It can reduce optional history capacity at a fixed total target, so the existing estimate/overflow/omission diagnostics remain essential. If enabled required context cannot fit, it fails explicitly before dispatch.

## Situational framing

The enabled variant adds a compact `situational_frame` as **data**, separately from trusted guidance. Code supplies the facts that this runtime handles text, has no physical sensors and has not verified an external broadcast. It does not assert a real location or activity. Operator scenarios are labeled assumptions, with kind unspecified/simulated_livestream/fictional and an optional bounded description. Physical location/activity remain unknown. Existing history carries conversational claims, while cultural references remain in their own untrusted layer.

The frame cannot accept caller-supplied sensor/broadcast facts, arbitrary protected fields or identifier-like descriptions. This is attribution, not world simulation or automatic interpretation of a viewer's intent. An explicit fictional scenario can be supplied by an operator; an ordinary utterance's implied frame still needs interpretation in the same model call. The character may join a social/imagined frame without claiming physical experience. Actual language adherence remains a human-evaluation question.

## Narrow contextual correction

Audit/reproduction found that a current ambiguous abbreviation such as “gg” lacked retrieval cues even when eligible prior viewer context explicitly mentioned a game. The cultural engine now permits a bounded prior-context window to support cues **for a term matched in the current message**. It does not retrieve every term in old history. The earlier explicit-referent path remains. Runtime supplies only eligible same-viewer/thread/visibility history. This common correction applies equally to C/D, preserving the comparison's shared retrieval behavior; it is not a new definitive intent rule or corpus change.

No other selector or compression change was justified by the short fixtures. The existing mandatory D continuity and recent-record priorities remain common to A/B/C/D. Culture stays optional with its own 200-token default/300 cap; creative suggestions retain serious/listening guards and cooldown. State/memory proposals still pass the existing schema, evidence, revision, privacy and consent checks. A protected-state attempt under enhanced guidance is rejected with one request and no rewrite.

Run a free software check with:

```powershell
python -m src.cognitive.lab --character configs/cognitive/may-v2.yaml --ephemeral --pragmatics configs/pragmatics/enhanced.yaml --scene simulated_livestream
```

Omit `--pragmatics` to retain the original guidance. `--scene`/description require the opt-in guidance and cannot make simulation an external fact. A/B experiments should use separate ephemeral sessions or isolated conversation DBs; guidance is not silently folded into character identity/fingerprint. The phase stops after offline acceptance. The next useful step is a small, separately authorized human A/B pilot, not more offline modules as a proxy for conversational quality.
