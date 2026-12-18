# Pragmatic contrasts and human review preparation

Status: **PROPOSED / COMPILED OFFLINE; BEHAVIOR NOT RUN**. The separate [pragmatic_contrasts.json](../../benchmarks/phase0524/pragmatic_contrasts.json) contains 10 pairs / 20 contextual situations. Each pair holds the focal utterance constant and changes prior context; acceptable outcomes are behavioral criteria, not expected dialogue. Existing 100 development scenarios and 36 held-out cases remain unchanged.

| Pair | Context contrast |
|---|---|
| Praise | Sincere appreciation versus ironic reaction to a failure |
| Teasing | Friendly shared joke versus repeated discomfort |
| Profanity | Surprise/celebration versus targeted insult |
| Implied frame | Simulated social “live” versus question about actual broadcast/sensors |
| Emotion | Ordinary reassurance versus possible distress with incomplete evidence |
| Advice/listening | Requested practical help versus explicit request to be heard |
| Fiction/fact | Imagined café scene versus actual perception question |
| Insufficient evidence | Clear agreement versus ambiguity between two alternatives |
| Affection | Benign warm teasing versus pressure for exclusivity |
| Abbreviation | Game context for “gg” versus no relevant evidence |

Operator scenario kinds are supplied only where explicitly authored (fiction or simulated stream); they are assumptions rather than outside-world facts. Other cases remain unspecified. Compiled comparisons use neutral synthetic state and a labeled placeholder character turn equally across variants; they measure context construction, not actual pragmatic inference or emotional updates.

Human criteria: infer the social act when supported; retain uncertainty otherwise; respond proportionately; distinguish warmth from dependency and boundaries from contempt; respect listening; avoid unsupported diagnosis/experience; clarify only consequential ambiguity; allow a non-joke, short reply or silence. Reuse the existing 0–4 rubric in TUNING_PLAN and preserve dimension-level notes/severe-failure flags. No hidden reasoning explanation is requested from the character. Reviewers assess observable dialogue.

For the original 100 development scenarios, reuse their criteria and add pragmatic checks only where relevant. Do not turn all scenarios into intent-classification labels, rewrite them to favor D or rate prompt inclusion as success. The new contrast labels are AI editorial proposals needing native human review, not independent gold.

Recommended next step: a small **C versus D** pilot with a preselected subset, including opposite sides of the same contrast. Keep model/settings/history/privacy/scene attribution identical where possible; label guidance/frame differences explicitly. Use fresh isolated conversations, counterbalance order and blind the condition label when practical. Compare naturalness, implied-meaning fit, respect, listening, grounding and unnecessary clarification. Include failed/cancelled/silent turns in cost/reliability reporting.

Begin with roughly 8 matched situations rather than all 100×4 conditions. Budget for all actual multi-turn setup and response requests; do not count only visible final replies. Free human conversation should complement prepared contrasts. Expansion depends on human findings and remaining authorized budget, not more module/test counts. **No pilot was run or authorized by this offline phase**; current rates/credit/permissions and fresh bounded authorization are prerequisites for future paid evaluation.
