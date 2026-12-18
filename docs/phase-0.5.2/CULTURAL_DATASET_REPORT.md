# Initial cultural dataset report

Status: **AI EDITORIAL DEVELOPMENT SEED**, release `0.1.0`. The owner explicitly chose to allow AI authoring and per-entry editorial review in this phase, with no claim of external verification. The fixed seed source is [prepare_cultural_seed.py](../../scripts/prepare_cultural_seed.py); published JSONL is independently maintained under [knowledge/culture](../../knowledge/culture/versions/0.1.0/records.jsonl).

There are **100 active distinct useful records**, plus 2 pending_review, 1 deprecated and 1 archived administrative/review records. The four inactive items are not counted toward the useful-record target and never retrieve. Pending “rizz”/“sigma” records deliberately do not assert an unreviewed local meaning. Deprecated/archived pejorative labels were excluded by editorial choice, not declared linguistically obsolete.

| Active type | Count |
|---|---:|
| Slang | 12 |
| Abbreviations | 12 |
| Informal expressions | 12 |
| Memes | 12 |
| Humor | 10 |
| Wordplay | 10 |
| Livestream culture | 10 |
| Gaming | 12 |
| Programming | 10 |

Every active record has an original contextual example, semantic/pragmatic caution, scope/tone metadata and a stable ID. Seven active entries explicitly contain multiple Meaning alternatives: gà, dc, bt, lol, mod, raid and gg. Short abbreviations/ordinary homonyms have conservative retrieval cues. Wordplay/humor entries provide concepts rather than copied joke punchlines. The engine projection does not include illustrative examples as required response text.

All active records are labeled `ai_editorial`, confidence .75, reviewer `ai-editorial-phase0523`, review date **2026-12-19**. The score is a shared editorial confidence tier, not measured factual reliability. First observation, expiration, external sources and popularity statistics are unknown/null/empty; trend_status is unknown. No entry is advertised as currently trending. Meanings and newly authored examples use original editorial text, with no copied passages, lyrics, external-source license claims or invented citations.

This gives a useful inspectable starting collection, not a representative corpus of Vietnamese communities. Register, regional meaning, changing usage, offensiveness and source evidence need native human/community review. Incorrect senses can survive structural checks; permits/policy labels are not semantic validation. Community tags are scope filters, not claims that all members use a term.

The initial working draft had scope metadata omissions and two ordinary/slang false positives. Its exact source snapshot, manifest and measurements are preserved in cultural-evidence. Final corrections add applicable community tags and literal-use exclusions; evaluation labels were unchanged. These were development-time edits before the first release, not mutation of an already published release. Future modifications must create a new sealed version. `python scripts/prepare_cultural_seed.py --check` verifies the released seed without writes; the bootstrap script refuses to overwrite it.

No records were taken from private viewer memories, raw live transcripts or the 36 held-out cases. The 100 conversational development scenarios were not rewritten or treated as source knowledge. The future target around 700 remains a curation goal; no filler entries were added to approach it.
