"""Offline retrieval metrics only; never a conversational intelligence score."""
import json
import hashlib
from pathlib import Path
import statistics
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.culture import CultureEngine
from src.culture.engine import dump
from src.cognitive.contracts import Profile,Event
from src.cognitive.store import Store
from src.cognitive.context import build,compile_messages
import yaml

def main():
    out=Path('docs/phase-0.5.2/cultural-evidence');out.mkdir(parents=True,exist_ok=True)
    dataset=Path('benchmarks/phase0523/retrieval_dev.jsonl');manifest=json.loads(dataset.with_name('manifest.json').read_text())
    assert hashlib.sha256(dataset.read_bytes()).hexdigest()==manifest['sha256']
    cases=[json.loads(line) for line in dataset.read_text(encoding='utf-8').splitlines()]
    started=time.perf_counter();engine=CultureEngine.load();rebuild_ms=(time.perf_counter()-started)*1000
    index=dump(engine.snapshot_index());assert index==dump(CultureEngine.load().snapshot_index())
    tp=fp=fn=negative=false_positive_cases=0;latency=[];results=[]
    for c in cases:
        start=time.perf_counter();r=engine.search(c['text'],context=c['context'],communities=c['communities']);latency.append((time.perf_counter()-start)*1000)
        actual={h['id'] for h in r['hits']};expected=set(c['expected_ids'])
        tp+=len(actual&expected);fp+=len(actual-expected);fn+=len(expected-actual)
        if not expected:negative+=1;false_positive_cases+=bool(actual)
        results.append({'id':c['id'],'expected_ids':sorted(expected),'actual_ids':sorted(actual),'pass':actual==expected,'decisions':r['decisions']})
    p=Profile.model_validate(yaml.safe_load(Path('configs/cognitive/may-v2.yaml').read_text(encoding='utf-8')))
    s=Store(':memory:',p);e=Event(id='culture-example',viewer='synthetic',text='Mình muốn xin vía may mắn.',private=True,at=100);s.observe(e)
    base=build(p,s,e);r=engine.search(e.text);ir=build(p,s,e,cultural=engine.snippets(r),cultural_budget=200)
    report={'status':'MEASURED_OFFLINE_SOFTWARE','cases':len(cases),'exact_set_accuracy':sum(r['pass'] for r in results)/len(results),'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,'false_positive_rate_negative_queries':false_positive_cases/negative,'counts':{'tp':tp,'fp':fp,'fn':fn,'negative_queries':negative,'false_positive_queries':false_positive_cases},'lookup_ms':{'median':statistics.median(latency),'p95':sorted(latency)[int(.95*(len(latency)-1))],'max':max(latency)},'load_validate_index_ms':rebuild_ms,'deterministic_index_sha256':hashlib.sha256(index.encode()).hexdigest(),'index_rebuild_byte_identical':True,'context_overhead_estimated_tokens':ir['used']-base['used'],'cultural_used_tokens':ir['cultural_used_tokens'],'cultural_budget':200,'paid_calls':0,'heldout_used':0,'quality':'UNVERIFIED; retrieval labels are AI editorial, no model/human conversation evaluated'}
    (out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    (out/'retrieval-results.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
    (out/'compiled-context.json').write_text(json.dumps({'status':'SYNTHETIC OFFLINE CONTEXT','context':ir,'messages':compile_messages(ir)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
