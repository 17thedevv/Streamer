"""Run identical cases across per-model configs. Dry run unless --execute."""
import argparse
import asyncio
import json
import os
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import yaml
from src.benchmark.schema import Case
from src.benchmark.suite import run_suite
from src.budget import Budget, Limits
from src.cli import load_price
from src.cost_model import D
from src.providers import HTTPProvider, MockProvider


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--configs',nargs='+',default=['configs/benchmarks/mock.yaml'])
    p.add_argument('--suite-id',default='suite-dry')
    p.add_argument('--execute',action='store_true')
    p.add_argument('--repeats',type=int,default=3)
    p.add_argument('--seed',type=int,default=17)
    p.add_argument('--split',choices=['dev','heldout'],default='dev')
    p.add_argument('--limit',type=int)
    p.add_argument('--budget-config',help='Explicit owner run/day/month USD limits; defaults zero')
    args=p.parse_args()
    limits_data=yaml.safe_load(Path(args.budget_config).read_text()) if args.budget_config else {}
    limits=Limits(**{k:D(v) for k,v in limits_data.get('limits_usd',{}).items()})
    directory=Path('benchmarks/results/private')/args.suite_id
    directory.mkdir(parents=True,exist_ok=True)
    # Shared persistent ledger with the single-model CLI; daily/monthly totals cannot reset per suite.
    budget=Budget(Path('benchmarks/results/private/budget.sqlite'),limits)
    cases=[Case.model_validate_json(line) for path in sorted(Path('benchmarks/datasets').glob('*.jsonl')) for line in path.read_text(encoding='utf-8').splitlines()]
    cases=[c for c in cases if c.split==args.split][:args.limit]
    entries=[]
    for path in args.configs:
        config=yaml.safe_load(Path(path).read_text(encoding='utf-8'))
        if config['provider']=='mock' or not args.execute:
            provider=MockProvider()
            provider.is_mock=config['provider']=='mock'
        else:
            if not config.get('owner_authorized') or not config.get('billing_ceiling_verified') or not config.get('research_permission_verified') or min(limits.run,limits.daily,limits.monthly)<=0:
                raise ValueError('Live suite blocked: authorization, verified ceilings/permissions and positive shared limits required')
            key=os.environ.get(config['key_env'])
            if not key:
                raise ValueError('Required API key not configured')
            provider=HTTPProvider(config['adapter'],config['base_url'],key,config.get('timeout_seconds',30))
        entries.append((config.get('id',config['model']),provider,config,load_price(config['price'])))
    report=asyncio.run(run_suite(entries,cases,budget,directory,args.suite_id,args.repeats,args.seed,not args.execute))
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
