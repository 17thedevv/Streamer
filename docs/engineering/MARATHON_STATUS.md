# LunarLive development marathon

Review branch `development/nguyet-marathon` from `70917f3`. The baseline
matched `origin/master`, passed 265 tests and validated 216 cases, including
36 held-out cases. The integrated release uses the normal Nguyệt terminal.

## Local product readiness

| Workstream | Outcome | Evidence |
| --- | --- | --- |
| Repository and workflow | **VERIFIED**. The task scope replaces the Phase 0.4 restriction while maintaining owner, privacy, holdout and spending gates. | [AGENTS.md](../../AGENTS.md) · [Roadmap](../roadmap/ROADMAP_V2.md) |
| Text MVP and multi-viewer | **VERIFIED offline**. The mock terminal keeps private and simulated public turns distinct, preserves FIFO order through pause/resume, attributes replies, discards duplicate events before further inference, and bounds the queue. Existing tests cover invalid decisions, interrupted inference, clean shutdown and restarted history. | [Launcher](../../src/cognitive/nguyet.py) · [Local product tests](../../tests/test_nguyet_local_product.py) · [Terminal tests](../../tests/test_nguyet.py) |
| Persistent memory | **VERIFIED offline**. An says an eligible preference, the operator consents to store it, and a restarted session supplies it to An's context. Bình and public chat cannot read it. Forget invalidates the source and derived records. An can share and admit a replacement afterward. Fictional, revoked and unobserved preferences are rejected. | [Store](../../src/cognitive/store.py) · [Restart and isolation tests](../../tests/test_nguyet_local_product.py) |
| Character | **VERIFIED offline** for a missing context path. Nguyệt's default launcher had no cultural engine. `--culture` adds a reviewed reference for “xin vía” and adds none for a plain greeting. Current-source preparation produced 27 character gates and 24 grounding gates on development fixtures. **UNVERIFIED** whether personality, mood, register, cultural use or structured output affects the owner-observed generic style. The default profile and compiler stay in place. | [Culture test](../../tests/test_nguyet_local_product.py) · [Character preparation](../../scripts/prepare_character_diagnosis.py) · [Grounding preparation](../../scripts/prepare_livestream_grounding.py) · [Human rubric](../phase-0.5.2/HUMAN_EVALUATION_RUBRIC.md) |
| Autonomy | **VERIFIED offline**. Mock-only idle scheduling waits for activity, attempts one idle stimulus per eligible activity cycle, honors a model wait decision, attributes a synthetic continuation and preempts idle work on a new viewer message. | [Runtime](../../src/cognitive/runtime.py) · [Virtual-clock tests](../../tests/test_nguyet_local_product.py) |
| Reliability | **VERIFIED offline**. The two-hour accelerated rehearsal completed after fixing an utterance-retention off-by-one. Pruning now runs when creating a new utterance, preserving lineage through evidence retained by durable memories. A one-minute wall-clock run also passed. | [Rehearsal](../../scripts/rehearse_nguyet.py) · [Retention regressions](../../tests/test_nguyet_local_product.py) |
| Voice and integration | **VERIFIED offline**. The integrated launcher segmented validated speech, synthesized WAVs and awaited Windows playback. Fault fixtures verified that cancellation or a playback error preserves only the acknowledged prefix. Listening quality is **NOT RUN**. | [Voice sink](../../src/cognitive/voice.py) · [Audio regressions](../../tests/test_nguyet_voice.py) |
| Financial and live gates | **BLOCKED**. The 30,000 VND development capacity and exact Scope A session require explicit owner approval. B and C need their own approvals and prerequisites. The operating allocation remains 300,000 VND/month. This work made zero paid inference or token-count calls, used no provider credentials and made no shared ledger or authorization changes. | [Scope procedures](../phase-1/LIVE_AUTHORIZATION_PROPOSAL.md) · [Operating budget](../phase-1/UPDATED_OPERATING_BUDGET.md) |

## Run the local release

```powershell
python -m src.cognitive.nguyet --ephemeral --local-config configs/cognitive/nguyet-local.yaml --script configs/cognitive/nguyet-local-demo.txt
python -m scripts.rehearse_nguyet --duration 7200
```

For an interactive session omit `--script`. Reuse your private `--directory`
and viewer IDs for continuity or use `--ephemeral` for a clean session.
`--voice mock` plays a synthetic cue and `--voice windows-vi` requires a
Vietnamese system voice visible to PowerShell. `--autonomy`, `--culture`
and `--voice` are mock-only and can be saved in the
[local preset](../../configs/cognitive/nguyet-local.yaml).
Cross-session memory uses evidence-bound preferences and retained acknowledged
history. Corrections currently use viewer deletion followed by a fresh,
consented statement. Automatic consolidation and semantic recall of older
stories remain future work.

## Verification

- **VERIFIED offline.** `python -m pytest -q` passed 279 tests.
  `python scripts/validate_workspace.py` passed. All 36 held-out cases and
  their dataset manifests match the baseline.
