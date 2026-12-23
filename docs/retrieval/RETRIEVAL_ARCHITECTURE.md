# Retrieval architecture and lifecycle

```mermaid
flowchart LR
  Turn[Nguyệt turn] --> Query[Current text and scoped callback cue]
  Store[Authoritative SQLite events and memory] --> Eligible[Eligible source records]
  Knowledge[Reviewed culture and operator notes] --> Eligible
  Eligible --> Index[Versioned SQLite vectors by eligible ID]
  Query --> E5[Local E5 CPU encoder]
  E5 --> Exact[Exact cosine]
  Index --> Exact
  Query --> Lexical[Grounded memory and cultural aliases]
  Exact --> Rank[Domain ranking and abstention]
  Lexical --> Rank
  Rank --> Verify[Verify live evidence and record version]
  Verify --> Compiler[Dynamic Context Compiler]
```

## Retrieval policy

- Memory uses the same persisted episodic, semantic, social and prospective
  record contract. Admission stays evidence-bound. Semantic eligibility
  requires matching viewer on memory and original event, affirmative consent,
  confidence of at least .8, an accepted source provenance, and public
  visibility on both records for public turns. Every vector lookup starts
  from scoped IDs. Durable viewer memory can be relevant across sessions.
- The current utterance is the query. A recognized callback can add up to
  240 characters from the preceding same-viewer, same-thread, same-visibility
  turn within 30 minutes. The scope excludes generated replies and other
  viewers. Query whitespace is normalized and the current text is capped at
  600 characters before E5's 512-token limit.
- Hybrid preserves grounded memory hits and cultural aliases. With no lexical
  hit, it may take one dense result per domain. Its minimum cosine is
  .87 for memory, .86 for culture and .85 for supplementary character
  notes. The top result must lead by .025 over the next eligible result.
  Semantic-only mode uses looser domain floors and smaller top-k than the
  compiler could admit. It is useful for measuring potential recall.
- Culture keeps the existing lifecycle, community, topic, cue, and literal
  controls. Exact aliases or an explicit definition request activate
  reactive retrieval. The separate creative path retains its existing
  trigger and cooldown policy. Character retrieval uses explicitly phrased
  interest or opinion queries and the [operator-maintained fictional notes](../../knowledge/character/nguyet.json).
  Profile identity, interests, current self and safety instructions remain
  in their existing context layers.
- The compiler rechecks eligible memory against the authoritative rows and
  serializes retrieved items with attribution in the untrusted JSON user
  message. It deduplicates memory by viewer and case-folded fact and limits
  opted-in memory to 360 estimated tokens and character notes to one item
  of up to 120. Culture retains its default 200-token allocation. These
  limits sit inside the full compiler target. Ranking contributes optional
  context while the compiler retains final authority over selection.

## Derived storage and recovery

The [SQLite index](../../src/retrieval/index.py) stores the domain, record ID,
source ID, model fingerprint, source fingerprint and the 384-component
normalized Float32 vector. Fingerprints include source content and metadata.
Opening an embedding-enabled session checks the model space and public corpus
versions. SQLite triggers invalidate memory vectors on record and evidence
mutation. Correction and forget update the same SQLite store and remove those
vectors in the same transaction. A bounded worker embeds at most 16 new rows
per turn. Before a batch is persisted, the service checks its source versions
again inside the write transaction. Before dispatch, the runtime checks the
state revision. Transient results are discarded if the scope has changed.

Interrupted rebuilds preserve valid rows from earlier batches. Remaining
rows can be rebuilt on request or on eligible queries. A bad dimension,
non-finite data or invalid norm causes a reported lexical fallback and evicts
the corrupt row. Startup failures also report a reason and degrade to
eligible lexical retrieval. A failed authoritative query still fails closed.
The default product uses the same original lexical path without loading the
encoder. Retrieval diagnostics expose counts and domain names. They are
local operator data with the same access boundary as the conversation store.

Deletion is logical, including removal from searchable data and compiler
inclusion. SQLite pages, journals, backups and storage snapshots may retain
residual bytes. A session file with a vector index carries the same privacy
classification as its source. Keep it out of version control.

An additional local collection needs stable record and evidence IDs, a
domain-specific visibility rule and a projection the compiler can bound.
Reuse the derived SQLite schema only once that domain can enumerate
authorized records and invalidate outdated projections from its own
authoritative source.
