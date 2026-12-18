"""Offline V1/V2 compilation, historical continuity reproduction and evidence."""
import asyncio
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import types
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import yaml
from src.cognitive.contracts import Profile,Event
from src.cognitive.context import build,compile_messages,ContextOverflow
from src.cognitive.store import Store
from scripts.audit_character_context import capture,seed

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/phase-0.5.2/v2-evidence'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(name):return Profile.model_validate(yaml.safe_load((ROOT/f'configs/cognitive/{name}.yaml').read_text(encoding='utf-8')))
def describe(ir):return {'minimum_required_tokens':ir.get('minimum_required_tokens'),'estimated_input_tokens':ir['estimated_input_tokens'],'target':ir['target'],'layers':dict(Counter(i['layer'] for i in ir['included'])),'omitted':ir['omitted']}

def pressure(profile):
    s=Store(':memory:',profile)
    s.observe(Event(id='social-source',viewer='synthetic-viewer',text='synthetic',private=True,at=99))
    s.relationship('synthetic-viewer','Synthetic continuity marker',sources=['social-source'])
    s.mutate(0,emotion='trầm lắng',intention='listen')
    for index in range(24):seed(s,index,'Dữ liệu giả lập về công việc và tâm trạng. '*8,'[Lịch sử giả lập phục vụ đo lựa chọn context.] '*8)
    e=Event(id='pressure-current',viewer='synthetic-viewer',thread='audit',private=True,text='Mình cần được nghe, chưa cần lời khuyên.',at=300);s.observe(e)
    return s,e

async def main():
    OUT.mkdir(parents=True,exist_ok=True)
    a,b=load('reference'),load('may-v2')
    old=types.ModuleType('src.cognitive._context_audit_baseline');sys.modules[old.__name__]=old
    code=subprocess.check_output(['git','show','2fac2a9:src/cognitive/context.py'],cwd=ROOT).decode()
    exec(compile(code,'context-at-2fac2a9.py','exec'),old.__dict__)
    s,e=pressure(a);before=old.build(a,s,e);after=build(a,s,e)
    assert {'self','intention','social'}<={i['id'] for i in before['omitted']}
    assert {'current_self','active_intention','social_context'}<={i['layer'] for i in after['included']}
    config=json.loads((ROOT/'docs/phase-0.5.2/evidence/audit-summary.json').read_text(encoding='utf-8'))['active_local_configuration']
    pressure_rows={}
    for label,p in [('original',a),('v2',b)]:
        store,event=pressure(p);ir=build(p,store,event)
        pressure_rows[label]=describe(ir)
        (OUT/f'{label}-long-context.json').write_text(json.dumps({'status':'VERIFIED_OFFLINE; synthetic history; no inference','context':ir,'native_request':await capture(compile_messages(ir),config)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    scenarios=[json.loads(t) for t in (ROOT/'benchmarks/phase052/development_scenarios.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(scenarios)==100
    comparisons=[]
    for case in scenarios:
        row={'id':case['id'],'category':case['category'],'quality':'NOT RUN','variants':{}}
        for label,p in [('original',a),('v2',b)]:
            store=Store(':memory:',p)
            seed(store,0,case['viewer_turns'][0],'[SYNTHETIC RESPONSE SLOT: not generated or expected dialogue]')
            e=Event(id='current',viewer='synthetic-viewer',thread='audit',private=True,text=case['viewer_turns'][1],at=102);store.observe(e)
            ir=build(p,store,e)
            row['variants'][label]=describe(ir)
            if case['id']=='dev052-personality_consistency-01':
                (OUT/f'{label}-addressing-context.json').write_text(json.dumps({'status':'VERIFIED_OFFLINE; no inference','context':ir,'native_request':await capture(compile_messages(ir),config)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            store.db.close()
        comparisons.append(row)
    assert not subprocess.check_output(['git','diff','2fac2a9','--','configs/cognitive/reference.yaml','configs/cognitive/phase051-authorization.example.json','benchmarks/datasets','benchmarks/phase052','src/cognitive/gateway.py','src/providers'],cwd=ROOT).strip()
    profile_hash=sha(ROOT/'configs/cognitive/reference.yaml')
    assert profile_hash==json.loads((ROOT/'docs/phase-0.5.2/evidence/audit-summary.json').read_text())['profile_sha256']
    report={'status':'VERIFIED_OFFLINE','baseline':'2fac2a9','paid_calls':0,'heldout_evaluated':0,'profile_sha256':{'original':profile_hash,'v2':sha(ROOT/'configs/cognitive/may-v2.yaml')},'original_profile_unchanged':True,'generation_configuration_unchanged':config,'historical_pressure':describe(before),'remediated_original_pressure':describe(after),'pressure_comparison':pressure_rows,'development_scenarios_compared':len(comparisons),'behavioral_quality':'UNVERIFIED; no generated replies or human comparative evaluation','regression_gate':'See pytest-output.txt and workspace.json'}
    (OUT/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (OUT/'development-context-comparison.json').write_text(json.dumps(comparisons,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'scenarios':100,'historical_omitted_continuity':True,'profiles':{k:{'minimum':v['minimum_required_tokens'],'used':v['estimated_input_tokens'],'history_records':v['layers'].get('conversation_context',0)} for k,v in pressure_rows.items()},'paid_calls':0}))

if __name__=='__main__':asyncio.run(main())
