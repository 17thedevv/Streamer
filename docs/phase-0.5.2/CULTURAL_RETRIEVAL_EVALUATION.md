# Offline cultural retrieval evaluation

Status: **MEASURED OFFLINE SOFTWARE**, no inference. The independent cultural development set has **107 frozen labeled queries**, stored separately from the existing 100 conversation scenarios and original 36 held-out cases: [retrieval_dev.jsonl](../../benchmarks/phase0523/retrieval_dev.jsonl), [manifest/hash](../../benchmarks/phase0523/manifest.json). “Independent” here means a distinct retrieval task/data artifact; labels were authored/reviewed by AI, not independent human gold.

Expected relevant IDs were assigned explicitly before the first retrieval run, not produced by the engine. The same labels/hash were retained during development fixes. Cases cover exact/alias/case/NFD/accent matching, contextual follow-up, multiple senses, overlaps, abbreviations, unknown terms, ordinary meanings, lifecycle exclusions and community filters. Additional security/context/cooldown/rollback behaviors are regression tests rather than artificially included as successful retrieval queries.

| Metric | Initial working draft | Final development result |
|---|---:|---:|
| Exact result-set accuracy | 101/107 (94.39%) | 107/107 (100%) |
| Record precision | 82/84 (97.62%) | 86/86 (100%) |
| Record recall | 82/86 (95.35%) | 86/86 (100%) |
| False-positive rate on negative queries | 1/21 (4.76%) | 0/21 (0%) |

There were four community-filter false negatives and two extraneous record hits initially (one on a negative query and one on a positive query). Fixes corrected reviewed scopes and added data-driven literal exclusions. Both measurements and the initial source snapshot are retained: [initial metrics](cultural-evidence/metrics-initial.json), [initial results](cultural-evidence/retrieval-results-initial.json), [initial seed](cultural-evidence/seed-before-corrections.jsonl). Final per-query outcomes: [retrieval-results.json](cultural-evidence/retrieval-results.json).

Final latency and context overhead are recorded exactly in [metrics.json](cultural-evidence/metrics.json). Lookup is measured with perf_counter, one local pass over 107 queries, including normalization/filtering/ranking; P95 is the sorted nearest-lower .95 index, not inference latency. Timings vary by host/cache/scheduler and are not production guarantees. Loading validates the dataset and builds the in-memory index; a fresh rebuild serializes byte-identically and records its SHA-256. No provider token-count call was made.

The sanitized V2 sample adds **118 estimated tokens** under a **200-token cultural budget**, while preserving mandatory D context. These are the existing heuristic estimates, not real tokenizer/billing measurements. In a tight/long context cultural items may be omitted entirely; omission is not a failure to preserve mandatory continuity.

**Important limitation:** perfect development results follow targeted fixes on this very development set. They do not establish out-of-sample precision, universal slang understanding, human factual correctness or improved conversational intelligence. Unknown senses, gym versus chat “rep”, creative metaphors, unlisted literal contexts, multiple occurrences of a homonym, unsupported spelling and culture/region variation can still fail. The engine returns reference candidates; it must not assert user intent from a match. Native human review and later separately authorized conversational A/B tests are required for quality claims.

Reproduce measured software checks with `python scripts/evaluate_culture.py`; do not regenerate or relabel the frozen query set to improve a score. New challenge cases should be versioned separately with review rationale. No original held-out evaluation occurred.
