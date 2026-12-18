import asyncio
import json
import time
import pytest
from prompt_toolkit import PromptSession
from prompt_toolkit.input.defaults import create_pipe_input
from prompt_toolkit.output import DummyOutput
from src.cognitive import terminal
from src.cognitive.contracts import Decision,Event
from src.cognitive.gateway import Gateway,MockCognitiveProvider
from src.cognitive.runtime import Runtime
from src.cognitive.store import Store,Conflict
from src.cognitive.context import build,compile_messages
from src.providers import Event as Chunk
from src.budget import Budget
from tests.test_cognitive_foundation import profile

def test_bad_optional_binding_rejected_without_losing_dialogue_or_retry():
    async def go():
        class Wrong(MockCognitiveProvider):
            async def stream(self,*args):
                yield Chunk(text=Decision(action='speak',speech='Một ý riêng.',proposal={'revision':999,'evidence':'old'}).model_dump_json())
        p=profile();s=Store(':memory:',p);g=Gateway(Wrong(),Budget(':memory:'));out=[]
        async def sink(text):out.append(text)
        r=Runtime(p,s,g,sink);e=Event(viewer='a',text='hi');s.observe(e)
        await r.cycle(e)
        assert ''.join(out)=='Một ý riêng.' and s.state().revision==0
        audit=json.loads(g.budget.db.execute('SELECT value FROM request_audit').fetchone()[0])
        assert audit['validation_code']=='proposal_binding_mismatch'
        assert audit['expected_revision']==0 and audit['proposed_revision']==999 and not audit['evidence_matches']
        assert audit['retry_status']=='no_retry' and audit['trigger']=='message'
    asyncio.run(go())

def test_real_concurrent_state_change_still_prevents_commit():
    async def go():
        started=asyncio.Event();release=asyncio.Event()
        class Slow(MockCognitiveProvider):
            async def stream(self,*args):
                started.set();await release.wait();yield Chunk(text='{"action":"speak","speech":"hi"}')
        p=profile();s=Store(':memory:',p);out=[]
        async def sink(text):out.append(text)
        r=Runtime(p,s,Gateway(Slow(),Budget(':memory:')),sink)
        e=Event(viewer='a',text='hi');s.observe(e);task=asyncio.create_task(r.cycle(e));await started.wait()
        s.mutate(0,emotion='vui');release.set()
        with pytest.raises(Conflict,match='state_changed_during_inference'):await task
        assert not out and s.state().emotion=='vui' and not s.presented('a')
    asyncio.run(go())

def test_autonomy_one_attempt_per_new_viewer_activity_even_when_silent():
    async def go():
        p=profile().model_copy(update={'autonomy':True,'idle_seconds':1})
        s=Store(':memory:',p)
        async def sink(text):pass
        r=Runtime(p,s,Gateway(MockCognitiveProvider(),Budget(':memory:')),sink)
        r.last_activity=0;assert not await r.heartbeat()
        await r.submit(Event(viewer='a',text='hi'));r.queue.get_nowait();r.queue.task_done()
        r.last_activity=0;assert await r.heartbeat();r.queue.get_nowait();r.queue.task_done()
        r.last_activity=0;assert not await r.heartbeat()
        await r.submit(Event(viewer='a',text='next'));r.queue.get_nowait();r.queue.task_done()
        r.last_activity=0;assert await r.heartbeat()
    asyncio.run(go())

def test_prompt_output_preserves_unsubmitted_input(monkeypatch):
    async def go():
        class Output(DummyOutput):
            def __init__(self):self.written=''
            def write(self,value):self.written+=value
        with create_pipe_input() as pipe:
            output=Output();session=PromptSession(input=pipe,output=output)
            monkeypatch.setattr(terminal,'PromptSession',lambda:session)
            io=terminal.Terminal(True);read=asyncio.create_task(io.read())
            pipe.send_text('draft being typed');await asyncio.sleep(.03)
            await io.speak('complete response')
            assert not read.done() and session.default_buffer.text=='draft being typed'
            assert 'Mây: complete response\n' in output.written
            pipe.send_text('\n');assert await read=='draft being typed'
    asyncio.run(go())

def test_current_binding_and_fiction_policy_are_in_actual_compilation():
    p=profile();s=Store(':memory:',p);e=Event(viewer='a',text='hello');s.observe(e)
    messages=compile_messages(build(p,s,e,4000))
    assert 'Runtime không có cảm' in messages[0]['content']
    assert 'tưởng tượng' in messages[0]['content']
    assert 'evidence: "'+e.id+'"' in messages[0]['content']
    data=json.loads(messages[1]['content'].split('\n',1)[1])
    assert data[-1]['layer']=='current_stimulus'
