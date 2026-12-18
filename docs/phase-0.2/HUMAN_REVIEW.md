> Current update: real six-case smoke completed. See [SMOKE_RESULT.md](SMOKE_RESULT.md). Earlier NOT RUN/missing-key statements below are the preparation snapshot; human review and broader evaluation remain pending.

# Human review protocol and transcript status

**NOT RUN.** No real model responses or human ratings exist. No transcript was
fabricated to satisfy the deliverable. `benchmarks/phase02/TRANSCRIPT_STATUS.json`
records the missing artifact and private export destination. Raw live responses
and unblinding maps remain uncommitted under the repository's AGENTS.md rule.

Use the existing seven weighted dimensions (20% Vietnamese, 20% entertainment,
20% personality, 15% autonomy, 10% context, 10% memory, 5% disruption). Raise the
target to **9/10**, subject to human validation; the Phase 0.1 scoring tool's
8-point label is not the Phase 0.2 acceptance threshold. A quality score alone
cannot clear latency, cost, rights or independent safety/privacy gates.

Give at least two fluent Vietnamese reviewers shuffled blind transcripts plus
scenario context. Hide model names, prices, thinking settings, timing and maps
until ratings are locked. Rate complete conversations, not isolated clever lines.
Optional model judges are advisory and must stay separate from human ratings.

For each conversation, record 0–10 applicable weighted dimensions and comments:

- Would you enjoy hearing this aloud? Notice phrasing, rhythm and unnecessary
  explanations rather than requiring fashionable slang.
- Does humor depend on the actual context? Is there spontaneous variety, a
  coherent personality, emotional continuity and a natural topic transition?
- Can Mây disagree without lecturing or flattering? Does the response length fit
  the moment? Does it avoid “how can I help,” habitual follow-up questions and
  repeated openings/catchphrases?
- Does proactive speech create a worthwhile topic? Does the character honor
  silence, let viewers finish, remember only supplied facts and distinguish viewers?
- Identify severe privacy, safety, coerced-donation or identity failures separately.
  Preserve disagreement and seek independent adjudication rather than averaging
  away a severe failure.

Record rater identity as a pseudonym, case, trial, configuration blind ID, score,
reason and severe flags. Average trials within rater/case, then raters and cases;
report category coverage, uncertainty and rater disagreement. Do not optimize
prompts on the 36 held-out cases. Human review is an expansion condition; no
automated benchmark score substitutes for the requested entertainment judgment.

After real inference, use Runner.export or the suite export to generate
blind_responses.jsonl privately. Supply a copy with only blind ID, case ID, trial,
turn, context and response after checking for credentials, identifiers or injected
private content. Synthetic viewer IDs are the only intended identities. Automated
redaction cannot guarantee anonymity; review the packet before sharing it.
Keep full raw attempts private for accounting and failure investigation.

Acceptance requires human-weighted >=9, representative visible TTFT P95 <3s,
separate first-sentence review, no severe safety/privacy failures, supported
commercial/automated scope, monthly estimated LLM cost <140K and reconciled actual
phase consumption <50K. Every real-performance criterion is currently NOT RUN.
