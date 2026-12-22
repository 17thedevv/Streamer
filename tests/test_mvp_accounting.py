import asyncio
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
import sqlite3

import httpx
import pytest

from src.budget import Budget, BudgetExceeded
from src.budget.mvp_accounting import PHASE_RUN
from src.budget.settlement import (
    PreflightEvidence, Pricing, ReservationEvidence, ReviewedEnvelope,
    ReviewedPostedCharge, assess_settlement, shadow_preflight,
)
from src.cognitive.contracts import Decision
from src.cognitive.nguyet import chat, configuration
from src.cognitive.nguyet_mvp_live import MODEL, AuthorizedGeminiProvider, MvpGateway
from src.cognitive.store import Store
from src.providers import HTTPProvider, ProviderError
from src.providers.gemini_accounting import ENDPOINT, METHOD, GeminiUsageEvidence
from tests.test_nguyet_mvp_live import authorization


FULL = Decimal('0.0117504')
MESSAGES = [{'role': 'system', 'content': 'Fixture'}, {'role': 'user', 'content': 'Xin chào'}]
IDENTITY = {'modelVersion': 'fixture-version', 'responseId': 'fixture-response', 'serviceTier': 'standard'}
COMPLETE = {
    'promptTokenCount': 2000, 'candidatesTokenCount': 100, 'thoughtsTokenCount': 0,
    'cachedContentTokenCount': 200, 'totalTokenCount': 2100,
}
PRICE = Pricing(METHOD, MODEL, 'standard', Decimal('.30'), Decimal('2.50'), Decimal('.03'), 'fixture:rates')
ORIGINAL = ReservationEvidence('fixture-reservation', FULL, PRICE, 32768, 768)
REVIEW = ReviewedEnvelope(PRICE, 'fixture-version', 768, 'fixture:contract', 'fixture:count-contract')


def provider_evidence(usage, *, completion=True, **identity):
    evidence = GeminiUsageEvidence(status=200, completed=completion)
    evidence.observe({**IDENTITY, **identity, 'usageMetadata': usage}, [{'finishReason': 'STOP'}])
    return evidence


def assess(evidence, *, review=REVIEW, posted=None, validated=True):
    return assess_settlement(ORIGINAL, evidence, evidence_ref='fixture:evidence',
                             decision_validated=validated, review=review, posted=posted)


def frames_response(frames):
    text = ''.join('data: ' + json.dumps(frame) + '\n\n' for frame in frames)
    return httpx.Response(200, text=text)


def reply_frame(**fields):
    reply = Decision(action='speak', speech='Fixture').model_dump_json()
    return {**IDENTITY, 'candidates': [{'content': {'parts': [{'text': reply}]}, 'finishReason': 'STOP'}], **fields}


def shadow_record(budget):
    (record,) = budget.db.execute('SELECT evidence FROM mvp_shadow_settlement').fetchone()
    return json.loads(record)


def test_mvp_wire_matches_frozen_gemini_adapter(tmp_path):
    approval = authorization(cap='3000', requests=2)
    calls = []

    def respond(request):
        calls.append((request.method, str(request.url), json.loads(request.content)))
        return frames_response([reply_frame(usageMetadata=COMPLETE)])

    transport = httpx.MockTransport(respond)
    budget = Budget(tmp_path / 'ledger.sqlite', approval.limits())
    try:
        gateway = MvpGateway(AuthorizedGeminiProvider('fixture', approval, transport=transport), budget, approval)
        asyncio.run(gateway.reason(MESSAGES))
        legacy = HTTPProvider('gemini', ENDPOINT, 'fixture', transport=transport)

        async def legacy_call():
            parameters = {
                'maxOutputTokens': 768, 'thinkingConfig': {'thinkingLevel': 'minimal'},
                'responseMimeType': 'application/json', 'responseJsonSchema': Decision.model_json_schema(),
            }
            return [event async for event in legacy.stream(MESSAGES, MODEL, parameters)]

        asyncio.run(legacy_call())
        assert calls[0] == calls[1]
        assert budget.report()['charged_or_ceiling_usd'] == str(FULL)
        shadow = shadow_record(budget)
        assert shadow['decision']['kind'] == 'full_conservative'
        assert shadow['decision']['reason'] == 'combined_output_contract_unverified'
        assert shadow['provider']['final_usage']['reasoning'] == 0
        assert shadow['provider']['identity'] == IDENTITY
        account = gateway.cost_report()
        assert account['priced_requests'] == 1
        assert account['reported_token_cost_usd'] == Decimal('.00085')
        assert account['verified_posted_charge_usd'] is None
        assert account['pending_usd'] == 0
        assert account['available_headroom_usd'] == Decimal('.05') - FULL
        assert account['remaining_attempts'] == 1
        assert budget.db.execute('SELECT amount, actual, basis FROM reservations').fetchone() == (
            str(FULL), str(FULL), 'conservative_ceiling',
        )
        assert budget.db.execute('SELECT exposure FROM mvp_booked_settlement').fetchone() == (str(FULL),)
    finally:
        budget.db.close()


