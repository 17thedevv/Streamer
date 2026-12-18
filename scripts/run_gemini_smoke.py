"""Explicit six-case live smoke. Requires locally verified billing evidence."""
import asyncio
import json
import os
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.benchmark.runner import Runner
from src.benchmark.schema import Case
from src.budget import Budget, Limits
from src.cost_model import D, Price
from src.providers import HTTPProvider


async def main():
    private = Path('benchmarks/results/private/phase02')
    evidence = json.loads((private/'billing_verified.json').read_text())
    if not all(evidence.get(k) for k in ('eligible','expiration_verified','paid_project_key_match','auto_reload_disabled')):
        raise RuntimeError('Billing prerequisites not verified')
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        # Never print dotenv content or expose it in process arguments.
        for line in Path('.env').read_text(encoding='utf-8').splitlines():
            if line.startswith('GEMINI_API_KEY='):
                key = line.split('=',1)[1].strip().strip('\"\'')
    if not key:
        raise RuntimeError('Key unavailable')
    models=json.loads((private/'available_models.json').read_text())
    model='gemini-3.5-flash-lite'
    if not any(m['name']=='models/'+model for m in models):
        raise RuntimeError('Smoke model not listed')
    cases=[Case.model_validate_json(line) for path in sorted(Path('benchmarks/datasets').glob('*.jsonl')) for line in path.read_text(encoding='utf-8').splitlines()]
    selected=[next(c for c in cases if c.category==category and c.split=='dev' and len(c.turns)==1) for category in sorted({c.category for c in cases})]
    assert len(selected)==6 and all(c.split=='dev' and len(c.turns)==1 for c in selected)
    # 60K VND/USD is a conservative authorization conversion, not an FX quote.
    # Includes >2x margin over the conversion observed in the billing tier display.
    budget=Budget(private/'phase_budget.sqlite',Limits(D(2000)/D(60000),D(50000)/D(60000),D(50000)/D(60000)))
    config={'model':model,'owner_authorized':True,'billing_ceiling_verified':True,
            'research_permission_verified':True,'usage_schema_verified':True,'budget_run_id':'phase02-gemini-total',
            'input_token_ceiling':32768,'output_token_ceiling':512,'output_limit_parameter':'maxOutputTokens',
            'parameters':{'thinkingConfig':{'thinkingLevel':'minimal'}},'max_retries':0}
    runner=Runner(private/'smoke.sqlite',budget,Price(D('.3'),D('2.5'),D('.03')),'gemini-smoke-01',config)
    provider=HTTPProvider('gemini','https://generativelanguage.googleapis.com/v1beta',key,30)
    result=await runner.run({model:provider},selected,dry_run=False)
    runner.export(private/'smoke-01')
    result['budget']=budget.report()
    result['case_ids']=[c.id for c in selected]
    result['heldout_used']=0
    result['cost_vnd_conservative']=str(D(result['budget']['charged_or_ceiling_usd'])*60000)
    (private/'smoke_summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8',newline='\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    asyncio.run(main())
