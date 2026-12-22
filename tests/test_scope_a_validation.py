import asyncio
from contextlib import closing
import json
import sys

import httpx
import pytest

from scripts.prepare_extended_validation import prepare_comparison, write_json
from scripts import run_extended_validation as runner
from scripts.run_extended_validation import PairGateway, run_pair, validate_packet
from src.budget import Budget, BudgetExceeded
from src.cognitive.context_experiment import gemini_body
from src.cognitive.contracts import Decision
from src.cognitive.nguyet import configuration
from src.cognitive import nguyet_mvp_live as live
from src.cognitive.nguyet_mvp_live import MODEL, AuthorizedGeminiProvider, ScopedAuthorization
from src.providers.api import ProviderError
from tests.test_development_capacity import scoped_payload
from tests.test_nguyet_mvp_live import authorization, transport_fixture


@pytest.fixture
def packet(tmp_path):
    snapshot, plan = prepare_comparison(shuffle=list.reverse)
    (tmp_path / 'starting-context.sqlite').write_bytes(snapshot)
    write_json(tmp_path / 'operator-plan.json', plan)
    config = configuration()
    checked_plan, checked_snapshot, packet_sha256 = validate_packet(tmp_path, config)
    _, data = scoped_payload(packet_sha256=packet_sha256)
    return checked_plan, checked_snapshot, config, ScopedAuthorization.model_validate(data)


def provider_fixture(approval, calls, *, reject=False, missing_usage=False):
    def respond(request):
        calls.append(json.loads(request.content))
        if reject:
            return httpx.Response(503)
        decision = Decision(action='speak', speech='Lời thử.') if len(calls) == 1 else Decision(action='wait')
        payload = {
            'modelVersion': MODEL, 'serviceTier': 'standard', 'responseId': f'fixture-{len(calls)}',
            'candidates': [{'finishReason': 'STOP', 'content': {'parts': [{'text': decision.model_dump_json()}]}}],
        }
        if not missing_usage:
            payload['usageMetadata'] = {'promptTokenCount': 2000, 'candidatesTokenCount': 55}
        return httpx.Response(200, text='data: ' + json.dumps(payload) + '\n\n')
    return AuthorizedGeminiProvider('fixture', approval, transport=httpx.MockTransport(respond))


def test_scope_a_runs_frozen_pair_with_blind_feedback_and_conservative_accounting(tmp_path, packet):
    plan, snapshot, config, approval = packet
    calls = []
    budget = Budget(tmp_path / 'ledger.sqlite', approval.limits())
    with closing(budget.db):
        gateway = PairGateway(provider_fixture(approval, calls), budget, approval)
        asyncio.run(run_pair(gateway, config, snapshot, plan, tmp_path))
        assert gateway.attempts_left == 0
        assert budget.report()['charged_or_ceiling_usd'] == '0.0235008'
    output = tmp_path / 'comparison-run'
    assert len(calls) == 2
    assert calls == [gemini_body(plan['arms'][name]['messages']) for name in plan['dispatch_order']]
    records = [json.loads((output / f'{name}.json').read_bytes()) for name in plan['dispatch_order']]
    assert records[0]['state_before'] == records[1]['state_before']
    assert all(record['viewer'] == plan['viewer'] for record in records)
    assert all(record['shadow']['provider']['final_usage'] == {'input': 2000, 'output': 55} for record in records)
    assert all(record['audit']['cost_basis'] == 'conservative_ceiling' for record in records)
    assert records[0]['audit']['first_presented_s'] is not None
    assert records[1]['runtime_traces'][-1]['first_presented_s'] is None
    assert records[1]['runtime_traces'][-1]['complete_response_s'] >= 0
    blind = json.loads((output / 'owner-review.json').read_bytes())
    assert set(blind) == {'context', 'responses', 'owner_notes'}
    assert blind['responses'] == [
        {'slot': '1', 'outcome': 'presented', 'presented_speech': 'Lời thử.'},
        {'slot': '2', 'outcome': 'wait', 'presented_speech': ''},
    ]
    assert (tmp_path / 'starting-context.sqlite').read_bytes() == snapshot


