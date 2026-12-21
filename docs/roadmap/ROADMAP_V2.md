# LunarLive product roadmap V2

Nguyệt's first product milestone is an owner-operated text livestream simulation in the terminal. The current decision is **VERIFIED offline** and **BLOCKED** for paid execution pending fresh approval. Prior development runs established that Gemini could participate in a short conversation through evaluation runners. The interactive Gemini launcher and owner acceptance are **NOT RUN**.

## Current repository state

| Milestone | Evidence |
| --- | --- |
| Research and benchmark foundation | **VERIFIED** — Provider and cost research, mock benchmarks and headless simulation are in the repository. The manifest covers 216 benchmark cases, including 36 frozen held-out cases. [Research and usage](../../README.md) |
| Local cognitive runtime | **VERIFIED offline** — Persistent state, consent-scoped memory, context selection, viewer routing, presentation acknowledgement, cancellation and budget controls are exercised by regression tests. [Architecture milestones](../architecture/IMPLEMENTATION_ROADMAP.md) |
| Character and livestream preparation | **VERIFIED offline** — Nguyệt uses the V2 personality, pragmatic guidance and simulated setting. The historical pilots measured continuity and sampled three single-turn development cases. Owner review identified conversational quality as later work. [Prior evidence](../phase-0.5.2/NGUYET_CONTINUITY.md) |
| Phase 1.2 terminal MVP | **VERIFIED offline** — Launch, storage, chronological presentation, two-viewer isolation, attribution, inspection, cancellation, shutdown and recovery have offline checks. The shared ledger and provider prerequisites were checked separately. [Acceptance evidence](../phase-1/MVP_ACCEPTANCE.md) |

## Release gates in order

1. **Accept the existing Gemini MVP.** Obtain fresh bounded approval, run the actual launcher with the owner and preserve the session privately. Close the gate only after the owner can switch viewers, inspect context/cost, interrupt and exit safely. Record observations that remain pending. [Session guide](../phase-1/LIVE_SESSION_GUIDE.md)
2. **Resolve observed product defects.** Reproduce blockers in development fixtures, then verify the narrow fix with offline regressions. Use a fresh approval for any paid rerun. Order fixes by effect on operator control, viewer isolation, continuity and evidence integrity. [Issue log](../phase-1/KNOWN_ISSUES.md)
3. **Evaluate conversation quality.** After product acceptance, use owner-selected development conversations to diagnose naturalness, continuity, tone and pacing. Keep Nguyệt's accepted profile and settings as a reference. Test one evidence-backed change at a time after explicit approval, using a shared human-review rubric and matched settings. Reserve the 36 held-out cases for a separately authorized frozen final evaluation.
4. **Decide next product surface.** Use repeat owner sessions, measured latency and reconciled costs to decide whether a separate media or platform phase is warranted. TTS, avatar, OBS, production UI, payments and livestream integrations are deferred until the owner authorizes a new scope. Paid spend defaults to zero for every new run.
