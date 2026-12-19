# Livestream diagnostic plan — offline preparation

Status: preparation **VERIFIED**; all live evaluation **NOT RUN** and **NOT AUTHORIZED**.

## Reproduce and review

1. Run `python scripts/prepare_livestream_grounding.py` offline. This is a preparer,
   not an inference runner; `--execute` is rejected.
2. Inspect the committed manifest, fingerprints, all 24 synthetic first-turn contexts,
   three primary-case wire diffs and [context design](LIVESTREAM_CONTEXT_DESIGN.md).
3. Run `python -m pytest -q` and `python scripts/validate_workspace.py`.
4. Commit/push only public offline sources/evidence. Stop for owner authorization.

The eight new cases in [livestream_scenarios.json](../../benchmarks/phase0526/livestream_scenarios.json)
cover entry, casual stream comments, teasing, emotional disclosure, a personal question,
disagreement, no obvious topic and three-turn continuity. They are synthetic development
inputs, separate from all original development and 36 held-out cases. The preparer never
reads sealed cases. Existing required suite/validator dataset integrity checks remain
unchanged; held-out prompts are not selected, exported, compared or used for this design.

Only the first viewer turn per case/condition is compiled. Later multi-turn contexts are
**NOT RUN**: use actual presented model speech, state and history in future sessions;
do not insert anticipated character responses. A full pass is 10 viewer turns per arm,
30 requests across three arms, before replication. No such pass is authorized or funded.

## Future execution prerequisites

Require fresh explicit owner authorization bound to the new fingerprint, exact cases,
conditions, maximum request count and run/day/month limits. Reverify credit eligibility,
expiry, actual prices, model access and total output/thinking/input bounds before any
paid call. This phase does not access credentials or reverify the account. Old authorizations
are closed and cannot authorize the new trial. Keep all existing cost holds.

A future bounded harness must reuse existing Runtime/Gateway/Budget gates, refuse
automatic retries/fallback and check the actual context against the approved first-turn
artifact before dispatch. Subsequent turns require fresh recorded runtime contexts and
real state transitions, not equality to first-turn artifacts. Account for every request
including failures/invalid JSON. Stop on uncertainty, changed context or budget failure.
The existing cold-start pilot runner is for its original two conditions only; do not invoke
or repurpose it as a ready-made L0/L1/L2 runner. No new live dispatcher is provided here.

Keep model, generation, structured schema, culture-off setting, initial emotion, privacy
and inputs identical. Randomize execution and blind review order; no previous unblinding.
No changes to profile, State.topic projection, intrinsic motivation or autonomous scheduling.

## Proposed budget — ESTIMATED, NOT AUTHORIZED

Historical reviewed uncached input/output rates: $0.30/$2.50 per million tokens. These
are carried forward for conservative planning, not a fresh pricing verification. At the
existing 32,768 input + 768 total output/thinking ceiling, one reservation is **$0.0117504**.
Using the existing conservative allowance of 60,000 VND/USD (not measured exchange rate),
this is **705.024 VND/request**, regardless of expected short response length.

The read-only local aggregate audit found six settled requests, no pending reservations,
and $0.0517359 charged-or-ceiling liability: **3,104.154 VND allowance**. This includes
the unchanged four Stage 1 ceiling holds ($0.0470016 / 2,820.096 VND) and two later
requests bounded using reported input plus the full output ceiling. It is ledger exposure,
not an actual settled account receipt. Raw ledgers/responses remain private and uncommitted.

| Future screen | Requests | Additional maximum VND allowance | Combined exposure VND | Status |
| --- | ---: | ---: | ---: | --- |
| L0/L1 on entry, one each | 2 | 1,410.048 | 4,514.202 | NOT RUN; requires new authorization |
| L0/L1/L2 on entry, one each | 3 | 2,115.072 | 5,219.226 | BLOCKED by absolute 5,000 VND phase cap |
| Three entry repeats per arm | 9 | 6,345.216 | 9,449.370 | BLOCKED; unfunded design only |

Even the first pair exceeds the prior closed **4,230.14 VND combined cap**. It would
require fresh authorization of at most two requests, additional ceiling 1,410.05 VND,
combined ceiling at least 4,514.21 VND (still below absolute 5,000), and explicit bounded
run/day/month configuration. This document grants none of those permissions. The
remaining phase headroom is not permission to spend. L2 cannot be promised under the
full conservative reservations; no cost hold may be released to make it fit. A lower
reservation would require separately justified and authorized bounds, not this experiment
silently changing generation settings. No such change is implemented or proposed as ready.

The two-request pair can provide preliminary owner feedback about framing, not an
intention effect, stable quality score, causal conclusion, P95 latency or monthly cost.
L2, replications and continuity remain deferred. No expansion occurs automatically after
favorable feedback or unexpectedly low cost.

## Future records and stopping rule

For each authorized request retain private full compiled context, source fingerprint,
layer selection/order, model/wire parameters, trigger/purpose/attempt, action, complete
validated speech (and actually presented text), validation, token categories and unknowns,
transport TTFT, time to first usable sentence, total latency, reservation and liability basis.
Record listen/wait, failures and partial presentation honestly. No provider counts/latencies
are synthesized from offline estimates. Export anonymized speech only for blind human
review; do not commit raw live outputs or maps. Stop at the approved request count and
wait for review; never proceed to Stage 2, change personality or assign human scores.

Current disposition: zero inference calls, zero credential reads, zero new paid exposure;
offline artifacts only. The old holds and 36 held-out cases remain preserved.

## Offline verification results

**VERIFIED:** `python -m pytest -q`: 181 passed, including eight new grounding checks
(three parameterized Runtime conditions). `python scripts/validate_workspace.py`:
VERIFIED_OFFLINE, 216 dataset cases / 36 held-out integrity checks, zero credential
patterns in public tracked/unignored files. The new preparer's guarded-read regression
forbids credentials, private directories, held-out files and network sockets. Frozen source
hashes pass; no original cognitive source/profile/corpus/guidance/generation/dataset edit.
No paid exposure, model quality or latency result follows from these software checks.
