# Character Design V2 evidence — Phase 0.5.2.2

**VERIFIED offline implementation; quality improvement UNVERIFIED.** Baseline `2fac2a9` independently verified: 105 tests and workspace validator passed, original profile and 100 dev scenarios present. Final regression suite: **114 tests passed**; workspace validator passed. Zero additional paid inference, no live credential loaded, no original dataset change, zero held-out evaluation calls.

## Reproduce

```powershell
python scripts/verify_character_v2.py
python -m pytest -q
python scripts/validate_workspace.py
```

The evidence tool executes the historical selector from Git to reproduce lost continuity, then compiles both current profiles across all 100 dev scenarios. It uses four intercepted native HTTP fixtures for selected sanitized examples. Synthetic budgets/credentials live only in memory; the URL is `offline.invalid` with `httpx.MockTransport`. It reads generation configuration from the prior committed audit snapshot, not .env or a live provider endpoint. No model generates a reply. Placeholder history is explicitly synthetic and is neither a raw live response nor an expected answer.

| Evidence | Scope |
|---|---|
| [summary.json](v2-evidence/summary.json) | Profile fingerprints, historical before/after pressure, unchanged original generation snapshot, zero-spend scope |
| [development-context-comparison.json](v2-evidence/development-context-comparison.json) | 100 dev cases × original/V2, compiled token estimates, selected layers/omissions; quality NOT RUN |
| [original-addressing-context.json](v2-evidence/original-addressing-context.json) / [v2-addressing-context.json](v2-evidence/v2-addressing-context.json) | Sanitized exact compiled/native request structure for the same addressing-preference scenario |
| [original-long-context.json](v2-evidence/original-long-context.json) / [v2-long-context.json](v2-evidence/v2-long-context.json) | Long history with active listening intention, emotional and social continuity retained |
| [pytest-output.txt](v2-evidence/pytest-output.txt) / [workspace.json](v2-evidence/workspace.json) | Required regression/validator results |

## Regression coverage

[test_character_v2.py](../../tests/test_character_v2.py) adds nine parameter-expanded cases:

- Both profiles under long histories, for viewer messages and internal idle continuation: all essential D layers remain mandatory and included.
- Exact minimum budget succeeds; one token below that estimate fails with layer diagnostics.
- Multiple viewers/private-public boundaries and deletion do not leak essential social summaries.
- Optional culture data cannot become system instructions or durable personal memory; over-limit and private-tagged snippets reject.
- V2 cannot reopen/rebind an original-profile DB.
- Context overflow before dispatch creates no request and cannot relabel the previous request's audit/usage.

The preexisting 105 cases continue to pass, including memory consent/retrieval, privacy/deletion, chronological presentation, state authority/rollback, token-bound guard, cancellation/recovery and durable spending liability. Fixtures verify software behavior only.

## Acceptance checklist

| Criterion | Result |
|---|---|
| Original profile available and unchanged | VERIFIED byte hash and Git diff; remains default |
| Independently configurable V2 | VERIFIED strict Profile loading; same schema; isolated fingerprint |
| Addressing and social policy represented consistently | VERIFIED semantic configuration; actual language adherence UNVERIFIED |
| Proportionate teasing/profanity/affection/conflict guidance | IMPLEMENTED; no hardcoded dialogue; human validation NOT RUN |
| Essential emotional/intention/social continuity survives pressure | VERIFIED for D, both message/idle, long/tight/multiviewer fixtures |
| Explicit mandatory overflow and inspectable omissions | VERIFIED; no paid dispatch on overflow |
| Existing memory/privacy/budget guarantees | VERIFIED regression coverage; adapter/ledger/ceiling logic preserved |
| 100 development scenarios and original generation preserved | VERIFIED; compilation-only comparison; no scenario rewrite |
| Original 36 held-out cases untouched | VERIFIED dataset diff/manifest; evaluated count 0 |
| Cultural knowledge preparation without a retrieval system | VERIFIED empty default optional seam; retrieval NOT IMPLEMENTED |
| Paid calls / additional agents / product expansion | None |

Hypotheses left open: whether V2 sounds more natural, maintains pronouns across actual long conversations, calibrates warmth/refusals, avoids forced jokes and uses the reduced remaining history effectively. Richer instructions consume more space; do not call that an intelligence gain. The next milestone is cultural knowledge retrieval; any live A/B evaluation separately requires fresh authorization and verified billing/model prerequisites.
