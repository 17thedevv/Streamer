---
name: retrieval-engineering
description: Develop or evaluate LunarLive local retrieval, including embedding models, query construction, lexical and semantic ranking, vector indexing, and attributed memory or knowledge in Dynamic Context.
---

# Retrieval engineering

1. Reproduce the affected query through Nguyệt's [local retrieval modes](../../../docs/retrieval/INTEGRATION_GUIDE.md). Inspect [query and eligibility](../../../src/retrieval/sources.py) before changing [ranking](../../../src/retrieval/search.py). Keep grounded lexical retrieval as the comparison, and measure abstention as well as recall.
2. Keep record ownership, consent, source provenance and scope authoritative before searching. Use the existing [index and lifecycle](../../../docs/retrieval/RETRIEVAL_ARCHITECTURE.md) for memory changes, model upgrades, and recovery. Route questions about admission or forget semantics to `memory-engineering`.
3. Keep the selected model's query and passage formatting, pooling, and normalization together with the fingerprint. Measure CPU inference, working set, and the scoped search path before widening the deployment. Check each domain's eligibility and token budget independently. Route compiler and authority-layer changes to `cognitive-engineering`.
4. Follow the [evaluation](../../../docs/retrieval/RETRIEVAL_EVALUATION.md) for synthetic Vietnamese cases, local scale, and the sealed split. Freeze judgments before tuning, preserve the conversational holdout, and keep real viewer data and installed assets out of Git. Use a separate conversational comparison for claims about speech.
