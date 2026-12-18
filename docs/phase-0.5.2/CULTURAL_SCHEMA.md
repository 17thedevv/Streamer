# Cultural schema and integrity contract

Schema `1.0`: [Record and Meaning](../../src/culture/schema.py); release `0.1.0`: [manifest](../../knowledge/culture/versions/0.1.0/manifest.json).

The generated [JSON Schema bundle](../../knowledge/culture/schema-1.0.json) contains Record, Manifest and Pointer schemas for external editors. Runtime validates their strict typed equivalents, including the trusted-reviewer list's shape; a string cannot impersonate a list through substring membership.

| Fields | Contract |
|---|---|
| `id`, `record_type`, `sense_key`, `canonical` | Deterministic ID from type + NFC/casefold canonical term + stable sense key; aliases/definition edits preserve ID, canonical rename/new sense requires a deliberate new record. Types: slang, abbreviation, informal, meme, humor, wordplay, livestream, gaming, programming. |
| `aliases`, `language` | Bounded explicit spelling variants; vi/vi-en; normalized duplicate aliases reject. |
| `meanings[]` | One to three semantic/pragmatic alternatives. A match is not an intent verdict. |
| `tones`, `communities`, `topics` | Connotations, applicable scopes and lexical inspiration/filter tags. |
| `appropriate`, `inappropriate`, `examples` | Usage cautions and original illustrative contexts; examples are never mandatory character replies. |
| `sources`, `provenance`, `license` | Reference identifiers/URLs when actually known; original_editorial or reviewed_reference. External references require declared permitted-reference provenance; no scraping or fetching is performed. |
| `verification`, `confidence`, `reviewer` | unverified/ai_editorial/human_reviewed/source_verified and editorial confidence, not a calibrated probability. Active records need non-unverified review, date, confidence ≥.7 and a reviewer trusted by the manifest. Source-verified status additionally requires references. |
| `first_observed`, `last_reviewed`, `expires` | Known dates only; first-observed/expiry may be null. Future review dates and expired records do not retrieve. Expiry earlier than review is invalid. |
| `trend_status`, `lifecycle`, `schema_version` | No unsupported current-trending state. pending_review/active/deprecated/archived lifecycle; only eligible active records retrieve. |
| `required_cues`, `literal_contexts`, `creative` | Conservative ambiguity cues, literal phrase exclusions and eligibility for optional inspiration. |

Unknown metadata remains null/empty/unknown. The initial seed has no external sources or first-observed dates and no claims about present popularity. `last_reviewed` is the date of the explicitly authorized **AI editorial review**, not an independent human or source verification.

Every loaded row is revalidated, including objects created with unsafe model-copy operations. Duplicate IDs and duplicate canonical/semantic definitions reject the release. Different valid meanings may share a canonical term. Known instruction-like payloads, credential/email/long identifier patterns, oversized text and unsupported numerical-popularity/current-trend claims reject before indexing. These conservative checks can also reject benign instructional examples; paraphrased poisoning, private prose and incorrect meanings still require trusted editorial judgment.

The manifest records schema/release version, source path/hash/count and trusted reviewers. The pointer records manifest path/hash; paths must remain inside the knowledge root and records inside the version directory. Hashes are checked over canonical UTF-8/LF source bytes. Publication canonicalizes validated JSONL and never overwrites an existing sealed version. Derived index rebuilding writes outside the source tree. Pointer changes validate the target first and atomically replace only the pointer; failed target validation leaves the previous pointer intact.

Projection to the existing CulturalSnippet retains canonical term, all brief meaning alternatives, pragmatic caution, release/review source and review date; oversize projections are skipped with a reason. It remains bounded public `trust=data`, never system instructions, personal memory or verified runtime experience. Manifest review metadata is not a claim that all language interpretations are correct.
