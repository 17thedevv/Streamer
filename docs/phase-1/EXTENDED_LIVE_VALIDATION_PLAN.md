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

After a separate authorization and capacity review, prepare a narrow one-shot execution path using the existing gateway, attempt counter, runtime validator and presentation sink. Restore **independent copies of the starting snapshot** for the two arms. Verify the snapshot, selected IDs and wire digest against the private plan before each attempt. Keep Extended in this experimental runner. The default launcher and profile stay in the original condition. Stop on a diverging wire digest, an unexpected tier or model, a failed or interrupted first arm, or a missing accounting record. Do not auto-retry or use the first response as the other arm's history.

The operator should use actual acknowledged utterances and explicit silence outcomes to fill the neutral slots in the private presentation order. Keep usage, costs, order, context IDs and labels in the operator record. The `blind_packet` helper excludes operational fields and requires a complete pair to produce a filled review packet. Have the owner lock their feedback before revealing the arm assignment.

## Record and decision

- Per arm, retain the request ID, provider model/version, service tier, native field presence and final provider input/output/thinking/cache counts. Mark missing categories **UNVERIFIED**. Record selected/omitted IDs and scopes for completeness.
- Record transport TTFT as first structured chunk, first acknowledged speech and full response latency. Preserve the measurement origins and write null speech timing for silence. Capture exact acknowledged dialogue privately. Include provider finish status and runtime errors. One early stream order can affect timing or incidental cache hits, so record both.
- Report estimated token cost at verified rates with missing categories visible, actual reservation and full conservative settlement as separate amounts. Independently posted debit remains unverified unless a matched record becomes available. [Settlement policy](SETTLEMENT_POLICY.md)
- Ask which reply better carries the same story, remembers the relevant detail, sounds like Nguyệt, and avoids pretending the imagined scene is real. Note a specific defect or strength with the verbatim evidence. Two responses can flag a regression and measure input on one fixture. Quality equivalence and general latency remain untested.

**BLOCKED for execution** by the 10,000 VND phase ceiling, a 95.624 VND headroom gap, and the need for fresh approval. The one-shot live path and provider evidence are **NOT RUN**. [Proposal A](LIVE_AUTHORIZATION_PROPOSAL.md)
