"""Capture offline evidence only. Never contacts an inference provider."""
import importlib.metadata
import json
from pathlib import Path
import platform
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def run(arguments):
    result=subprocess.run([sys.executable,*arguments],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
    if result.returncode:
        raise RuntimeError(f'Failed {arguments}:\n{result.stdout}\n{result.stderr}')
    return result.stdout


def main():
    docs=ROOT/'docs/phase-0.1'
    test_output=run(['-m','pytest','-q'])
    (docs/'pytest-output.txt').write_text(test_output,encoding='utf-8', newline='\n')
    validation=json.loads(run(['scripts/validate_workspace.py']))
    runs={}
    for split in ('dev','heldout'):
        args=['-m','src.cli','benchmark','--execute','--split',split,'--run-id',f'offline-{split}-verified']
        data=json.loads(run(args))
        assert data['status']=='MOCK'
        model=next(iter(data['models'].values()))
        assert model['error_rate']==0 and model['cost_usd']==0
        runs[split]={'status':'MOCK_INFRASTRUCTURE_ONLY','attempts':model['attempts'],'successes':model['successes'],
                     'paid_cost_usd':0,'quality':'NOT RUN','real_provider_performance':'NOT RUN'}
    (ROOT/'benchmarks/results/mock_validation.json').write_text(json.dumps(runs,indent=2),encoding='utf-8', newline='\n')
    simulation=json.loads(run(['-m','src.cli','simulate']))
    assert all(r['duration_seconds']==7200 and r['status']=='MOCK_SIMULATION' for r in simulation)
    configs=[f'configs/providers/{name}.yaml' for name in ('claude-haiku-5-5','gpt-6-luna','gemini-2.5-flash-lite','deepseek-flash-peak','groq-gpt-oss-120b')]
    dry=json.loads(run(['scripts/run_suite.py','--configs',*configs,'--suite-id','five-models-dry-verified','--limit','2']))
    assert dry['status']=='NOT RUN' and dry['budget']['requests']==0
    run(['-m','compileall','-q','src','scripts'])
    revision=subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,capture_output=True,text=True)
    implementation_commit=revision.stdout.strip() if revision.returncode==0 else 'UNBORN: no commit yet'
    report={
        'date':'2026-12-15','timezone':'Asia/Bangkok','status':'VERIFIED_OFFLINE',
        'framework_gate':'VERIFIED_OFFLINE_WITH_DOCUMENTED_RESEARCH_UNKNOWNS',
        'intelligence_gate':'BLOCKED: no authorized real inference/evaluation',
        'python':platform.python_version(),'direct_dependency_versions':{p:importlib.metadata.version(p) for p in ('httpx','pydantic','PyYAML','pytest')},
        'pytest':test_output.strip(),'validation':validation,'full_dataset_mock_runs':runs,
        'five_model_suite_dry_run':{'models':len(dry['models']),'status':'NOT RUN','paid_requests':0},
        'accelerated_simulation':[{k:v for k,v in r.items() if k not in ('trace',)} for r in simulation],
        'real_models_benchmarked':0,'human_ratings':0,'paid_inference_usd':0,'purchases':0,
        'real_time_two_hour_test':'NOT RUN','implementation_commit':implementation_commit,
        'commands':['python -m pytest -q','python scripts/validate_workspace.py','python -m src.cli benchmark --execute --split dev --run-id offline-dev-verified','python -m src.cli benchmark --execute --split heldout --run-id offline-heldout-verified','python -m src.cli simulate','python scripts/run_suite.py --configs <five candidate configs> --suite-id five-models-dry-verified --limit 2','python -m compileall -q src scripts']}
    (docs/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8', newline='\n')
    print(json.dumps({'pytest':test_output.strip(),'validation':validation,'mock_runs':runs,'dry_suite_models':len(dry['models'])},indent=2))


if __name__=='__main__':
    main()
