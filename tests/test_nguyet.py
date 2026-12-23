import asyncio
import json
import os
import subprocess
import sys

from scripts.prepare_livestream_grounding import SCENARIOS, load
from src.budget import Budget
from src.cognitive.contracts import Decision, Event, Proposal
from src.cognitive.gateway import Gateway, MockCognitiveProvider
from src.cognitive.nguyet import NguyetRuntime, ROOT, chat, configuration
from src.cognitive.runtime import Runtime
from src.cognitive.store import Store
from src.providers import Event as Chunk


def test_nguyet_terminal_uses_her_name_and_ephemeral_storage(tmp_path):
    script = tmp_path / 'conversation.txt'
    script.write_text('Chào Nguyệt!\n/status\n/cost\n/exit\n', encoding='utf-8')
    directory = tmp_path / 'nguyet-store'
    run = subprocess.run(
        [sys.executable, '-m', 'src.cognitive.nguyet', '--script', str(script),
         '--directory', str(directory), '--ephemeral'],
        cwd=ROOT, capture_output=True, encoding='utf-8', timeout=15,
        env={**os.environ, 'PYTHONUTF8': '1'},
    )
    assert run.returncode == 0, run.stderr
    assert 'Nguyệt · livestream giả lập · mock' in run.stdout
    assert 'Nguyệt: ' in run.stdout and 'Mây' not in run.stdout
    assert '/3000 token.' in run.stdout
    assert '0 lượt API trong sổ.' in run.stdout
    assert not directory.exists()


def test_nguyet_rehearsal_routes_each_reply_and_context_to_its_viewer(capsys):
    profile, guidance, frame = configuration()
    first = 'Câu riêng của An về tấm vé màu lam.'
    second = 'Câu riêng của Bình về trời mưa.'
    last = 'Mình nhắc lại chuyện hồi nãy nè.'
    received = []
    speech = 'Phản hồi mô phỏng giống nhau.'

    class Fixture:
        is_mock = True

        async def stream(self, messages, model, parameters):
            layers = json.loads(messages[1]['content'].split('\n', 1)[1])
            received.append(layers)
            yield Chunk(text=Decision(action='speak', speech=speech).model_dump_json())

    script = iter(['/viewer an', first, '/say binh ' + second, '/status', '/context', last, '/exit'])
    store = Store(':memory:', profile)
    budget = Budget(':memory:')
    try:
        assert asyncio.run(chat(profile, guidance, frame, store, Gateway(Fixture(), budget), script)) == 0
        assert len(received) == 3 and budget.report()['requests'] == 0
        targets = [json.loads(next(layer['value'] for layer in layers if layer['layer'] == 'current_stimulus'))
                   for layers in received]
        assert [target['viewer'] for target in targets] == ['an', 'binh', 'an']
        assert all(target['visibility'] == 'private' for target in targets)
        history = [[json.loads(layer['value'])['text'] for layer in layers if layer['layer'] == 'conversation_context']
                   for layers in received]
        assert history == [[], [], [first, speech]]
        output = capsys.readouterr().out
        assert output.count(f'Nguyệt → an: {speech}') == 1
        assert output.count(f'Nguyệt → binh: {speech}') == 1
        assert 'Người xem hiện tại: an.' in output
        assert 'Context [binh]' in output
        assert '"viewer": "binh"' in output
    finally:
        store.db.close()
        budget.db.close()


def test_later_queued_input_is_not_history_for_earlier_turn():
    profile, guidance, frame = configuration()
    store = Store(':memory:', profile)
    budget = Budget(':memory:')
    first = Event(viewer='an', text='earlier message', private=True)
    later = Event(viewer='an', text='queued message', private=True)
    presented = []

    async def present(text):
        presented.append(text)

    async def replay():
        runtime = NguyetRuntime(profile, store, Gateway(MockCognitiveProvider(), budget), present,
                                pragmatics=guidance, frame=frame, expression_chunk_size=3000)
        assert await runtime.submit(first)
        assert await runtime.submit(later)
        await runtime.cycle(runtime.queue.get_nowait())
        assert all(later.id not in item['sources'] for item in runtime.last_context['included'])
        await runtime.cycle(runtime.queue.get_nowait())
        history = [json.loads(item['text'])['text'] for item in runtime.last_context['included']
                   if item['layer'] == 'conversation_context']
        assert len(presented) == 1
        assert history == ['earlier message', presented[0]]

    try:
        asyncio.run(replay())
    finally:
        store.db.close()
        budget.db.close()


