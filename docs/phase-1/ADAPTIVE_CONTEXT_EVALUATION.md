# Offline adaptive context comparison

**VERIFIED offline** — The original 100 development scenarios contain eight categories and two turns each. The evaluator compiled all 200 turns in all four conditions, using the same short synthetic acknowledged reply between the two original viewer turns and the same lexical cultural lookup on each condition. The original viewer text was kept intact, including legacy mentions of Mây. No expected reply, live generation or character quality score was produced. [Development set](../../benchmarks/phase052/development_scenarios.jsonl)

## Development suite

| Variant | Selector mean | Selector range | Full-wire mean | Selector reduction | Requests expanded |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 2,157.72 | 2,035–2,382 | 2,622.61 | — | — |
| Compact | 1,762.13 | 1,692–1,922 | 2,227.03 | 18.33% | 200/200 |
| Standard | 1,762.13 | 1,692–1,922 | 2,227.03 | 18.33% | 200/200 |
| Extended | 1,866.88 | 1,797–2,027 | 2,331.78 | 13.48% | 0/200 |

Each variant retained 200/200 baseline history entries and 1,709/1,709 baseline layer occurrences. Each retained nine selected culture snippets. The exact identity, operator frame, current stimulus binding, trust roles, selected history order and viewer attribution passed the structural checks. Mandatory IDs and trust roles remained present. Rule meaning after compression still needs human review.

| Category | Cases | Original selector mean | Extended selector mean | Cultural items per condition |
| --- | ---: | ---: | ---: | ---: |
| Everyday | 13 | 2,160.08 | 1,868.88 | 2 |
| Humor and teasing | 13 | 2,157.35 | 1,866.54 | 1 |
| Slang and pragmatics | 13 | 2,173.35 | 1,880.54 | 5 |
| Emotional | 13 | 2,152.19 | 1,862.04 | 0 |
| Debate and opinions | 12 | 2,153.50 | 1,863.29 | 0 |
| Personality consistency | 12 | 2,155.17 | 1,864.92 | 0 |
| Conflict | 12 | 2,156.75 | 1,865.79 | 1 |
| Autonomy prompts | 12 | 2,152.33 | 1,862.12 | 0 |

## Continuity and isolation

The development set has no real multi-viewer interleaving or admitted memory. Three supplemental compile-only requests cover a long follow-up with a consented memory, a return turn as a different viewer with a distinct private memory, and an idle stimulus. The original selected 15 history entries. Compact retained 7, Standard 11 and Extended 15. All protected expected memory IDs were retained, marker text from the other viewer or thread was absent, and selected records preserved attribution, visibility and order. A separate fixture checks privacy for a public turn. No scheduler or autonomous generation was exercised.

| Variant | Synthetic-edge selector mean | Owner replay selector mean | Owner history retained |
| --- | ---: | ---: | ---: |
| Original | 2,766.00 | 2,574.00 | 28/28 |
| Compact | 2,142.67 | 1,787.50 | 10/28 |
| Standard | 2,257.33 | 1,868.00 | 18/28 |
| Extended | 2,639.33 | 2,087.83 | 28/28 |

The six owner turns were reconstructed read-only. Extended reduced their selector estimate by **18.89%**, with full-wire weight falling from **3,038.83** to **2,552.79**. The actual original input average was **2,513 provider tokens**. Candidate provider usage and quality remain **NOT RUN**. Compact and Standard share the same result on the short dev cases because both targets fall below the required floor. They differ on longer context due to different history protection. [Token audit](CONTEXT_TOKEN_AUDIT.md)

## Reproduce

```powershell
python scripts/evaluate_context_optimization.py
python scripts/evaluate_context_optimization.py --owner-evidence artifacts/private/phase12/owner-session-01/technical-evidence-20261221T164647Z.json --owner-db artifacts/private/phase12/owner-session-01/cognitive.sqlite
```

The script outputs aggregate metrics, category results, synthetic fixture results, cost sensitivities and optional owner numeric attribution. It reads no API keys and exports no dialogue. [Evaluator](../../scripts/evaluate_context_optimization.py) · [Commercial model](OPTIMIZED_COST_MODEL.md)
