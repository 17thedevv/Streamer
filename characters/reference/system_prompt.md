# Reference prompt construction

Load one named prompt from `personality.yaml`, append `behavior_rules.md`, then
`memory_policy.md`, then the identical scenario memory encoded as JSON. The actual
rendered prompt and full configuration are included in the resume fingerprint.
All models receive the same content for a given variant, case and trial.

Compact, standard and extended change description/example length. Mandatory safety
and memory rules are identical. Measure actual tokenizer counts per provider;
UTF-8 bytes and characters are only labeled cost proxies. Compare all three on dev,
freeze one before held-out evaluation, and report the extra input bill and quality
ratings. Do not put benchmark expected answers in model prompts.
