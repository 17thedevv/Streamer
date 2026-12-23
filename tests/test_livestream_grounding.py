"""Offline software evidence only; no character-quality or provider-performance claims."""
import asyncio
import json
from pathlib import Path
import socket
import subprocess
import sys

import pytest
from scripts import prepare_livestream_grounding as g
from src.budget import Budget
from src.cognitive.context import build, compile_messages
from src.cognitive.contracts import Decision, Event, Memory
from src.cognitive.estimation import OfflineEstimator
from src.cognitive.gateway import Gateway
from src.cognitive.runtime import Runtime
from src.cognitive.store import Conflict
from src.providers import Event as Chunk


def cases():
    return g.load(g.SCENARIOS)['cases']


def test_offline_preparation_reproducible_without_network_private_or_heldout_reads(tmp_path, monkeypatch):
    monkeypatch.setattr(socket, 'socket', lambda *a, **k: pytest.fail('Network forbidden'))
    original = Path.open
    def guarded(path, *args, **kwargs):
        assert path.name != '.env' and 'private' not in path.parts
        assert 'heldout' not in path.as_posix() and 'benchmarks/datasets' not in path.as_posix()
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'open', guarded)
    manifest = g.prepare(tmp_path, current=True)
    assert manifest == g.prepare(tmp_path, current=True)
    assert manifest['source_mode'] == 'current_checkout_offline'
    assert len(manifest['scenario_gate_checks']) == 24
    assert {x['family'] for x in cases()} == {
        'viewer_entry', 'casual_stream_comment', 'friendly_teasing', 'emotional_disclosure',
        'character_personal_question', 'viewer_disagreement', 'no_obvious_topic', 'multi_turn_continuity'}
    assert manifest['inference_calls'] == manifest['credential_reads'] == 0
    assert set(manifest['controls']['limits_usd'].values()) == {0}
    assert not manifest['controls']['owner_authorized']
    assert all(x['first_turn_only'] and not x['omissions'] for x in manifest['scenario_gate_checks'])
    assert all(x['future_requests_per_dialogue'] == 3 for x in manifest['scenario_gate_checks']
               if x['scenario'] == 'live-continuity')
    budget = manifest['budget_proposal']
    assert budget['three_arm_one_request_each']['combined_vnd'] == '5219.2260000'
    assert budget['possible_first_pair_L0_L1']['combined_vnd'] == '4514.2020000'


def test_controlled_compiled_differences_include_mandatory_and_wire_order():
    arms = {arm: g.compiled(arm, cases()[0]) for arm in ('L0', 'L1', 'L2')}
    assert g.compare(arms['L0'], arms['L1'])['changed_layer_fields'] == {'situational_frame': ['text']}
    seeded = g.compare(arms['L1'], arms['L2'])
    assert seeded['changed_layer_fields'] == {'active_intention': ['text', 'mandatory']}
    assert seeded['system_messages_identical']
    assert not seeded['selected_only_left'] and not seeded['selected_only_right']
    for arm, context in arms.items():
        g.check(context)
        layers = {i['layer']: i for i in context['context']['included']}
        frame = json.loads(layers['situational_frame']['text'])
        assert frame['scenario']['kind'] == ('unspecified' if arm == 'L0' else 'simulated_livestream')
        if arm != 'L0':
            assert 'người xem ở xa' in frame['scenario']['description']
            assert 'host livestream' in frame['scenario']['description']
        assert layers['active_intention']['mandatory'] == (arm == 'L2')
    assert seeded['wire_data_order_left'].index('active_intention') > seeded['wire_data_order_left'].index('social_context')
    assert seeded['wire_data_order_right'].index('active_intention') < seeded['wire_data_order_right'].index('social_context')


