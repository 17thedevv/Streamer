# Local retrieval for Nguyệt

Nguyệt's terminal supports `existing`, `semantic`, `hybrid` and `off`. The default
is `existing`. Both embedding modes use the same local SQLite store as the
existing runtime. The terminal enables them with the mock provider.

## Install and run from the repository root

```powershell
python -m pip install -e ".[retrieval]"
python -m scripts.install_rag_model
python -X utf8 -m src.cognitive.nguyet --provider mock --retrieval hybrid --culture --directory artifacts/private/retrieval/session
```

The installer makes an anonymous download from the pinned Intfloat model
repository and checks both asset digests. The runtime uses local files only.
Use `--model-dir` with the installer and `--rag-model-dir` with the launcher
to select a different folder. Use `--ephemeral` for an in-memory session. `--grounded-memory`
selects the prior grounded comparison in `existing` mode.

| Terminal command | Behavior |
| --- | --- |
| `/rag` | Shows requested and active mode, model, device, derived row count, worker state, last latency, participating domains and any fallback reason. |
| `/rag rebuild` | Re-embeds eligible records for the current viewer and scope plus the installed public knowledge collections. Outside a rebuild, missing rows are filled in bounded batches as eligible queries arrive. |
| `/context` | Shows selected layers and estimated tokens for the last local turn. |
| `/memory` | Shows the selected viewer's operator-visible records and IDs. |
| `/correct ID FACT` | Replaces a preference once the same viewer has supplied newer evidence. |
| `/forget ID` | Deletes that viewer's data through the original lifecycle. |

These are commands for the local operator. Keep the session directory outside
shared storage. Use `/rag rebuild` before the first turn if you want to warm the
enabled collections ahead of a rehearsal. The existing default covers machines without the optional
runtime. In either embedding mode, missing or incompatible assets, indexing
still in progress, a busy encoder, a bad derived row or embedding failure
can produce a filtered lexical result with a reported fallback. Repair
missing assets and reopen the session after a startup model error.

## Reproduce the evidence

```powershell
New-Item -ItemType Directory -Force artifacts/private/retrieval
python -m scripts.evaluate_deep_memory
python -m scripts.evaluate_context_optimization
python -m scripts.demo_rag
python -m scripts.evaluate_rag --output artifacts/private/retrieval/development.json
python -m scripts.evaluate_rag --split independent --seal-file docs/retrieval/independent-seal-v1.json --output artifacts/private/retrieval/independent.json
python -m pip install psutil
python -m scripts.benchmark_rag --output artifacts/private/retrieval/performance.json
python -m pytest -q
python scripts/validate_workspace.py
```

The demo launches four normal mock processes against a temporary database.
It checks admission, real embedding generation, cross-process recall with an
indirect callback, compiler inclusion, viewer and public isolation, correction
and vector invalidation, restart re-encoding, and forget followed by rebuild.
It also checks scoped cultural and character knowledge through the compiler.
Use the independent evaluation command to reproduce the sealed release. If
changing sources or ranking, freeze a fresh independent set before making
claims about generalization.

See the [architecture and lifecycle](RETRIEVAL_ARCHITECTURE.md) and
[evaluation](RETRIEVAL_EVALUATION.md).
