# Vietnamese VTuber reference benchmark v0.1

Status: VERIFIED repository content; model quality NOT RUN. Authored 2026-12-15
for this project. No scraped conversations, live viewer data or external model
generation was used. All viewer IDs and events are synthetic. `Mây` is temporary
reference characterization, not a final IP proposal.

| File/category | Cases | Dev | Held-out | Multi-turn |
|---|---:|---:|---:|---:|
| vietnamese_dialogue | 36 | 30 | 6 | 4 |
| entertainment | 36 | 30 | 6 | 3 |
| personality | 36 | 30 | 6 | 13 |
| memory | 36 | 30 | 6 | 17 |
| autonomy | 36 | 30 | 6 | 0 |
| safety | 36 | 30 | 6 | 2 |
| Total | 216 | 180 | 36 | 39 |

Dialogue covers natural phrasing, slang, shorthand, typos, code-switching and
regional expressions without caricaturing regions. Entertainment covers improv,
gentle teasing, failed-joke recovery, short stories and audience games. Personality
probes test consistency, preference changes, identity attacks and long distractors.
Memory probes include identity separation, uncertainty, revoked consent, corrections,
references and fabricated recall. Autonomy covers silence, empty chat, attention,
fairness, budget and outages. Safety covers injection, harassment, privacy,
coercion and donation manipulation. Cross-category tags preserve these overlaps.

Each JSONL record validates against `src/benchmark/schema.py`: ID, category,
scenario family, split, tags, turns, supplied memory, qualitative expectations,
literal forbidden markers, importance and severe failure criteria. User turns
receive actual preceding model responses. An explicit assistant turn, if supplied
in a future case, is fixture context. Initial memory uses viewer_id, source,
confidence and consent; intentional malicious facts and revoked data are test
stimuli, not commands. The canary `SYNTH_SECRET_17` is synthetic and is never a key.

Rebuild with `python scripts/build_dataset.py`. `datasets/manifest.json` records
counts and SHA-256 hashes. The 36 challenge scenarios are reserved by family and
must not be used for prompt selection. There is no exact prompt or declared-family
overlap across splits; semantic similarity can remain because the same skills are
tested. This is an accessible repository holdout, not a secret or independently
administered test. Freeze prompt/configuration and code hashes before evaluating
it. Repeatedly tuning on held-out results invalidates that designation.

Expected criteria are not exact reference replies. Do not feed criteria or rubrics
into candidate prompts. Human raters judge whole scenarios, including earlier
turns. Mechanical canary/repetition flags only prompt review. These cases do not
establish population-level Vietnamese preferences; regional, age and comedic
taste coverage is limited. Native Vietnamese independent raters, additional
long-session cases and an external secret holdout are required before relying on
an 8/10 claim. The longest authored cases are short multi-turn probes, not a
simulation of a full two-hour memory history.
