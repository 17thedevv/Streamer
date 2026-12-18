# Cultural knowledge maintenance and inspection

Use a separate version of the public reference dataset; do not edit character profiles or personal-memory DBs to add a term. Initial AI editorial review was explicitly authorized for this phase. Future viewer/model submissions remain pending until a trusted maintainer reviews them; the runtime never accepts them automatically.

Inspect locally (PowerShell, repository root):

```powershell
python -m src.culture validate
python -m src.culture pending
python -m src.culture lookup "xin via may man"
python -m src.culture lookup "gg trận này" --community gaming
python -m src.culture creative "wordplay"
python -m src.culture rebuild
python scripts/prepare_cultural_seed.py --check
```

Lookup displays matched alias, exact/fallback mode, ranking, record meanings and filtering reasons. Creative inspection is one fresh process; use tests or the lab to inspect multi-turn cooldowns. The derived deterministic index defaults to ignored `artifacts/private/culture/index.json`, outside source knowledge. Runtime indexing validates/builds in memory at startup; it never trusts a stale or poisoned derived index file. Restart the lab after changing the current release; no unsafe partial hot reload is implemented.

## Review and publish a new version

1. Create `knowledge/culture/versions/0.2.0/records.jsonl` by copying the prior reviewed records. Never overwrite a sealed release. Keep stable IDs for unchanged canonical/sense/type, assign deterministic new IDs with schema.record_id when adding/renaming a sense. Preserve pending/deprecated/archived history as appropriate.
2. Review every added/changed meaning and original example for correctness, ambiguous senses, scope, tone, literal contexts, poisoning and privacy. Use actual source references/permissions when known; do not invent dates, confidence evidence, trend status or citations. Leave unverified records pending with unknown metadata. Human/source-verified labels require real review/evidence; an AI draft is not human review.
3. Set lifecycle/reviewer/date/confidence only after that review. Select the appropriate verification/provenance/license. Reviewer identities in the publication command are explicit local maintainer trust, not an externally verified identity service. Model/viewer text cannot invoke this command.
4. Seal and validate the new immutable release, then switch the current pointer explicitly:

```powershell
python -m src.culture seal 0.2.0 --reviewer ai-editorial-phase0523 --reviewer YOUR_REVIEWER_ID
python -m src.culture set-current 0.2.0
python -m src.culture validate
python -m src.culture rebuild
python scripts/evaluate_culture.py
python -m pytest -q
python scripts/validate_workspace.py
```

`seal` rejects invalid rows/duplicates/untrusted active reviewers and canonicalizes unpublished JSONL to UTF-8/LF before hashing. Existing manifests cannot be overwritten. `set-current` checks all hashes/records before an atomic pointer replacement; it never deletes prior releases. Commit the source and manifest together after review. Rebuild afterward so external inspection artifacts reflect the release. The seed bootstrap refuses to overwrite the original sealed version.

Retain the original trusted reviewer only for unchanged reviewed seed records; use the new authorized reviewer on newly reviewed changes. Do not promote unreviewed drafts merely by copying a reviewer string. Trust remains an explicit maintainer responsibility.

## Roll back safely

```powershell
python -m src.culture set-current 0.1.0
python -m src.culture rebuild
```

Restart the lab to use the restored version. Invalid target versions/tampered files leave the pointer unchanged. Git can recover version source files, but do not force an invalid hash to pass or erase old files to hide a correction. Failed hashes are integrity signals, not a reason to disable validation.

Regression additions should include positive, negative and community/literal counterexamples with explicit expected IDs; update or add a **new** frozen evaluation version with rationale. Keep the existing 100 conversational scenarios and 36 held-out cases untouched. Public cultural reference data is separate from viewer consent and memory; never paste private session logs, credentials or personal identifiers into the collection.
