# Nguyệt development capacity and sequential live authorization

**VERIFIED offline. BLOCKED pending owner approval.** Phase 1.2.5 adds an opt-in development ceiling of **30,000 VND cumulative** on the existing shared ledger. The legacy authorization format still caps requests at **10,000 VND** cumulative. To use the revised ceiling, the launcher requires a separate owner-approved capacity record and a fresh authorization bound to one scope. It grants neither attempts nor money on its own. The **300,000 VND monthly operating plan** is separate. [Operating budget](UPDATED_OPERATING_BUDGET.md) · [Development policy](../../src/budget/development_policy.py)

## Capacity and financial evidence

On 2026-12-23 UTC+07, the shared ledger held **8,685.576 VND** across 21 settled rows. There were zero pending rows, no overrun flag, and zero exposure for the current day. Month exposure was **8,685.576 VND**. The historical owner approval retains all six of its consumed attempts. The legacy ceiling leaves **1,314.424 VND**. The revised ceiling, if approved, leaves **21,314.424 VND** before any new work. The preflight took a read-only snapshot. The file SHA-256 matched before and after preparation.

Reservation and settlement use the existing shared run, UTC+07 daily and monthly ceilings, pending carry, overrun latch and durable attempt counter. A scope record freezes the reviewed rates and its maximum new exposure. Every dispatched or uncertain attempt continues to reserve **705.024 VND** using 32,768 input units, the existing 768 output setting, Standard rates of USD 0.30 and USD 2.50 per million, and the 60,000 VND/USD ledger allowance. Reduced settlement remains disabled. Available headroom cannot restore consumed attempts. An older approval cannot acquire the revised cap.

