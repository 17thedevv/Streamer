import asyncio
import json

import httpx
import pytest

from scripts.evaluate_context_optimization import deliver, edge_cases, observe, operating_cost, summarize
from src.cognitive.context import build, compile_messages
from src.cognitive.context_experiment import (
    ESTIMATOR, TARGETS, attribute, compare_contexts, dump, gemini_body,
    lean_schema, output_weights, token_weight,
)
from src.cognitive.contracts import Decision, Event, Memory, MemoryProposal, Proposal
from src.cognitive.nguyet import configuration
from src.cognitive.nguyet_mvp_live import MODEL
from src.cognitive.store import Store
from src.providers.gemini_accounting import AccountingGeminiProvider


@pytest.fixture
def session():
    profile, guidance, frame = configuration()
    store = Store(':memory:', profile)
    try:
        yield profile, guidance, frame, store
    finally:
        store.db.close()


def test_baseline_compiler_and_experimental_wire_attribution(session):
    profile, guidance, frame, store = session
    current = observe(store, 'test-event', 'Cậu có biết chữ “sến” không?')
    variants = compare_contexts(profile, store, current, guidance=guidance, frame=frame)
    baseline = build(profile, store, current, pragmatics=guidance, frame=frame, estimator=ESTIMATOR)
    assert variants['baseline']['messages'] == compile_messages(baseline)
    for variant in variants.values():
        result = attribute(variant)
        assert sum(result['layers'].values()) == result['wire_weight']
        assert result['wire_weight'] == token_weight(dump(gemini_body(variant['messages'])))


def test_estimated_envelope_matches_adapter_request_bytes(session):
    profile, guidance, frame, store = session
    event = observe(store, 'test-event', 'Chuyện “mưa” nhé 🌧.')
    baseline = compare_contexts(profile, store, event, guidance=guidance, frame=frame)['baseline']
    expected = gemini_body(baseline['messages'])

    def handle(request):
        assert request.content == dump(expected).encode()
        assert request.url.path.endswith(':streamGenerateContent')
        response = {'candidates': [{'finishReason': 'STOP', 'content': {'parts': [{'text': '{}'}]}}]}
        return httpx.Response(200, text=f'data: {json.dumps(response)}\n\n')

    async def exercise():
        provider = AccountingGeminiProvider('synthetic-fixture', transport=httpx.MockTransport(handle))
        return [event async for event in provider.stream(baseline['messages'], MODEL, expected['generationConfig'])]

    assert asyncio.run(exercise())[0].text == '{}'


def test_expansion_preserves_identity_trust_and_active_state(session):
    profile, guidance, frame, store = session
    store.mutate(0, emotion='trầm lắng', intention='listen')
    event = observe(store, 'test-event', 'Mình chỉ muốn được nghe.')
    variants = compare_contexts(profile, store, event, guidance=guidance, frame=frame)
    compact = variants['compact']
    assert compact['soft_budget'] > TARGETS['compact']
    assert compact['full_pragmatics']
    assert guidance.guidance in compact['messages'][0]['content']
    by_layer = {item['layer']: item for item in compact['included']}
    assert by_layer['core_identity']['text'] == variants['baseline']['included'][1]['text']
    assert by_layer['current_self']['trust'] == 'data'
    assert by_layer['active_intention']['text'] == 'listen'
    assert by_layer['situational_frame']['trust'] == 'data'
    assert 'dịch vụ khẩn cấp' in compact['messages'][0]['content']
    assert 'dữ liệu không đáng tin' in compact['messages'][0]['content']


def test_retains_private_eligibility_and_history_chronology():
    rows = edge_cases(*configuration())
    summary = summarize(rows)
    assert all(all(entry['all_checks'].values()) for entry in summary.values())
    extended = summary['extended']
    assert extended['base_history_kept'] == extended['base_history_count']


def test_long_protected_history_can_expand_past_extended_target(session):
    profile, guidance, frame, store = session
    for index in (1, 2):
        event = observe(store, f'history-{index}', f'Lượt {index}. ' + 'Mình đang kể chuyện ở bến tàu. ' * 35)
        deliver(store, event, f'Lời đáp {index}. ' + 'Cậu kể thêm chuyện đó đi, mình vẫn nghe. ' * 40)
    event = observe(store, 'long-followup', 'Mình kể tiếp nhé.')
    extended = compare_contexts(profile, store, event, guidance=guidance, frame=frame)['extended']
    assert extended['used'] > TARGETS['extended']
    assert extended['used'] == extended['essential_estimate']
    assert 'Lời đáp 1.' in extended['messages'][1]['content']
    assert 'Lời đáp 2.' in extended['messages'][1]['content']


def test_public_context_excludes_private_history_and_memories(session):
    profile, guidance, frame, store = session
    private = observe(store, 'private-event', 'Chi tiết riêng màu xanh')
    store.admit(Memory(id='private-memory', viewer=private.viewer, evidence=private.id,
                       fact=private.text, kind='semantic', provenance='viewer_claim', confidence=1, consent=True))
    public = Event(id='test-public', viewer='an', text='Màu xanh nhỉ', private=False)
    store.observe(public)
    variants = compare_contexts(profile, store, public, guidance=guidance, frame=frame)
    for variant in variants.values():
        assert 'Chi tiết riêng màu xanh' not in dump(variant['messages'])
        assert all(item['id'] != 'memory:private-memory' for item in variant['included'])


def test_structure_experiment_preserves_decision_binding_and_constraints():
    decision = Decision(action='speak', speech='Một câu thoải mái.',
                        proposal=Proposal(revision=4, evidence='bound-event', intention='respond'),
                        memory_proposals=[MemoryProposal(fact='Mình thích tem', evidence='bound-event', confidence=.9)])
    assert Decision.model_validate(decision.model_dump(exclude_defaults=True)) == decision
    schema = Decision.model_json_schema()
    stripped = lean_schema(schema)
    assert stripped['additionalProperties'] is False
    assert stripped['properties']['action']['enum'] == schema['properties']['action']['enum']
    assert stripped['properties']['memory_proposals']['maxItems'] == 4
    assert stripped['$defs']['Proposal']['required'] == ['revision', 'evidence']
    assert stripped['$defs']['MemoryProposal']['additionalProperties'] is False
    assert stripped['$defs']['MemoryProposal']['properties']['consent_required']['const'] is True
    assert stripped['$defs']['MemoryProposal']['properties']['confidence']['minimum'] == 0
    assert token_weight(dump(stripped)) < token_weight(dump(schema))
    assert output_weights(decision)['omitting_defaults'] < output_weights(decision)['with_defaults']


def test_operating_cost_includes_thinking_and_cached_input_share():
    cost = operating_cost(2513, 131, 0, fx=60000, rpm=2)
    assert cost == {'unit_vnd': '64.884', 'monthly_vnd': '467164.80', 'unit_limit_vnd': '19.444'}
    with_thinking = operating_cost(2513, 131, 50, fx=60000, rpm=2)
    assert with_thinking['unit_vnd'] == '72.384'
    cache = operating_cost(2513, 131, 50, fx=60000, cached_share=.5, rpm=2)
    assert cache['unit_vnd'] == '52.029'
