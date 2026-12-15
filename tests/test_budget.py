from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
import pytest
from src.budget import Budget, BudgetExceeded, Limits
from src.cost_model import D


def test_default_zero_even_zero_cost(tmp_path):
    with pytest.raises(BudgetExceeded):
        Budget(tmp_path/'budget.db').reserve('r',0)


def test_reserve_reconcile_release_and_global_daily(tmp_path):
    b = Budget(tmp_path/'budget.db', Limits(D(1),D(1),D(1)))
    rid = b.reserve('r', '.9')
    with pytest.raises(BudgetExceeded):
        b.reserve('other', '.2')
    b.reconcile(rid, '.1')
    b.reserve('other', '.8')
    assert b.report()['reserved_usd'] == '.8' or D(b.report()['reserved_usd']) == D('.8')


def test_unknown_charge_full_and_survives_restart(tmp_path):
    path = tmp_path/'budget.db'
    b = Budget(path, Limits(D(1),D(1),D(1)))
    rid = b.reserve('r', '.8')
    b.reconcile(rid)
    b2 = Budget(path, Limits(D(1),D(1),D(1)))
    with pytest.raises(BudgetExceeded):
        b2.reserve('r', '.3')


def test_overrun_latches_shutdown(tmp_path):
    b = Budget(tmp_path/'b.db', Limits(D(1),D(1),D(1)))
    rid = b.reserve('r','.1')
    with pytest.raises(BudgetExceeded):
        b.reconcile(rid,'.2')
    with pytest.raises(BudgetExceeded):
        b.reserve('new','.01')
    assert b.report()['overrun']


def test_pending_carries_across_midnight(tmp_path):
    now = [datetime(2026,12,31,23,59,tzinfo=timezone(timedelta(hours=7)))]
    b = Budget(tmp_path/'b.db', Limits(D(1),D(1),D(1)), now=lambda: now[0])
    b.reserve('r','.8')
    now[0] += timedelta(minutes=2)
    with pytest.raises(BudgetExceeded):
        b.reserve('r','.3')


def test_atomic_concurrent_process_connections(tmp_path):
    path = tmp_path/'b.db'
    Budget(path, Limits(D(1),D(1),D(1)))
    def reserve(_):
        b = Budget(path, Limits(D(1),D(1),D(1)))
        try:
            b.reserve('r','.6')
            return True
        except BudgetExceeded:
            return False
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(reserve,range(4))) == 1


def test_reconcile_once_only(tmp_path):
    b = Budget(tmp_path/'b.db', Limits(D(1),D(1),D(1)))
    rid = b.reserve('r','.1')
    b.reconcile(rid,0)
    with pytest.raises(ValueError):
        b.reconcile(rid,0)
