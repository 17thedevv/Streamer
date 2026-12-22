import asyncio
from contextlib import closing
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import json

import pytest

from src.budget import Budget, BudgetExceeded
from src.budget.development_policy import ATTEMPT_RESERVATION_VND, CAPACITY_POLICY, SCOPES, VND_PER_USD
from src.budget.mvp_accounting import PHASE_RUN
from src.cognitive import nguyet_mvp_live as live
from tests.test_nguyet_mvp_live import authorization, transport_fixture


def scoped_payload(scope='A', **overrides):
    capacity = live.CapacityApproval(
        policy=CAPACITY_POLICY, approval_id='offline-capacity', owner_authorized=True, cumulative_vnd='30000',
    )
    now = datetime.now(timezone.utc)
    stage = SCOPES[scope]
    data = {
        **authorization(cap='10000', requests=stage.attempts).model_dump(),
        'approval_id': f'offline-{scope}',
        'scope': scope, 'issued_at': now, 'valid_until': now + stage.window,
        'capacity_fingerprint': live.fingerprint(capacity), 'max_new_vnd': stage.max_new_vnd,
        'combined_run_vnd': '30000', 'daily_vnd': '30000', 'monthly_vnd': '30000',
        'packet_sha256': 'a' * 64 if scope == 'A' else None,
        **overrides,
    }
    return capacity, data


def test_capacity_alone_cannot_authorize_larger_legacy_run(tmp_path, monkeypatch):
    capacity, data = scoped_payload()
    capacity_path = tmp_path / 'capacity.json'
    capacity_path.write_text(capacity.model_dump_json())
    monkeypatch.setattr(live, 'load_key', lambda: pytest.fail('Unexpected credential access'))
    with pytest.raises(ValueError):
        live.open_gateway(capacity_path)
    approval_path = tmp_path / 'approval.json'
    approval_path.write_text(live.ScopedAuthorization.model_validate(data).model_dump_json())
    with pytest.raises(ValueError):
        live.open_gateway(approval_path)
    oversized = {**authorization(cap='10000', requests=2).model_dump(), 'combined_run_vnd': '30000'}
    with pytest.raises(ValueError, match='10000'):
        live.Authorization.model_validate(oversized)


@pytest.mark.parametrize('change', [
    {'combined_run_vnd': '30000.001'}, {'daily_vnd': '30000.001'}, {'monthly_vnd': '30000.001'},
    {'max_requests': 3}, {'max_requests': 1, 'max_new_vnd': ATTEMPT_RESERVATION_VND},
    {'max_new_vnd': '1400'}, {'input_usd_per_million': '0.15'},
    {'credit_verified': False}, {'owner_authorized': False}, {'packet_sha256': None},
])
def test_scoped_approval_rejects_overrides(change):
    _, data = scoped_payload(**change)
    with pytest.raises(ValueError):
        live.ScopedAuthorization.model_validate(data)


@pytest.mark.parametrize('scope', ['A', 'B', 'C'])
def test_scope_windows_and_attempt_limits(scope):
    _, data = scoped_payload(scope)
    assert live.ScopedAuthorization.model_validate(data).max_requests == SCOPES[scope].attempts
    expiry = data['valid_until']
    invalid = (
        {'valid_until': expiry + timedelta(seconds=1)}, {'valid_until': expiry.replace(tzinfo=None)},
        {'issued_at': data['issued_at'].replace(tzinfo=None)},
        {'issued_at': datetime.now(timezone.utc) + timedelta(minutes=1)},
        {'valid_until': datetime.now(timezone.utc) - timedelta(seconds=1)},
        {'max_requests': SCOPES[scope].attempts + 1},
    )
    for change in invalid:
        with pytest.raises(ValueError):
            live.ScopedAuthorization.model_validate({**data, **change})


def test_scope_and_packet_are_bound_before_credential_access(tmp_path, monkeypatch):
    capacity, data = scoped_payload()
    capacity_path, approval_path = tmp_path / 'capacity.json', tmp_path / 'scope.json'
    capacity_path.write_text(capacity.model_dump_json())
    approval_path.write_text(live.ScopedAuthorization.model_validate(data).model_dump_json())
    monkeypatch.setattr(live, 'load_key', lambda: pytest.fail('Unexpected credential access'))
    for scope, packet in [('B', None), ('A', 'b' * 64)]:
        with pytest.raises(ValueError, match='does not match'):
            live.open_gateway(approval_path, capacity_path=capacity_path, scope=scope, packet_sha256=packet)
    capacity_path.write_text(json.dumps({**capacity.model_dump(mode='json'), 'owner_authorized': False}))
    with pytest.raises(ValueError, match='explicit owner approval'):
        live.open_gateway(approval_path, capacity_path=capacity_path, scope='A', packet_sha256='a' * 64)
    capacity_path.write_text(capacity.model_copy(update={'approval_id': 'other-capacity'}).model_dump_json())
    with pytest.raises(ValueError, match='does not match'):
        live.open_gateway(approval_path, capacity_path=capacity_path, scope='A', packet_sha256='a' * 64)