def test_usage_complete_with_explicit_zero_and_cached_input():
    result = assess(provider_evidence(COMPLETE))
    assert result.kind == 'complete_usage'
    assert result.proposed_usd == Decimal('.000796')
    assert result.evidence_refs[-1] == 'fixture:contract'


def test_terminal_cost_shows_distinct_usage_and_ledger_categories(capsys):
    approval = authorization(cap='3000', requests=1)
    transport = httpx.MockTransport(lambda request: frames_response([reply_frame(usageMetadata=COMPLETE)]))
    profile, guidance, frame = configuration()
    store = Store(':memory:', profile)
    budget = Budget(':memory:', approval.limits())
    try:
        gateway = MvpGateway(AuthorizedGeminiProvider('fixture', approval, transport=transport), budget, approval)
        assert asyncio.run(chat(profile, guidance, frame, store, gateway, iter(['Fixture', '/cost', '/exit']))) == 0
        output = capsys.readouterr().out
        assert 'Ước tính token đã báo cáo: 51.000 VND' in output
        assert 'Phí đã đối soát với nhà cung cấp: chưa xác minh' in output
        assert 'Dự phòng đang chờ: 0.000 VND' in output
        assert 'Nghĩa vụ đã ghi sổ: 705.024 VND' in output
        assert 'Dư địa theo hạn mức: 2294.976 VND' in output
        assert 'Còn 0 lượt theo quyền chạy' in output
    finally:
        store.db.close()
        budget.db.close()


@pytest.mark.parametrize('missing', ['thoughtsTokenCount', 'cachedContentTokenCount', 'totalTokenCount'])
def test_missing_usage_keeps_output_and_thinking_allowance(missing):
    usage = {key: value for key, value in COMPLETE.items() if key != missing}
    evidence = provider_evidence(usage)
    result = assess(evidence)
    assert result.kind == 'verified_input'
    assert result.proposed_usd == Decimal('.00252')
    if missing == 'thoughtsTokenCount':
        assert 'reasoning' not in evidence.final_usage


@pytest.mark.parametrize('invalid', [None, False, -1, '0', 0.0])
def test_invalid_counter_never_becomes_explicit_zero(invalid):
    evidence = provider_evidence({**COMPLETE, 'thoughtsTokenCount': invalid})
    assert evidence.final_usage['reasoning'] != 0
    assert assess(evidence).kind == 'unknown_liability'


@pytest.mark.parametrize('bad', [
    {'totalTokenCount': 2099},
    {'totalTokenCount': 2101, 'toolUsePromptTokenCount': 0},
    {'cachedContentTokenCount': 2001},
    {'toolUsePromptTokenCount': 20, 'totalTokenCount': 2120},
])
def test_contradictory_or_unpriced_usage_retains_reservation(bad):
    result = assess(provider_evidence({**COMPLETE, **bad}))
    assert result.kind == 'unknown_liability'
    assert result.proposed_usd == FULL


@pytest.mark.parametrize('identity', [
    {'modelVersion': 'unknown-version'}, {'serviceTier': 'priority'}, {'responseId': ''},
])
def test_identity_must_match_independent_review(identity):
    result = assess(provider_evidence(COMPLETE, **identity))
    assert result.kind in ('full_conservative', 'unknown_liability')
    assert result.proposed_usd == FULL


def test_changed_price_provenance_blocks_reduction():
    review = replace(REVIEW, pricing=replace(PRICE, evidence_ref='other:rates'))
    assert assess(provider_evidence(COMPLETE), review=review).kind == 'full_conservative'


