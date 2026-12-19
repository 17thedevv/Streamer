# Structured output and conversational expression

**UNVERIFIED causal hypothesis; VERIFIED offline request-format artifacts; live execution NOT RUN / BLOCKED.** Existing production/runtime contracts are unchanged.

Current Gateway.reason always requests application/json with Decision.model_json_schema. The runtime validates the complete Decision, then presents speech; low raw JSON TTFT is not the same as early usable dialogue. Decision includes optional proposals and memory metadata as well as speech. These requirements could influence expression or consume output capacity, but four valid greetings cannot establish that effect.

## Separate diagnostic specification

Compare unchanged configuration B on two fixed development cases, diag-greeting and diag-opinion. Use two paired repeats per case (eight requests) only after preceding state/context results justify the test and funding is separately approved. Fix the state condition before viewing format results. Restores/fresh stores keep the starting snapshot identical across request formats.

| Control | Speech-only diagnostic |
| --- | --- |
| Existing compiled runtime contract and Decision JSON schema | Derived diagnostic-only system text requesting plain speech; no Decision response schema |
| responseMimeType application/json | responseMimeType text/plain |
| Existing maxOutputTokens 768 and minimal thinking | Same requested limits/thinking |
| Model selects action and optional metadata | Validated nonempty text becomes Decision(speak); intentional validated empty output can only map to wait |
| Full Decision must validate | Wrap text in Decision with proposal=null, memory_proposals=[]; reuse Runtime.validate and snapshot-revision guard |

[structured-vs-speech-only.json](diagnostic-preparation/structured-vs-speech-only.json) includes one synthetic greeting example envelope for each format. [The system-text diff](diagnostic-preparation/structured-vs-speech-only.diff) shows the exact derivative edits. Existing profile/system source files are untouched. The viewer data message is identical. The derivative removes the JSON/proposal/memory-format paragraph, adds a plain-speech output instruction and adjusts the extra-fields wording, while preserving privacy, truthfulness, physical-experience and peer-conversation boundaries.

## Unavoidable differences

This is not perfect isolation of schema serialization. System output instructions, schema size, allowed action representation and metadata tasks differ. Equal output-token ceilings do not imply equal available speech capacity: JSON and metadata use tokens in the control. Empty speech cannot express the structured listen/wait distinction. Removing metadata tasks may change cognitive load, not merely the visible format.

Keep trials single-turn for this format experiment. Validate structured proposals through existing checks and apply no durable production state/memory writes in either arm. An ephemeral validation store may be used and discarded; never bypass validation to display text. A future live wrapper must distinguish a completed empty generation from safety blocking, truncation, cancellation, malformed transport and missing results. The existing adapter does not retain finishReason/modelVersion, so this distinction and provider accounting need a reviewed implementation before the speech-only arm is executable.

`validate_speech_only` in the offline preparer is a guard specification and unit-tested adapter: it rejects metadata-looking output, sensitive text, speech over the existing length limit and stale revision; it performs no inference, presentation, state mutation or persistence. It does not replace spending authorization. Current Gateway.reason is structurally JSON-only; bypassing it with a direct unbudgeted provider call is prohibited.

Future execution must use the same durable phase ledger, reserve all billable input/output/thinking liability, retain uncertainty, disallow retries/fallback and require an expiring fingerprint-bound authorization. No credential loading, HTTP transport or executable paid path is supplied in this preparation.

Compare raw transport TTFT separately by format, and compare first **validated, acknowledged** usable response using the same whole-response collector policy. Do not stream/display unvalidated plain text while buffering JSON. Record omissions, output length, parse/validation failures, silence and censorship/transport outcomes separately. Human reviewers see only opaque responses and scenario context, not format labels, traces or costs. No paid judge.
