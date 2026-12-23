import asyncio
from contextlib import closing
import json
import sqlite3

import pytest

from src.budget import Budget
from src.cognitive.contracts import Event, MemoryProposal
from src.cognitive.context import build
from src.cognitive.estimation import OfflineEstimator
from src.cognitive.gateway import Gateway
from src.cognitive.nguyet import NguyetRuntime, chat, configuration, run
from src.cognitive.store import Conflict, Store
from src.cognitive.voice import local_process
from src.providers import Event as Chunk


class InspectingProvider:
    is_mock=True

    def __init__(self):
        self.contexts=[]

    async def stream(self,messages,model,parameters):
        layers=json.loads(messages[-1]['content'].split('\n',1)[1])
        self.contexts.append(layers)
        current=json.loads(layers[-1]['value'])
        decision={'action':'speak','speech':f'Lượt {len(self.contexts)}.'}
        if current['text']=='Hôm nay mình buồn.':
            state=next(json.loads(x['value']) for x in layers if x['layer']=='current_self')
            decision['proposal']={'evidence':current['event_id'],'revision':state['revision'],
                                  'emotion':'trầm lắng','intention':'listen'}
        yield Chunk(text=json.dumps(decision,ensure_ascii=False))


def layer(context,name):
    return next(item['value'] for item in context if item['layer']==name)


def test_scoped_emotion_and_intention_resume_without_exporting_to_other_viewers(tmp_path,monkeypatch):
    provider=InspectingProvider()
    monkeypatch.setattr('src.cognitive.nguyet.MockCognitiveProvider',lambda:provider)
    for lines in (
        '/viewer an\nHôm nay mình buồn.\n/say binh Chào cậu.\n/exit\n',
        '/viewer an\n/public on\nChào mọi người.\n/public off\nMình kể tiếp nhé.\n/exit\n',
    ):
        script=tmp_path/'chat.txt'
        script.write_text(lines,encoding='utf-8')
        assert asyncio.run(run(tmp_path/'conversation',script))==0
    states=[json.loads(layer(context,'current_self'))['emotion'] for context in provider.contexts]
    intents=[layer(context,'active_intention') for context in provider.contexts]
    assert states==['bình thản','bình thản','bình thản','trầm lắng']
    assert intents==['respond or remain silent']*3+['listen']


def test_public_social_context_uses_public_identifier_after_private_alias():
    profile,guidance,frame=configuration()
    store=Store(':memory:',profile)
    with closing(store.db):
        store.observe(Event(viewer='an',text='Tên riêng',display_name='Bí danh riêng',private=True))
        public=Event(viewer='an',text='Chào mọi người',display_name='An')
        ir=build(profile,store,public,pragmatics=guidance,frame=frame)
        social=next(json.loads(item['text']) for item in ir['included'] if item['layer']=='social_context')
        assert social['display_name']=='an'
        assert not any('Bí danh riêng' in item['text'] for item in ir['included'])


def test_receipt_survives_journal_pruning_and_restart(tmp_path):
    profile,_,_=configuration()
    path=tmp_path/'conversation.sqlite'
    original=Event(viewer='an',text='Tin cũ',private=True)
    store=Store(path,profile)
    with closing(store.db):
        assert store.observe(original)[0]
        for index in range(211):
            store.observe(Event(viewer='binh',text=f'Tin {index}'))
        assert not store.conversation('an','main')
    store=Store(path,profile)
    with closing(store.db):
        assert not store.observe(original)[0]
        assert not store.conversation('an','main')


@pytest.mark.parametrize('text,admitted',[
    ('Mình thích đàn, hãy nhớ buổi diễn nhé.',False),
    ('Hãy nhớ: Mình thích đàn và truyện tranh.',False),
    ('Mình thích đàn. Không cần nhớ giúp mình.',False),
    ('Hãy nhớ: Mình thích đàn.',True),
])
def test_consent_binds_the_complete_preference(text,admitted):
    profile,_,_=configuration()
    store=Store(':memory:',profile)
    with closing(store.db):
        event=Event(viewer='an',text=text,private=True)
        store.observe(event)
        store.propose_memory(MemoryProposal(fact='Mình thích đàn',confidence=.95,evidence=event.id),event)
        assert bool(store.memories('an')) is admitted


def test_correction_through_terminal_preserves_unrelated_preference_and_refuses_wrong_owner(tmp_path):
    provider=InspectingProvider()
    profile,guidance,frame=configuration()
    store=Store(tmp_path/'session.sqlite',profile,grounded_memory=True)
    budget=Budget(':memory:')
    with closing(store.db),closing(budget.db):
        gateway=Gateway(provider,budget)
        first=['/viewer an','Mình thích bạc hà','/remember Mình thích bạc hà',
               'Mình thích ukulele','/remember Mình thích ukulele','/exit']
        assert asyncio.run(chat(profile,guidance,frame,store,gateway,iter(first)))==0
        old=next(memory for memory in store.memories('an') if 'bạc hà' in memory.fact)
        with pytest.raises(ValueError,match='Unknown viewer'):
            store.correct_preference('binh',old.id,'Mình thích trà sen')
        second=['/viewer an','Mình thích trà sen',f'/correct {old.id} Mình thích trà sen',
                'Trà sen thơm nhỉ?','/exit']
        assert asyncio.run(chat(profile,guidance,frame,store,gateway,iter(second)))==0
        assert len(store.memories('an'))==2
        assert {memory.fact for memory in store.memories('an')}=={'Mình thích trà sen','Mình thích ukulele'}
        context=provider.contexts[-1]
        assert 'bạc hà' not in json.dumps(context,ensure_ascii=False)
        assert 'Mình thích trà sen' in layer(context,'relevant_memory')