@pytest.mark.parametrize('reject', [True, False])
def test_scope_a_stops_on_first_arm_error_with_no_partial_blind_packet(tmp_path, packet, reject):
    plan, snapshot, config, approval = packet
    path = tmp_path / 'ledger.sqlite'
    budget = Budget(path, approval.limits())
    calls = []
    with closing(budget.db):
        gateway = PairGateway(provider_fixture(approval, calls, reject=reject, missing_usage=not reject),
                              budget, approval)
        with pytest.raises(ProviderError if reject else ValueError):
            asyncio.run(run_pair(gateway, config, snapshot, plan, tmp_path))
        assert gateway.attempts_left == 1
        assert budget.report()['charged_or_ceiling_usd'] == '0.0117504'
    output = tmp_path / 'comparison-run'
    assert len(calls) == 1 and not (output / 'owner-review.json').exists()
    record = json.loads((output / f"{plan['dispatch_order'][0]}.json").read_bytes())
    assert record['error'] == ('ProviderError' if reject else 'ValueError')
    assert record['provider_error_kind'] == ('outage' if reject else None)
    # A fresh approval ID cannot silently repeat the same frozen pair.
    renewed = approval.model_copy(update={'approval_id': 'renewed-fixture'})
    budget = Budget(path, renewed.limits())
    with closing(budget.db):
        gateway = PairGateway(provider_fixture(renewed, calls), budget, renewed)
        assert gateway.attempts_left == 2
        with pytest.raises(BudgetExceeded, match='already launched'):
            gateway.begin_pair()
    assert len(calls) == 1


def test_scope_a_packet_validation_rejects_altered_request(tmp_path, packet):
    plan, _, config, _ = packet
    plan['arms']['extended']['messages'][-1]['content'] = 'Changed request'
    (tmp_path / 'operator-plan.json').write_text(json.dumps(plan), encoding='utf-8')
    with pytest.raises(ValueError, match='differs from the frozen'):
        validate_packet(tmp_path, config)


def test_scope_a_entry_point_preflights_offline_and_uses_both_approvals(tmp_path, packet, monkeypatch, capsys):
    _, _, _, approval = packet
    path = tmp_path / 'ledger.sqlite'
    prior = authorization(cap='10000', requests=6)
    budget = Budget(path, prior.limits())
    with closing(budget.db):
        live.MvpGateway(transport_fixture([], prior), budget, prior)
    packet_dir = tmp_path / 'frozen'
    packet_dir.mkdir()
    for name in ('operator-plan.json', 'starting-context.sqlite'):
        (tmp_path / name).rename(packet_dir / name)

    monkeypatch.setattr(runner, 'PRIVATE', tmp_path)
    monkeypatch.setattr(runner, 'LEDGER', path)
    monkeypatch.setattr(live, 'LEDGER', path)
    monkeypatch.setattr(live, 'load_key', lambda: pytest.fail('Unexpected credential access'))
    monkeypatch.setattr(sys, 'argv', ['run_extended_validation', 'frozen', '--preflight'])
    assert runner.main() == 0
    assert json.loads(capsys.readouterr().out)['packet_sha256'] == approval.packet_sha256
    assert not (packet_dir / 'comparison-run').exists()

    capacity, _ = scoped_payload()
    capacity_path, approval_path = tmp_path / 'capacity.json', tmp_path / 'approval.json'
    capacity_path.write_text(capacity.model_dump_json())
    approval_path.write_text(approval.model_dump_json())
    calls = []
    monkeypatch.setattr(live, 'load_key', lambda: 'offline-stub')
    monkeypatch.setattr(live, 'AuthorizedGeminiProvider', lambda _, auth: provider_fixture(auth, calls))
    monkeypatch.setattr(sys, 'argv', ['run_extended_validation', 'frozen', '--development-capacity',
                                      str(capacity_path), '--authorization', str(approval_path)])
    assert runner.main() == 0
    assert len(calls) == 2 and (packet_dir / 'comparison-run' / 'owner-review.json').is_file()