def test_cumulative_frames_do_not_sum_or_fill_missing_final_fields(tmp_path):
    approval = authorization(cap='3000', requests=1)
    transport = httpx.MockTransport(lambda request: frames_response([
        {**IDENTITY, 'usageMetadata': {**COMPLETE, 'candidatesTokenCount': 5, 'totalTokenCount': 2005}},
        reply_frame(usageMetadata={'promptTokenCount': 2000, 'candidatesTokenCount': 95, 'totalTokenCount': 2095}),
        {'usageMetadata': {'promptTokenCount': 2000, 'candidatesTokenCount': 100, 'totalTokenCount': 2100}},
    ]))
    budget = Budget(tmp_path / 'cumulative.sqlite', approval.limits())
    try:
        gateway = MvpGateway(AuthorizedGeminiProvider('fixture', approval, transport=transport), budget, approval)
        asyncio.run(gateway.reason(MESSAGES))
        evidence = shadow_record(budget)['provider']
        assert evidence['frames'] == evidence['terminal_usage_frame'] == 3
        assert evidence['final_usage'] == {'input': 2000, 'output': 100, 'total': 2100}
    finally:
        budget.db.close()


@pytest.mark.parametrize('ending', [
    'missing-final', 'decreasing', 'conflicting-identity', 'done-without-finish',
    'malformed-sse', 'invalid-decision', 'rate-limit', 'safety',
])
def test_uncertain_streams_keep_full_exposure(ending):
    approval = authorization(cap='3000', requests=1)
    partial = {**IDENTITY, 'usageMetadata': COMPLETE}
    finish = reply_frame()
    if ending == 'missing-final':
        response = frames_response([partial, finish])
    elif ending == 'decreasing':
        usage = {**COMPLETE, 'candidatesTokenCount': 90, 'totalTokenCount': 2090}
        response = frames_response([partial, {**finish, 'usageMetadata': usage}])
    elif ending == 'conflicting-identity':
        response = frames_response([partial, {**finish, 'responseId': 'different', 'usageMetadata': COMPLETE}])
    elif ending == 'done-without-finish':
        response = httpx.Response(200, text='data: ' + json.dumps(partial) + '\n\ndata: [DONE]\n\n')
    elif ending == 'malformed-sse':
        response = httpx.Response(200, text='data: ' + json.dumps(partial) + '\n\ndata: broken\n\n')
    elif ending == 'invalid-decision':
        response = frames_response([{**IDENTITY, 'usageMetadata': COMPLETE, 'candidates': [
            {'content': {'parts': [{'text': 'invalid'}]}, 'finishReason': 'STOP'},
        ]}])
    elif ending == 'rate-limit':
        response = httpx.Response(429)
    else:
        finish['candidates'][0]['finishReason'] = 'SAFETY'
        response = frames_response([{**finish, 'usageMetadata': COMPLETE}])

    budget = Budget(':memory:', approval.limits())
    try:
        gateway = MvpGateway(AuthorizedGeminiProvider(
            'fixture', approval, transport=httpx.MockTransport(lambda request: response)), budget, approval)
        if ending in ('malformed-sse', 'rate-limit', 'done-without-finish'):
            with pytest.raises((ProviderError, ValueError)):
                asyncio.run(gateway.reason(MESSAGES))
        elif ending == 'invalid-decision':
            with pytest.raises(ValueError):
                asyncio.run(gateway.reason(MESSAGES))
        else:
            asyncio.run(gateway.reason(MESSAGES))
        assert budget.report()['charged_or_ceiling_usd'] == str(FULL)
        assert shadow_record(budget)['decision']['kind'] == 'unknown_liability'
        assert gateway.cost_report()['unknown_settled_liability_usd'] == FULL
    finally:
        budget.db.close()


@pytest.mark.parametrize('interrupted', [False, True])
def test_timeout_and_cancellation_keep_partial_usage_and_full_exposure(interrupted):
    approval = authorization(cap='3000', requests=1)

    async def exercise():
        reached = asyncio.Event()

        class Stream(httpx.AsyncByteStream):
            async def __aiter__(self):
                yield ('data: ' + json.dumps({'usageMetadata': COMPLETE}) + '\n\n').encode()
                reached.set()
                if interrupted:
                    await asyncio.Future()
                else:
                    raise httpx.ReadTimeout('fixture timeout')

        provider = AuthorizedGeminiProvider('fixture', approval, transport=httpx.MockTransport(
            lambda request: httpx.Response(200, stream=Stream()),
        ))
        budget = Budget(':memory:', approval.limits())
        try:
            gateway = MvpGateway(provider, budget, approval)
            task = asyncio.create_task(gateway.reason(MESSAGES))
            await asyncio.wait_for(reached.wait(), timeout=3)
            if interrupted:
                task.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await task
            else:
                with pytest.raises(ProviderError, match='timeout'):
                    await task
            record = shadow_record(budget)
            assert record['provider']['latest_usage']['input'] == 2000
            assert record['provider']['final_usage'] is None
            assert record['decision']['proposed_usd'] == str(FULL)
            assert budget.report()['charged_or_ceiling_usd'] == str(FULL)
            assert gateway.attempts_left == 0
        finally:
            budget.db.close()

    asyncio.run(exercise())


