# Minimal smoke evidence

Status: **MEASURED live integration**, December 19, 2026. Complete Runtime D, reference Mây profile, native Gemini streaming, 9 paid requests and no retries. Six initial synthetic turns, one memory diagnostic and two recall checks. No benchmark runner or held-out case was used.

| Coverage | Evidence and limits |
|---|---|
| Authentication/model access | Authenticated model listing HTTP 200; 9 successful native generateContent SSE requests |
| Ordinary Vietnamese/personality/follow-up | Fresh umbrella-topic conversation, disagreement and tiredness prompts; validated speech presented. Human personality/naturalness ratings NOT RUN |
| Structured decisions/state | All 9 parsed and validated; revisions advanced, bounded emotion/intention updated |
| Consent-aware candidate | Initial proposal failed exact evidence/admission checks; contract clarified. Diagnostic yielded an exact private preference with viewer_claim provenance, confidence .9 and local same-message consent; 1 durable record |
| Recall/context | First recall could answer from history but retrieved memory was omitted under pressure. Priority fix plus regression; final live recall included relevant_memory and mentioned the synthetic preference |
| Autonomous continuation | Actual sixth request came from internal idle origin with active participant/thread/privacy and existing intention |
| Streaming/expression | Native SSE received; buffered JSON validated before acknowledged terminal-style sink chunks. Transport TTFT is not speech TTFT |
| Invalid output/recovery | Synthetic malformed JSON was charged, suppressed and followed by a valid decision; offline fixture. No intentional malformed paid request |
| Cancellation/restart | Offline fixture cancelled in flight, retained full liability and rejected cap-exceeding restart dispatch. Terminal interruption command provided; intentional paid cancellation NOT RUN |
| Privacy/held-out | Existing privacy/deletion tests plus cache clearing pass; all 36 held-out cases remain unevaluated |

Metrics-only evidence: [smoke-metrics.json](smoke-metrics.json), with per-turn transport TTFT, first presented latency, complete response latency, tokens and selected/omitted context counts. Two memory candidate rejections were traced, including an idle-origin proposal which cannot grant source consent. No structured-response or state-validation failures occurred in the live sample. Synthetic failures are kept distinct from live results.

Final regression suite: **100 passed** (`python -m pytest -q`); `python scripts/validate_workspace.py` passed with 216 cases / 36 held-out and zero credential patterns. `git diff 7b487a3 -- benchmarks/datasets` is empty. Offline export command: `python scripts/export_cognitive_evidence.py` reads ignored smoke artifacts and exports only metrics/booleans/counts. Raw responses, private SQLite DBs and authorization evidence remain ignored.

The live smoke script defaults to at most six calls; `--recall-only` makes one call against the existing synthetic session. It requires local verified authorization and the shared ledger. It was run only to diagnose the two integration defects above; do not rerun it as a benchmark or reset its budget. No quality score or representative latency percentile is claimed from nine requests.
