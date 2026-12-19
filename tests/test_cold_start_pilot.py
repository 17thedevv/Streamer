import asyncio
import json
import pytest
from src.budget import Budget, Limits, BudgetExceeded
from src.cost_model import D
from src.providers import Event
from src.evaluation import cold_start_pilot as p


def ledger(tmp_path):
    limit = p.budget_limit(dict(additional_vnd='1410.05', combined_vnd='4230.14', phase_vnd=5000))
    b = Budget(tmp_path / 'budget.sqlite', Limits(limit, limit, limit))
    for _ in range(4):
        rid = b.reserve(p.SCOPE, p.LIABILITY); b.reconcile(rid)
    return b


def test_strict_rounded_combined_cap_does_not_allow_six_full_unknown_requests(tmp_path):
    b = ledger(tmp_path)
    assert b.limits.run * p.RATE <= D('4230.14')
    b.reserve(p.SCOPE, p.LIABILITY)
    with pytest.raises(BudgetExceeded): b.reserve(p.SCOPE, p.LIABILITY)
    b.db.close()


def test_actual_runtime_contexts_and_two_calls_with_safe_output_holds(tmp_path, monkeypatch):
    monkeypatch.setattr(p, 'load_key', lambda: pytest.fail('Fixtures must not access key'))
    b = ledger(tmp_path)
    old = b.db.execute('SELECT * FROM reservations ORDER BY id').fetchall()
    directory = tmp_path / 'pilot'; calls = []
    class Fixture:
        is_mock = False
        kind = 'gemini'
        async def stream(self, messages, model, parameters):
            assert (directory / 'actual-contexts-before-dispatch.json').exists()
            calls.append((messages, model, parameters))
            yield Event(text=json.dumps({'action': 'speak', 'speech': 'fixture-' + str(len(calls)), 'proposal': None}))
            yield Event(usage={'input': 1600, 'output': 80})
    asyncio.run(p.run_pilot(b, Fixture(), lambda: None, directory))
    assert len(calls) == 2
    assert calls[0][1:] == calls[1][1:]
    assert calls[0][0][0] == calls[1][0][0]
    assert calls[0][0][1] != calls[1][0][1]
    assert D(b.report()['charged_or_ceiling_usd']) * p.RATE <= p.COMBINED_VND
    assert b.db.execute('SELECT * FROM reservations WHERE id IN (?,?,?,?) ORDER BY id', tuple(r[0] for r in old)).fetchall() == old
    rows = b.db.execute('SELECT actual,basis FROM reservations WHERE id NOT IN (?,?,?,?)', tuple(r[0] for r in old)).fetchall()
    assert all(D(r[0]) == D('.0024') and r[1] == 'reported_input_full_output_thinking_ceiling' for r in rows)
    review = json.loads((directory / 'blind-review.json').read_text())
    assert len(review['candidates']) == 2 and review['human_scores'] is None
    assert all('condition' not in c for c in review['candidates'])
    with pytest.raises(BudgetExceeded): asyncio.run(p.run_pilot(b, Fixture(), lambda: None, directory))
    assert len(calls) == 2
    b.db.close()


def test_context_mismatch_blocks_before_reservation(tmp_path):
    b = ledger(tmp_path)
    class Fixture:
        is_mock = False
        kind = 'gemini'
        async def stream(self, *args):
            pytest.fail('Mismatched context must not dispatch')
            yield
    b.db.execute("CREATE TABLE cold_pilot_attempts(condition TEXT PRIMARY KEY,status TEXT,request_id TEXT,payload TEXT)")
    s = p.create_sessions(b, Fixture(), lambda: None)
    try:
        with pytest.raises(ValueError): asyncio.run(s['cold']['gateway'].reason([{'role': 'user', 'content': 'changed'}]))
        assert b.report()['requests'] == 4
    finally:
        for item in s.values(): item['store'].db.close()
        b.db.close()


def test_failed_request_retains_full_ceiling_and_stops_pair(tmp_path):
    b = ledger(tmp_path); calls = []
    class Fixture:
        is_mock = False
        kind = 'gemini'
        async def stream(self, *args):
            calls.append(1)
            yield Event(text='incomplete')
            raise ValueError('fixture transport failure')
    with pytest.raises(ValueError): asyncio.run(p.run_pilot(b, Fixture(), lambda: None, tmp_path / 'pilot'))
    assert len(calls) == 1 and b.report()['requests'] == 5
    assert D(b.report()['charged_or_ceiling_usd']) == p.PRIOR + p.LIABILITY
    assert b.db.execute('SELECT status FROM cold_pilot_attempts').fetchone()[0] == 'failed'
    b.db.close()


@pytest.mark.parametrize('usage', [{}, {'input': 1600, 'output': 769}])
def test_uncertain_input_or_violated_output_ceiling_never_dispatches_second(tmp_path, usage):
    b = ledger(tmp_path); calls = []
    class Fixture:
        is_mock = False
        kind = 'gemini'
        async def stream(self, *args):
            calls.append(1)
            yield Event(text=json.dumps({'action': 'speak', 'speech': 'fixture', 'proposal': None}))
            yield Event(usage=usage)
    with pytest.raises(BudgetExceeded): asyncio.run(p.run_pilot(b, Fixture(), lambda: None, tmp_path / 'pilot'))
    assert len(calls) == 1 and b.report()['requests'] == 5
    assert D(b.report()['charged_or_ceiling_usd']) == p.PRIOR + p.LIABILITY
    b.db.close()