- **VERIFIED offline.** The accelerated product-worker run submitted 263 events
  including duplicates, rejected four on overload and presented 248 of 251
  mock requests. The three remaining requests exercised invalid model output,
  disconnection and cancellation. The queue peaked at eight, selected context
  at 2,978 estimated tokens, and Python allocations at 679,787 traced bytes.
  Persistence reopened successfully. SQLite grew from 983,040 bytes at restart
  to 1,179,648 bytes at exit, with 200 events, 200 utterances and 100 traces.
  There were zero financial reservations. The accelerated run took 115.06
  seconds locally. That runtime includes memory tracing and offline processing.
- **VERIFIED offline.** `--duration 60 --real-time` completed in 60.02 seconds
  with 10 presentations, all three injected faults and a successful restart.
  A full two-hour wall-clock run is **NOT RUN**. In the separate legacy
  scheduling simulator, the adaptive strategy's modeled p95 delay was 35
  seconds and the synthetic budget exhausted. That fixture predates the
  product-worker workload and provides scheduling evidence under its
  assumptions. Provider latency and production operating cost remain
  **UNVERIFIED**.

## Voice foundation

The test machine has about 16 GiB RAM and an RTX 3050 Laptop GPU with 4 GiB
VRAM. PowerShell 7 discovered Microsoft An (`vi-VN`), while Windows PowerShell
5.1 exposed only legacy English voices on this machine. A synthetic
Vietnamese line produced 79,910 frames at 22,050 Hz (3.62 seconds), took 1.87
seconds to synthesize in one observation, and received synchronous playback
acknowledgment. The whole-WAV result includes process startup. First audible
sample latency, pronunciation, emotion, pacing and voice consistency still
need listening and timing trials. [Windows voices](https://support.microsoft.com/vi-vn/accessibility/windows/narrator/appendix-a-supported-languages-and-voices) · [WAV synthesis API](https://learn.microsoft.com/en-us/dotnet/api/system.speech.synthesis.speechsynthesizer.setoutputtowavefile)

The normal launcher also completed a mock reply through Microsoft An with
zero API calls. In one silent-WAV device check, cancellation returned in
8 ms after the request to cancel. Acoustic cancellation-to-silence remains
**NOT RUN**.

| Candidate | Fit and open evidence |
| --- | --- |
| Windows Vietnamese voice | Selected for local integration because the voice and playback system were already available. CPU-based WAV segments have zero incremental provider charge and require no model download. The adapter queues one segment at a time to keep cancellation and attribution simple. Suitability for broadcast and commercial rights are **UNVERIFIED**. |
| eSpeak NG | Local alternative with Vietnamese regional voices and WAV output. The engine and distribution license are documented. Naturalness, expressiveness and latency were **NOT RUN** on this machine. [Language list](https://github.com/espeak-ng/espeak-ng/blob/master/docs/languages.md) · [Engine and license](https://github.com/espeak-ng/espeak-ng) |
| Piper voices | Local neural candidate. Engine and model terms need individual verification, including the recording datasets used to train the Vietnamese voice. The work used no model download or listening comparison. [Piper commercial-use guidance](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md) |
| Azure Speech | Lists Vietnamese voices and documents streaming formats and per-character billing. Region, actual cost, prosody and cancellation measurements need separate authorization and evaluation. At 7,200 replies of 100–200 characters, the 50,000 VND allocation implies an **ESTIMATED** ceiling of about 34,700–69,400 VND per million characters before fees. [Language support](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support#text-to-speech) · [Billing and audio formats](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/faq-tts) |

## Reproduction and remaining gates

- Historical comparison manifests still check their frozen sources and can be
  reproduced from the baseline checkout. To prepare fresh offline context
  artifacts, use `python -m scripts.prepare_character_diagnosis --current-output <new-directory>`
  or `python -m scripts.prepare_livestream_grounding --current-output <new-directory>`.
  The new output hashes the current sources. Historical live approval binding
  stays on the frozen path.
- Before a real-viewer trial, complete the authorized Scope A pair and owner
  review, the Scope B live routing, interruption, recovery and accounting
  checks, and the Scope C qualitative session. Obtain posted-charge evidence
  and verify budget feasibility and dialogue quality. Audio needs Vietnamese
  listening, cancellation-to-silence measurements, measured operating cost and
  appropriate voice rights before public use.
- Before exposing the runtime to a public audience, authorize and verify platform
  identity and privacy, moderation, broadcast controls, workload and real-duration
  recovery. Simulated viewers use operator-provided IDs and bounded FIFO. Platform
  identity resolution and live audience fairness remain untested.

The project and workflow skills guided scope and Git delivery. Cognitive and
memory skills exposed missing controls and data lifecycle gaps. Character and
evaluation skills separated compiled treatment from actual behavior. The
memory and livestream skill inventories now reflect the local launcher.
The inference-budget skill preserved the approval and evidence boundaries.
