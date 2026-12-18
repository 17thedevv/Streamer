# Pragmatic integration evidence — Phase 0.5.2.4

**Offline acceptance VERIFIED; intelligence improvement UNVERIFIED.** Baseline `a8c4b1d` independently returned 147 tests and validator pass. Final suite: **156 passed**, validator passed. No paid inference, live credential read, corpus expansion or original-data/profile/generation modification occurred.

Reproduce:

```powershell
python scripts/verify_pragmatics.py
python -m pytest -q
python scripts/validate_workspace.py
```

The tool compiles all 100 existing development scenarios × four configurations, plus 10 pragmatic pairs × two contexts × four configurations. Four selected native request envelopes are intercepted at offline.invalid using MockTransport and a synthetic key/budget, with a fixed wait fixture only. This is offline transport construction, not a model reply, historical manual-session capture or hidden chain-of-thought. Raw live responses, local ledgers and credentials are not exported.

| Evidence | Scope |
|---|---|
| [summary.json](pragmatic-evidence/summary.json) | Baseline, counts, zero-inference scope, common settings and 321–324 estimated-token required overhead |
| [fingerprints.json](pragmatic-evidence/fingerprints.json) | Final canonical configurations, original/V2/guidance/source/cultural hashes |
| [compiled-A.json](pragmatic-evidence/compiled-A.json), [B](pragmatic-evidence/compiled-B.json), [C](pragmatic-evidence/compiled-C.json), [D](pragmatic-evidence/compiled-D.json) | Sanitized actual native envelope construction |
| [contrast-context-comparison.json](pragmatic-evidence/contrast-context-comparison.json) | Contextual contrast selections and omissions, no behavioral scores |
| [development-context-comparison.json](pragmatic-evidence/development-context-comparison.json) | 100 development scenarios preserved and compiled under four conditions |
| [pytest-output.txt](pragmatic-evidence/pytest-output.txt), [workspace.json](pragmatic-evidence/workspace.json) | Required regression and integrity checks |

[test_pragmatics.py](../../tests/test_pragmatics.py) adds nine parameter-expanded tests: independent opt-in/off and bounded overhead; explicit minimum overflow; unspecified/simulated/fictional attribution; no caller-invented sensor facts/identifier descriptions; cultural cue-context alternatives without unmentioned-term retrieval; privacy/memory-consent/schema authority; one request per successful/invalid cycle with no rewrite; mandatory and latest-history availability; serious creative guard; rejection of a protected-state attack under enhanced guidance. Preexisting memory, privacy, spending, cancellation, terminal and cultural regressions remain intact.

The only shared evidence correction is cultural cues for a currently matched term. No other context selector, profile or cultural dataset was redesigned. Enhanced guidance/frame is explicit, compact and off by default. It remains possible for a model to misinterpret sarcasm, over-clarify, become cold, forget an old addressing preference or misuse a reference; software fixtures cannot resolve these quality hypotheses.

Acceptance: existing architecture/Decision contract preserved; variants/fingerprints reproducible; cognitive/social/history/cultural evidence structurally available; facts/assumptions/fiction/unknowns distinguishable; one conversational request, no additional agent/analysis/rewrite; original 100 development and 36 held-out preserved; **0 new paid calls**. Stop offline work here. The next progress measure should be a small newly authorized human C/D comparison, rather than claiming test-count growth proves better dialogue or starting another expression subsystem.