def test_posted_charge_requires_bound_evidence_and_detects_overrun():
    evidence = provider_evidence(COMPLETE)
    receipt = ReviewedPostedCharge(ORIGINAL.reservation_id, IDENTITY['responseId'], FULL * 2,
                                   'fixture:posted_receipt', 'fixture:review')
    verdict = assess(evidence, posted=receipt)
    assert verdict.kind == 'verified_provider_charge' and verdict.overrun
    assert verdict.proposed_usd == FULL * 2
    assert assess(evidence, posted=replace(receipt, response_id='unrelated')).kind == 'unknown_liability'


def test_reviewed_output_overrun_does_not_reduce_exposure():
    usage = {**COMPLETE, 'thoughtsTokenCount': 700, 'totalTokenCount': 2800}
    result = assess(provider_evidence(usage))
    assert result.kind == 'unknown_liability'
    assert result.overrun and result.proposed_usd == FULL


def test_count_tokens_interface_requires_request_and_contract_binding():
    checked_at = datetime(2026, 12, 22, tzinfo=timezone.utc)
    expires = checked_at + timedelta(seconds=10)
    count = PreflightEvidence('v1beta:countTokens', 'frozen-request', 'fixture-version', 'standard',
                              3009, 'fixture:count', expires)
    assert shadow_preflight(ORIGINAL, count, request_digest='frozen-request', checked_at=checked_at) == FULL
    assert shadow_preflight(ORIGINAL, count, request_digest='different', checked_at=checked_at, review=REVIEW) == FULL
    assert shadow_preflight(ORIGINAL, count, request_digest='frozen-request', checked_at=expires, review=REVIEW) == FULL
    assert shadow_preflight(ORIGINAL, count, request_digest='frozen-request', checked_at=checked_at,
                            review=replace(REVIEW, count_contract_ref=None)) == FULL
    assert shadow_preflight(ORIGINAL, count, request_digest='frozen-request',
                            checked_at=checked_at, review=REVIEW) == Decimal('.0028227')


def test_atomic_booking_and_idempotent_shadow_preserve_historical_rows(tmp_path):
    path = tmp_path / 'history.sqlite'
    approval = authorization(cap='3000', requests=1)
    budget = Budget(path, approval.limits())
    try:
        old = budget.reserve(PHASE_RUN, Decimal('.005'))
        budget.reconcile(old)
        original = budget.db.execute('SELECT * FROM reservations WHERE id=?', (old,)).fetchone()
        transport = httpx.MockTransport(lambda request: frames_response([reply_frame(usageMetadata=COMPLETE)]))
        provider = AuthorizedGeminiProvider('fixture', approval, transport=transport)
        gateway = MvpGateway(provider, budget, approval)
        asyncio.run(gateway.reason(MESSAGES))
        request = gateway.request_id
        gateway.accounting.record_shadow(request, provider.evidence, decision_validated=True)
        with pytest.raises(ValueError, match='Conflicting'):
            gateway.accounting.record_shadow(request, provider.evidence, decision_validated=False)
        with pytest.raises(ValueError, match='already settled'):
            budget.reconcile(request)
        with pytest.raises(sqlite3.IntegrityError, match='Immutable'):
            budget.db.execute('UPDATE reservations SET amount=? WHERE id=?', ('0', request))
        with pytest.raises(sqlite3.IntegrityError, match='Immutable'):
            budget.db.execute('INSERT OR REPLACE INTO mvp_reservation_evidence SELECT * FROM mvp_reservation_evidence')
        assert budget.db.execute('SELECT COUNT(*) FROM mvp_booked_settlement').fetchone()[0] == 1
        assert budget.db.execute('SELECT COUNT(*) FROM mvp_shadow_settlement').fetchone()[0] == 1
        assert budget.db.execute('SELECT * FROM reservations WHERE id=?', (old,)).fetchone() == original
        assert gateway.attempts_left == 0
    finally:
        budget.db.close()


