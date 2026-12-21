import asyncio
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json

import httpx
import pytest

from src.budget import Budget, BudgetExceeded
from src.cognitive.contracts import Decision
from src.cognitive.nguyet_mvp_live import Authorization, MvpGateway, ROOT, open_gateway
from src.providers import HTTPProvider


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


def transport_fixture(calls):
    def respond(request):
        body = json.loads(request.content)
        assert body['generationConfig']['maxOutputTokens'] == 768
        assert body['generationConfig']['thinkingConfig'] == {'thinkingLevel': 'minimal'}
        calls.append(body)
        reply = Decision(action='speak', speech='Fixture').model_dump_json()
        response = {'candidates':[{'content':{'parts':[{'text':reply}]}, 'finishReason':'STOP'}]}
        return httpx.Response(200, text='data: ' + json.dumps(response) + '\n\n')

    return HTTPProvider('gemini', 'https://fixture.invalid/v1beta', 'fixture', transport=httpx.MockTransport(respond))


def test_gemini_request_quota_cannot_be_reset_by_restarting_mvp(tmp_path):
    path = tmp_path / 'shared.sqlite'
    approval = authorization(cap='3000', requests=1)
    calls = []
    messages = [{'role':'user', 'content':'Synthetic fixture'}]
    budget = Budget(path, approval.limits())
    try:
        first = MvpGateway(transport_fixture(calls), budget, approval)
        assert asyncio.run(first.reason(messages)).speech == 'Fixture'
        assert budget.report()['charged_or_ceiling_usd'] == '0.0117504'
    finally:
        budget.db.close()
    restarted = Budget(path, approval.limits())
    try:
        second = MvpGateway(transport_fixture(calls), restarted, approval)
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
        gateway = MvpGateway(transport_fixture(calls), budget, approval)
        with pytest.raises(BudgetExceeded, match='run'):
            asyncio.run(gateway.reason([{'role':'user', 'content':'Synthetic fixture'}]))
        assert not calls and budget.report()['requests'] == 1
        assert budget.report()['charged_or_ceiling_usd'] == '0.005'
    finally:
        budget.db.close()
