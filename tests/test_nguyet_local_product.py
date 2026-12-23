import asyncio
import json
from pathlib import Path
import subprocess
import sys
import pytest

from src.budget import Budget
from src.cognitive.contracts import Event
from src.cognitive.gateway import Gateway
from src.cognitive.nguyet import NguyetRuntime, chat, configuration, run
from src.cognitive.store import Store
from src.providers import Event as ProviderEvent


class CapturingProvider:
    is_mock = True

    def __init__(self):
        self.contexts = []

    async def stream(self, messages, model, parameters):
        context = json.loads(messages[-1]['content'].split('\n', 1)[1])
        self.contexts.append([(item['layer'], item['value']) for item in context])
        yield ProviderEvent(text=json.dumps({'action': 'speak', 'speech': f'Lượt {len(self.contexts)}.'}))


def test_private_memory_survives_restart_then_forget(tmp_path, monkeypatch):
    provider = CapturingProvider()
    monkeypatch.setattr('src.cognitive.nguyet.MockCognitiveProvider', lambda: provider)
    directory = tmp_path / 'conversation'

    def launch(name, lines):
        script = tmp_path / name
        script.write_text('\n'.join(lines), encoding='utf-8')
        assert asyncio.run(run(directory, script)) == 0

    fact = 'Mình thích đàn ukulele'
    launch('first.txt', ['/viewer an', fact, f'/remember {fact}', f'/remember {fact}', '/exit'])
    launch('second.txt', [
        '/viewer an', 'Đàn ukulele thì sao?',
        '/say binh Đàn ukulele thì sao?',
        '/public on', 'Đàn ukulele thì sao?',
        '/public off', '/forget an', 'Đàn ukulele thì sao?', '/exit',
    ])
    contexts = provider.contexts
    recalled = [json.loads(value) for layer, value in contexts[1] if layer == 'relevant_memory']
    assert len(recalled) == 1
    assert recalled[0]['fact'] == fact
    assert recalled[0]['viewer'] == 'an' and recalled[0]['visibility'] == 'private'
    for context in contexts[2:]:
        assert all(layer != 'relevant_memory' and fact not in value for layer, value in context)
    profile, _, _ = configuration()
    store = Store(directory / 'cognitive.sqlite', profile)
    try:
        assert not store.memories('an')
        assert all(fact not in turn['text'] for turn in store.conversation('an', 'main'))
        assert len(store.conversation('binh', 'main')) == 2
    finally:
        store.db.close()


def test_shared_chat_and_fifo_overload_preserve_visibility_and_chronology():
    async def exercise():
        profile, guidance, frame = configuration()
        budget = Budget(':memory:')
        store = Store(':memory:', profile)
        provider = CapturingProvider()
        replies = []

        async def present(text):
            replies.append((runtime.active_event.viewer, text))

        runtime = NguyetRuntime(profile, store, Gateway(provider, budget), present,
                                queue_capacity=3, pragmatics=guidance, frame=frame)
        try:
            a = Event(viewer='an', text='Chủ đề đàn ukulele')
            private = Event(viewer='an', text='Hoa giấy tím ở nhà', private=True)
            b = Event(viewer='binh', text='Mình đang nghe chủ đề đàn')
            for event in (a, private, b):
                assert await runtime.submit(event)
            assert not await runtime.submit(Event(viewer='chi', text='Tin quá tải'))
            worker = asyncio.create_task(runtime.worker())
            try:
                await asyncio.wait_for(runtime.queue.join(), 5)
                assert await runtime.submit(a)
                assert await runtime.submit(Event(viewer='an', text='Chuyển sang chuyện sách?'))
                await asyncio.wait_for(runtime.queue.join(), 5)
            finally:
                await runtime.close()
                worker.cancel()
                await asyncio.gather(worker, return_exceptions=True)
            assert [viewer for viewer, _ in replies] == ['an', 'an', 'binh', 'an']
            public = store.conversation('an', 'main', public=True)
            assert [turn['text'] for turn in public if turn['role'] == 'viewer'] == [
                a.text, b.text, 'Chuyển sang chuyện sách?',
            ]
            assert private.text not in json.dumps(provider.contexts[2:], ensure_ascii=False)
            assert 'Tin quá tải' not in json.dumps(provider.contexts, ensure_ascii=False)
            assert a.text in json.dumps(provider.contexts[2], ensure_ascii=False)
        finally:
            store.db.close()
            budget.db.close()

    asyncio.run(exercise())


