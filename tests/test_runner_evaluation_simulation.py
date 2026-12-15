import asyncio
import json
from pathlib import Path
import pytest
from src.providers import MockProvider, ProviderError, Event
from src.benchmark.schema import Case
from src.benchmark.runner import Runner
from src.benchmark.metrics import aggregate, percentile
from src.budget import Budget, Limits, BudgetExceeded
from src.cost_model import Price,D
from src.evaluation.scoring import evaluate_ratings, WEIGHTS
from src.simulation.engine import simulate, generate_events


def case():
    return Case(id='case', category='personality',family='test',split='dev',tags=['test'],
                turns=[{'content':'Chào'},{'content':'Nói tiếp nhé'}],expected=['Không bịa'])


def runner(tmp_path, config=None):
    return Runner(tmp_path/'r.db',Budget(tmp_path/'b.db'),Price(D('.1'),D('.5')),'r',config or {'max_retries':0})


def test_dry_run_no_calls(tmp_path):
    mock = MockProvider()
    report = asyncio.run(runner(tmp_path).run({'candidate':mock},[case()]))
    assert mock.calls == 0 and report['logical_requests'] == 2


def test_mock_multiturn_resume_blinding(tmp_path):
    mock = MockProvider()
    r = runner(tmp_path)
    asyncio.run(r.run({'real-name':mock},[case()],dry_run=False))
    assert mock.calls == 2
    asyncio.run(r.run({'real-name':mock},[case()],dry_run=False))
    assert mock.calls == 2
    r.export(tmp_path/'packet')
    packet = (tmp_path/'packet/blind_responses.jsonl').read_text(encoding='utf-8')
    assert 'real-name' not in packet and 'ttft' not in packet and 'cost_usd' not in packet
    assert r.summary()['status'] == 'MOCK'
    assert r.rows()[0]['ttft_s'] <= r.rows()[0]['first_sentence_s'] <= r.rows()[0]['latency_s']


def test_changed_prompt_rejected_on_resume(tmp_path):
    r = runner(tmp_path)
    asyncio.run(r.run({'m':MockProvider()},[case()],dry_run=False))
    with pytest.raises(ValueError,match='fingerprint'):
        asyncio.run(r.run({'m':MockProvider()},[case()],repeats=2,dry_run=False))


def test_default_blocks_live_before_network(tmp_path):
    provider = MockProvider()
    provider.is_mock = False
    with pytest.raises(BudgetExceeded):
        asyncio.run(runner(tmp_path).run({'m':provider},[case()],dry_run=False))
    assert provider.calls == 0


def test_error_trace_no_multiturn_contamination(tmp_path):
    mock = MockProvider([ProviderError('authentication')])
    r = runner(tmp_path)
    asyncio.run(r.run({'m':mock},[case()],dry_run=False))
    assert mock.calls == 1
    assert r.summary()['models']['model-01']['error_rate'] == 1


def test_retry_trace_and_limits(tmp_path, monkeypatch):
    async def no_wait(_):
        pass
    monkeypatch.setattr('src.benchmark.runner.asyncio.sleep',no_wait)
    mock = MockProvider([ProviderError('rate_limit',True,1)])
    r = runner(tmp_path,{'max_retries':1})
    asyncio.run(r.run({'m':mock},[case()],dry_run=False))
    assert len(r.rows()) == 3 and mock.calls == 3
    assert r.rows()[0]['error'] == 'rate_limit'


def test_missing_usage_conservatively_charged_and_caps_enforced(tmp_path):
    class MissingUsage(MockProvider):
        is_mock = False
        async def stream(self,messages,model,parameters):
            assert parameters['max_tokens'] == 256
            yield Event(text='Chào.')
    b = Budget(tmp_path/'b.db',Limits(D(1),D(1),D(1)))
    config = {'owner_authorized':True,'billing_ceiling_verified':True,'research_permission_verified':True,'max_retries':0,'parameters':{'max_tokens':9999}}
    r = Runner(tmp_path/'r.db',b,Price(D('.1'),D('.5')),'r',config)
    asyncio.run(r.run({'m':MissingUsage()},[case()],dry_run=False))
    assert r.rows()[0]['cost_basis'] == 'conservative_ceiling'
    assert D(b.report()['charged_or_ceiling_usd']) > 0


def test_percentiles_and_timeout_denominator():
    assert percentile([1,2,3],.95) == 2.9
    result = aggregate([{'error':'timeout'}, {'error':None,'ttft_s':1,'usage':{'input':10,'cached':5}}])
    assert result['timeout_rate'] == .5 and result['cache_utilization'] == .5
    assert aggregate([])['error_rate'] is None


def test_llm_not_ground_truth_and_severe_veto():
    ratings = [{'blind_model':'m','case_id':f'case-{k}','rater':'human-a','origin':'human','category':k,'score':9,'severe_failure':k=='disruption'} for k in WEIGHTS]
    ratings += [{'blind_model':'m','case_id':'judge','rater':'judge-a','origin':'llm','category':'memory','score':10}]
    report = evaluate_ratings(ratings)['m']
    assert report['decision'] == 'REJECT_PENDING_ADJUDICATION'
    assert report['score'] == pytest.approx(9) and report['llm_ratings_excluded'] == 1


def test_incomplete_scores_do_not_pass():
    row = dict(blind_model='m',case_id='c',rater='a',origin='human',category='memory',score=10)
    assert evaluate_ratings([row])['m']['score'] is None


def test_simulation_two_hours_deterministic_and_labeled():
    p = Price(D('.1'),D('.5'))
    baseline = asyncio.run(simulate('every_message',p))
    batch = asyncio.run(simulate('batch',p))
    selective = asyncio.run(simulate('selective',p))
    assert baseline['duration_seconds'] == 7200
    assert batch['requests'] < baseline['requests']
    assert selective['requests'] < baseline['requests']
    assert 'NOT RUN' in batch['quality'] and batch['status'] == 'MOCK_SIMULATION'
    assert batch == asyncio.run(simulate('batch',p))


def test_simulation_budget_zero_and_realtime_clock():
    assert asyncio.run(simulate('adaptive',Price(D(1),D(2)),budget_usd=D(0)))['requests'] == 0
    waits = []
    async def fake_sleep(seconds):
        waits.append(seconds)
    asyncio.run(simulate('adaptive',Price(D(1),D(2)),duration=3,realtime=True,tick_sleep=fake_sleep))
    assert waits == [1,1,1]


def test_all_scenarios_schema_and_holdout():
    paths = sorted(Path('benchmarks/datasets').glob('*.jsonl'))
    cases = [Case.model_validate_json(line) for p in paths for line in p.read_text(encoding='utf-8').splitlines()]
    assert len(cases) == 216 and len({c.id for c in cases}) == 216
    assert sum(c.split=='heldout' for c in cases) == 36
    assert not ({c.family for c in cases if c.split=='heldout'} & {c.family for c in cases if c.split=='dev'})
    assert sum(len(c.turns)>1 for c in cases) >= 30
