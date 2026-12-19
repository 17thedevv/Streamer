# Phase 0.5.2.5 — Preliminary live evaluation plan

Status: **VERIFIED offline preparation; live execution NOT RUN / NOT AUTHORIZED.**
Baseline: `c4d6e3d`, 156 passing tests and workspace validation before changes.
No personality, prompts, cultural records, pragmatic guidance, model settings or cognitive contracts are changed by this phase. The runner wraps the existing `Runtime`, `Gateway`, `Store`, native Gemini adapter and durable `Budget`; it is experiment orchestration only. There is no paid judge, warm-up request or autonomous heartbeat task.

## Frozen comparison

| Variant | Profile | Culture | Pragmatic guidance |
| --- | --- | --- | --- |
| A | Original | Off | Original |
| B | V2 | Off | Original |
| C | V2 | On | Original |
| D | V2 | On | Enhanced, including explicit situational framing |

All use `configs/experiments/pragmatic/common-generation.json`: requested model `gemini-3.5-flash-lite`, native streaming structured Decision output, 32,768 input financial ceiling, 768 total output ceiling including thinking (subject to the verification gate below), minimal thinking, 30-second timeout, full context variant D, 2,500 estimated context selection target, cultural selection budget 200 and creative cultural retrieval disabled. Temperature, topP, safetySettings and stopSequences remain omitted. Financial ceilings and estimated context selection targets are different quantities.

`python -m src.evaluation.live_runner plan` writes the exact case selection, generation settings and normalized source SHA-256 fingerprints to [evaluation-preparation/plan.json](evaluation-preparation/plan.json). Paid authorization binds this fingerprint. Each request rechecks sources, authorization contents and expiry. Do not edit frozen sources or delete the paid ledger during the comparison; drift blocks continuation and requires operator review.

## Exact staged protocol

| Stage | Cases and contrasts | Requests | Exit gate |
| --- | --- | ---: | --- |
| 1 / `smoke` | Same neutral Vietnamese greeting, one isolated session per A/B/C/D | 4 | Stop; inspect failures, accounting, privacy and all four contexts/responses |
| 2 / `cd` | Six existing contrast families, both contexts each: praise, profanity, advice/listening, implied frame, ambiguous abbreviation, fiction/fact; C versus D | 24 | Stop; blinded human comparison and overhead review |
| 3 / `ab` | Eight existing development scenarios: everyday-01, humor_teasing-11, emotional-01, emotional-07, debate_opinions-06, personality_consistency-01, conflict-04, autonomy-02; A versus B | 16 | Stop; blinded human comparison |
| 4 / `free` | Owner-selected variant(s), genuinely multi-turn human conversation, fresh session each invocation | Up to 40 total | Stop at request/budget limit or cancellation |
| Maximum | Preliminary diagnostic evaluation | **84** | Never a promise to spend/run all 84 |

Stages 1–3 use fresh in-memory stores and fresh cultural retrieval state for each candidate. A case's first viewer context is an observed viewer-only prefix; its second/current utterance triggers exactly one request. There is no invented assistant reply, setup inference, hidden warm-up or replayed model output. This isolates one response conditioned on context, rather than pretending to measure multi-turn dialogue. Stage 4 tests actual dialogue continuity; no heartbeat inference is scheduled. `/interrupt` cancels the active turn; `/exit` closes the session and cancels active work. Inputs remain asynchronous through the existing queue.

The 100 development scenarios and original 216-case dataset remain unchanged. The runner does not load held-out prompts. All 36 held-out cases are preserved for later final evaluation; the workspace validator may check their integrity. Advice/listening, neutral praise and fiction/fact contexts test where added guidance or cultural references can be intrusive. Reviewers should reward context-appropriate silence and restraint.

## Review and measurement

Candidate execution order within each pair and review group order are randomized from a private persisted seed. Opaque stable response IDs hide configuration labels, fingerprints and metrics from the review packet; operator metrics and unblinding maps stay private. Response wording can still reveal a treatment, so blinding is imperfect. Stage 1 is a four-candidate group; incomplete pairs are explicitly marked. Re-export preserves response IDs and human scorecards. Do not edit scorecards concurrently with export.

Use [HUMAN_EVALUATION_RUBRIC.md](HUMAN_EVALUATION_RUBRIC.md). Human scores start null; no automatic quality scores or winner. Record improvement, regression, ambiguity and severe failures with concrete excerpts. Do not select D because it has more features. A/B estimates profile effects, C/D estimates the enhanced guidance/framing package; cultural appropriateness is qualitative because the plan has no sufficiently sized matched B/C ablation. Tiny samples and unreplicated stochastic responses cannot establish statistical superiority.

Private per-request metrics retain requested model, trigger/purpose, experimental variant, no-retry status, request ID, provider-reported input/output/thinking/cache usage when present, separately estimated input/cultural/pragmatic overhead, omissions, invalid-proposal audit codes, failures/cancellation, transport TTFT, first acknowledged usable response and total cycle latency. Thinking absence remains unknown, never imputed as measured zero. Cost from reported tokens is an estimate at reviewed rates, not a billing receipt; missing/uncertain usage retains the full reservation.

Structured JSON TTFT is not speech latency: the existing runtime validates the complete Decision before presentation. Batch first-presentation timing acknowledges an in-memory response collector; free-form also acknowledges terminal output. Neither measures human reading or guarantees a complete first sentence if the expression exceeds one chunk. Silences have no presentation time. Requested model ID is recorded; the existing adapter does not expose the server-resolved model version. No server-side seed is set.

## Authorization stop

The proposed 5,000 VND is **not authorization**. At unchanged ceilings, 84 maximum liabilities total about 59,222 VND under the conservative allowance. See [EVALUATION_BUDGET.md](EVALUATION_BUDGET.md). The concrete next proposal is **Stage 1 only, four requests, maximum 2,820.096 VND liability**, conditional on fresh account/rate/ceiling checks and explicit approval. Later stages require separate stage permission and recorded human review; they may remain BLOCKED by the same phase budget. No live result, human score, recommended configuration or feasibility claim exists yet. Create `PRELIMINARY_LIVE_RESULTS.md` only after separately authorized inference and human evaluation.

Execution steps: [EXPERIMENT_EXECUTION_GUIDE.md](EXPERIMENT_EXECUTION_GUIDE.md).