def test_nguyet_idle_once_per_activity_and_yields_to_chat():
    async def exercise():
        profile, guidance, frame = configuration()
        budget = Budget(':memory:')
        store = Store(':memory:', profile)
        entered_idle = asyncio.Event()
        cancelled = asyncio.Event()
        replies = []
        now = 0
        idle_attempts = []

        class Fixture:
            is_mock = True

            async def stream(self, messages, model, parameters):
                text = messages[-1]['content']
                if 'Chat vắng' not in text:
                    yield ProviderEvent(text='{"action":"speak","speech":"Chuyện cái ô."}')
                    return
                idle_attempts.append(runtime.active_event.viewer)
                if len(idle_attempts) == 1:
                    entered_idle.set()
                    try:
                        await asyncio.Event().wait()
                    finally:
                        cancelled.set()
                if len(idle_attempts) == 2:
                    yield ProviderEvent(text='{"action":"wait"}')
                else:
                    yield ProviderEvent(text='{"action":"speak","speech":"Nối lại chuyện cái ô nhé."}')

        async def present(text):
            replies.append((runtime.active_event.viewer, text))

        runtime = NguyetRuntime(profile.model_copy(update={'autonomy': True}), store,
                                Gateway(Fixture(), budget), present, clock=lambda: now,
                                pragmatics=guidance, frame=frame)
        worker = asyncio.create_task(runtime.worker())
        try:
            assert not await runtime.heartbeat()
            assert await runtime.submit(Event(viewer='an', text='Kể chuyện cái ô', private=True))
            await asyncio.wait_for(runtime.queue.join(), 5)
            assert not await runtime.heartbeat()
            now += profile.idle_seconds
            assert await runtime.heartbeat()
            await asyncio.wait_for(entered_idle.wait(), 5)
            assert await runtime.submit(Event(viewer='binh', text='Chào Nguyệt', private=True))
            await asyncio.wait_for(runtime.queue.join(), 5)
            assert cancelled.is_set()
            assert not await runtime.heartbeat()
            now += profile.idle_seconds
            assert await runtime.heartbeat()
            await asyncio.wait_for(runtime.queue.join(), 5)
            now += profile.idle_seconds
            assert not await runtime.heartbeat()
            assert [viewer for viewer, _ in replies] == ['an', 'binh']
            assert await runtime.submit(Event(viewer='binh', text='Tiếp chuyện nhé', private=True))
            await asyncio.wait_for(runtime.queue.join(), 5)
            now += profile.idle_seconds
            assert await runtime.heartbeat()
            await asyncio.wait_for(runtime.queue.join(), 5)
            assert idle_attempts == ['an', 'binh', 'binh']
            assert replies[-1] == ('binh', 'Nối lại chuyện cái ô nhé.')
        finally:
            await runtime.close()
            worker.cancel()
            await asyncio.gather(worker, return_exceptions=True)
            store.db.close()
            budget.db.close()

    asyncio.run(exercise())


def test_script_can_resume_paused_session(tmp_path):
    profile, guidance, frame = configuration()
    store = Store(tmp_path / 'session.sqlite', profile)
    budget = Budget(':memory:')
    provider = CapturingProvider()
    try:
        store.mutate(store.state().revision, paused=True)
        assert asyncio.run(chat(profile, guidance, frame, store, Gateway(provider, budget),
                                iter(['Một tin trong lúc tạm dừng', '/resume', '/exit']))) == 0
        assert len(provider.contexts) == 1
        assert not store.state().paused
    finally:
        store.db.close()
        budget.db.close()


def test_pause_before_arrivals_preserves_queue_order():
    async def exercise():
        profile, guidance, frame = configuration()
        provider = CapturingProvider()
        with_store = Store(':memory:', profile)
        budget = Budget(':memory:')
        replies = []

        async def present(text):
            replies.append(runtime.active_event.text)

        runtime = NguyetRuntime(profile, with_store, Gateway(provider, budget), present,
                                pragmatics=guidance, frame=frame)
        worker = asyncio.create_task(runtime.worker())
        try:
            await asyncio.sleep(0)
            await runtime.pause()
            for text in ('Tin thứ nhất', 'Tin thứ hai'):
                assert await runtime.submit(Event(viewer='an', text=text, private=True))
            await asyncio.sleep(0)
            assert runtime.queue.qsize() == 2 and not replies
            await runtime.pause(False)
            await asyncio.wait_for(runtime.queue.join(), 5)
            assert replies == ['Tin thứ nhất', 'Tin thứ hai']
        finally:
            await runtime.close()
            await asyncio.wait_for(worker, 5)
            with_store.db.close()
            budget.db.close()

    asyncio.run(exercise())


