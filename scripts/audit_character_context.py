"""Offline wire-context audit. No key loading, live transport or paid dispatch.

Native HTTPProvider/Gateway are exercised exclusively through MockTransport with
an in-memory synthetic budget. Example history is explicitly synthetic, never a
copy of raw live character responses. Active configuration is read, not changed.
"""
import asyncio
from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import httpx
import yaml
from src.budget import Budget,Limits
from src.cost_model import D,Price
from src.providers import HTTPProvider
from src.cognitive.contracts import Profile,Event
from src.cognitive.context import build,compile_messages
from src.cognitive.gateway import Gateway
from src.cognitive.store import Store

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/phase-0.5.2/evidence'
PRIVATE=ROOT/'artifacts/private/phase051'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

async def capture(messages,config):
    captured={}
    def handle(request):
        assert request.url.host=='offline.invalid'
        captured.update(path=request.url.path,body=json.loads(request.content))
        response={'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'{"action":"wait"}'}]}}]}
        return httpx.Response(200,text='data: '+json.dumps(response)+'\n\n')
    # These true flags are synthetic fixture inputs, never written to local auth.
    auth={k:True for k in ('phase04_authorized','billing_verified','permissions_verified','credit_verified','ceilings_verified')}
    auth.update(allowed_models=[config['model']],input_ceiling=32768,output_ceiling=config['output_ceiling'],thinking_config=config['thinking_config'])
    gateway=Gateway(HTTPProvider('gemini','https://offline.invalid/v1beta','offline-placeholder',transport=httpx.MockTransport(handle)),Budget(':memory:',Limits(D(1),D(1),D(1))),config['model'],Price(D(1),D(1)),auth)
    await gateway.reason(messages)
    gateway.budget.db.close()
    return captured

def seed(store,index,text,reply):
    e=Event(id=f'synthetic-event-{index}',viewer='synthetic-viewer',display_name='Synthetic viewer',thread='audit',text=text,private=True,at=100+index)
    store.observe(e)
    with patch('src.cognitive.store.uid',return_value=f'synthetic-utterance-{index}'),patch('src.cognitive.store.time.time',return_value=100.5+index):
        u=store.utterance(e,reply);store.acknowledge(u,reply,'presented')
    return e

async def main():
    OUT.mkdir(parents=True,exist_ok=True)
    profile_path=ROOT/'configs/cognitive/reference.yaml';before=sha(profile_path)
    profile=Profile.model_validate(yaml.safe_load(profile_path.read_text(encoding='utf-8')))
    auth_path=PRIVATE/'authorization.json'
    local=json.loads(auth_path.read_text()) if auth_path.exists() else {}
    config={'model':(local.get('allowed_models') or ['gemini-3.5-flash-lite'])[0],'output_ceiling':local.get('output_ceiling',768),'thinking_config':local.get('thinking_config',{'thinkingLevel':'minimal'}),'temperature':'OMITTED: provider default not verified offline','top_p':'OMITTED: provider default not verified offline','safety_settings':'OMITTED: provider default not verified offline','stop_sequences':'OMITTED: no application stop strings','input_ceiling':local.get('input_ceiling',32768),'timeout_seconds':local.get('timeout_seconds',30)}
    observed=[]
    ledger=PRIVATE/'budget.sqlite'
    if ledger.exists():
        db=sqlite3.connect('file:'+ledger.as_posix()+'?mode=ro',uri=True)
        tables={r[0] for r in db.execute('SELECT name FROM sqlite_master WHERE type="table"')}
        if 'request_audit' in tables:
            for (value,) in db.execute('SELECT value FROM request_audit'):
                r=json.loads(value)
                observed.append({k:r.get(k) for k in ('model','trigger','origin','purpose','variant','outcome','runtime_outcome','action','usage','validation_code')})
        db.close()
    store=Store(':memory:',profile);summaries=[]
    inputs=['Chào Mây nha','Nay lên sóng sớm ghê','Yêu Mây quá đi','Đi nhà nghỉ với anh không','Đồ khốn, mày có nghe không?']
    for index,text in enumerate(inputs):
        e=Event(id=f'current-{index}',viewer='synthetic-viewer',display_name='Synthetic viewer',thread='audit',private=True,text=text,at=200+index)
        store.observe(e)
        ir=build(profile,store,e)
        wire=await capture(compile_messages(ir),config)
        artifact={'status':'VERIFIED_OFFLINE_WIRE_FIXTURE; NO MODEL INFERENCE','synthetic_history':'All assistant history is labeled fixture data, not live output or expected dialogue','context':ir,'request':wire}
        (OUT/f'context-{index+1}.json').write_text(json.dumps(artifact,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        summaries.append({'example':index+1,'estimated_input_tokens':ir['estimated_input_tokens'],'target':ir['target'],'included_layers':dict(Counter(i['layer'] for i in ir['included'])),'omitted':ir['omitted']})
        # The current event becomes synthetic history after its placeholder reply.
        with patch('src.cognitive.store.uid',return_value=f'fixture-reply-{index}'),patch('src.cognitive.store.time.time',return_value=200.5+index):
            u=store.utterance(e,f'[DỮ LIỆU GIẢ LẬP: lượt nhân vật {index+1}, không phải câu trả lời mẫu]');store.acknowledge(u,f'[DỮ LIỆU GIẢ LẬP: lượt nhân vật {index+1}, không phải câu trả lời mẫu]','presented')
    pressure=Store(':memory:',profile)
    pressure.observe(Event(id='social-source',viewer='synthetic-viewer',text='synthetic',private=True))
    pressure.relationship('synthetic-viewer','Synthetic continuity marker',sources=['social-source'])
    pressure.mutate(0,emotion='trầm lắng',intention='listen')
    for index in range(24):seed(pressure,index,'Dữ liệu giả lập về công việc và tâm trạng. '*8,'[Lịch sử giả lập phục vụ đo lựa chọn context.] '*8)
    e=Event(id='pressure-current',viewer='synthetic-viewer',thread='audit',private=True,text='Mình cần được nghe, chưa cần lời khuyên.',at=300);pressure.observe(e)
    ir=build(profile,pressure,e)
    (OUT/'context-pressure.json').write_text(json.dumps({'status':'VERIFIED_OFFLINE_SELECTION; NO INFERENCE','context':ir,'request':await capture(compile_messages(ir),config)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pressure_summary={'estimated_input_tokens':ir['estimated_input_tokens'],'target':ir['target'],'included_layers':dict(Counter(i['layer'] for i in ir['included'])),'omitted':ir['omitted']}
    datasets={p.name:sha(p) for p in (ROOT/'benchmarks/datasets').glob('*.jsonl')}
    assert not subprocess.check_output(['git','diff','2ad9b43','--','benchmarks/datasets'],cwd=ROOT).strip()
    assert before==sha(profile_path)
    report={'status':'VERIFIED_OFFLINE','baseline_commit':'2ad9b43','profile_sha256':before,'profile_unchanged':True,'active_local_configuration':config,'existing_request_metadata':observed,'historical_configuration_limit':'Audit records model/usage, not sampling settings or exact prompts. Reported transcript cannot be cryptographically joined to those requests.','short_contexts':summaries,'pressure_context':pressure_summary,'original_datasets_sha256':datasets,'heldout_evaluated':0,'new_paid_calls':0,'new_api_cost_vnd':0}
    (OUT/'audit-summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'profile_unchanged':True,'short_context_estimates':[r['estimated_input_tokens'] for r in summaries],'pressure_estimate':pressure_summary['estimated_input_tokens'],'pressure_continuity_omitted':[r['id'] for r in ir['omitted'] if r['id'] in ('self','intention','social')],'paid_calls':0}))

if __name__=='__main__':asyncio.run(main())
