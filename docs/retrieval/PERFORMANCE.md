# Local retrieval performance

**VERIFIED** on Windows 11, Intel Core i5-12450H (8 cores, 12 logical CPUs)
with 16 GB RAM, and an NVIDIA RTX 3050 Laptop GPU with 4,096 MiB. Python
3.13, SQLite 3.49.1, ONNX Runtime 1.28.0, NumPy 2.2.6 and tokenizers 0.23.1.
E5-small used the pinned INT8 ONNX graph and two CPU inference threads.
The [numeric report](performance.json) and [benchmark script](../../scripts/benchmark_rag.py)
record the synthetic workloads and timings.

| Stage | Samples | Median ms | P95 ms | P99 ms |
| --- | ---: | ---: | ---: | ---: |
| Cold verification, tokenizer and ONNX init | 1 | 1,144 | — | — |
| Warm query, batch 1 | 120 | 7.24 | 12.09 | 22.56 |
| Warm document, batch 1 | 100 | 8.42 | 25.43 | 27.86 |
| Warm documents, batch 16 | 36 | 93.63 | 103.48 | — |
| Grounded lexical retrieval | 120 | 4.24 | 4.72 | 5.12 |
| Fetch 80 scoped vector BLOBs | 120 | .39 | .59 | .92 |
| Exact cosine over 80 vectors | 120 | .17 | .40 | .79 |
| Selective fusion | 120 | .04 | .08 | .22 |
| Hybrid retrieval including eligibility and validation | 120 | 24.16 | 29.82 | 31.70 |
| Context compilation after retrieval | 120 | 14.31 | 17.15 | 19.76 |
| Retrieval and request compilation | 120 | 38.70 | 44.47 | 45.93 |

The same compiler measured 9.63 ms median for additive estimation and
79.85 ms for full serialization in a separate synthetic replay with 80
history inputs and 30 repeats. Selection matched at 16 items and 2,947
estimated tokens. That reproduces the additive benefit reported previously
(10.32 vs 75.72 ms) on a comparable newly generated fixture. The full RAG
path includes schema validation, candidate and evidence projection, and
SQLite reads. These timings end at compiled request generation, before
generative inference or expression.

The model files occupy 135.43 MB. Working set was 90.60 MB before the
session, 491.30 MB after initialization, and 504.14 MB after the warm
path with a 580.35 MB peak. Peak during the synthetic 100,000-row scan
was 732.78 MB. Warm back-to-back turns consumed average process CPU equal
to 1.91 fully occupied logical cores. Compiling beside a 16-document encoder
batch moved compiler P95 from 17.15 to 17.78 ms across 30 paired operations.
This exercised contention with the compiler. Continuous voice, avatar
contention and power draw were **NOT RUN**. GPU inference was **BLOCKED**
by the absence of a CUDA execution provider in this environment. The CPU
run made no model GPU allocation. Dedicated GPU resource requirements
for future workloads are **UNVERIFIED**.

## Scoped search scale

**VERIFIED** with seeded, normalized Float32 vectors in temporary SQLite
files. Timings include eligible ID batch fetching and exact cosine over
the entire stated scope (12 samples each). Synthetic insertion includes
vector generation and SQLite writes. It excludes model inference and
authoritative text rows, so it bounds the index component separately. The
80-record real E5 rebuild including four character notes took 770.35 ms.

| Eligible vectors | SQLite size MB | Insert ms | Reopen ms | Exact median ms | Exact P95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | .32 | 17 | 4.84 | .40 | .71 |
| 1,000 | 2.22 | 56 | 10.21 | 4.55 | 12.41 |
| 10,000 | 21.17 | 261 | 5.16 | 98.41 | 121.87 |
| 50,000 | 105.55 | 1,221 | 5.60 | 459.83 | 534.31 |
| 100,000 | 211.06 | 2,353 | 5.67 | 1,034.63 | 1,087.37 |

A transactional synthetic delete and insert took 2.73–9.49 ms.
At 10,000 eligible rows the scan consumes most of the 150 ms turn budget
before embedding, validation or compilation. At 50,000 it exceeds the
budget by itself. Global store growth is distinct from the per-viewer
eligible set. For the measured workload, scope partitioning and small local
collections justify exact search. A large per-viewer or shared corpus would
need scoped performance evidence before adopting a different index.

## Retention projection

**ESTIMATED** using 15 stream hours a week (60 per four-week month),
two candidate turns/minute, 100 recurring synthetic viewers, 2% durable
admission, 5% of admissions corrected, 2% removed, and 100–140 UTF-8 bytes
of fact text per retained record. Approximates index bytes at 2.11 kB per
vector plus fixed SQLite allocation. Corrections replace rows. Store size
also includes authoritative records, turn history, and SQLite overhead.

| Horizon | Candidate turns | Admissions | Corrections | Deleted | Retained | Index variable MB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Week | 1,800 | 36 | 2 | 1 | 35 | .07 |
| Month | 7,200 | 144 | 7 | 3 | 141 | .30 |
| Six months | 43,200 | 864 | 43 | 17 | 847 | 1.79 |
| Year | 86,400 | 1,728 | 86 | 35 | 1,693 | 3.57 |

The steady-state average is about 17 retained facts per viewer after a
year, though activity is unlikely to be uniform. At the measured median
batch speed, 151 monthly encodes including corrections correspond to
roughly 0.9 seconds of dense batch wall time under ideal full batches.
Live admission often uses singleton batches and rebuild includes SQL and
source reads. Repeated preferences use the existing deduplication and
correction policy. The duplicate-fact cap at compilation protects context.
Long-term relevance under real changing preferences and skewed audience
activity remains **UNVERIFIED**. Local electricity and hardware costs
remain outside the zero embedding API charge.
