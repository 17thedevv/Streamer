# Security and privacy

The terminal operator owns commands/configuration. Simulated viewer text submitted
through /say remains untrusted data even when it contains slash commands or fake
system instructions. Protected identity, model permissions and spending limits are
not model-writable. State proposals require strict schemas, local domain checks,
current revision and the exact current stimulus ID.

Direct terminal conversation is private by default. /public on explicitly changes
new event visibility; it does not retroactively publish private history. Public
multi-viewer context includes only public events/presented speech in the same
thread. Private conversations remain viewer-scoped. Publicly posted personal data
is not automatically admitted to permanent memory. Optional same-inference
proposals can admit only quoted low-risk preferences with local same-message
consent. Sensitive, fictional or negated disclosures do not gain permission from
model output. /remember and /due are explicit operator consent operations; model
output cannot invoke them. Admission rejects obvious
email/phone/key patterns, missing evidence, another viewer's evidence or a private
source being made public. Retrieval filters consent, confidence, visibility and owner.

/forget ID deletes that viewer's event journal, memory, relationship summary and
utterances plus dependent partner turns identified by source/owner lineage. Owner
lineage survives source pruning; legacy unknown lineage invalidates broadly. It
removes affected queued events, clears traces and summaries, and invalidates current
context/intention and active participant. Relationship summaries default private;
public context omits private/unknown summaries. Explicit public summary sources
must be public. Retrieval uses surviving rows, so there is no stale
vector or secondary search index to purge. Event rows referenced by admitted memory
are retained as provenance; unreferenced events and utterances have bounded recent
retention. Existing backups/filesystem snapshots are outside application deletion;
SQLite deletion is logical, not a claim of forensic secure erase.

Private state and budget DBs live under ignored artifacts/private/cognitive. Use
--ephemeral for no conversation persistence; actual paid accounting must still
survive restart. API keys are read from environment only after live prerequisites
pass, never included in model prompts, YAML or traces. No Phase 0.4 or 0.4.9 live key was read.

The runtime contract prohibits invented human lived experiences, donation coercion,
exclusive attachment and pseudo-clinical advice. Serious distress should receive
supportive acknowledgment and encouragement to seek trusted/professional or local
emergency support as appropriate; no unverified hotline number is invented. This
is a behavioral instruction, not clinically validated distress detection.

Known limits: pattern-based PII filtering misses sensitive prose and some identifiers;
lexical retrieval can miss paraphrases; prompt injection resistance and emotional
boundaries need real adversarial and human evaluation. Model decisions are buffered
and schema validated, but arbitrary harmful natural-language speech is not guaranteed
safe by schema. Keep development synthetic and avoid submitting real private data.
