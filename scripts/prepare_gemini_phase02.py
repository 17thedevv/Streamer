"""Offline-only Phase 0.2 preparation. Never reads credentials or calls an API."""
import csv
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import yaml
from src.benchmark.schema import Case

ROOT = Path(__file__).resolve().parents[1]


def select_subset(cases):
    selected = []
    for category in sorted({c.category for c in cases}):
        dev = [c for c in cases if c.category == category and c.split == 'dev']
        multi = [c for c in dev if len(c.turns) > 1][:2]
        single = [c for c in dev if len(c.turns) == 1][:4-len(multi)]
        selected.extend(single + multi)
    assert len(selected) == 24 and all(c.split == 'dev' for c in selected)
    return selected


def main():
    destination = ROOT / 'benchmarks/phase02'
    destination.mkdir(parents=True, exist_ok=True)
    cases = [Case.model_validate_json(line) for path in sorted((ROOT/'benchmarks/datasets').glob('*.jsonl')) for line in path.read_text(encoding='utf-8').splitlines()]
    selected = select_subset(cases)
    manifest = {'status':'VERIFIED_OFFLINE', 'subset_ids':[c.id for c in selected],
                'categories':{k:sum(c.category==k for c in selected) for k in sorted({c.category for c in selected})},
                'heldout_reserved':36, 'dataset_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'benchmarks/datasets').glob('*.jsonl'))},
                'live_inference':'BLOCKED: missing key and account credit verification'}
    (destination/'subset_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8',newline='\n')
    (destination/'representative_dev.jsonl').write_text(''.join(c.model_dump_json()+'\n' for c in selected),encoding='utf-8',newline='\n')
    plan = {'phase':'0.2-A','base_commit':'288d23e','authorized_phase_cap_vnd':50000,
            'monthly_operating_target_vnd':140000,'reported_credit_vnd_approx':210000,
            'credit_eligibility_verified':False,'credit_expiration_verified':False,'account_rates_verified':False,
            'usd_vnd_verified':False,'holdout_enabled':False,
            'stages_vnd':{'smoke':2000,'representative_dev':8000,'paired_ablation':15000,'conversation_sessions':10000,'final_holdout':10000,'retry_and_fx_reserve':5000},
            'thinking_variants':['lowest supported level','next supported level'],
            'personality_variants':['compact','standard','extended'],
            'memory_variants':['none','scenario memory','scenario memory plus 8 synthetic distractors'],
            'design':'Paired contrasts; screen models first, vary one factor at a time; no automatic full factorial.',
            'expansion_gate':'Human review of naturalness, safety and diversity plus reconciled remaining budget; no automatic expansion.',
            'live_status':'BLOCKED','paid_consumption_vnd':0}
    (destination/'evaluation_plan.yaml').write_text(yaml.safe_dump(plan,sort_keys=False),encoding='utf-8',newline='\n')
    rows = [
      ['gemini-3.1-pro-preview','Pro',2,12,.2,'<=200K input; higher tier above threshold','quality anchor; preview'],
      ['gemini-3.6-flash','Flash',.75,3.75,.075,'promotion through 2026-12-31; doubles 2027-01-01','previous-generation comparator'],
      ['gemini-3.5-flash-lite','Flash-Lite',.3,2.5,.03,'standard text rate','efficiency comparator'],
      ['gemini-3.8-flash','Flash','','','','pricing UNVERIFIED in this snapshot','newest Flash discovered; prioritize price verification'],
      ['gemini-2.5-flash-lite','Flash-Lite legacy','','','','account access restricted to prior active users','do not assume Phase 0.1 access'],
    ]
    with (destination/'MODEL_COMPARISON.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['model','family','input_usd_per_million','output_including_thinking_usd_per_million','cache_read_usd_per_million','rate_scope','role','account_availability','quality','p95_ttft','first_usable_sentence','safety'])
        for row in rows:
            writer.writerow(row+['UNVERIFIED','NOT RUN','NOT RUN','NOT RUN','NOT RUN'])
    configs = ROOT/'configs/phase02'
    configs.mkdir(parents=True,exist_ok=True)
    for model,family,inp,out,cache,scope,role in rows[:3]:
        config={'provider':'gemini','adapter':'gemini','model':model,'base_url':'https://generativelanguage.googleapis.com/v1beta',
                'key_env':'GEMINI_API_KEY','owner_authorized':True,'billing_ceiling_verified':False,'research_permission_verified':False,
                'usage_schema_verified':False,'credit_eligibility_verified':False,'credit_expiration_verified':False,
                'limits_usd':{'run':0,'daily':0,'monthly':0},'authorized_phase_cap_vnd':50000,'budget_run_id':'phase02-gemini-total',
                'price':{'input':inp,'output':out,'cached_input':cache},'rate_scope':scope,
                'personality':'standard','output_token_ceiling':512,'input_token_ceiling':32768,
                'output_limit_parameter':'maxOutputTokens','timeout_seconds':30,'max_retries':0,'repeats':1,
                'parameters':{},'thinking_configuration_status':'UNVERIFIED: select only model-supported native setting before calls'}
        (configs/(model+'.yaml')).write_text(yaml.safe_dump(config,sort_keys=False),encoding='utf-8',newline='\n')
    (destination/'TRANSCRIPT_STATUS.json').write_text(json.dumps({'status':'NOT RUN','real_transcripts':0,'human_ratings':0,'reason':'API key missing; no account credit proof','export_destination':'benchmarks/results/private/phase02/','privacy':'Do not commit raw live responses or unblinding maps. Human-review exports require redaction review.'},indent=2),encoding='utf-8',newline='\n')
    print(json.dumps({'subset':len(selected),'heldout_reserved':36,'paid_calls':0,'status':'BLOCKED'}))


if __name__ == '__main__':
    main()
