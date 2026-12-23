---
name: livestream-engineering
description: Prepare future LunarLive Vietnamese TTS, voice identity, streaming audio, emotional delivery, interruption, avatars, OBS, chat, audience attention, moderation, or session reliability.
---

# Livestream engineering

Use this skill for voice and broadcast readiness or a separately scoped
integration milestone. Check [AGENTS.md](../../../AGENTS.md) and the
[Voice and Livestream Runtime phases](../../../docs/roadmap/ROADMAP_V2.md) first.
Current work within the phase boundary uses design, synthetic rehearsal and
acceptance preparation.

## Workflow

1. Verify the current baseline in the [Nguyệt terminal](../../../src/cognitive/nguyet.py), [grounding design](../../../docs/phase-0.5.2/LIVESTREAM_CONTEXT_DESIGN.md), [known issues](../../../docs/phase-1/KNOWN_ISSUES.md) and [simulator](../../../src/simulation/engine.py). The terminal has viewer routing, an attributed simulated frame and validated text presentation with interruption. The simulator validates scheduling with synthetic events. Vietnamese TTS, streamed audio, avatar/OBS control, real platform chat and production moderation are planned.
2. For voice, preserve validated speech, pronunciation and Vietnamese register. Prepare representative short and long lines for tone, pacing, pauses, names and emotional transitions. Define time from turn to first audible audio, continuity, full duration, interruption to silence and stale audio suppression. Plan playback acknowledgment with a turn ID so interrupted audio contributes only the portion delivered. Use `inference-budget` for the [TTS allocation](../../../docs/phase-1/UPDATED_OPERATING_BUDGET.md#tts-and-operational-reserve) and future provider spend.
3. For a future broadcast, map chat identity, thread, visibility and platform events into the existing event boundary. Rehearse competing viewers, shared versus private context, fair attention, appropriate silence, moderation routing and operator override. Specify avatar and OBS cues at the presentation boundary and validate that cancellation stops stale cues and responses.
4. Model long-session reliability with bounded queues, disconnects, duplicate events, backpressure, clean shutdown and recovery. Separate transport, validation and first presentation measurements. Avoid feeding unvalidated text or private material to a public output.

## Validate and complete

Use the [mock terminal rehearsal](../../../configs/cognitive/nguyet-demo.txt),
[grounding regressions](../../../tests/test_livestream_grounding.py) and
[simulator tests](../../../tests/test_runner_evaluation_simulation.py) as
applicable, plus AGENTS.md checks after edits. Deliver the current capability
inventory, proposed interface, failure cases, measurable acceptance and open
owner gates. Actual speech quality, audio timing, broadcast compatibility and
continuous live operation require measurement after scope approval.
