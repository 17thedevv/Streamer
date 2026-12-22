# Extended context preliminary live validation

**VERIFIED offline. NOT RUN live.** The prepared pair changes only context compilation. It uses the final turn of the existing two-turn development case `dev052-autonomy-03`, a callback to an unfinished story about an umbrella. Both arms receive the same synthetic acknowledged reply, consented umbrella preference, curious state with a continue-story intention, private viewer and simulated livestream frame. The earlier reply is fixture text. The starter history tests a specific recall and lets the owner judge initiative, grounding and natural Vietnamese. [Development fixture](../../benchmarks/phase052/development_scenarios.jsonl)

| Arm | Compiler | Selector estimate | Full-wire weight | Selected items |
| --- | --- | ---: | ---: | ---: |
| A | Original | 2,477 | 2,941.50 | 12 |
| B | Extended | 2,069 | 2,534.00 | 12 |

The selected IDs match, including the two earlier viewer statements, the acknowledged reply and the consented memory. The compiler output hashes differ as intended. The same event, profile, emotional state, history, viewer, memory and operator frame come from one frozen, in-memory SQLite snapshot. Both use Gemini 3.5 Flash-Lite Standard via the existing Developer API streaming endpoint, with the current structured Decision schema, 768 output setting and minimal thinking. The estimates describe this fixture. Provider input savings and conversational quality are unverified. [Phase 1.2.3 comparisons](ADAPTIVE_CONTEXT_EVALUATION.md)

## Offline packet and review procedure

```powershell
python scripts/prepare_extended_validation.py extended-ab-02
```

The script creates an ignored private directory containing `starting-context.sqlite`, `operator-plan.json` and `owner-review-template.json`. The first prepared packet is `extended-ab-01`. The operator plan contains both compiled messages, their wire digests, independent random dispatch and presentation orders, schema, snapshot digest, item IDs and omissions. Keep it and the database from the owner during blind review. The template has neutral slots and a common context. The packet is offline-only and cannot dispatch or authorize requests. [Preparation script](../../scripts/prepare_extended_validation.py)

Scope A now has an offline-tested one-shot runner. It verifies both request digests against the frozen packet before opening the gateway, claims the packet once in the shared ledger, and restores an independent copy of the starting snapshot for each arm. The existing runtime validates and acknowledges each actual reply. Extended remains opt-in through this runner. The default terminal uses Original. The runner stops on packet mismatch, an unexpected reported model or tier, failed or interrupted execution, missing final input or output counts, or missing accounting evidence. It makes zero automatic retries. [Runner and preflight](../../scripts/run_extended_validation.py) · [Exact authorization and launch steps](LIVE_AUTHORIZATION_PROPOSAL.md#exact-scope-a-procedure)

The ignored `comparison-run` directory holds each attempted arm's evidence and SQLite state. A complete pair creates `owner-review.json` from acknowledged utterances or explicit silence in the frozen presentation order. Share only that file during review. Lock the owner's feedback before opening the operator plan for unblinding. An interrupted or failed pair remains unscored. An isolated partial result cannot restart the frozen pair.

## Record and decision

- Per arm, retain the request ID, provider model/version, service tier, native field presence and final provider input/output/thinking/cache counts. Mark missing categories **UNVERIFIED**. Record selected/omitted IDs and scopes for completeness.
- Record transport TTFT as the first structured chunk, first local sink acknowledgment and full response latency. The local acknowledgment precedes the separate owner review. Speech timing is null for silence. Capture exact acknowledged dialogue, provider finish status and runtime errors privately. Keep the dispatch order because it can affect timing or incidental cache hits.
- Report estimated token cost at verified rates with missing categories visible, actual reservation and full conservative settlement as separate amounts. Independently posted debit remains unverified unless a matched record becomes available. [Settlement policy](SETTLEMENT_POLICY.md)
- Ask which reply better carries the same story, remembers the relevant detail, sounds like Nguyệt, and avoids pretending the imagined scene is real. Note a specific defect or strength with the verbatim evidence. Two responses can flag a regression and measure input on one fixture. Quality equivalence and general latency remain untested.

**BLOCKED for execution** pending approval of the revised capacity, a fresh Scope A approval and current account checks. The runner passed offline transport tests. The actual Gemini comparison is **NOT RUN**. [Scope A approval](LIVE_AUTHORIZATION_PROPOSAL.md)
