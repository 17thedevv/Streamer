---
name: inference-budget
description: Prepare bounded LunarLive inference, integrate providers, audit Gemini token consumption, verify rate assumptions, or investigate reservations, settlement, and operating cost.
---

# Inference budget

Use this skill for provider dispatch, usage evidence, approvals and cost. Apply
[AGENTS.md](../../../AGENTS.md) at every entry point. Start with offline fixtures.

## Prepare a provider or session

1. Identify the exact launcher and adapter. Nguyệt uses the [MVP authorization and gateway](../../../src/cognitive/nguyet_mvp_live.py) and [Gemini accounting adapter](../../../src/providers/gemini_accounting.py). The [generic adapter](../../../src/providers/api.py) and [gateway](../../../src/cognitive/gateway.py) serve other paths with different contracts. Preserve wire behavior and historical run fingerprints unless changing that contract is the task.
2. Read the current [development capacity and authorization procedure](../../../docs/phase-1/LIVE_AUTHORIZATION_PROPOSAL.md) and [scope policy](../../../src/budget/development_policy.py). Verify the exact model, endpoint, service tier, pricing date and permitted usage against official sources when the task permits. Distinguish public rates from owner-provided account evidence for credit, billing tier, spend ceilings and permissions. Historical values are assumptions until refreshed.
3. Derive per-attempt conservative exposure and aggregate it with existing and pending usage under cumulative, daily and monthly limits. Use synthetic exposure for offline rehearsal. Get explicit owner authorization for the specific scope and any required development capacity. Bind scope and packet, expiry, exact caps and attempt allowance using the current procedure. Missing prerequisites mean BLOCKED. Keep approval evidence private and respect expiry, durable attempts and stop conditions across restart.

## Diagnose usage and cost

1. Trace the exact request shape from selection estimate to native wire envelope, admission, usage metadata and applied booking. Inspect [context attribution](../../../docs/phase-1/CONTEXT_TOKEN_AUDIT.md) for schema, framing, history and serialization overhead. Compare qualifying terminal cumulative snapshots without summing frames. Track input, cached input subset, candidate output, thinking, tool units and missing fields. Preserve the distinction between omitted, invalid and explicit zero counters.
2. Read the [ledger](../../../src/budget/ledger.py), [MVP accounting](../../../src/budget/mvp_accounting.py) and [settlement policy](../../../docs/phase-1/SETTLEMENT_POLICY.md) for uncertain usage, interrupted attempts and provider evidence. Keep the full applied hold on the current MVP path. Shadow estimates and offline preflight calculations leave admission and booking intact. Verified posted charges require independently matched billing evidence.
3. Report three amounts individually when available. Show the estimated token cost using reported or assumed counts and documented rates, the actual conservative ledger exposure, and any verified provider-posted charge. Keep the development ceiling and session authorization distinct from the [monthly operating plan](../../../docs/phase-1/UPDATED_OPERATING_BUDGET.md), currently 300,000 VND/month. Model hours, reply cadence, FX, thinking, cache assumptions, failures and voice costs with the [cost model](../../../src/cost_model/model.py) and label assumptions ESTIMATED.

## Validate and complete

Use temporary SQLite and mocked transport. Run the relevant
[accounting](../../../tests/test_mvp_accounting.py),
[capacity](../../../tests/test_development_capacity.py) and
[scope](../../../tests/test_scope_a_validation.py) regressions, then AGENTS.md
checks after changes. Verify that unsafe configuration blocks before credential
access, pending exposure and attempt counts survive restart, and malformed or
missing usage never releases exposure. Report source dates, amount basis,
unverified fields and the exact approval or evidence still needed.
