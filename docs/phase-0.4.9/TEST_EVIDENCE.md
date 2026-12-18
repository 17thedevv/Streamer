# Test evidence

Status: VERIFIED offline, 2026-12-19. Baseline `a1f014e`: **78 passed**; observations committed before fixes in `199b5ad`. Remediation `f93111f`: **96 passed**, including 18 new cases.

Reproduce from repository root:

```powershell
python -m pytest -q
python scripts/validate_workspace.py
python scripts/verify_cognitive_review.py
```

The evidence script repeats required checks, runs the existing terminal demo in ephemeral/mock mode using a temporary directory, checks dataset bytes against baseline and exports the evidence bundle. It never reads credentials or calls a real inference endpoint. The schema fixture intercepts `HTTPProvider` using `httpx.MockTransport` at `fixture.test` with a synthetic key. Positive synthetic budget limits exercise accounting locally and do not authorize a real request.

| Evidence | Scope |
|---|---|
| [baseline.json](baseline.json) | Pre-fix chronology failure and code observations |
| [evidence/pytest-output.txt](evidence/pytest-output.txt) | Complete final regression result |
| [evidence/workspace.json](evidence/workspace.json) | 216 cases, 36 held-out, manifest integrity, safe defaults and credential-pattern scan |
| [evidence/terminal-mock.txt](evidence/terminal-mock.txt) | Synthetic terminal demo and zero mock accounting |
| [evidence/verification.json](evidence/verification.json) | LF-normalized source digest, dataset hashes, tested checkpoint and explicit limits |

Coverage includes chronology, recent selection under pressure, partial/unpresented speech, consent/dedup/sensitive/fiction cases, one-request memory admission, candidate restart, native schema/protected fields/schema-inclusive dispatch rejection, active idle thread, private summary visibility, transitive deletion after retention, queue/cache invalidation and transaction rollback. [FINDINGS.md](FINDINGS.md) maps tests to findings. Existing tests cover injection boundaries, stale revisions, cancellation, failed sinks, recovery, silence, pause, default live blocking and unknown-usage liability.

Held-out preservation means zero held-out evaluation calls. The required validator parses schemas and hashes; no held-out case is used for cognitive evaluation or synthetic test design. `git diff a1f014e -- benchmarks/datasets` is empty.

Review paid inference count: 0; incremental review API cost: 0 VND. This describes review execution, not an external billing-account audit. The static validator explicitly does not audit billing. Committed terminal output is synthetic; no raw live responses, private ledgers or unblinding maps are included. Mock timing is not real latency. Human quality, actual model behavior, current credit balance/expiration and monthly cost feasibility remain NOT RUN / UNVERIFIED.