The existing six replies averaged **64.884 VND** in reported components, with thinking and cache counts absent. Estimates for comparable turns remain separate from exposure and provider-posted debit. The exact combined output and thinking bound on the deployed streaming endpoint and posted charges remain **UNVERIFIED**. The Standard prices below are the last reviewed rates and must be refreshed before launch. [Public Gemini pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) · [Historical live usage](MVP_ACCEPTANCE.md#live-usage-latency-and-cost) · [Settlement policy](SETTLEMENT_POLICY.md)

| Sequence | Attempts | Maximum new reservation | Window | Example combined run cap | Example daily cap | Example monthly cap | Reported-component estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · Original vs Extended | 2 | 1,410.048 | 15 min | 10,095.624 | 1,410.048 | 10,095.624 | 129.768 |
| B · Remaining technical acceptance | 4 | 2,820.096 | 20 min | 12,915.720 | 4,230.144 | 12,915.720 | 259.536 |
| C · Owner character evaluation | 8 | 5,640.192 | 30 min | 18,555.912 | 9,870.336 | 18,555.912 | 519.072 |

All monetary values are VND. The example caps assume the opening exposure above, all three scopes on the same ledger day and month, and every allowed attempt booked at the full reservation. Full use would leave **11,444.088 VND** against the revised development ceiling. Recalculate from actual exposure before each scope. Add the scope allowance independently to cumulative, daily and monthly exposure, carrying pending reservations under the existing ledger rules. Stop if the caps do not fit the reviewed ceiling or the actual account/project limits.

## Before each scope

1. Refresh shared ledger exposure against the agreed day and month, including pending carry and any overrun flag. Take a read-only snapshot and retain the private evidence reference.
2. Verify the Gemini project and endpoint permission for `gemini-3.5-flash-lite`, the active billing tier and current Standard rates, available prepaid credit, auto-reload state, and project spend and quota limits. Compare available credit and project limits with the proposed scope. Save dated evidence privately without API credentials. Public prices alone cannot establish account readiness. Use owner-provided account evidence or the already approved account access for this check. Stop on missing or conflicting evidence, changed rates, or an unavailable model. No authenticated checks or provider requests were made during this preparation.
3. Obtain explicit owner approval for the **30,000 VND capacity** and unique, explicit **scope authorization**. Keep each approval and its evidence privately under a new ID. Bind each scope record to the capacity fingerprint. Issue the scope file just before execution with ISO 8601 issuance and expiry using an explicit offset. A change to scope, rate, cap or time requires another approval. Zero automatic retries and no provider cache creation.
4. Run only that scope. Stop on expiry, budget or attempt exhaustion, provider or accounting anomalies, a privacy or attribution error, or owner request. After exit, report results and inconclusive checks, collect owner feedback, and wait for the next scope's authorization.

## Exact Scope A procedure

Run the offline preflight from the repository root. It verifies the frozen packet against the current compiler, reports its digest, and prints current exposure and minimum exact caps without reading the Gemini key.

```powershell
Set-Location -LiteralPath 'D:\Project-17\LunarLive'
python -m scripts.run_extended_validation extended-ab-01 --preflight
```

With the snapshot above, the owner decision can be recorded as “I approve the 30,000 VND cumulative development capacity. I authorize Scope A on the frozen `extended-ab-01` packet for 15 minutes, two attempts, zero automatic retries, and up to 1,410.048 VND in new reservations. I approve combined, daily and monthly caps of 10,095.624 / 1,410.048 / 10,095.624 VND, subject to the billing and ledger refresh.” If refreshed amounts differ, review the updated exact caps with the owner before issuing the scope file.

After both approvals and successful checks, create the following files under the ignored `artifacts/private/phase125/` directory. Use unique IDs, preserve prior approval files, and record the owner decision and billing evidence alongside them.

- `development-capacity.json` has `policy` = `nguyet-development-v1`, `approval_id` = the approved capacity record ID, `owner_authorized` = true and `cumulative_vnd` = `"30000"`.
- Run the preflight again with `--development-capacity artifacts/private/phase125/development-capacity.json` to obtain the validated `capacity_fingerprint` and `packet_sha256`.
- `scope-a.json` has `phase` = `nguyet-mvp`, `scope` = `A`, the new scope `approval_id`, `capacity_fingerprint` and `packet_sha256` from that preflight, `issued_at` and `valid_until` 15 minutes apart, `max_requests` = 2, and `max_new_vnd` = `"1410.048"`. Use only the approved `combined_run_vnd`, `daily_vnd` and `monthly_vnd`. Set `input_usd_per_million` = `"0.30"` and `output_and_thinking_usd_per_million` = `"2.50"` after confirming those rates. Set `owner_authorized`, `billing_verified`, `permissions_verified`, `credit_verified`, `ceilings_verified`, `auto_reload_disabled` and `model_verified` to true only after each is verified.

```powershell
python -m scripts.run_extended_validation extended-ab-01 `
  --development-capacity artifacts/private/phase125/development-capacity.json `
  --authorization artifacts/private/phase125/scope-a.json
```

At exit, share only `artifacts/private/phase124/extended-ab-01/comparison-run/owner-review.json` with the owner for feedback. It exists only after both arms complete. Review the private technical evidence and lock the owner's feedback before unblinding. Stop after the comparison. [Scope A evidence procedure](EXTENDED_LIVE_VALIDATION_PLAN.md)

## Scopes B and C

After each preceding scope's report and owner feedback, issue a separate scope JSON with the refreshed caps and time window in the table. Use the same capacity fingerprint and prerequisite fields, omit `packet_sha256`, and set `scope`, `approval_id`, `max_requests` and `max_new_vnd` for the approved scope. Use separate private persistent directories.

```powershell
python -m src.cognitive.nguyet --provider gemini --scope B `
  --development-capacity artifacts/private/phase125/development-capacity.json `
  --authorization artifacts/private/phase125/scope-b.json `
  --directory artifacts/private/phase125/scope-b-session
```

Scope B uses the owner's messages to verify routing, isolation, attribution, context and status, cancellation, accounting and recovery. An interrupt attempt that finishes before cancellation leaves interruption inconclusive. [Scope B walkthrough](REMAINING_TECHNICAL_ACCEPTANCE.md)

```powershell
python -m src.cognitive.nguyet --provider gemini --scope C `
  --development-capacity artifacts/private/phase125/development-capacity.json `
  --authorization artifacts/private/phase125/scope-c.json `
  --directory artifacts/private/phase125/scope-c-session
```

Scope C gives the owner up to eight attempts to explore natural Vietnamese, character voice, emotion, humor, livestream awareness and continuity in the original terminal configuration. This yields initial qualitative evidence. [Scope C walkthrough](INTERACTIVE_CHARACTER_EVALUATION_PLAN.md)
