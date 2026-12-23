---
name: memory-engineering
description: Implement or diagnose LunarLive working and persistent viewer memory, retrieval, episodic or semantic recall, social continuity, consolidation, provenance, consent, or deletion.
---

# Memory engineering

Use this skill for memory admission, retrieval, storage and deletion. Start with
[Store](../../../src/cognitive/store.py), [memory policy code](../../../src/cognitive/memory.py),
[contracts](../../../src/cognitive/contracts.py) and the
[security and privacy contract](../../../docs/architecture/SECURITY_PRIVACY.md).

## Current implementation

- Working context uses recent observed turns and acknowledged speech. Bounded candidates are cleared on restart and excluded from retrieval.
- Local SQLite persists eligible evidence-bound memories. Episodic, semantic, social and prospective records share the same store. Retrieval filters by owner, consent, confidence and visibility, then ranks by due status, lexical overlap, importance and time. Social context also reads operator-managed relationship summaries. Nguyệt's local launcher exposes `/remember`, `/memory` and `/forget` for private consented preferences and viewer deletion. Check the target launcher's actual commands before adding an operator workflow.
- Nguyệt can `/correct` a quoted preference using newer evidence from the selected viewer. A correction retires old source events and potentially derived speech. The optional grounded retrieval uses direct anchors and recent same-scope viewer text for explicit callbacks. Use the [development replay](../../../scripts/evaluate_deep_memory.py) to measure irrelevant retrieval independently from visibility violations.
- Opt-in Nguyệt retrieval derives local vectors only from eligible records. Use [retrieval-engineering](../retrieval-engineering/SKILL.md) for search or index changes, and test invalidation through the source transaction. Automatic long-horizon consolidation and production identity resolution are future capabilities. Verify continuity by reopening the local store with the same viewer ID.

## Workflow

1. Specify who may admit, read, correct and delete the fact, its source event and claim status, and the expected behavior across restart, viewer switch, scope change and missing evidence.
2. Follow the existing admission boundary. Same-inference model proposals are optional and must quote the complete eligible preference in the local consent clause. Check unrelated consent phrases and truncated quotes as negative cases. Operator admission also requires ownership, evidence and permission. Keep generated speech and model inference out of durable factual recall. Surface uncertainty or missing recall when evidence is absent.
3. Preserve private/public visibility, stable viewer identity and thread attribution for conversation. Remember that memory retrieval itself is viewer-scoped. Carry source and owner lineage through derived records so forget invalidates dependent speech, summaries, traces, queued work and cached context. If authorized consolidation is required, preserve evidence, consent and deletion reachability through the derived records.

## Validate and complete

Use synthetic viewer IDs in in-memory and temporary persistent stores. Prove
admission, restart and recall, refusal without consent, viewer and visibility
isolation, deletion after pruning and absence of stale derived context.
Exercise the affected launcher using the
[foundation](../../../tests/test_cognitive_foundation.py) and
[privacy and lifecycle regressions](../../../tests/test_cognitive_review.py),
then run AGENTS.md checks. Report implemented recall separately from any
unverified extraction quality or long-term behavior. Application deletion
provides logical removal and invalidation within the local store.
