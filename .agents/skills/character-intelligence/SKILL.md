---
name: character-intelligence
description: Diagnose generic assistant dialogue or tune LunarLive character identity, natural Vietnamese, register, pragmatic intent, emotional continuity, humor, cultural use, or simulated livestream grounding.
---

# Character intelligence

Use this skill when the defect or goal is something a viewer hears in speech
or notices across turns. Use `conversation-evaluation` for comparison design
and scoring, and `cognitive-engineering` if the expected context never arrives.

## Workflow

1. Start with the actual character entry point and a concrete development turn. [Nguyệt's profile](../../../configs/cognitive/nguyet.yaml) and [terminal configuration](../../../src/cognitive/nguyet.py) identify her voice, configured pragmatic guidance and attributed simulation frame. [Mây's opt-in profile](../../../configs/cognitive/may-v2.yaml) and the [reference benchmark prompts](../../../src/character/prompts.py) belong to other paths.
2. Compare the actual speech and preceding acknowledged turns with identity, worldview, pronouns, emotional state, viewer relationship and frame as compiled. Use the [assistant-style diagnosis](../../../docs/phase-0.5.2/ASSISTANT_STYLE_DIAGNOSIS.md) to check formulaic offers, repetitive questions, disproportionate reactions, weak callbacks and inactive treatments before attributing the defect to a profile or model. Treat stored topic, profile interests and model-visible intention as distinct inputs.
3. Use Vietnamese development contrasts that distinguish teasing from insult, venting from a request for advice, ambiguous slang from a literal reading, and a simulated host role from verified activity. Look for specific opinions, natural pronouns, proportionate warmth, contextual humor and appropriate silence. Read the [pragmatic contrasts](../../../docs/phase-0.5.2/PRAGMATIC_CONTRAST_SET.md) or [livestream grounding audit](../../../docs/phase-0.5.2/LIVESTREAM_GROUNDING_AUDIT.md) when relevant.
4. Inspect the [culture engine](../../../src/culture/engine.py) and [knowledge release](../../../knowledge/culture/current.json) when retrieval is involved. Check which launcher attaches the engine, whether the cue retrieved a record, and whether the compiler included it. Treat cultural meanings and [supplementary character notes](../../../knowledge/character/nguyet.json) as optional attributed data. Use [retrieval-engineering](../retrieval-engineering/SKILL.md) for search behavior and the [culture update guide](../../../docs/phase-0.5.2/CULTURAL_KNOWLEDGE_UPDATE_GUIDE.md) for corpus changes.
5. Isolate one supported hypothesis in a short development comparison. Prefer a targeted change tied to observed speech over adding prompt volume, rules or modules. Preserve personality and defaults during diagnosis. Keep scene claims grounded and relationship changes supported by prior interaction.

## Validate and complete

Use the [offline diagnostic preparer](../../../scripts/prepare_character_diagnosis.py)
with `--current-output` for a new fingerprint on the active checkout.
Use the historical checkout for the frozen experiment.
Check the relevant [pragmatics](../../../tests/test_pragmatics.py),
[culture](../../../tests/test_culture.py) or
[grounding](../../../tests/test_livestream_grounding.py) tests. Run AGENTS.md
checks after changes. Report the observable symptom, supporting turn or
synthetic reproduction, competing explanations and the smallest next comparison.
Use the [human rubric](../../../docs/phase-0.5.2/HUMAN_EVALUATION_RUBRIC.md)
for evidence of improved speech.
