# Local embedding model selection

Official cards and repository artifacts consulted on 2026-12-23. Only the
selected E5-small asset was downloaded and benchmarked on this host.

| Candidate | Retrieval contract and provenance | Decision |
| --- | --- | --- |
| Intfloat multilingual E5-small | MIT. Multilingual XLM-R family, 12 layers, approximately 118M parameters, 384 dimensions, 512 input tokens. E5 expects `query:` and `passage:` prefixes in any language, with masked mean pooling and L2 normalization. The card includes Vietnamese Mr. TyDi retrieval. | **VERIFIED** with officially published quantized ONNX and tokenizer. Pinned CPU assets total 135,429,554 bytes. [Model card](https://huggingface.co/intfloat/multilingual-e5-small) · [Pinned artifacts](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx) |
| Intfloat multilingual E5-base | MIT. Multilingual XLM-R family, approximately 278M parameters, 768 dimensions and 512 input tokens. Same E5 prefix, pooling and normalization. The official card includes Vietnamese Mr. TyDi retrieval and the repo provides ONNX artifacts. | **ESTIMATED** full weights approximately 1.1 GB. Doubles Float32 vector bytes relative to small. Revisit if a Vietnamese offline comparison demonstrates a meaningful gain. Local latency, working set and dialogue **NOT RUN**. [Model card](https://huggingface.co/intfloat/multilingual-e5-base) · [ONNX assets](https://huggingface.co/intfloat/multilingual-e5-base/tree/main/onnx) |
| BAAI BGE-M3 | MIT. XLM-R large family, approximately 568M parameters, 1,024 dimensions and up to 8,192 tokens. Provides dense, sparse and multi-vector retrieval without a query prefix. Its multilingual evaluations motivate a future Vietnamese comparison. | **ESTIMATED** full weights approximately 2.27 GB. The short local records and modest corpus gave little reason to pay the additional footprint or integrate its sparse and multi-vector paths. Local CPU, compatibility of a selected ONNX/INT8 export and GPU fit **NOT RUN**. [Model card](https://huggingface.co/BAAI/bge-m3) · [Official implementation](https://github.com/FlagOpen/FlagEmbedding) |
| Sentence Transformers multilingual MiniLM-L12-v2 | Apache-2.0. Multilingual 12-layer MiniLM, approximately 118M parameters, 384 dimensions and 128 input tokens. Sentence Transformers mean pooling, without E5 prefixes. The training objective emphasizes multilingual paraphrase similarity. ONNX assets are published. | The selected E5 artifact has a retrieval-specific contract and upstream Vietnamese retrieval evidence. Comparative Vietnamese quality, RAM and latency on this host **NOT RUN**. [Model card](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) · [ONNX assets](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/tree/main/onnx) |

The pinned Intfloat revision is `614241f622f53c4eeff9890bdc4f31cfecc418b3`.
The repository verifies SHA-256 of `model_qint8_avx512_vnni.onnx` and
`tokenizer.json` before use. ONNX Runtime loaded this artifact on the
tested Core i5 with the CPU provider and two intra-operation threads. Other
hosts and providers require verification. The development environment
contained PyTorch, but the implementation uses only ONNX Runtime, NumPy and
the tokenizer in the optional retrieval extra. The torch and Sentence
Transformers inference paths were **NOT RUN**. The small model also has
community exports, which would require adapting and checking their
pooling/normalization contract. [Community ONNX repository](https://huggingface.co/Xenova/multilingual-e5-small/tree/main/onnx)

The listed upstream licenses permit commercial use subject to their terms.
Retain the relevant notices if redistributing model assets and verify the
exact artifact's origin and notices. The checkout distributes implementation
and an installer. It records the upstream revision and asset digests and
keeps weights local. Future upstream release cadence and long-term
maintenance for these models are **UNVERIFIED**. [MIT terms](https://opensource.org/license/mit) · [Apache 2.0 terms](https://www.apache.org/licenses/LICENSE-2.0)
