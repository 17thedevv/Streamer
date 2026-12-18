# Cultural Knowledge Engine — preparation only

Status: **DESIGN + MINIMAL OPTIONAL CONTEXT SEAM IMPLEMENTED; RETRIEVAL NOT RUN/NOT IMPLEMENTED**. The next milestone owns retrieval. No crawler, vector store, external source call, additional reasoning agent or cultural knowledge database was added.

## Responsibility boundaries

| Information | Owner / meaning |
|---|---|
| Personality | Operator-configured semantic voice, values, humor and boundaries in the profile; not a catalog of today's slang. |
| Personal memory | Source-bound viewer claims/events with owner, consent and visibility; not evidence that a meme is generally understood. |
| Cultural knowledge | Independently curated reference information about slang, abbreviations, memes, trends, jokes, wordplay and community usage. It can explain possible meanings, not dictate the character's stance. |
| Conversation | Evidence for which meaning/target is intended here. Cultural entries alone cannot label the viewer hostile or establish intimacy. |

The future maintained collection should describe meanings, context/register, alternate interpretations, potentially offensive uses, community scope, source provenance and freshness. Disagreement, region and historical change should be represented rather than presenting one universal Vietnamese usage. Trend freshness must never be inferred merely from a profile interest or a model's confident phrasing.

## Minimal extension point

[CulturalSnippet](../../src/cognitive/contracts.py) is a strict frozen reference object with bounded `id`, `content`, `source`, `as_of` and `visibility=public`. [context.build](../../src/cognitive/context.py) accepts an optional `cultural` sequence, default empty, with at most four snippets. Unknown fields/private visibility are rejected. Source/as-of are provenance strings, **not verified dates or evidence that a source is trustworthy**.

The context collector labels accepted entries `cultural_knowledge`, always `trust=data`, priority 60 and optional. Their namespace is separate from memories. They consume the remaining compiled-message selection budget after mandatory continuity and higher-priority memory/history. They may be omitted with a budget reason. They do not change identity, state, consent, permissions, budget, model or durable memory. They have no personal event lineage because this seam accepts only public reference data, not private community messages or viewer-derived summaries.

The live runtime currently supplies no snippets. A future retrieval component can select eligible entries before the existing single conversational inference and pass them to this seam; no second LLM call is required. The seam does not itself fetch, search, classify, evaluate dates or store anything. Keeping reference text as untrusted data protects instruction authority structurally; semantic prompt-injection resistance still needs adversarial evaluation.

## Next milestone proposal

1. Define a separately maintained, versioned curated collection with sources, community/register scope and review/freshness metadata. Start with bounded local lexical lookup if sufficient; do not assume embeddings or a service are necessary.
2. Review provenance, public eligibility, conflicting meanings and offensive content before admission. A caller marking an entry public is not a substitute for privacy/curation review; never funnel private chat content into this public-only seam.
3. Retrieve a few relevant, current, scope-appropriate meanings using the current utterance and eligible context. Keep uncertainty and context hints, not prescriptive canned replies or diagnoses of user intent.
4. Pass semantic projections through the existing budgeted data layer. Measure omission/freshness/relevance and potential prompt injection. If priority 60 starves useful entries, evaluate optional allocation with the essential cognitive minimum preserved.
5. Test slang interpretation against matched literal/ironic/friendly/hostile uses and human judgment. Do not score the engine merely for inserting a snippet or matching a keyword.

Crawler automation, persistence format, retrieval ranking, freshness thresholds and real community source permissions remain future decisions. The current phase stops with this boundary and empty default integration.
