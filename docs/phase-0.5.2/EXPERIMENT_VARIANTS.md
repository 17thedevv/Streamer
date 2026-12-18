# Reproducible pragmatic experiment configurations

Status: VERIFIED offline preparation; live comparisons NOT RUN. Configurations are explicit experiment descriptions consumed by `scripts/verify_pragmatics.py`; they are not authorization files or a new live runner.

| Experiment | Profile | Culture | Pragmatics | Fingerprint prefix |
|---|---|---|---|---|
| [A](../../configs/experiments/pragmatic/A.json) | Original | Off | Existing contract | 66e96151cdc1 |
| [B](../../configs/experiments/pragmatic/B.json) | V2 | Off | Existing contract | 6974f8b49285 |
| [C](../../configs/experiments/pragmatic/C.json) | V2 | Reactive on | Existing contract | dffe98ac99e3 |
| [D](../../configs/experiments/pragmatic/D.json) | V2 | Reactive on | Enhanced guidance + attributed frame | 93f16ce4fa3a |

Full authoritative fingerprints are in [fingerprints.json](pragmatic-evidence/fingerprints.json). They include finalized relevant source hashes and change if those inputs change.

**All four experiments use complete context variant D.** These experiment letters must not be confused with the older A/B/C/D reduced context ablations. Mandatory continuity, cultural cue correction, privacy, consent, schema, provider, budgets and expression pipeline are shared. Creative cultural retrieval is off in all four to avoid another confound.

[common-generation.json](../../configs/experiments/pragmatic/common-generation.json) preserves the audited snapshot: `gemini-3.5-flash-lite`, minimal thinking, 768 output cap, conservative 32768 input ceiling, 30s timeout, JSON Schema, target 2500 and cultural budget 200. Temperature/top-p/safety/stop sequences stay omitted. No current availability, price, provider defaults or credit verification is claimed from this snapshot. Generation configuration is identical in all intercepted wire requests.

Fingerprints use canonical JSON over config, profile/guidance hashes, generation settings and relevant shared source/cultural release hashes. Dynamic scenario text/assumptions are recorded in the sanitized context fixture rather than treated as a fixed identity. Profile changes retain their Store fingerprint protections; use separate ephemeral sessions/fresh directories. Do not reset the shared paid ledger between future conditions.

Free mock equivalents, repository root:

```powershell
# A
python -m src.cognitive.lab --ephemeral --culture-off
# B
python -m src.cognitive.lab --ephemeral --character configs/cognitive/may-v2.yaml --culture-off
# C
python -m src.cognitive.lab --ephemeral --character configs/cognitive/may-v2.yaml
# D
python -m src.cognitive.lab --ephemeral --character configs/cognitive/may-v2.yaml --pragmatics configs/pragmatics/enhanced.yaml
```

For a reviewed fictional/simulated fixture, add the corresponding `--scene` and optional synthetic `--scene-description` to D. The marker is not proof of a real activity. These commands default to deterministic mock and cannot establish conversational quality. A later paid comparison must verify the actual local authorization/generation matches the frozen common settings; changing flags is not a billing authorization. C versus D tests the guidance/framing bundle, not each sentence independently.
