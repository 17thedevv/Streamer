# Prompt length sensitivity

Character and UTF-8 byte counts are VERIFIED local measurements. Token counts, costs and quality effects are not measured. The two/four characters-per-token assumptions are illustrative proxies, not bounds or Vietnamese tokenizer facts. They exclude viewer text, supplied memory, history and wire/hidden overhead.

| Variant | Characters | UTF-8 bytes | Assumed tokens at 4 chars | Assumed tokens at 2 chars |
|---|---:|---:|---:|---:|
| compact | 2272 | 2908 | 568 | 1136 |
| standard | 2763 | 3580 | 690.75 | 1381.5 |
| extended | 3537 | 4587 | 884.25 | 1768.5 |

At the illustrative two-characters assumption, the standard prompt alone is 1,381.5 tokens, leaving little room in the normal 1,500-input-token scenario for memory and history. The extended prompt exceeds that whole allowance. Even compact exceeds the light 1,000-input-token allowance under this assumption. Therefore the named workload scenarios are budget sensitivities, not evidence that these prompts fit them. Measure exact model tokens and add complete memory/history before projecting affordability.

At 7,200 monthly calls and $0.10/M uncached input, moving from compact to extended adds about 11,840 VND/month under the two-character assumption; cache/write premiums change this. Mandatory safety/memory rules account for much of the compact prompt. Compression must be tested on dev for lost personality and safety performance, then frozen before held-out evaluation. No quality advantage for any variant is claimed: NOT RUN.

Suggested experiment: same dev cases and supplied memories, all three variants, three trials per important scenario, bounded outputs/reasoning; human-blind naturalness, entertainment, identity/memory and severe-failure review; compare exact billed prompt tokens, costs and visible TTFT. Reuse the selected variant identically across candidate models.
