# Nguyệt deep engineering checkpoint

The baseline was `a49e9ad` on `development/nguyet-marathon` and `70917f3`
on `master`. The development branch matched its remote. The baseline demo
completed with zero API calls, 279 tests passed and the workspace validator
confirmed the 36 preserved held-out cases.

## Adversarial findings and corrections

| Severity | Reproduction and cause | Verified correction |
| --- | --- | --- |
| P0 privacy | Observe a private display name and compile a public reply for the same ID. Recent private metadata became the public social name. | Public social projection uses the stable viewer ID. The visible chat retains its own public attribution. |
| P0 consent | A message mentions a preference and says “hãy nhớ” about another subject. A second fixture quotes only part of a combined claim. Both were eligible for durable admission. | Require the complete quoted consent clause and exact cited text. Reject fictional or revoked claims before temporary staging. The explicit operator path still requires the viewer's source and consent. |
| P1 replay | Observe an event, prune the timeline, reopen and redeliver the same ID. The event was admitted again when its journal row disappeared. | Keep a bounded 4,096-event receipt window across reopen. Admission, event and receipt roll back together on write failure. Older receipts can expire and explicit viewer deletion removes that viewer's receipts. |
| P1 state | An's private sad/listening state appeared in Bình's turn and An's public turn. | The normal launcher scopes emotion and intention by viewer, thread and visibility while keeping one monotonic revision. An resumes the saved private scope. Old unscoped state is neutralized on first scope selection. |
| P1 memory | Updating a preference required deleting the whole viewer. A match on “mình” could return unrelated facts, and topic-only callbacks missed. | `/correct` requires a new observed quote and retires the old evidence and conservatively dependent speech. Unrelated input and preferences survive. The optional grounded arm measures direct anchors, accent-fold fallback and a recent same-scope callback. |
| P1 reliability | An event-write error followed by a broken trace could kill the worker and leave script draining blocked. A second launcher could reopen the same DB during delivery. | Make failure traces best effort, handle worker exit and guard the normal persistent launcher with a session lock. Regressions exercise failed SQL writes, retry of the admission after rollback and release on close. |
| P1 audience | A single public chatter could fill all slots. Repeating the same pending message spent another slot. | Preserve FIFO among admitted messages, reserve capacity through a per-viewer public limit, and coalesce only exactly repeated pending public input from the same viewer and thread. Private input is unaffected. |
| P1 expression | Cancel between child creation and handle return, or between sink completion and the outer acknowledgement task. The store also accepted arbitrary text and allowed a completed update after interruption. | Own and reap child startup, avoid nested acknowledgment-task scheduling, and validate the exact monotonically acknowledged prefix and terminal status. Local device completion and scripted interrupt/failure tests cover the boundary. |
| P2 culture | “Ăn gà xong vào game lại bị gọi là gà.” The first, literal occurrence blocked lookup of the later gaming sense. | Match each eligible occurrence against its literal exclusions. No new records or trend claims. |
| P2 cost of compilation | The offline estimator reserialized all selected items on every candidate. | The default character estimator accumulates provably additive wire weights. Independent full serialization remains available for other estimators and matches the optimized IR under pressure. |

[Runtime](../../src/cognitive/runtime.py) · [Store](../../src/cognitive/store.py) · [Launcher](../../src/cognitive/nguyet.py) · [Regression reproductions](../../tests/test_deep_nguyet.py)

## Capability acceptance matrix

L0 missing, L1 design/interface, L2 minimal implementation, L3 robust offline
coverage, L4 realistic integrated operational evidence, L5 human validated.
Ratings apply to the capability under test. Current live and human acceptance
are **NOT RUN** for all rows. Historical owner evidence applies to the old
single-viewer path only.

