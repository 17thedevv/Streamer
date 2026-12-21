# Nguyệt and conversation continuity

**VERIFIED offline.** Nguyệt uses the V2 personality in her [own profile](../../configs/cognitive/nguyet.yaml).
The local launcher uses existing pragmatic guidance and an operator-supplied simulated livestream frame.
The terminal, compiled identity and presented history all use Nguyệt's name. The frozen Mây profiles
and L0/L1/L2 evidence remain reproducible.

```powershell
python -m src.cognitive.nguyet --ephemeral
```

The launcher defaults to mock inference. Remove `--ephemeral` to persist Nguyệt's private local
conversation in `artifacts/private/cognitive/nguyet`. See the [MVP usage](NGUYET_MVP.md).

## Three-turn replay

The [regression](../../tests/test_nguyet.py) reuses the development case `live-continuity` and simulates
two acknowledged character responses followed by a listen action. At the historical 2,500 estimated
input-token target, selection omitted a history entry by the third turn. At Nguyệt's 3,000 target,
the third request retained both prior viewer messages and both prior character responses in sequence.
The third viewer message remained the current stimulus. A private message from a different viewer
stayed out of the prompt.

The 500-token increase applies to local context selection for Nguyệt. Longer histories can still
be trimmed. The replay verifies data flow, presentation and privacy.

## Live continuity pilot

**VERIFIED:** after the owner raised the phase ceiling to 10,000 VND, Gemini 3.5 Flash-Lite completed
the prepared three-turn development conversation with zero retries. The third request kept all four
available history items, including the first viewer message. Exact request preflight returned 1,859,
2,177 and 2,501 input tokens. The request capped output plus thinking at 768 tokens. The measured
whole-response presentation times in the local collector were 1.56, 1.68 and 1.40 seconds.

Ledger exposure increased by 463.266 VND to 4,009.284 VND using the reviewed allowance, with all four
previous holds preserved. The exact posted debit is **UNVERIFIED**. The owner found that the
conversation kept its thread. Three turns in one dialogue cannot establish P95 latency or a conversational quality score. The private
operator records retain actual prompts, usage and speech for review.

## Single-turn pilot

**VERIFIED:** `live-tease`, `live-emotion` and `live-disagree` ran once each, in separate private
sessions, with zero retries. Ledger exposure increased by 446.148 VND to 4,455.432 VND. The owner
found the response quality still needed work and chose to prioritize finishing the MVP. Scores
remain unset and the transcripts stay in the private evaluation directory.

Further scenarios require a separate bounded run. All 36 held-out cases are reserved for the frozen
final evaluation.