def test_interactive_stop_error_recovery_and_private_recording(tmp_path, monkeypatch, capsys):
    profile, guidance, frame = configuration()
    path = tmp_path / 'cognitive.sqlite'
    store = Store(path, profile)
    budget = Budget(':memory:')

    async def replay():
        signals = [asyncio.Event() for _ in range(4)]
        cancelled = []
        calls = []

        class Fixture:
            is_mock = True

            async def stream(self, messages, model, parameters):
                layers = json.loads(messages[1]['content'].split('\n', 1)[1])
                stimulus = json.loads(layers[-1]['value'])
                index = len(calls)
                calls.append(stimulus['text'])
                signals[index].set()
                if index in (0, 3):
                    try:
                        await asyncio.Future()
                    finally:
                        cancelled.append(index)
                elif index == 1:
                    yield Chunk(text='invalid decision')
                else:
                    self_item = next(layer for layer in layers if layer['layer'] == 'current_self')
                    proposal = Proposal(revision=json.loads(self_item['value'])['revision'],
                                        evidence=stimulus['event_id'], emotion='vui')
                    yield Chunk(text=Decision(action='speak', speech='We recovered.', proposal=proposal).model_dump_json())

        async def input_lines():
            yield '/viewer an'
            yield 'a' * 12001
            yield 'a response to cancel'
            await signals[0].wait()
            yield '/interrupt'
            yield '/say binh malformed delivery'
            await signals[1].wait()
            yield 'recovery'
            await signals[2].wait()
            yield 'a response to stop on exit'
            await signals[3].wait()
            yield 'queued when exiting'
            yield '/exit'

        lines = input_lines()

        async def read(_terminal):
            return await anext(lines)

        monkeypatch.setattr('src.cognitive.nguyet.Terminal.read', read)
        result = await asyncio.wait_for(chat(profile, guidance, frame, store, Gateway(Fixture(), budget), None), 5)
        assert result == 1  # Earlier provider error is reflected in the exit status.
        assert cancelled == [0, 3]
        assert calls == ['a response to cancel', 'malformed delivery', 'recovery', 'a response to stop on exit']

    try:
        asyncio.run(replay())
        output = capsys.readouterr().out
        assert 'tin nhắn vượt giới hạn độ dài' in output
        assert 'Đã ngắt lượt [an].' in output
        assert 'Nguyệt → an: We recovered.' in output
    finally:
        store.db.close()
        budget.db.close()

    reopened = Store(path, profile)
    try:
        assert reopened.presented('an') == ['We recovered.']
        assert not reopened.presented('binh')
        assert all(event.text != 'queued when exiting' for event in reopened.history('an', 'main'))
        values = [json.loads(value) for (value,) in reopened.db.execute('SELECT value FROM traces ORDER BY rowid')]
        record = next(value for value in values if value['outcome'] == 'nguyet_turn'
                      and value['state_after']['revision'] > value['state_before']['revision'])
        assert record['state_after']['emotion'] == 'vui'
        assert record['request_id']
        assert 'current_stimulus' in {item['layer'] for item in record['context_included']}
        assert sum(value['outcome'] == 'nguyet_turn' for value in values) == 4
    finally:
        reopened.db.close()


def test_nguyet_retains_the_three_turn_thread_with_more_history_space():
    case = next(case for case in load(SCENARIOS)['cases'] if case['id'] == 'live-continuity')
    fixture_speech = [
        'Một đoạn phản hồi giả lập dùng để đo dung lượng lịch sử. ' * 4,
        'Một đoạn giả lập thứ hai dùng để kiểm tra mạch hội thoại. ' * 4,
    ]
    profile, guidance, frame = configuration()

    async def replay(profile):
        store = Store(':memory:', profile)
        budget = Budget(':memory:')
        prompts = []
        spoken = []

        class Fixture:
            is_mock = True
            kind = 'gemini'

            async def stream(self, messages, model, parameters):
                turn = len(prompts)
                prompts.append(messages)
                decision = Decision(action='speak', speech=fixture_speech[turn]) if turn < 2 else Decision(action='listen')
                yield Chunk(text=decision.model_dump_json())

        async def present(text):
            spoken.append(text)

        runtime = Runtime(profile, store, Gateway(Fixture(), budget), present, pragmatics=guidance, frame=frame)
        try:
            store.observe(Event(viewer='different-viewer', text='Unrelated private marker', private=True, at=0))
            for index, text in enumerate(case['viewer_turns'], start=1):
                _, event = store.observe(Event(
                    id=str(index) * 32, viewer='synthetic-viewer', display_name='synthetic-viewer',
                    text=text, private=True, at=index,
                ))
                await runtime.cycle(event)
                assert runtime.last_context['used'] <= profile.context_target
            assert ''.join(spoken) == ''.join(fixture_speech)
            assert not await runtime.heartbeat() and budget.report()['requests'] == 0
            layers = json.loads(prompts[-1][1]['content'].split('\n', 1)[1])
            history = [json.loads(item['value']) for item in layers if item['layer'] == 'conversation_context']
            return prompts[-1], history, runtime.last_context['omitted']
        finally:
            await runtime.close()
            budget.db.close()
            store.db.close()

    _, old_history, old_omissions = asyncio.run(replay(profile.model_copy(update={'context_target': 2500})))
    assert len(old_history) < 4
    assert any(omission['reason'] == 'selection_budget' for omission in old_omissions)

    messages, history, omissions = asyncio.run(replay(profile))
    assert [turn['text'] for turn in history] == [
        case['viewer_turns'][0], fixture_speech[0], case['viewer_turns'][1], fixture_speech[1],
    ]
    assert [turn['display_name'] for turn in history if turn['role'] == 'character'] == ['Nguyệt', 'Nguyệt']
    assert '"name":"Nguyệt"' in messages[0]['content']
    assert 'Nguyệt là host livestream' in messages[1]['content']
    assert case['viewer_turns'][2] in messages[1]['content']
    assert 'Unrelated private marker' not in messages[1]['content']
    assert not omissions
