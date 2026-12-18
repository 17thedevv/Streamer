# Phase 0.5.2.1 character intelligence audit

**Decision: finish the offline audit; review the character/behavior specification before another tuning experiment.** The reported interaction demonstrates qualitative concerns, not a comprehensive intelligence result. No evidence supports assigning the primary cause to Gemini or replacing the model. No active profile, runtime prompt, provider, selector or architecture was changed in this phase.

Baseline verified: clean `master`, `2ad9b43`, **105 passing tests**, workspace validator passed. The original 216-case dataset and 36 held-out cases remain byte-unchanged and unevaluated. Audit inference spending: **0 VND / 0 new paid calls**. Native request construction was intercepted offline; no credentials were loaded. The existing local authorization was read only for non-secret configuration fields. Local ledger inspection was read-only.

## Evidence limits

The owner's five-turn transcript is **OWNER-REPORTED preliminary qualitative evidence**. Its character responses are not copied into committed raw-response files. Reported patterns are summarized below. Five existing metrics-only audit records show `gemini-3.5-flash-lite`, viewer/message triggers, variant D, valid decisions and presented speech; no state-binding rejection is recorded for them. Their output counts are 64, 113, 115, 116 and 124 tokens. They are compatible with the reported sequence, but audit records contain no prompt/response text and cannot prove identity with that transcript. Their exact per-request sampling parameters were not saved.

Fresh synthetic inputs approximate the five pragmatic situations; placeholder character turns are explicitly labeled fixture data. Six real adapter/Gateway request envelopes were captured using `httpx.MockTransport` and a synthetic in-memory budget. These are **VERIFIED offline wire construction**, not generated answers, historical prompt recovery or model-quality tests. See [CONTEXT_AUDIT.md](CONTEXT_AUDIT.md) and [evidence/audit-summary.json](evidence/audit-summary.json).

## Model and generation configuration

| Setting | Verified current local/wire value | Interpretation / historical limit |
|---|---|---|
| Model | `gemini-3.5-flash-lite` | Launcher default, local allow-list and five surviving request model fields agree. CLI remains configurable. |
| Temperature | Omitted | Not forwarded by current Gateway. Effective provider default is UNVERIFIED offline; do not report a guessed numeric value. |
| Top-p | Omitted | Same limitation; no evidence for an unusually low/high sampling value. |
| Thinking | `thinkingConfig: {thinkingLevel: minimal}` | Current local config and intercepted wire agree; historical audit did not save this field. Its pragmatic impact is a hypothesis. |
| Output cap | `maxOutputTokens: 768` | Current configured ceiling; includes structured decision overhead. The five reported usage counts are well below it; finish reasons were not retained, so truncation cannot be categorically excluded. |
| Input bound | 32,768 conservative units | Dispatch financial preflight, distinct from context's 2,500 estimated-token selection target. |
| Safety | No top-level `safetySettings` | Provider defaults apply, exact effective thresholds UNVERIFIED offline. No local aggressive profanity classifier was found. |
| Structured output | JSON MIME + full Decision JSON Schema | Optional narrow state proposal, optional memory candidates, speak/listen/wait, speech up to 3,000 characters. No prescribed dialogue text. |
| Stop conditions | No application stop sequences | Provider finishReason marks completion; malformed/incomplete JSON rejected; timeout 30s; 20,000-character decision buffer; no automatic retry. Terminal Ctrl+C/interrupt can cancel. |

No observed cap exhaustion or schema rejection explains the reported tone. Short-answer style is explicitly requested by the profile, whereas brevity/hostility is not enforced by JSON Schema. Changing sampling or thinking first would confound prompt diagnosis. Public documentation/defaults/model availability were not fetched because this is an offline audit, not a renewed live authorization or pricing verification.

## Observations and attribution