def test_new_capacity_keeps_prior_holds_and_exhausted_approval(tmp_path):
    path = tmp_path / 'ledger.sqlite'
    legacy = authorization(cap='10000', requests=1)
    _, data = scoped_payload('B', combined_run_vnd='30000')
    scoped = live.ScopedAuthorization.model_validate(data)
    messages = [{'role': 'user', 'content': 'Offline fixture'}]
    calls = []
    budget = Budget(path, legacy.limits())
    with closing(budget.db):
        hold = budget.reserve(PHASE_RUN, Decimal('7980.552') / VND_PER_USD)
        budget.reconcile(hold)
        gateway = live.MvpGateway(transport_fixture(calls, legacy), budget, legacy)
        asyncio.run(gateway.reason(messages))
        prior_rows = budget.db.execute('SELECT * FROM reservations ORDER BY rowid').fetchall()
        prior_approval = budget.db.execute('SELECT * FROM nguyet_mvp_approvals').fetchall()
        legacy_fingerprint = hashlib.sha256(
            json.dumps(legacy.model_dump(mode='json'), sort_keys=True).encode(),
        ).hexdigest()
        assert prior_approval == [(legacy.approval_id, legacy_fingerprint, 1)]
    live.check_scope_headroom(path, scoped)
    budget = Budget(path, scoped.limits())
    with closing(budget.db):
        gateway = live.MvpGateway(transport_fixture(calls, scoped), budget, scoped)
        for _ in range(scoped.max_requests):
            asyncio.run(gateway.reason(messages))
        assert budget.db.execute('SELECT * FROM reservations ORDER BY rowid').fetchall()[:2] == prior_rows
        assert budget.db.execute('SELECT * FROM nguyet_mvp_approvals WHERE id=?',
                                 (legacy.approval_id,)).fetchall() == prior_approval
    with pytest.raises(BudgetExceeded, match='attempts are exhausted'):
        live.check_scope_headroom(path, scoped)
    budget = Budget(path, legacy.limits())
    with closing(budget.db):
        gateway = live.MvpGateway(transport_fixture(calls, legacy), budget, legacy)
        assert gateway.attempts_left == 0
        with pytest.raises(BudgetExceeded, match='quota'):
            asyncio.run(gateway.reason(messages))
    assert len(calls) == 1 + SCOPES['B'].attempts


@pytest.mark.parametrize('cap', ['combined_run_vnd', 'daily_vnd', 'monthly_vnd'])
def test_each_scope_cap_can_block_with_other_caps_available(tmp_path, cap):
    path = tmp_path / 'ledger.sqlite'
    _, data = scoped_payload('B', **{cap: '3000'})
    approval = live.ScopedAuthorization.model_validate(data)
    yesterday = datetime.now(timezone(timedelta(hours=7))) - timedelta(days=35)
    budget = Budget(path, approval.limits(), now=lambda: yesterday)
    calls = []
    with closing(budget.db):
        budget.reserve(PHASE_RUN, Decimal('2500') / VND_PER_USD)
        gateway = live.MvpGateway(transport_fixture(calls, approval), budget, approval)
        with pytest.raises(BudgetExceeded, match='current cumulative, daily or monthly'):
            live.check_scope_headroom(path, approval)
        with pytest.raises(BudgetExceeded, match=dict(combined_run_vnd='run', daily_vnd='daily',
                                                     monthly_vnd='monthly')[cap]):
            asyncio.run(gateway.reason([{'role': 'user', 'content': 'Offline fixture'}]))
    assert not calls


def test_reviewed_capacity_preserves_overrun_block(tmp_path):
    path = tmp_path / 'ledger.sqlite'
    _, data = scoped_payload('C')
    approval = live.ScopedAuthorization.model_validate(data)
    budget = Budget(path, approval.limits())
    with closing(budget.db):
        budget.db.execute("INSERT INTO flags VALUES ('overrun')")
        live.MvpGateway(transport_fixture([], approval), budget, approval)
    with pytest.raises(BudgetExceeded, match='operator audit'):
        live.check_scope_headroom(path, approval)