def test_pending_crash_recovery_keeps_attempt_and_calendar_carryover(tmp_path):
    path = tmp_path / 'crash.sqlite'
    approval = authorization(cap='1000', requests=1)
    clock = [datetime(2026, 12, 31, 23, 59, tzinfo=timezone(timedelta(hours=7)))]
    now = lambda: clock[0]
    budget = Budget(path, approval.limits(), now=now)
    transport = httpx.MockTransport(lambda request: pytest.fail('Unexpected provider request'))
    provider = AuthorizedGeminiProvider('fixture', approval, transport=transport)
    gateway = MvpGateway(provider, budget, approval)
    try:
        gateway.claim()
        gateway.accounting.origin = gateway.reservation_origin
        rid = budget.reserve(PHASE_RUN, FULL)
        with pytest.raises(sqlite3.IntegrityError, match='Immutable'):
            budget.reconcile(rid, Decimal('0.001'))
        assert budget.db.execute('SELECT state FROM reservations WHERE id=?', (rid,)).fetchone() == ('pending',)
    finally:
        budget.db.close()
    clock[0] += timedelta(minutes=2)
    reopened = Budget(path, approval.limits(), now=now)
    try:
        gateway = MvpGateway(provider, reopened, approval)
        assert gateway.cost_report()['pending_usd'] == FULL
        assert reopened.db.execute('SELECT amount FROM mvp_reservation_evidence WHERE id=?', (rid,)).fetchone() == (str(FULL),)
        assert reopened.db.execute('SELECT count(*) FROM mvp_booked_settlement').fetchone() == (0,)
        with pytest.raises(BudgetExceeded, match='daily'):
            reopened.reserve('different-run', FULL)
        with pytest.raises(BudgetExceeded, match='quota'):
            asyncio.run(gateway.reason(MESSAGES))
    finally:
        reopened.db.close()


def test_restart_after_booking_before_shadow_reports_unknown_hold(tmp_path):
    path = tmp_path / 'booked-no-shadow.sqlite'
    approval = authorization(cap='3000', requests=1)
    transport = httpx.MockTransport(lambda request: pytest.fail('Unexpected provider request'))
    provider = AuthorizedGeminiProvider('fixture', approval, transport=transport)
    budget = Budget(path, approval.limits())
    try:
        gateway = MvpGateway(provider, budget, approval)
        gateway.claim()
        gateway.accounting.origin = gateway.reservation_origin
        rid = budget.reserve(PHASE_RUN, FULL)
        budget.reconcile(rid)
    finally:
        budget.db.close()
    reopened = Budget(path, approval.limits())
    try:
        gateway = MvpGateway(provider, reopened, approval)
        assert gateway.cost_report()['unknown_settled_liability_usd'] == FULL
        assert gateway.cost_report()['pending_usd'] == 0
        assert gateway.cost_report()['reported_token_cost_usd'] is None
        assert gateway.attempts_left == 0
    finally:
        reopened.db.close()


def test_overrun_latch_is_preserved_on_restart(tmp_path):
    path = tmp_path / 'overrun.sqlite'
    approval = authorization(cap='3000', requests=2)
    budget = Budget(path, approval.limits())
    try:
        old = budget.reserve(PHASE_RUN, FULL)
        with pytest.raises(BudgetExceeded, match='exceeded'):
            budget.reconcile(old, FULL * 2)
    finally:
        budget.db.close()
    reopened = Budget(path, approval.limits())
    try:
        transport = httpx.MockTransport(lambda request: pytest.fail('Unexpected provider request'))
        gateway = MvpGateway(AuthorizedGeminiProvider('fixture', approval, transport=transport), reopened, approval)
        with pytest.raises(BudgetExceeded, match='overrun'):
            asyncio.run(gateway.reason(MESSAGES))
        assert gateway.cost_report()['available_headroom_usd'] == 0
        assert reopened.report()['overrun']
        assert reopened.db.execute('SELECT count(*) FROM mvp_reservation_evidence').fetchone() == (0,)
    finally:
        reopened.db.close()


def test_concurrent_mvp_connections_reserve_under_same_cap(tmp_path):
    path = tmp_path / 'concurrent.sqlite'
    approval = authorization(cap='1000', requests=2)
    transport = httpx.MockTransport(lambda request: frames_response([reply_frame(usageMetadata=COMPLETE)]))

    def launch(_):
        budget = Budget(path, approval.limits())
        try:
            gateway = MvpGateway(AuthorizedGeminiProvider('fixture', approval, transport=transport), budget, approval)
            try:
                asyncio.run(gateway.reason(MESSAGES))
            except BudgetExceeded:
                return False
            return True
        finally:
            budget.db.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(launch, range(2))) == 1
    with sqlite3.connect(path) as db:
        assert db.execute('SELECT COUNT(*) FROM mvp_reservation_evidence').fetchone() == (1,)
        assert db.execute('SELECT COUNT(*) FROM mvp_booked_settlement').fetchone() == (1,)
        assert db.execute('SELECT consumed FROM nguyet_mvp_approvals').fetchone() == (2,)