| Capability | Baseline → checkpoint | Evidence and remaining limit |
| --- | --- | --- |
| Cognitive runtime | L3 → L3 | Scoped revisions, restart receipts, pause/cancel and SQL fault recovery. No platform delivery reconciliation. |
| Dynamic Context | L3 → L3 | Same IR and selection under optimized estimates. Original/Extended replay verifies trust and chronology. Live semantic effects remain unknown. |
| Persistent memory | L2 → L3 | Restart, nonadmission, correction, repeated preferences, privacy, deletion and bounded receipt tests. Durable facts still require an eligible source; automatic long-horizon consolidation remains open. |
| Character continuity | L2 → L3 | Scoped emotional state and acknowledged speech survive local reopen. Long-term fictional worldview evolution remains open. |
| Character intelligence | L2 → L2 | Twelve Nguyệt-specific comparisons isolate one value change and include endings, sarcasm, teasing and advice contrasts. Actual Vietnamese dialogue and intent understanding await review. |
| Cultural intelligence | L2 → L3 retrieval | Literal/slang conflict corrected and existing retrieval regression suite retained. Natural use, humor and editorial native review remain open. |
| Emotional continuity | L2 → L3 state | An's private emotion returns on her next private turn after a viewer switch and reopen. Appropriateness and gradual transitions remain open. |
| Conversational autonomy | L2 → L3 scheduling | One mock attempt per eligible viewer activity, silence/listening gate and cancellation on new input. Real initiative and bounded live cost remain open. |
| Social context | L2 → L3 privacy | Public names and context cannot inherit a private display alias or intention. No inference of closeness or sensitive viewer traits. |
| Multi-viewer experience | L2 → L3 local | FIFO, duplicate coalescing, one-chatter saturation, privacy and grouped fixture checks. Platform identity and sustained live fairness remain open. |
| Voice and expression | L2 → L3 software | Ten local cases, completed physical playback call, retained prefix and child cleanup tests. No perceptual acceptance or first audible sample measurement. |
| Reliability | L2 → L3 | Two- and six-hour accelerated product rehearsals, four-minute paced run and storage, provider and cancel faults. Full two-hour wall-clock rehearsal and production workload remain open. |
| Financial integrity | L3 → L3 | Mock/live guard, bound approval and conservative accounting regression suite. No shared ledger, authorization or provider change. Posted charges remain unverified. |
| Integrated product | L2 → L3 local | Normal terminal, `/state`, `/memory`, `/correct`, alternative mock profile, local voice and guarded reopen. Production interface and broadcast remain out of scope. |

## Measurements and further work

- **Regression.** The final code passed 294 tests under `python -m pytest -q`
  and passed the workspace validator. The 36 held-out cases and manifests,
  live accounting and authorization implementation, and default character
  configuration had no diff from the branch baseline.
- **Memory.** Across 61 authored development situations with restart, corrections,
  delayed or ambiguous callbacks, near-matches, public/private scope and deletion,
  the lexical arm selected the expected set in 29 cases and the grounded arm in
  61. Precision/eligible recall were 0.261/0.605 and 1.000/1.000 respectively.
  Both passed ownership and visibility checks. Mean context estimate moved from
  2,883.79 to 2,882.34. A bare callback initially selected a stale preference.
  The second pass bounded recalled cues to same-scope viewer input within 30
  minutes and required adequate anchor overlap on ambiguous topics. These are
  curated local cases, and the arm remains opt-in pending independent scenarios
  and real-output review. Existing durable entries migrate unchanged. This
  release does not retroactively audit prior consent.
  [Corpus](../../benchmarks/development/nguyet-memory.json) · [Replay](../../scripts/evaluate_deep_memory.py)
- **Character.** The twelve paired situations preserved identical user messages
  when only one worldview value changed. A separate Original/Extended compile
  passed the same cases with mean prompt estimates of 2,141.75 and 1,868.00.
  The authored criteria cover conversational endings, concrete perspective,
  mood, sarcasm and group disagreement. Semantic outcomes and native-speaker
  ratings remain **NOT RUN**. [Nguyệt comparison](../../scripts/prepare_deep_character.py)
- **Context.** On 30 runs with 80 eligible turns, independent full
  serialization took 75.72 ms median and the additive estimator 10.32 ms.
  Both produced 2,933 estimated tokens and all 15 selected items matched.
  Original and Extended retained 200/200 baseline history records across
  200 development turns and 15/15 on the three synthetic edges. Mean wire
  estimates were 2,622.61 and 2,331.78 respectively. Compiler savings and
  faster local selection do not establish a better reply. [Comparator](../../scripts/evaluate_context_optimization.py)