def test_operator_cannot_store_fiction_or_unobserved_preference():
    profile, _, _ = configuration()
    store = Store(':memory:', profile)
    try:
        fact = 'Mình thích đàn ukulele'
        for text in (f'Trong truyện, nhân vật nói {fact}', f'{fact}, đừng lưu nha'):
            store.observe(Event(viewer='an', text=text, private=True))
        store.observe(Event(viewer='binh', text=fact, private=True))
        with pytest.raises(ValueError, match='Missing viewer evidence'):
            store.remember_preference('an', fact)
        assert not store.memories('an')
    finally:
        store.db.close()


def test_opt_in_culture_changes_actual_context_only_on_relevant_queries(tmp_path, monkeypatch):
    provider = CapturingProvider()
    monkeypatch.setattr('src.cognitive.nguyet.MockCognitiveProvider', lambda: provider)
    script = tmp_path / 'culture.txt'
    script.write_text('Chào Nguyệt!\nXin vía may mắn nghĩa là gì?\n', encoding='utf-8')
    assert asyncio.run(run(None, script)) == 0
    assert asyncio.run(run(None, script, culture=True)) == 0
    assert [any(layer == 'cultural_knowledge' for layer, _ in context)
            for context in provider.contexts] == [False, False, False, True]


def test_integrated_preset_and_demo_run_through_cli():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, '-m', 'src.cognitive.nguyet', '--ephemeral',
         '--local-config', 'configs/cognitive/nguyet-local.yaml',
         '--script', 'configs/cognitive/nguyet-local-demo.txt'],
        cwd=root, capture_output=True, text=True, encoding='utf-8', timeout=15,
    )
    assert result.returncode == 0, result.stderr
    assert 'văn hoá: True' in result.stdout
    assert 'cultural_knowledge' in result.stdout
    assert 'Đã xoá dữ liệu hội thoại của [an]' in result.stdout
    assert '0 lượt API trong sổ' in result.stdout


def test_live_launcher_rejects_local_preset_before_reading_files(tmp_path):
    result = subprocess.run(
        [sys.executable, '-m', 'src.cognitive.nguyet', '--provider', 'gemini',
         '--authorization', str(tmp_path / 'missing-approval.json'),
         '--local-config', str(tmp_path / 'missing-preset.yaml')],
        cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, encoding='utf-8', timeout=15,
    )
    assert result.returncode == 2
    assert 'local preset, autonomy, culture and voice require mock mode' in result.stderr


def test_utterance_retention_applies_before_the_next_viewer_event():
    profile, _, _ = configuration()
    store = Store(':memory:', profile)
    try:
        for index in range(201):
            event = Event(viewer='an', text=f'Tin {index}', private=True)
            store.observe(event)
            utterance = store.utterance(event, f'Lượt {index}')
            store.acknowledge(utterance, f'Lượt {index}', 'presented')
            if index == 0:
                first = utterance
        assert store.db.execute('SELECT count(*) FROM utterances').fetchone() == (200,)
        assert not store.db.execute('SELECT 1 FROM timeline WHERE ref=?', (first,)).fetchone()
        assert not store.db.execute('SELECT 1 FROM dependencies WHERE record=?', (first,)).fetchone()
        assert store.presented('an')[-1] == 'Lượt 200'
    finally:
        store.db.close()


def test_pruned_public_reply_cannot_leave_a_tainted_memory_source():
    profile, _, _ = configuration()
    store = Store(':memory:', profile)
    try:
        an = Event(viewer='an', text='Cùng bàn về nhạc')
        binh = Event(viewer='binh', text='Mình thích đàn ukulele')
        for event in (an, binh):
            store.observe(event)
        store.remember_preference('binh', binh.text)
        derived = store.utterance(binh, 'Tiếp chuyện nhạc của An.', sources=[an.id])
        for index in range(201):
            event = Event(viewer='chi', text=f'Tin {index}')
            store.observe(event)
            store.utterance(event, 'Đã nhận.')
        assert not store.db.execute('SELECT 1 FROM utterances WHERE id=?', (derived,)).fetchone()
        assert store.memories('binh')
        store.forget('an')
        assert not store.memories('binh')
    finally:
        store.db.close()
