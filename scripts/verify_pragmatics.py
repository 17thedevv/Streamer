"""Offline, credential-free A/B/C/D context fingerprints and contrast preparation."""
import asyncio
import hashlib
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import yaml
from src.cognitive.contracts import Profile,Event
from src.cognitive.pragmatics import PragmaticGuidance,SituationFrame
from src.cognitive.context import build,compile_messages
from src.cognitive.store import Store
from src.culture import CultureEngine
from scripts.audit_character_context import capture,seed

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/phase-0.5.2/pragmatic-evidence'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def summarize(ir):return {'estimated_tokens':ir['used'],'minimum_tokens':ir['minimum_required_tokens'],'cultural_tokens':ir['cultural_used_tokens'],'layers':[i['layer'] for i in ir['included']],'omitted':ir['omitted']}

def make(cfg,previous,text,frame_kind='unspecified'):
    generation=json.loads((ROOT/cfg['generation']).read_text())
    p=Profile.model_validate(yaml.safe_load((ROOT/cfg['profile']).read_text(encoding='utf-8')))
    s=Store(':memory:',p)
    seed(s,0,previous,'[SYNTHETIC prior character slot; not a recommended reply]')
    e=Event(id='current',viewer='synthetic-viewer',thread='audit',text=text,private=True,at=102);s.observe(e)
    s.mutate(0,emotion='bình thản',intention='respond')
    s.relationship(e.viewer,'Synthetic local conversation; no exclusive relationship inferred',sources=['synthetic-event-0'])
    cultural=[]
    if cfg['culture']:
        engine=CultureEngine.load();cultural=engine.snippets(engine.search(text,context=previous))
    guide=PragmaticGuidance.model_validate(yaml.safe_load((ROOT/cfg['pragmatics']).read_text(encoding='utf-8'))) if cfg['pragmatics'] else None
    frame=SituationFrame(kind=frame_kind) if guide else None
    ir=build(p,s,e,generation['context_target'],generation['context_variant'],cultural=cultural,cultural_budget=generation['cultural_budget'],pragmatics=guide,frame=frame)
    s.db.close()
    return ir

async def main():
    OUT.mkdir(parents=True,exist_ok=True)
    variants={name:json.loads((ROOT/f'configs/experiments/pragmatic/{name}.json').read_text()) for name in 'ABCD'}
    fingerprints={}
    common={p:sha(ROOT/p) for p in ('src/cognitive/context.py','src/cognitive/runtime.py','src/cognitive/lab.py','src/cognitive/pragmatics.py','src/cognitive/contracts.py','src/cognitive/estimation.py','src/cognitive/gateway.py','src/providers/api.py','src/culture/engine.py','src/culture/schema.py','knowledge/culture/current.json','knowledge/culture/versions/0.1.0/manifest.json','knowledge/culture/versions/0.1.0/records.jsonl')}
    for name,cfg in variants.items():
        generation=json.loads((ROOT/cfg['generation']).read_text())
        assert not generation['live_authorized'] and generation['context_variant']=='D'
        parts={'config':cfg,'profile_sha256':sha(ROOT/cfg['profile']),'guidance_sha256':sha(ROOT/cfg['pragmatics']) if cfg['pragmatics'] else None,'generation':generation,'shared_sources_sha256':common}
        fingerprints[name]={'fingerprint':hashlib.sha256(canonical(parts).encode()).hexdigest(),**parts}
    assert len({canonical(v['generation']) for v in fingerprints.values()})==1
    contrasts=json.loads((ROOT/'benchmarks/phase0524/pragmatic_contrasts.json').read_text(encoding='utf-8'))
    contrast_results=[];overhead=[]
    for pair in contrasts['pairs']:
        for side,previous in enumerate(pair['contexts']):
            frames=pair.get('frames',['unspecified','unspecified']);row={'pair':pair['id'],'side':side,'quality':'NOT RUN','variants':{}}
            compiled={}
            for name,cfg in variants.items():
                ir=make(cfg,previous,pair['utterance'],frames[side]);compiled[name]=ir;row['variants'][name]=summarize(ir)
                if pair['id']=='implied_frame' and side==0:
                    wire=await capture(compile_messages(ir),fingerprints[name]['generation'])
                    (OUT/f'compiled-{name}.json').write_text(json.dumps({'status':'SYNTHETIC OFFLINE NATIVE FIXTURE; no inference','fingerprint':fingerprints[name]['fingerprint'],'context':ir,'request':wire},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            overhead.append(compiled['D']['minimum_required_tokens']-compiled['C']['minimum_required_tokens'])
            contrast_results.append(row)
    cases=[json.loads(line) for line in (ROOT/'benchmarks/phase052/development_scenarios.jsonl').read_text(encoding='utf-8').splitlines()]
    rows=[]
    for c in cases:
        rows.append({'id':c['id'],'category':c['category'],'behavior':'NOT RUN; reuse behavioral criteria, no expected dialogue','variants':{name:summarize(make(cfg,c['viewer_turns'][0],c['viewer_turns'][1])) for name,cfg in variants.items()}})
    assert len(rows)==100
    culture_cases=[json.loads(line) for line in (ROOT/'benchmarks/phase0523/retrieval_dev.jsonl').read_text(encoding='utf-8').splitlines()]
    engine=CultureEngine.load()
    culture_pass=sum({h['id'] for h in engine.search(c['text'],context=c['context'],communities=c['communities'])['hits']}==set(c['expected_ids']) for c in culture_cases)
    assert culture_pass==len(culture_cases)
    preserved=['configs/cognitive','src/cognitive/gateway.py','src/providers','knowledge/culture','benchmarks/phase052','benchmarks/phase0523','benchmarks/datasets']
    assert not subprocess.check_output(['git','diff','a8c4b1d','--',*preserved],cwd=ROOT).strip()
    report={'status':'VERIFIED_OFFLINE_CONFIGURATION_ONLY','baseline':'a8c4b1d','development_cases':len(rows),'contrast_pairs':len(contrasts['pairs']),'contrast_contexts':len(contrast_results),'mandatory_guidance_plus_framing_overhead_estimated_tokens':{'min':min(overhead),'max':max(overhead)},'native_fixtures':4,'existing_culture_dev_exact_sets':{'passed':culture_pass,'cases':len(culture_cases),'quality_limit':'Same previously tuned dev labels, not generalization evidence'},'shared_model_generation_identical':True,'profiles_corpus_original_datasets_unchanged':True,'paid_calls':0,'live_credentials_read':False,'heldout_evaluated':0,'human_quality':'NOT RUN; no intelligence improvement claimed'}
    for name,value in [('fingerprints.json',fingerprints),('contrast-context-comparison.json',contrast_results),('development-context-comparison.json',rows),('summary.json',report)]:
        (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':asyncio.run(main())
