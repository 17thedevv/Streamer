"""Reproduce Phase 0.4.9 software evidence offline, without loading credentials."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]

def main():
    evidence=ROOT/'docs/phase-0.4.9/evidence'
    evidence.mkdir(parents=True,exist_ok=True)
    def run(args):
        result=subprocess.run(args,cwd=ROOT,capture_output=True,encoding='utf-8',timeout=60)
        if result.returncode:raise RuntimeError(result.stdout+'\n'+result.stderr)
        return result.stdout
    tests=run([sys.executable,'-m','pytest','-q'])
    validation=run([sys.executable,'scripts/validate_workspace.py'])
    with tempfile.TemporaryDirectory(prefix='lunarlive-review-') as directory:
        demo=run([sys.executable,'-m','src.cognitive.lab','--ephemeral','--directory',directory,'--script','configs/cognitive/demo.txt'])
    assert 'Session accounting' in demo and 'Lab cycle rejected' not in demo
    assert not run(['git','diff','a1f014e','--','benchmarks/datasets']).strip()
    datasets={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'benchmarks/datasets').glob('*.jsonl'))}
    digest=hashlib.sha256()
    for p in sorted((ROOT/'src/cognitive').glob('*.py')):
        digest.update(p.name.encode()+p.read_bytes().replace(b'\r\n',b'\n'))
    report={
        'status':'VERIFIED_OFFLINE',
        'recorded_at_utc':datetime.now(timezone.utc).isoformat(),
        'baseline':'a1f014e','baseline_evidence_commit':'199b5ad','remediation_commit':'f93111f',
        'tests':tests.strip(),'workspace':json.loads(validation),
        'terminal_demo':'VERIFIED: ephemeral mock script completed without rejected cycles',
        'source_sha256_lf_normalized':digest.hexdigest(),'datasets_sha256':datasets,
        'datasets_unchanged_since_baseline':True,'heldout_evaluated':0,
        'paid_inference_calls_in_review':0,'api_cost_vnd_in_review':0,
        'spending_evidence_scope':'Only this offline review execution; not an external billing audit',
        'gemini_schema':'VERIFIED offline HTTP fixture; live compatibility NOT RUN',
        'human_conversation':'NOT RUN','intelligence_and_naturalness':'UNVERIFIED',
        'readiness':'Offline gate VERIFIED; live execution BLOCKED pending new authorization and prerequisites'
    }
    for name,value in [('pytest-output.txt',tests),('workspace.json',validation),('terminal-mock.txt',demo),('verification.json',json.dumps(report,indent=2,ensure_ascii=False)+'\n')]:
        (evidence/name).write_text(value,encoding='utf-8',newline='\n')
    print(json.dumps(report,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
