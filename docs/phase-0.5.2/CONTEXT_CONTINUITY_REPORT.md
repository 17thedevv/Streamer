# Context continuity remediation

Status: **VERIFIED offline**. Code: [context.py](../../src/cognitive/context.py), `build/compile_messages`; [runtime.py](../../src/cognitive/runtime.py), `cycle`; tests: [test_character_v2.py](../../tests/test_character_v2.py).

## Reproduction and root cause

The evidence tool loads `context.py` directly from audit checkpoint `2fac2a9`, seeds 24 long synthetic exchanges, sets emotion to trầm lắng, intention to listen and a source-linked private social summary, then compiles variant D. It independently reproduces the audit: history outranks optional self/intention/social, which are all omitted at 2500 estimated tokens. No real conversation or held-out case was used.

The same original-profile fixture with the remediated selector retains all three. [summary.json](v2-evidence/summary.json) contains before/after inclusion and omission records. The unchanged original profile isolates the selector change; V2 is also measured separately.

## Purpose-aware minimum retention

For complete conversational variant **D**, including internal idle continuation, these layers are selected before optional competition:

| Required layer | Minimum semantic content |
|---|---|
| Runtime contract | Authority, grounding, consent/privacy/safety and current decision revision/evidence |
| Core identity | Complete configured identity, personality, style, interests, values and boundaries |
| Current stimulus | Event ID, origin, viewer/thread, visibility and current text |
| Current self | Current emotion and revision, without serialized state/DB bookkeeping |
| Active intention | Present intention, verbatim as untrusted dynamic data; empty fallback is optional |
| Social context | Current viewer ID/name and privacy-filtered relationship summary with source lineage |

The summary is already bounded by Store's 500-character admission limit. It is not silently summarized, cut mid-fact or promoted to trusted system instructions. Private summaries remain excluded from public contexts. Different viewers keep their own social records; no new affinity score or automatic relationship inference was added.

`minimum_required_tokens` reports the actual compiled-message estimate of the required set. If it exceeds the target, **ContextOverflow includes required/target estimates and layer names**, before Gateway dispatch or budget reservation. Required context is never silently dropped. This can explicitly reject very long stimuli or a target too small for V2; the right response is to review the target/content, not evade privacy or spending bounds.

After the minimum, remaining capacity selects eligible memory, recent/relevant chronological conversation, optional empty-intention fallback and optional cultural reference snippets. Existing lexical/consent/visibility memory filtering and source dependencies are retained. This is semantic projection plus budgeted selection, not a second inference or a fabricated learned summary. Included/omitted inspection stays available. Reduced A/B/C context variants remain deliberate diagnostic ablations; they do not promise D's full cognitive minimum. Profile A/B experiments use **D for both**.

## Financial and error-path integrity

A newly important pre-dispatch overflow exposed an audit-attribution risk: the Gateway could still hold the previous request ID and usage when context construction failed. A worker exception could then mark the preceding request failed. `cycle` now clears the previous per-attempt diagnostics before building context. A regression first presents a mock response, then forces overflow and confirms no second dispatch, unchanged first audit record and no stale usage. The underlying ledger, ceilings, reconciliation and provider adapter were not changed.

Store profile fingerprints remain intact, including rejection of V2 against an original-profile DB. Existing privacy, memory, deletion, interruption, audit and budget regressions continue passing. Mandatory social source lineage remains available for derived-content deletion; cultural reference data cannot become a personal fact merely by entering context.

## Limits

- Estimates are heuristic, separate from provider usage and conservative dispatch ceilings.
- Essential context consumes capacity. Original/V2 long-history minima are 906/1668 estimated tokens; optional history shrinks accordingly.
- Selection can retain incomplete pairs; chronological speaker/sequence/presentation metadata remains accurate.
- No automatic user-pronoun preference extractor or dialogue summarizer was added. Semantic style guidance plus available social/history data is not a mechanical guarantee of addressing consistency.
- No generated response or human result establishes emotional continuity or intelligence improvement. These remain UNVERIFIED until a controlled live comparison.
