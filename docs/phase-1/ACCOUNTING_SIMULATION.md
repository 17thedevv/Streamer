# Offline accounting replay of the six owner requests

**VERIFIED offline** against the private Phase 1.2 export. All six original reservations and active settlements were 705.024 VND. The export records 15,078 input and 786 candidate-output tokens and lacks terminal thinking, cache and total counters. The existing paid ledger was opened read-only for integrity verification outside the replay. [Owner report](MVP_ACCEPTANCE.md)

| Turn | Original reservation (VND) | Reported component estimate (VND) | Strict shadow settlement (VND) | Conditional input-refined shadow (VND) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 705.024 | 48.516 | 705.024 | 148.266 |
| 2 | 705.024 | 54.492 | 705.024 | 153.342 |
| 3 | 705.024 | 77.880 | 705.024 | 158.580 |
| 4 | 705.024 | 65.922 | 705.024 | 163.872 |
| 5 | 705.024 | 70.332 | 705.024 | 169.182 |
| 6 | 705.024 | 72.162 | 705.024 | 169.362 |
| **Total** | **4,230.144** | **389.304** | **4,230.144** | **962.604** |

**ESTIMATED** — Input and output component prices use the approved USD 0.30 and USD 2.50 rates per million tokens and 60,000 VND/USD. Missing thinking is outside the reported-component estimate. The strict replay retains the entire reservation because the historical adapter did not preserve authoritative terminal frames, native response identity or the required endpoint guarantee. Exact provider charges remain **UNVERIFIED**.

The conditional replay supplies synthetic final-frame, response identity and reviewed-contract evidence around the real input/output counts. It holds all 768 output-plus-thinking units and calculates the possible input refinement. The recorded missing counters remain missing. This counterfactual quantifies the effect of a future reviewed policy.

| Scope | Booked ledger and strict shadow (VND) | Counterfactual if all six qualified (VND) |
| --- | ---: | ---: |
| Prior exposure retained | 4,455.432 | 4,455.432 |
| Six-request exposure | 4,230.144 | 962.604 |
| Combined exposure | 8,685.576 | 5,418.036 |
| Phase headroom under the existing 10,000 VND phase ceiling | 1,314.424 | 4,581.964 |
| Attempts left on the exhausted approval | 0 | 0 |

The counterfactual difference is 3,267.540 VND of simulated exposure. Further admission still requires each full reservation, available run/day/month headroom and a fresh authorization. Full Phase 1.2 live acceptance remains **BLOCKED**. [Settlement policy](SETTLEMENT_POLICY.md)

## Reproduce privately

```powershell
python scripts/replay_mvp_accounting.py artifacts/private/phase12/owner-session-01/technical-evidence-20261221T164647Z.json
```

The script reads the ignored export and emits aggregate usage and financial amounts plus per-turn amounts. It does not contact Gemini, read keys, open the paid ledger or write changes. [Replay code](../../scripts/replay_mvp_accounting.py)
