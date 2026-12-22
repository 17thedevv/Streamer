# Nguyệt context token audit

**VERIFIED** — Gemini reported 15,078 input tokens across six authorized requests, averaging **2,513**. The private audit and conversation store reproduce the original selected IDs, omissions and selector estimates on every turn. Raw live HTTP bodies were unavailable. An offline reconstruction matches the current Gemini adapter's serialized request bytes on a synthetic fixture. [Owner session report](MVP_ACCEPTANCE.md) · [Evaluator](../../scripts/evaluate_context_optimization.py)

## Cost attribution

**ESTIMATED** — The full baseline wire body averages **3,038.83 weighted units** and **12,737.5 bytes** across the six reconstructed turns. Attribution allocates the repository estimator's additive character weights to JSON fragments, including string escaping. The context selector estimate uses its existing message envelope, rounding and fixed offsets. The full-wire measurement also covers the schema and JSON body framing. HTTP headers, credentials and URLs are outside this allocation.

| Component | Mean full-wire weight | Evidence |
| --- | ---: | --- |
| Runtime instructions | 551.75 | Policy and per-turn event/revision bindings in the system instruction |
| Identity, personality, style, interests, values and boundaries | 904.25 | Exact Nguyệt profile projection |
| Current self state | 24.25 | Emotion and revision |
| Pragmatic guidance | 223.25 | Full operator guidance |
| Livestream situation frame | 145.25 | Operator assumption, runtime facts and unknown physical details |
| Social context | 41.00 | Single viewer ID, display name and relationship |
| Retrieved memories | 0 | No admitted memory in this session |
| Cultural knowledge | 0 | No culture attachment in the current Nguyệt launcher |
| Conversation history | 537.33 | Grows from 0 to 945.75 units by turn six |
| Active intention | 14.21 | Default or explicit intention |
| Current viewer message | 67.38 | Attributed stimulus including viewer, thread, visibility and event ID |
| Structured output schema | 459.50 | Decision and proposal schema |
| Provider framing | 70.67 | Remaining JSON body structure and framing |
| **Total** | **3,038.83** | Individual rows are rounded |

| Turn | Provider input tokens | Baseline selector estimate | Full-wire body weight |
| ---: | ---: | ---: | ---: |
| 1 | 1,837 | 2,036 | 2,500.75 |
| 2 | 2,119 | 2,252 | 2,717.00 |
| 3 | 2,410 | 2,484 | 2,949.00 |
| 4 | 2,704 | 2,723 | 3,187.50 |
| 5 | 2,999 | 2,966 | 3,430.50 |
| 6 | 3,009 | 2,983 | 3,448.25 |

These estimates cannot recover the per-layer Gemini bill. Google documents that system instructions contribute to input. Exact framing and schema attribution for this model remain **UNVERIFIED**. No token-count calls were made. [Gemini token guide](https://aistudio.google.com/docs/tokens)

## Removable serialization and repeated content

- The runtime prose enumerates fields already defined in the output schema. The experimental prose delegates structural constraints to the schema and retains crisis handling, privacy, trust, protected authority, memory consent and exact state/stimulus binding.
- Baseline data serializes each object's JSON as a string inside context JSON and escapes it again inside transport JSON. The experiment uses typed nested values and retains the untrusted-data marker. History carries speaker, role, thread, visibility, presented text and completion. Timestamps, storage IDs and lineage remain in the local IR.
- The profile, pragmatic layer, frame and runtime repeat some style and grounding advice. The experiment retains the exact profile and operator frame. It shortens pragmatic text for simpler states. The psychological and conversational effects of wording changes still require matched review.
- Active intention and current self are small. Their values remain available. The social payload can omit an exactly duplicated viewer display name. Growing history dominates later differences.

Actual provider input reduction is **NOT RUN**. The full financial reservation remains in force. [Compression design](CONTEXT_COMPRESSION_DESIGN.md) · [Settlement policy](SETTLEMENT_POLICY.md)
