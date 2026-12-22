# Nguyệt Gemini settlement policy v1

**VERIFIED offline.** Policy ID `nguyet-gemini-v1`. Applied settlement remains full conservative. Responses, usage-based differences and posted-charge assessments are separate shadow records. [Implementation](ACCOUNTING_IMPLEMENTATION.md)

## Provider evidence

The adapter tracks candidate finish reasons and reads cumulative provider counters as snapshots. Only a single snapshot carried on a finish frame or on a later frame can become final, after clean stream completion. Earlier usage remains diagnostic. An accepted legacy end marker without a candidate finish reason supplies no authoritative final usage. Terminal errors, decreasing counters and conflicting response identities prevent a narrower assessment. Missing fields remain omitted, explicit zero remains zero, and invalid values such as null, negative, boolean or string counts produce evidence flags.

The evaluator checks that cached input is a subset of prompt input. Total tokens cover prompt, candidate output, thoughts and tool-use prompt units. A total smaller than known components, or a total inconsistent with all present components, is contradictory. Complete pricing requires explicit input, output, thinking and cache counts and a corroborating total. This text path has no tools enabled. Positive tool-use counts remain unpriced. A missing thinking count cannot be filled from a prior frame, a total difference or minimal thinking settings. [GenerateContent response metadata](https://aistudio.google.com/api-reference/generate-content#Response)

Reported token cost is a dated-rate estimate of valid reported components. For the enabled authorization format there is no approved cached rate, so live estimates price reported input at the full rate even when a cached subset is reported. The offline evaluator can apply a reviewed cached rate. A provider tier differing from the agreed price suppresses the estimate. The system records that estimate separately from the evidence used to classify liability.

## Versioned shadow decisions

| Decision | Required evidence and proposed amount |
| --- | --- |
| Full conservative | A valid completion where endpoint evidence is insufficient or the provider identity is unverified. Keep the original reservation. |
| Verified input | Reviewed full-response input, an independently verified combined output and thinking limit for the exact deployment, matching model version, tier and pricing, and a response identifier. Price all input at the full rate and retain all 768 output/thinking units. |
| Complete usage | Verified input conditions plus explicit valid and priceable input, output, thinking and cache counts, with a consistent total. Price at the reviewed rates. This remains a usage estimate. |
| Unknown liability | Pre-dispatch failure after reservation, timeout, malformed or interrupted stream, untrusted terminal usage or contradictory evidence. Keep the full reservation. The same policy conservatively retains the hold for an actual HTTP rejection because automated zero settlement is outside this implementation. |
| Verified provider charge | An independent reviewer supplies a gross USD charge matched to the immutable reservation and native provider response ID, with both provider-record and review references. A mismatch leaves an unknown hold. A verified amount above the reservation is flagged in shadow. There is no active receipt ingestion or historical adjustment. |

An authenticated project aggregate is insufficient as request-level evidence. Keep promotional credits, fees, provider currency and actual debit separate from local planning conversion. [Billing audit](COST_ACCOUNTING_AUDIT.md#independent-billing-evidence)

## Activation decision

**BLOCKED.** Google's thinking guide describes a combined `max_output_tokens` cap with Interactions API examples. The v1beta GenerateContent specification describes `maxOutputTokens` as a response candidate limit. Google Developers Forum guidance supports combining thinking and output in the related Flash-Lite Developer API discussion about `generateContent`, but does not explicitly establish the hard bound for our Standard `v1beta:streamGenerateContent` structured-response path with `thinkingLevel: minimal`. The six historical streams lack thinking and total counts, so they cannot resolve the contract. No new requests were used to investigate this. [Thinking limit guide](https://aistudio.google.com/docs/thinking#token-limits) · [GenerateContent REST API](https://aistudio.google.com/api-reference/generate-content) · [Flash-Lite Developer API discussion](https://discuss.ai.google.dev/t/gemini-3-5-flash-lite-counttokens-pricing-quota-schema-coverage-and-thinking-cap/189068)

Request-specific admission also remains **BLOCKED**. The offline `shadow_preflight` accepts only an unexpired bound with a timezone-aware deadline, matching frozen request digest, count endpoint, model version, tier and independent coverage review. Stale or mismatched evidence returns the original amount. The interface has no network client and does not feed Budget. Local context estimates never qualify as a funding bound. [CountTokens REST contract](https://aistudio.google.com/api-reference/tokens/count-tokens)
