# LunarLive product roadmap V2

Nguyệt's first product milestone is an owner-operated text livestream simulation in the terminal. Offline acceptance and the single-viewer Gemini path are **VERIFIED**. The owner completed six live turns. Full live technical acceptance is **BLOCKED** on two-viewer routing, context inspection and interruption checks. [Technical acceptance report](../phase-1/MVP_ACCEPTANCE.md)

## Current repository state

| Milestone | Evidence |
| --- | --- |
| Research and benchmark foundation | **VERIFIED** — Provider and cost research, mock benchmarks and headless simulation are in the repository. The manifest covers 216 benchmark cases, including 36 frozen held-out cases. [Research and usage](../../README.md) |
| Local cognitive runtime | **VERIFIED offline** — Persistent state, consent-scoped memory, context selection, viewer routing, presentation acknowledgement, cancellation and budget controls are exercised by regression tests. [Architecture milestones](../architecture/IMPLEMENTATION_ROADMAP.md) |
| Character and livestream preparation | **VERIFIED offline** — Nguyệt uses the V2 personality, pragmatic guidance and simulated setting. The historical pilots measured continuity and sampled three single-turn development cases. Owner review identified conversational quality as later work. [Prior evidence](../phase-0.5.2/NGUYET_CONTINUITY.md) |
| Phase 1.2 terminal MVP | **VERIFIED offline** and **VERIFIED live** for the single-viewer Gemini path — The owner session confirmed startup, persistence, chronological presentation, single-viewer attribution and cost inspection. Two-viewer isolation, cancellation and recovery also have offline checks. [Acceptance evidence](../phase-1/MVP_ACCEPTANCE.md) |

## Release gates in order

1. **Complete Gemini MVP acceptance.** Use fresh bounded approval to verify `/viewer`, `/say`, two-viewer isolation, `/status`, `/context` and live interruption. Preserve the six-turn owner session as the baseline for startup, persistence, chronology, timing and cost. [Session guide](../phase-1/LIVE_SESSION_GUIDE.md)
2. **Review accounting and resolve observed product defects.** Review the Phase 1.2.1 evidence before changing financial behavior. Reproduce blockers in development fixtures and verify fixes with offline regressions. Use a fresh approval for any paid rerun. [Cost accounting audit](../phase-1/COST_ACCOUNTING_AUDIT.md) · [Issue log](../phase-1/KNOWN_ISSUES.md)
3. **Evaluate conversation quality.** After product acceptance, use owner-selected development conversations to diagnose naturalness, continuity, tone and pacing. Plan up to six Phase 1.3 requests at a 1,100 VND usage allowance based on the owner session. The current phase headroom supports one further reservation under separately authorized caps. Keep Nguyệt's accepted profile and settings as a reference, and reserve the 36 held-out cases for a separately authorized frozen final evaluation. [Cost basis and capacity](../phase-1/MVP_ACCEPTANCE.md#phase-13-planning-estimate)
4. **Decide next product surface.** Use repeat owner sessions, measured latency and reconciled costs to decide whether a separate media or platform phase is warranted. TTS, avatar, OBS, production UI, payments and livestream integrations are deferred until the owner authorizes a new scope. Paid spend defaults to zero for every new run.
