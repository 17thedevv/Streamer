# Hybrid retrieval evaluation

**Decision.** Keep `existing` as the default. Offer selective hybrid as a
local experiment for grounded callback gaps and explicit cultural queries.
Its three additional exact sets on development did not repeat on the
independent set. The semantic arm exposed more potentially relevant evidence
with too many spurious selections for default context.

## Baseline and comparison

**VERIFIED** from `826e284fc29a14a822dd2a365453b8b9b36a3727`. The original
fixture reproduced 29/61 exact sets for keyword and 61/61 for grounded retrieval.
Selected precision and eligible recall were .261/.605 and 1.000/1.000.
Mean context estimates were 2,883.79 and 2,882.34. The baseline suite passed 294
tests and the workspace validator counted 216 cases and 36 held-outs.

The expanded development set has the 61 original cases plus 93 new Vietnamese
queries. The independent set has 28 separately authored judgments over 15
other records. Judgments were committed in `0087be9` before tuning. The source
and model [seal](independent-seal-v1.json) was committed in `f22c625` before the
first independent run. The conversational holdout was outside both evaluations.
The same eligible corpus and expected sets were used across memory arms on
each query. Results score what the compiler included. The replay uses binary
relevance, macro recall over positive queries, MRR and binary nDCG@5. Selected
precision uses emitted items as the denominator. Precision@5 uses five slots
per query. Abstention uses queries with empty expected sets.

| Memory arm | Dev exact /154 | Dev R@5 | Dev precision | Dev abstain | Independent exact /28 | Independent R@5 | Independent precision | Independent abstain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A Original keyword | 38 | .708 | .226 | .463 | 0 | .667 | .160 | .000 |
| B Existing grounded | 114 | .805 | .662 | .951 | 10 | .667 | .357 | .714 |
| C Contextual semantic | 48 | .938 | .263 | .146 | 3 | .952 | .222 | .143 |
| C1 Message-only semantic | 44 | .841 | .231 | .146 | 3 | .952 | .222 | .143 |
| D Reciprocal rank fusion | 44 | .965 | .263 | .171 | 1 | .952 | .212 | .000 |
| E Selective hybrid | 117 | .832 | .669 | .951 | 10 | .667 | .357 | .714 |
| F SQLite FTS5 plus BM25 | 58 | .708 | .315 | .756 | 4 | .714 | .239 | .286 |

**VERIFIED** on these fixtures. Development hybrid R@1/R@3 was .792/.832
versus .766/.805 for grounded. Independent hybrid and grounded both measured
.500/.667. Semantic MRR was .885 on development and .881 on independent,
versus hybrid .827/.587. Every arm produced zero tested scope or deletion
violations. The independent set measures relevance and abstention, with
dedicated lifecycle and cross-viewer cases in development and the
[privacy regressions](../../tests/test_retrieval.py).

| Case family | Grounded R@5 | Semantic R@5 | Selective hybrid R@5 |
| --- | ---: | ---: | ---: |
| Development indirect callbacks, 7 cases | .333 | 1.000 | .667 |
| Development paraphrases, 24 | .375 | .917 | .375 |
| Development mixed Vietnamese/English, 3 | .333 | 1.000 | .667 |
| Development missing diacritics, 5 | 1.000 | .200 | 1.000 |
| Development exact entities, 25 | 1.000 | 1.000 | 1.000 |
| Independent indirect references, 2 | .500 | .500 | .500 |
| Independent paraphrases, 13 | .615 | 1.000 | .615 |

The message-only arm achieved .500 R@5 on development indirect references,
compared with 1.000 after adding scoped cues. Selective hybrid admitted two
of those additional indirect matches and one mixed-language paraphrase.
Semantic's development false-positive rate on expected-empty queries was
85.4%. The selected hybrid and grounded arms both measured 4.9%. On
independent queries both measured 28.6%, with only seven expected-empty
cases. The result limits confidence in generalization. Exact-set hits can be
lower than recall because multiple plausible but unjudged items can enter
context. Full [quality metrics by category](quality-metrics.tsv) include
precision@5, MRR, nDCG@5, false positives and mean estimated input.

FTS5 was available with `unicode61 remove_diacritics 0`. Its development
query plus occasional fixture index update had median .234 ms and P95
.426 ms. It is a fast secondary reference. BM25 underperformed grounded on
exact sets, precision and abstention on both splits, so the product keeps
the existing contextual lexical path.

## Knowledge and context cost

**VERIFIED** on 18 cultural scenarios. Existing, semantic, and hybrid
produced 12, 11 and 13 exact sets, respectively. Hybrid preserved all six
exact-alias cases and added the definition of respawn. It abstained on all
six expected-empty cases, including literal food uses and a cue-less
ambiguous term. Semantic confused some active aliases and proposed a
slang sense for an ambiguous case. Culture remained opt-in and reactive
semantic routing required an alias or explicit definition request.

The [runtime demo](../../scripts/demo_rag.py) checked that a question about
wordplay receives an attributed fictional character note, a neutral bus
message receives no knowledge, and an explicit game definition receives the
reviewed culture snippet. The four character notes are a software
integration check. Character quality ratings and cultural generalization
are **NOT RUN**.

**ESTIMATED** using the existing offline compiler estimator. Mean input on
development was 2,921.95 grounded, 2,926.69 semantic and 2,921.64 hybrid.
Independent grounded and hybrid both averaged 2,967.54. The cultural
experiment increased the hybrid mean from 2,094.72 to 2,101.17. Equal
estimated context size can conceal different content when the budget
displaces history. Local E5 incurred zero embedding API charges and made
zero extra generative calls. Any future provider input charge depends on the
actual selected tokens and approved provider rates.

## Privacy and remaining evidence

**VERIFIED** in synthetic sessions. The tests cover public/private and
cross-viewer eligibility, deleted and corrected rows across reopen, evidence
visibility and consent, model fingerprint changes, bad length and NaN,
SQL rollback and retry, busy encoding, an injected encoder allocation
failure, and deletion during encoding.
Retrieved instructions remain in untrusted compiler data. The demo uses the
normal mock endpoint with real E5. It observes a vector removed by
correction, re-embedded on the next session, and absent after forget and
rebuild. Protected authorization, capacities, liabilities and all 36
held-outs remain as at the baseline.

**NOT RUN** under real system-wide RAM exhaustion or with powered-off
hardware. The failure checks use timeouts, invalid data and forced SQL errors.
Real E5 also encoded an over-length input within its truncation limit and
rejected a malformed Unicode surrogate before native tokenization.
Model weights and SQLite data stay local. Logical invalidation and the
operator trust boundary are covered in the [architecture](RETRIEVAL_ARCHITECTURE.md).
Real Gemini conversation effects, output robustness against embedded
instructions, viewer ratings and actual online cost are **NOT RUN** pending
separate authorization. Mock output validates the software path.

[Model selection](EMBEDDING_MODELS.md) · [Performance](PERFORMANCE.md) · [Reproduction](INTEGRATION_GUIDE.md)