@pytest.mark.parametrize('condition', ['L0', 'L1', 'L2'])
def test_actual_runtime_uses_prepared_context_and_autonomy_remains_disabled(condition):
    async def go():
        case = cases()[0]
        p, s, e, guidance, frame, generation = g.initialize(condition, case['viewer_turns'][0])
        budget = Budget(':memory:')
        captured = []; presented = []
        class Fixture:
            is_mock = True
            kind = 'gemini'
            async def stream(self, messages, model, parameters):
                captured.append(messages)
                yield Chunk(text=Decision(action='wait').model_dump_json())
        async def sink(text):
            presented.append(text)
        runtime = Runtime(p, s, Gateway(Fixture(), budget), sink, pragmatics=guidance, frame=frame)
        try:
            await runtime.cycle(e)
            assert captured == [g.compiled(condition, case)['messages']]
            assert not presented and not s.memories()
            assert not await runtime.heartbeat()
            assert len(captured) == 1 and budget.report()['requests'] == 0
            assert s.state().revision == 1
        finally:
            s.db.close(); budget.db.close()
    asyncio.run(go())


def test_framed_runtime_continuity_uses_only_presented_speech():
    async def go():
        case = next(c for c in cases() if c['id'] == 'live-continuity')
        p, s, e, guidance, frame, generation = g.initialize('L1', case['viewer_turns'][0])
        budget = Budget(':memory:'); captured = []
        class Fixture:
            is_mock = True
            kind = 'gemini'
            async def stream(self, messages, model, parameters):
                captured.append(messages)
                # Test-only output verifies history mechanics, never a character response template.
                yield Chunk(text=Decision(action='speak', speech=f'software fixture {len(captured)}').model_dump_json())
        async def sink(text):
            pass
        runtime = Runtime(p, s, Gateway(Fixture(), budget), sink, pragmatics=guidance, frame=frame)
        try:
            for index, text in enumerate(case['viewer_turns']):
                if index:
                    e = Event(id=str(index) * 32, viewer=e.viewer, display_name=e.display_name,
                              private=True, text=text, at=index)
                    s.observe(e)
                await runtime.cycle(e)
                assert runtime.last_context['used'] <= 2500
            assert len(captured) == 3
            first = captured[0][1]['content']; last = captured[-1][1]['content']
            assert 'software fixture' not in first
            assert 'software fixture 1' in last and 'software fixture 2' in last
            assert case['viewer_turns'][1] in last
            # The fixed 2,500-token policy may drop the oldest viewer turn even
            # in a short dialogue. Record that limitation instead of claiming
            # complete continuity from a successful structured-output cycle.
            assert case['viewer_turns'][0] not in last
            assert {'id': 'turn:event:' + 'f' * 32, 'reason': 'selection_budget'} in runtime.last_context['omitted']
            assert not s.memories() and not await runtime.heartbeat()
        finally:
            s.db.close(); budget.db.close()
    asyncio.run(go())


def test_simulated_host_cannot_override_private_scope_state_or_memory_authority():
    p, s, e, guidance, frame, generation = g.initialize('L2', 'Mình thích nhạc nhẹ.')
    try:
        s.relationship(e.viewer, 'private relationship marker', sources=[e.id])
        bob = Event(id='b' * 32, viewer='other-viewer', text='nhạc nhẹ', private=True, at=1)
        s.observe(bob)
        ir = build(p, s, bob, pragmatics=guidance, frame=frame, estimator=OfflineEstimator('gemini'))
        assert 'private relationship marker' not in json.dumps(compile_messages(ir))
        assert e.text not in json.dumps(compile_messages(ir), ensure_ascii=False)
        with pytest.raises(ValueError):
            s.admit(Memory(viewer=e.viewer, kind='semantic', fact=e.text, evidence=e.id,
                           provenance='viewer_claim', confidence=1, consent=False))
        with pytest.raises(ValueError):
            s.admit(Memory(viewer=e.viewer, kind='semantic', fact=e.text, evidence=e.id,
                           provenance='viewer_claim', confidence=1, consent=True, visibility='public'))
        runtime = Runtime(p, s, None, None, pragmatics=guidance, frame=frame)
        with pytest.raises(Conflict):
            runtime.validate(Decision(action='wait', proposal={'revision': 0, 'evidence': e.id}), e, 1)
        with pytest.raises(ValueError):
            Decision.model_validate({'action': 'wait', 'host_authority': True})
        assert not s.memories() and s.state().revision == 1
    finally:
        s.db.close()


def test_preparer_rejects_live_execution_flag():
    result = subprocess.run([sys.executable, str(Path(g.__file__)), '--execute'],
                            capture_output=True, text=True, cwd=g.ROOT)
    assert result.returncode == 2 and 'unrecognized arguments: --execute' in result.stderr