def test_storage_failure_with_broken_trace_exits_script_without_hanging(monkeypatch):
    provider=InspectingProvider()
    profile,guidance,frame=configuration()
    store=Store(':memory:',profile)
    budget=Budget(':memory:')
    with closing(store.db),closing(budget.db):
        def unavailable(*args,**kwargs):
            raise sqlite3.OperationalError('Synthetic disk failure')
        monkeypatch.setattr(store,'observe',unavailable)
        monkeypatch.setattr(store,'trace',unavailable)

        async def exercise():
            return await asyncio.wait_for(chat(profile,guidance,frame,store,Gateway(provider,budget),
                                               iter(['Chào Nguyệt'])),3)
        assert asyncio.run(exercise())==1
        assert not provider.contexts


def test_context_incremental_estimate_matches_independent_full_serialization():
    profile,guidance,frame=configuration()
    store=Store(':memory:',profile)
    with closing(store.db):
        for index in range(50):
            event=Event(viewer='an',text=f'Câu {index} có dấu, dấu ngoặc "a" và xuống\ndòng.',private=True)
            store.observe(event)
        stimulus=Event(viewer='an',text='Câu trước thì sao?',private=True)

        class FullEstimator:
            name=OfflineEstimator().name

            def estimate(self,text):
                return OfflineEstimator().estimate(text)

        for target in (2400,3000,7000):
            fast=build(profile,store,stimulus,target=target,pragmatics=guidance,frame=frame)
            full=build(profile,store,stimulus,target=target,pragmatics=guidance,frame=frame,estimator=FullEstimator())
            assert fast==full


def test_public_flood_leaves_capacity_and_coalesces_only_pending_repeats():
    async def exercise():
        profile,guidance,frame=configuration()
        store=Store(':memory:',profile)
        budget=Budget(':memory:')
        provider=InspectingProvider()
        recipients=[]

        async def present(text):
            recipients.append(runtime.active_event.viewer)

        runtime=NguyetRuntime(profile,store,Gateway(provider,budget),present,queue_capacity=6,
                              pragmatics=guidance,frame=frame)
        with closing(store.db),closing(budget.db):
            for index in range(3):
                assert await runtime.submit(Event(viewer='flood',text=f'Tin {index}'))
            assert await runtime.submit(Event(viewer='flood',text='Tin 0'))
            assert not await runtime.submit(Event(viewer='flood',text='Tin quá hạn'))
            assert await runtime.submit(Event(viewer='binh',text='Cho mình nói một câu.'))
            assert await runtime.submit(Event(viewer='chi',text='Mình cũng đang nghe nè.'))
            task=asyncio.create_task(runtime.worker())
            try:
                await asyncio.wait_for(runtime.queue.join(),3)
                assert recipients==['flood','flood','flood','binh','chi']
                assert runtime.queue.coalesced==1 and runtime.queue.backpressure==1
                assert not runtime.queue.pending
            finally:
                await runtime.close()
                await task

    asyncio.run(exercise())


def test_audio_cancellation_waits_for_spawn_and_reaps_the_child(monkeypatch):
    async def exercise():
        entered=asyncio.Event()
        release=asyncio.Event()

        class Child:
            returncode=None
            killed=False
            reaped=False

            def kill(self):
                self.killed=True

            async def wait(self):
                self.reaped=True
                self.returncode=-1

        child=Child()

        async def spawn(*args,**kwargs):
            entered.set()
            await release.wait()
            return child

        monkeypatch.setattr('src.cognitive.voice.asyncio.create_subprocess_exec',spawn)
        player=asyncio.create_task(local_process('fixture'))
        await entered.wait()
        player.cancel()
        await asyncio.sleep(0)
        assert not player.done()
        release.set()
        with pytest.raises(asyncio.CancelledError):
            await player
        assert child.killed and child.reaped

    asyncio.run(exercise())


def test_interrupted_speech_cannot_be_replaced_or_reopened_as_completed():
    profile,_,_=configuration()
    store=Store(':memory:',profile)
    with closing(store.db):
        event=Event(viewer='an',text='Tiếp chuyện',private=True)
        store.observe(event)
        identity=store.utterance(event,'Phần đầu. Phần sau.')
        with pytest.raises(Conflict,match='Invalid presentation'):
            store.acknowledge(identity,'Đoạn chưa từng tạo.','presenting')
        store.acknowledge(identity,'Phần đầu. ','interrupted')
        with pytest.raises(Conflict,match='already finalized'):
            store.acknowledge(identity,'Phần đầu. Phần sau.','presented')
        visible=store.conversation('an','main')[-1]
        assert visible['text']=='Phần đầu. ' and not visible['complete']


def test_persistent_launcher_refuses_a_second_writer_and_releases_on_close(tmp_path,monkeypatch):
    async def exercise():
        active=asyncio.Event()
        release=asyncio.Event()

        async def hold(*args,**kwargs):
            active.set()
            await release.wait()
            return 0

        monkeypatch.setattr('src.cognitive.nguyet.chat',hold)
        owner=asyncio.create_task(run(tmp_path))
        await asyncio.wait_for(active.wait(),3)
        try:
            with pytest.raises(Conflict,match='session_already_open'):
                await run(tmp_path)
        finally:
            release.set()
            assert await owner==0
        assert await run(tmp_path)==0

    asyncio.run(exercise())
