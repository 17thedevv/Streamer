"""Offline acceptance evidence: files, schemas, config safety, source links, secrets."""
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import yaml
from src.benchmark.schema import Case

ROOT=Path(__file__).resolve().parents[1]
REQUIRED=['research/'+name for name in ['PROVIDER_MATRIX.csv','PROVIDER_RESEARCH.md','COMMERCIAL_USAGE.md','SUBSCRIPTION_ANALYSIS.md','SOURCES.md','COST_ANALYSIS.md','COST_SCENARIOS.csv']]
REQUIRED += ['docs/phase-0.1/'+name for name in ['FINAL_REPORT.md','EVIDENCE_INDEX.md','ACCEPTANCE_CHECKLIST.md','BLOCKERS.md','RECOMMENDATION.md']]
REQUIRED += ['characters/reference/'+name for name in ['personality.yaml','system_prompt.md','behavior_rules.md','memory_policy.md']]


def main():
    assert all((ROOT/p).is_file() for p in REQUIRED), 'Missing required deliverable'
    cases=[Case.model_validate_json(line) for path in sorted((ROOT/'benchmarks/datasets').glob('*.jsonl')) for line in path.read_text(encoding='utf-8').splitlines()]
    assert len(cases)>=200 and len({c.id for c in cases})==len(cases)
    assert len({c.category for c in cases})==6
    assert all(sum(c.category==k and c.split=='heldout' for c in cases)>=6 for k in {c.category for c in cases})
    assert not ({c.family for c in cases if c.split=='dev'} & {c.family for c in cases if c.split=='heldout'})
    prompts=['\n'.join(t.content for t in c.turns) for c in cases]
    assert len(set(prompts))==len(prompts)
    manifest=json.loads((ROOT/'benchmarks/datasets/manifest.json').read_text())
    for key,record in manifest.items():
        assert hashlib.sha256((ROOT/f'benchmarks/datasets/{key}.jsonl').read_bytes()).hexdigest()==record['sha256']
    matrix=list(csv.DictReader((ROOT/'research/PROVIDER_MATRIX.csv').open(encoding='utf-8')))
    assert len({r['provider'] for r in matrix})>=15
    sources=json.loads((ROOT/'research/evidence/source_records.json').read_text(encoding='utf-8'))
    source_ids={r['id'] for r in sources}
    assert len(source_ids)==len(sources)
    assert all(set(r['source_ids'].split(';')) <= source_ids for r in matrix)
    models=list((ROOT/'configs/providers').glob('*.yaml'))
    assert len(models)>=5
    for path in models+[ROOT/'configs/benchmarks/mock.yaml']:
        config=yaml.safe_load(path.read_text(encoding='utf-8'))
        assert not config['owner_authorized']
        assert all(value==0 for value in config['limits_usd'].values())
        assert not config.get('billing_ceiling_verified',False)
    # Git excludes ignored local ledgers and response packets, including before first commit.
    files=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
    violations=[]
    for name in filter(None,files):
        path=ROOT/name
        if path.is_file() and path.suffix in ('.py','.yaml','.md','.toml','.json','.jsonl','.csv',''):
            value=path.read_text(encoding='utf-8',errors='replace')
            if re.search(r'(?:sk-[A-Za-z0-9_-]{20,}|AIza[A-Za-z0-9_-]{25,}|gsk_[A-Za-z0-9]{20,})',value):
                violations.append(name)
        assert not name.endswith(('.sqlite','.sqlite3','.db')) and '/private/' not in name
        assert name != '.env'
    assert not violations, f'Potential credential patterns in {violations}'
    report={'status':'VERIFIED_OFFLINE','cases':len(cases),'heldout':sum(c.split=='heldout' for c in cases),'multi_turn':sum(len(c.turns)>1 for c in cases),'providers':len(matrix),'source_records':len(sources),'candidate_configs':len(models),'credential_patterns_found':0,'paid_inference_calls':'NOT AUDITED by static validator; inspect phase ledger','real_model_quality':'NOT AUDITED by static validator','real_model_latency':'NOT AUDITED by static validator'}
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
