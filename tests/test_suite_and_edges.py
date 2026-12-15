import asyncio
from datetime import datetime, timezone, timedelta
import json
import pytest
from src.benchmark.suite import run_suite
from src.benchmark.runner import Runner
from src.budget import Budget, BudgetExceeded, Limits
from src.cost_model import Price,Workload,D,estimate,token_cost
from src.providers import MockProvider,ProviderError,Event
from tests.test_runner_evaluation_simulation import case


def test_distinct_blind_ids_and_per_model_configuration(tmp_path):
    class CheckModel(MockProvider):
        async def stream(self,messages,model,parameters):
            assert model in ('model-a','model-b')
            async for event in super().stream(messages,model,parameters):
                yield event
    entries=[(name,CheckModel(),{'model':name,'max_retries':0},Price(D('.1'),D('.5'))) for name in ('model-a','model-b')]
    b=Budget(tmp_path/'budget.db')
    report=asyncio.run(run_suite(entries,[case()],b,tmp_path/'suite','suite',dry_run=False))
    rows=[json.loads(line) for line in (tmp_path/'suite/blind_responses.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len({r['blind_model'] for r in rows})==2 and len(rows)==4
    assert report['status']=='MOCK' and b.report()['requests']==0
    calls=sum(e[1].calls for e in entries)
    asyncio.run(run_suite(entries,[case()],b,tmp_path/'suite','suite',dry_run=False))
    assert sum(e[1].calls for e in entries)==calls


def test_suite_run_budget_is_shared_across_models(tmp_path):
    class SyntheticPaid(MockProvider):
        is_mock=False
        async def stream(self,messages,model,parameters):
            self.calls+=1
            yield Event(text='Chào.')
    # Each request reserves .0132352; two turns exhaust most of a .03 run cap.
    entries=[(name,SyntheticPaid(),{'model':name,'owner_authorized':True,'billing_ceiling_verified':True,'research_permission_verified':True},Price(D('.1'),D('.5'))) for name in ('a','b')]
    budget=Budget(tmp_path/'b.db',Limits(D('.03'),D(1),D(1)))
    with pytest.raises(BudgetExceeded):
        asyncio.run(run_suite(entries,[case()],budget,tmp_path/'suite','suite',dry_run=False))
    assert entries[1][1].calls==0


def test_monthly_limit_across_days(tmp_path):
    stamp=[datetime(2026,12,1,tzinfo=timezone(timedelta(hours=7)))]
    b=Budget(tmp_path/'b.db',Limits(D(1),D(1),D(1)),now=lambda:stamp[0])
    rid=b.reserve('a','.8')
    b.reconcile(rid,'.8')
    stamp[0]+=timedelta(days=1)
    with pytest.raises(BudgetExceeded):
        b.reserve('b','.3')


def test_cache_write_premium_and_exact_exhaustion():
    p=Price(D('.1'),D('.5'),cached_input=D('.01'),cache_write=D('.125'),payment_fee_ratio=D('.055'),minimum_payment_fee=D('.8'))
    result=estimate(p,Workload(cache_write_ratio=D(1)))
    assert result['cost_per_inference_usd']==D('.0002375')
    assert result['exhaustion_active_hours']==result['max_affordable_rpm']*D(60)/D(2)
    affordable=Workload(cache_write_ratio=D(1),rpm=result['max_affordable_rpm'])
    assert abs(estimate(p,affordable)['monthly_vnd']-D(70000))<D('.00001')


def test_long_retry_after_never_retries_early(tmp_path):
    mock=MockProvider([ProviderError('rate_limit',True,300)])
    r=Runner(tmp_path/'r.db',Budget(tmp_path/'b.db'),Price(D('.1'),D('.5')),'r',{'max_retries':5})
    asyncio.run(r.run({'m':mock},[case()],dry_run=False))
    assert mock.calls==1


def test_actual_cache_write_cost_is_within_reservation(tmp_path):
    class Writes(MockProvider):
        is_mock=False
        async def stream(self,messages,model,parameters):
            yield Event(text='Chào.')
            yield Event(usage={'input':1000,'output':100,'cached':0,'cache_write':1000})
    b=Budget(tmp_path/'b.db',Limits(D(1),D(1),D(1)))
    price=Price(D('.1'),D('.5'),cache_write=D('.125'))
    config={'owner_authorized':True,'billing_ceiling_verified':True,'research_permission_verified':True,'usage_schema_verified':True}
    r=Runner(tmp_path/'r.db',b,price,'r',config)
    asyncio.run(r.run({'m':Writes()},[case()],dry_run=False))
    assert D(r.rows()[0]['cost_usd'])==D('.000175')
    assert not b.report()['overrun']


def test_trial_variation_is_not_mislabeled_rater_disagreement():
    from src.evaluation.scoring import evaluate_ratings
    rows=[dict(blind_model='m',case_id='c',trial=i,rater='a',origin='human',category='memory',score=score) for i,score in enumerate((3,9))]
    report=evaluate_ratings(rows)['m']
    assert report['category_means']['memory']==6 and report['max_rater_disagreement'] is None
    with pytest.raises(ValueError,match='Duplicate'):
        evaluate_ratings(rows+[rows[0]])
