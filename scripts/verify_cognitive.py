"""Offline architecture evidence; never loads keys or dispatches live inference."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import yaml
from src.cognitive.contracts import Profile,Event,Memory
from src.cognitive.context import build,ContextOverflow
from src.cognitive.store import Store

def main():
    root=Path(__file__).resolve().parents[1]
    evidence=root/'docs/architecture/evidence';evidence.mkdir(parents=True,exist_ok=True)
    def run(args):
        result=subprocess.run([sys.executable,*args],cwd=root,capture_output=True,encoding='utf-8',timeout=60)
        if result.returncode:raise RuntimeError(result.stdout+'\n'+result.stderr)
        return result.stdout
    test=run(['-m','pytest','-q'])
    validation=json.loads(run(['scripts/validate_workspace.py']))
    demo=run(['-m','src.cognitive.lab','--ephemeral','--script','configs/cognitive/demo.txt'])
    assert 'Session accounting' in demo and 'Lab cycle rejected' not in demo
    profile=Profile.model_validate(yaml.safe_load((root/'configs/cognitive/reference.yaml').read_text(encoding='utf-8')))
    s=Store(':memory:',profile)
    source=Event(id='source-event',viewer='synthetic-01',text='likes mint',at=1000)
    s.observe(source)
    s.admit(Memory(id='mint-memory',viewer='synthetic-01',kind='semantic',fact='likes mint',evidence=source.id,provenance='viewer_claim',confidence=.9,consent=True,visibility='public',at=1000))
    stimulus=Event(id='current-event',viewer='synthetic-01',text='Tell me about mint',at=1001)
    s.observe(stimulus)
    comparisons=[]
    for variant in 'ABCD':
        for target in (1500,2500,4000):
            try:
                ir=build(profile,s,stimulus,target,variant)
                comparisons.append({'variant':variant,'target':target,'status':'VERIFIED_OFFLINE','used_proxy':ir['used'],'layers':[i['layer'] for i in ir['included']],'omitted':ir['omitted'],'quality':'NOT RUN'})
            except ContextOverflow:
                comparisons.append({'variant':variant,'target':target,'status':'BLOCKED: mandatory context exceeds allocation proxy','quality':'NOT RUN'})
    (evidence/'context_comparison.json').write_text(json.dumps(comparisons,indent=2),encoding='utf-8',newline='\n')
    unchanged=not subprocess.check_output(['git','diff','1755697','--','benchmarks/datasets'],cwd=root).strip()
    assert unchanged
    digest=hashlib.sha256()
    for path in sorted((root/'src/cognitive').glob('*.py')):digest.update(path.name.encode()+path.read_bytes())
    report={'status':'VERIFIED_OFFLINE','tests':test.strip(),'workspace':validation,'terminal_demo':'VERIFIED: ephemeral script exited without rejected cycles','source_sha256':digest.hexdigest(),'heldout_used':0,'original_dataset_unchanged':unchanged,'phase04_paid_calls':0,'live_gemini':'BLOCKED: fresh Phase 0.4 authorization required','human_comparative_quality':'NOT RUN','architecture_improves_intelligence':'UNVERIFIED','milestones_041_to_045':'IMPLEMENTED / VERIFIED OFFLINE','milestone_046':'Software integrated; LIVE BLOCKED','milestone_047':'Basic policy implemented / VERIFIED OFFLINE','milestone_048':'Initial offline hardening VERIFIED; production qualification NOT RUN'}
    (evidence/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8',newline='\n')
    (evidence/'pytest-output.txt').write_text(test,encoding='utf-8',newline='\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
