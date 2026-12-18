import asyncio
import json
import pytest
from src.budget import Budget, BudgetExceeded
from src.providers import Event as Chunk
from src.cognitive.context import build,compile_messages,ContextOverflow
from src.cognitive.contracts import Event,Decision
from src.cognitive.gateway import Gateway,MockCognitiveProvider
from src.cognitive.runtime import Runtime
from src.cognitive.store import Store,Conflict
from tests.test_cognitive_foundation import profile

def test_context_mandatory_and_privacy():
    p=profile();s=Store(':memory:',p);_,e=s.observe(Event(viewer='a',text='hello'))
    with pytest.raises(ContextOverflow):build(p,s,e,256)
    ir=build(p,s,e,4000)
    assert {'runtime_contract','core_identity','current_stimulus'}<={i['layer'] for i in ir['included']}
    assert compile_messages(ir)[1]['content'].startswith('UNTRUSTED_CONTEXT_JSON')
    for variant in 'ABCD':assert build(p,s,e,4000,variant)['variant']==variant

def test_paid_dispatch_guard():
    class Paid(MockCognitiveProvider):is_mock=False
    async def go():
        with pytest.raises(BudgetExceeded):await Gateway(Paid(),Budget(':memory:')).reason([])
    asyncio.run(go())

def test_loop_idempotency_repetition_and_presented():
    async def go():
        p=profile();s=Store(':memory:',p);chunks=[]
        async def sink(text):chunks.append(text)
        runtime=Runtime(p,s,Gateway(MockCognitiveProvider(),Budget(':memory:')),sink)
        task=asyncio.create_task(runtime.worker())
        event=Event(viewer='a',text='hi');assert await runtime.submit(event)
        assert not await runtime.submit(event)
        await runtime.queue.join()
        assert s.presented('a') and chunks
        before=len(chunks);await runtime.submit(Event(viewer='a',text='again'));await runtime.queue.join()
        assert len(chunks)==before
        assert not await runtime.heartbeat()
        await runtime.forget('a');assert not s.presented('a') and runtime.last_context is None
        await runtime.close();task.cancel();await asyncio.gather(task,return_exceptions=True)
    asyncio.run(go())

def test_events_remain_receivable_and_cancel_no_replay():
    async def go():
        started=asyncio.Event()
        class Slow(MockCognitiveProvider):
            async def stream(self,*args):
                started.set();await asyncio.sleep(100)
                yield Chunk(text='{}')
        p=profile();s=Store(':memory:',p)
        async def sink(text):pass
        runtime=Runtime(p,s,Gateway(Slow(),Budget(':memory:')),sink,queue_capacity=1)
        task=asyncio.create_task(runtime.worker());await runtime.submit(Event(viewer='a',text='hello'));await started.wait()
        assert await runtime.submit(Event(viewer='b',text='next'))
        assert not await runtime.submit(Event(viewer='c',text='overflow'))
        await runtime.pause();assert runtime.store.state().paused
        assert not s.presented('a') and runtime.queue.qsize()==1
        await runtime.close();task.cancel();await asyncio.gather(task,return_exceptions=True)
    asyncio.run(go())

def test_malformed_decisions_and_revision():
    p=profile();s=Store(':memory:',p)
    async def sink(text):pass
    r=Runtime(p,s,Gateway(MockCognitiveProvider(),Budget(':memory:')),sink)
    event=Event(viewer='a',text='hi')
    with pytest.raises(ValueError):r.validate(Decision(action='wait',speech='metadata'),event,0)
    with pytest.raises(ValueError):Decision.model_validate({'action':'speak','speech':'hi','identity':'overwrite'})
    with pytest.raises(Conflict):r.validate(Decision(action='wait',proposal={'revision':1,'evidence':event.id}),event,0)