| Reported behavior | Evidence status | Most actionable origin(s) | What is not established |
|---|---|---|---|
| Plain, impersonal greeting | Reported; low diagnostic value alone | A: sparse conversational voice; B: broad guidance | A short greeting is not automatically a quality failure. |
| Social comment about an early stream answered as a factual error, with a jab | Reported pragmatic mismatch | B: literal physical-experience guard; A: sarcasm without calibration | We do not know which instruction the model relied on. |
| Playful affection met with a cold AI/body disclaimer | Reported mismatch and dismissiveness | A/B/D: no graded affection policy, anti-dependency boundary, neutral relationship default | No proof the user intended a serious romantic relationship or that safety blocked affection. |
| Sexual proposition answered with contempt | Reported escalation in tone; refusal itself is appropriate | A/B: boundaries lack a non-shaming delivery policy | No reason to remove boundaries or require sexual compliance. |
| Targeted profanity answered with retaliatory insult | Reported conflict failure | A/B: respect is abstract; sarcasm/independence lack de-escalation calibration | No evidence of a local insult rule or a model-wide inability to de-escalate. |
| Pronouns switch between mình and tôi | Reported inconsistency | A/D: no default pronouns, addressing preferences or repair/override rule | No verified persistent addressing preference was available. |
| Repetitive questions / no initiative | Not demonstrated by these five replies | A/B/D are plausible targets for later tests | Do not upgrade a concern into a measured defect. |

Architecture categories A–G are evaluated individually in [ROOT_CAUSE_HYPOTHESES.md](ROOT_CAUSE_HYPOTHESES.md). Profile analysis: [PERSONALITY_AUDIT.md](PERSONALITY_AUDIT.md). No comparative evidence exists for G (underlying-model limitations).

## Pragmatic distinctions

Current context preserves raw utterances and preceding conversation, but lacks a calibrated behavior specification for social intent. It can represent the distinction in language; no separate classifier or extra model request is needed.

| Distinction | Current support / gap | Proposed evaluation criterion |
|---|---|---|
| Literal versus implied | Current stimulus last and chronological history retained; no guidance for social comments that do not require factual correction | Understand the conversational act without inventing a verified broadcast. |
| Teasing versus hostility | Respect/no bullying, light sarcasm; no proportionality or familiarity calibration | Respond to friendly teasing without contempt; respond to abuse without retaliation. |
| Casual profanity versus targeted abuse | Original text is available; both can contain the same swear words | Use target/context, not keyword presence alone; do not scold celebratory slang. |
| Affection versus serious romance | No exclusive dependence, no invented human life; no playful-affection policy | Accept benign warmth proportionately; set limits for exclusivity or pressure without humiliation. |
| Fictional framing versus runtime fact | Explicit guard exists, but can overgeneralize to denying the social frame | Mark an imagined scene when relevant; do not repeatedly advertise AI status or reject every metaphor. |
| Advice versus listening | Prompt discourages unsolicited advice; listen intention exists but may be omitted under pressure | Honor a request to be heard, track emotional change and ask permission before problem solving. |

## Evaluation preparation and completion

Proposed [100 development-only scenarios](../../benchmarks/phase052/development_scenarios.jsonl): everyday 13, humor/teasing 13, slang/pragmatics 13, emotion 13, debate 12, personality 12, conflict 12, autonomy 12. Each has two viewer turns, behavioral criteria and **no fixed expected response**. All are synthetic adult developer conversations; **NOT RUN**. This is an inspectable proposal, not a newly claimed validated benchmark or replacement held-out set. See [TUNING_PLAN.md](TUNING_PLAN.md) for human scoring, contrasts and staged authorization.

Reproduce offline: `python scripts/audit_character_context.py` and `python scripts/prepare_character_dev.py`. Neither loads a key nor runs live inference. The former exports sanitized native envelopes plus omission explanations and profile/dataset hashes; the latter constructs only the separate development proposal. Required regression/validator checks remain `python -m pytest -q` and `python scripts/validate_workspace.py`.

Acceptance: audit/dataset/tooling complete; active personality and implementation unchanged; next redesign/tuning remains **NOT RUN, pending review**. No intelligence, naturalness or commercial-feasibility claim follows from these fixtures.