- **Reliability.** At two accelerated hours the worker presented 249 turns
  and reopened once. At six hours it presented 729 and reopened five times.
  Both reached queue depth eight, protected four slots from one flooder,
  retained 24 memories, 200 utterances and 100 traces, and booked zero
  reservations. Final DB sizes were 1,302,528 and 1,388,544 bytes. The final
  two-hour rerun measured 43.23 ms context p95 and 92.65 ms mock completion p95. The
  six-hour run used 36.38 CPU seconds, 1,094,385 traced Python allocation
  bytes at peak and 130.47 ms mock completion p95. The 240.02-second paced
  run presented 89 turns, reopened once and processed invalid output,
  disconnect, interruption and a SQL write fault. It used 3.42 CPU
  seconds and peaked at 632,755 traced bytes. The traced figures exclude
  native SQLite allocations. Mock delays include local processing and
  any host contention. [Workload](../../scripts/rehearse_nguyet.py)
- **Voice.** Microsoft An synthesized all ten authored cases. First completed
  WAV ranged from 0.758 to 1.183 seconds including PowerShell startup.
  WAVs ranged from 2.609 to 10.207 seconds; the mixed case played to
  completion in 5.701 seconds for 5.178 seconds of audio across two
  segments. Internal synthesis start and audible onset were **NOT RUN**.
  For the next listening comparison use the same corpus, compare names,
  prosody, code switching and interruption, and record the exact build,
  hardware, model and voice rights. eSpeak documents Vietnamese dialects
  and remains an untreated lightweight option. Piper documents Vietnamese
  ONNX models and requires individual voice/provenance review. Local
  neural alternatives have no measured quality or latency on this host.
  [Voice corpus](../../benchmarks/development/nguyet-voice.json) · [eSpeak languages](https://github.com/espeak-ng/espeak-ng/blob/master/docs/languages.md) · [Piper voices](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/VOICES.md) · [Piper licensing](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md)
  VieNeu-TTS v3 Turbo documents an ONNX CPU path and streaming benchmarks
  on a different machine. Its CPU path is a candidate for this 4 GiB VRAM
  laptop, with exact weights, preset rights, dependencies and actual latency
  still to be verified. This checkpoint used the installed voice and needed
  no model download. [VieNeu model matrix and benchmarks](https://github.com/pnnbao97/VieNeu-TTS)
- **Financial.** The following sensitivities use the historical Gemini
  rates, 60 monthly hours, no assumed cache, a mixture of reply lengths,
  additional idle responses and failed attempts. Input/output/thinking
  units and exchange rates are assumptions. The 230,000 VND LLM allocation
  is part of the 300,000 VND operating plan. [Operating budget](../phase-1/UPDATED_OPERATING_BUDGET.md) · [Calculation](../../scripts/evaluate_context_optimization.py)

| ESTIMATED scenario | Viewer replies/min | Extra idle / failed-attempt share | Input / output / thinking | Monthly attempts | VND at 26k / 60k per USD |
| --- | ---: | --- | --- | ---: | ---: |
| Light | 0.8 | 4% / 3% | 2,450 / 95 / 35 | 3,088 | 85,101 / 196,386 |
| Planned | 1.5 | 8% / 7% | 2,850 / 150 / 100 | 6,271 | 241,307 / 556,862 |
| Busy | 2.0 | 12% / 10% | 3,200 / 230 / 200 | 8,960 | 474,074 / 1,094,016 |

Installed local WAV synthesis had zero incremental provider charge in this
run. The payer's reservation remains a separate conservative liability
subject to authorized run/day/month caps. Failed-attempt allowance here is
a modeling assumption rather than a retry policy. Scope A requires fresh
capacity and exact session approval, followed by scoped B and C and owner
assessment. Before any broadcast, validate consent, moderation, platform
identity, posted charges, voice rights and realistic operational continuity.
[Existing live gates](../phase-1/LIVE_AUTHORIZATION_PROPOSAL.md)

## Reproduce and resume

```powershell
python -m src.cognitive.nguyet --ephemeral --grounded-memory --script configs/cognitive/nguyet-local-demo.txt
python -m scripts.evaluate_deep_memory
python -m scripts.prepare_deep_character
python -m scripts.evaluate_deep_voice --voice windows-vi
python -m scripts.rehearse_nguyet --duration 240 --interval 3 --real-time
```

Use `--profile-output` to write the opt-in worldview profile to a new file,
then pass it as `--character` with an ephemeral session or new directory.
The before/after review checked the changed cross-module contracts again.
It added tests for replay on reopen, concurrent writers, failed persistence,
late audio interruption, final speech acknowledgement and exact estimator
parity. The local review still leaves real dialogue, human voice acceptance,
platform integration, production load and long-term semantic consolidation
open.
