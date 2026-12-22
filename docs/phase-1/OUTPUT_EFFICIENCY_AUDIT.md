# Structured output efficiency

**VERIFIED** — Gemini reported **786 candidate output tokens** for six owner replies, with 103–230 per response and a mean of 131. The private store keeps rendered speech, selected state and outcome traces. It does not retain the raw streamed JSON for these turns. Thinking counters were absent. Exact billed speech, state, memory and JSON portions are **UNVERIFIED**. [Owner evidence](MVP_ACCEPTANCE.md#live-usage-latency-and-cost) · [Gemini response fields](https://aistudio.google.com/api-reference/generate-content#Response)

| Owner turn | Provider candidate output tokens | Estimated speech-only weight |
| ---: | ---: | ---: |
| 1 | 103 | 2.75 |
| 2 | 109 | 9.50 |
| 3 | 230 | 18.75 |
| 4 | 115 | 18.25 |
| 5 | 109 | 14.75 |
| 6 | 120 | 24.50 |

The right column measures escaped speech characters with the offline estimator's additive weights. Subtracting it from provider usage cannot yield the JSON bill. State revisions advanced on all six turns. The longest candidate, turn three, also logged a rejected memory candidate. This suggests structured metadata is worth investigating. The raw decision and thought counts are needed to apportion the difference.

## Compact response and schema experiments

| Synthetic decision | Speech weight | JSON and metadata weight with defaults | Total with defaults | Total omitting defaults |
| --- | ---: | ---: | ---: | ---: |
| Speech | 18.00 | 17.00 | 35.00 | 25.50 |
| Same speech and state proposal | 18.00 | 34.50 | 52.50 | 42.75 |
| Same speech, state and memory proposal | 18.00 | 82.50 | 100.50 | 68.75 |
| Listen | 0.00 | 17.25 | 17.25 | 4.75 |

**VERIFIED offline** — Omitting default-only fields can round-trip to the identical strict Decision, including a state proposal's explicit revision/evidence and the memory's guarded consent semantics. A separate schema projection strips title and default annotations while retaining properties, required fields, enums, ranges, array limits and extra-field rejection. The schema footprint in the request drops from **459.50** to **331.25** weighted units in that fixture.

**NOT RUN** — How Gemini would actually emit valid shorter JSON under a lean schema, whether it would omit defaults, and whether schema annotations influence reliability. No savings from this experiment are credited in the commercial model. There is no new speech-length restriction, new output contract in production, decoder change or generation setting change. A future test should keep the speech task intact and measure candidate tokens, accepted state proposals, valid memory candidates and malformed decisions separately. [Regression fixture](../../tests/test_context_optimization.py)
