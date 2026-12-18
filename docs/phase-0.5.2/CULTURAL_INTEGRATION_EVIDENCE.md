# Cultural integration evidence

**VERIFIED offline**, baseline `9f9aad2`: 114 tests passed and validator passed. Final: **147 tests passed**, including 33 parameter-expanded cultural cases. No paid inference or key read occurred. Original/V2 profile files, Gemini adapter/gateway generation configuration, the 100 development conversations and original dataset/36 held-out cases remain unchanged.

Required checks and local tools:

```powershell
python -m pytest -q
python scripts/validate_workspace.py
python -m src.culture validate
python -m src.culture rebuild
python scripts/evaluate_culture.py
```

[test_culture.py](../../tests/test_culture.py) covers aliases, case/accent normalization, exact phrase overlap, short/ordinary negatives, multiple meanings, history reference gating, community filter, pending/deprecated/archived/expired/future review exclusions, confidence/reviewer checks, malicious instructions/PII/unsupported claims, duplicates, creative serious-mode/cooldown/scope handling, context budget/trust, personal-memory isolation, one-runtime-inference integration, recent-turn protection, hash tampering and atomic rollback. Existing memory/consent/deletion/budget/recovery/terminal regressions also continue passing.

The Runtime test uses a deterministic mock and confirms one Gateway request for the conversational cycle with cultural context, not a second extraction/reasoning request. Public reference data cannot be admitted with a cultural ID as personal evidence; actual viewer consent/evidence gates are unchanged. Forget clears ephemeral cultural exposure IDs. Budget audits record counts/token estimates rather than private cultural queries; no shared query log or personal DB is added.

The same context inspector exposes `cultural_retrieval` hit IDs/aliases/modes/scores/filter decisions, selected/omitted layer IDs, `cultural_budget_tokens` and `cultural_used_tokens`. All cultural payloads stay in user/data layers after trusted contract/identity, never as system instructions. The engine cannot modify state, identity, model or spending authorization. See the [sanitized synthetic compiled context](cultural-evidence/compiled-context.json); it is not a live response. [metrics.json](cultural-evidence/metrics.json) and [regression output](cultural-evidence/pytest-output.txt) distinguish retrieval/software evidence from intelligence claims.

Lab defaults to validated reactive lookup. For a free integration check:

```powershell
python -m src.cognitive.lab --character configs/cognitive/may-v2.yaml --ephemeral --cultural-budget 200
```

Optional flags: `--culture-off` for no retrieval, `--cultural-community gaming` or `--cultural-topic wordplay` for scope restrictions, and `--cultural-creative` for topic/interest inspiration. The original profile remains the default if --character is omitted. These flags do not change model generation or create a live authorization. No real-model comparison was run.

Acceptance: independently versioned knowledge loads/rebuilds/retrieves; reactive and optional creative modes work in offline tests; culture is optional/bounded and does not displace mandatory or selected recent continuity; lifecycle/review/poisoning checks and rollback pass; original scenarios and held-out preserved. Initial seed review is explicitly owner-authorized AI editorial review, not external verification. Pattern filtering cannot prove semantic safety or factual correctness, cooldowns are bounded/process-local, and contextual inference is still the model's responsibility. Stop here before live A/B testing or expanding the corpus toward 700.
