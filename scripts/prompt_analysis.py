"""Prompt size sensitivity. Character/byte counts are not tokenizer measurements."""
import csv
import hashlib
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.character import load_prompt
from src.cost_model import D


def main():
    root=Path(__file__).resolve().parents[1]
    rows=[]
    for variant in ('compact','standard','extended'):
        prompt=load_prompt(variant)
        chars,byte_count=len(prompt),len(prompt.encode('utf-8'))
        rows.append(dict(variant=variant,unicode_characters=chars,utf8_bytes=byte_count,
                         tokens_assuming_4_chars_per_token=str(D(chars)/4),
                         tokens_assuming_2_chars_per_token=str(D(chars)/2),
                         monthly_prompt_vnd_at_2_chars_per_token_and_0_10_usd_per_million=str(D(chars)/2*D('.1')/D(1000000)*7200*26000),
                         sha256=hashlib.sha256(prompt.encode()).hexdigest(),status='ESTIMATED proxies; exact model tokenizer NOT RUN'))
    path=root/'research/PROMPT_LENGTH_ANALYSIS.csv'
    with path.open('w',encoding='utf-8',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    lines=['# Prompt length sensitivity','', 'Character and UTF-8 byte counts are VERIFIED local measurements. Token counts, costs and quality effects are not measured. The two/four characters-per-token assumptions are illustrative proxies, not bounds or Vietnamese tokenizer facts. They exclude viewer text, supplied memory, history and wire/hidden overhead.','', '| Variant | Characters | UTF-8 bytes | Assumed tokens at 4 chars | Assumed tokens at 2 chars |','|---|---:|---:|---:|---:|']
    for row in rows:
        lines.append(f"| {row['variant']} | {row['unicode_characters']} | {row['utf8_bytes']} | {row['tokens_assuming_4_chars_per_token']} | {row['tokens_assuming_2_chars_per_token']} |")
    lines += ['', 'At the illustrative two-characters assumption, the standard prompt alone is 1,381.5 tokens, leaving little room in the normal 1,500-input-token scenario for memory and history. The extended prompt exceeds that whole allowance. Even compact exceeds the light 1,000-input-token allowance under this assumption. Therefore the named workload scenarios are budget sensitivities, not evidence that these prompts fit them. Measure exact model tokens and add complete memory/history before projecting affordability.','', 'At 7,200 monthly calls and $0.10/M uncached input, moving from compact to extended adds about 11,840 VND/month under the two-character assumption; cache/write premiums change this. Mandatory safety/memory rules account for much of the compact prompt. Compression must be tested on dev for lost personality and safety performance, then frozen before held-out evaluation. No quality advantage for any variant is claimed: NOT RUN.','', 'Suggested experiment: same dev cases and supplied memories, all three variants, three trials per important scenario, bounded outputs/reasoning; human-blind naturalness, entertainment, identity/memory and severe-failure review; compare exact billed prompt tokens, costs and visible TTFT. Reuse the selected variant identically across candidate models.']
    (root/'research/PROMPT_LENGTH_ANALYSIS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8', newline='\n')
    print('Wrote three prompt size measurements and labeled cost proxies.')


if __name__=='__main__':
    main()
