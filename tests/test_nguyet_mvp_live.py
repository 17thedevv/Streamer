import asyncio
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json

import httpx
import pytest

from src.budget import Budget, BudgetExceeded
from src.cognitive.contracts import Decision
from src.cognitive.nguyet_mvp_live import Authorization, AuthorizedGeminiProvider, MvpGateway, ROOT, open_gateway


def test_disabled_mvp_example_rejects_before_reading_key(monkeypatch):
    monkeypatch.setattr('src.cognitive.nguyet_mvp_live.load_key', lambda: pytest.fail('Unexpected key read'))
    with pytest.raises(ValueError):
        open_gateway(ROOT / 'configs/cognitive/nguyet-live-authorization.example.json')


def authorization(*, cap, requests):
    return Authorization(
        phase='nguyet-mvp', approval_id='offline-fixture', valid_until=datetime.now(timezone.utc)+timedelta(hours=1),
        owner_authorized=True, billing_verified=True, permissions_verified=True, credit_verified=True,
        ceilings_verified=True, auto_reload_disabled=True, model_verified=True, max_requests=requests,
        combined_run_vnd=cap, daily_vnd=cap, monthly_vnd=cap, input_usd_per_million='0.30',
        output_and_thinking_usd_per_million='2.50',
    )


def transport_fixture(calls, approval):
    def respond(request):
        body = json.loads(request.content)
        assert body['generationConfig']['maxOutputTokens'] == 768
        assert body['generationConfig']['thinkingConfig'] == {'thinkingLevel': 'minimal'}
        calls.append(body)
        reply = Decision(action='speak', speech='Fixture').model_dump_json()
        response = {'candidates':[{'content':{'parts':[{'text':reply}]}, 'finishReason':'STOP'}]}
        return httpx.Response(200, text='data: ' + json.dumps(response) + '\n\n')

    return AuthorizedGeminiProvider('fixture', approval, transport=httpx.MockTransport(respond))


def test_gemini_request_quota_cannot_be_reset_by_restarting_mvp(tmp_path):
    path = tmp_path / 'shared.sqlite'
    approval = authorization(cap='3000', requests=1)
    calls = []
    messages = [{'role':'user', 'content':'Synthetic fixture'}]
    budget = Budget(path, approval.limits())
    try:
        first = MvpGateway(transport_fixture(calls, approval), budget, approval)
        assert asyncio.run(first.reason(messages)).speech == 'Fixture'
        assert budget.report()['charged_or_ceiling_usd'] == '0.0117504'
    finally:
        budget.db.close()
    restarted = Budget(path, approval.limits())
    try:
        second = MvpGateway(transport_fixture(calls, approval), restarted, approval)
        assert second.attempts_left == 0
        with pytest.raises(BudgetExceeded, match='quota'):
            asyncio.run(second.reason(messages))
        assert restarted.report()['requests'] == len(calls) == 1
    finally:
        restarted.db.close()


def test_existing_phase_holds_can_block_new_mvp_dispatch(tmp_path):
    approval = authorization(cap='1000', requests=2)
    budget = Budget(tmp_path / 'shared.sqlite', approval.limits())
    calls = []
    try:
        hold = budget.reserve('cognitive-phase04-total', Decimal('.005'))
        budget.reconcile(hold)
        gateway = MvpGateway(transport_fixture(calls, approval), budget, approval)
        with pytest.raises(BudgetExceeded, match='run'):
            asyncio.run(gateway.reason([{'role':'user', 'content':'Synthetic fixture'}]))
        assert not calls and budget.report()['requests'] == 1
        assert budget.report()['charged_or_ceiling_usd'] == '0.005'
    finally:
        budget.db.close()


def test_mvp_expiry_is_checked_at_load_and_immediately_before_dispatch(monkeypatch):
    approval = authorization(cap='3000', requests=2)
    class Clock(datetime):
        current = approval.valid_until - timedelta(seconds=1)

        @classmethod
        def now(cls, tz=None):
            return cls.current

    monkeypatch.setattr('src.cognitive.nguyet_mvp_live.datetime', Clock)
    with pytest.raises(ValueError, match='timezone'):
        Authorization.model_validate({**approval.model_dump(), 'valid_until': approval.valid_until.replace(tzinfo=None)})

    budget = Budget(':memory:', approval.limits())
    calls = []
    reserve = budget.reserve

    def reserve_then_expire(run, amount):
        reservation = reserve(run, amount)
        Clock.current = approval.valid_until
        return reservation

    monkeypatch.setattr(budget, 'reserve', reserve_then_expire)
    try:
        gateway = MvpGateway(transport_fixture(calls, approval), budget, approval)
        messages = [{'role': 'user', 'content': 'Synthetic fixture'}]
        with pytest.raises(ValueError, match='expired'):
            asyncio.run(gateway.reason(messages))
        # The already created reservation remains held. A second attempt fails before claiming quota.
        assert not calls and budget.report()['charged_or_ceiling_usd'] == '0.0117504'
        assert gateway.attempts_left == 1
        with pytest.raises(ValueError, match='expired'):
            asyncio.run(gateway.reason(messages))
        assert gateway.attempts_left == 1
        with pytest.raises(ValueError, match='expired'):
            Authorization.model_validate_json(approval.model_dump_json())
    finally:
        budget.db.close()
