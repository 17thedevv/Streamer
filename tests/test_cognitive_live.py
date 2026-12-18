import asyncio
import json
import pytest
from pathlib import Path
from src.cognitive.live import validate_authorization,CAP_USD,PRIVATE
from src.cognitive.gateway import Gateway,MockCognitiveProvider
from src.providers import Event
from src.budget import Budget,Limits,BudgetExceeded
from src.cost_model import Price,D
from src.cognitive.context import build
from src.cognitive.contracts import Event as Stimulus,Memory
from src.cognitive.store import Store
from tests.test_cognitive_foundation import profile
from tests.test_cognitive_review import turn

def test_retrieved_memory_survives_long_recent_history():
    p=profile();s=Store(':memory:',p)
    source=Stimulus(viewer='a',text='Mình thích bạc hà',private=True);s.observe(source)
    s.admit(Memory(viewer='a',kind='semantic',fact=source.text,evidence=source.id,provenance='viewer_claim',confidence=.9,consent=True))
    for i in range(12):turn(s,str(i),'a','conversation '*25,'response '*30,private=True)
    e=Stimulus(viewer='a',text='Nhớ sở thích của mình không?',private=True);s.observe(e)
    ir=build(p,s,e,2500)
    assert any(x['layer']=='relevant_memory' for x in ir['included'])
    assert any(x['layer']=='conversation_context' for x in ir['included'])

def authorization():
    a=json.loads(Path('configs/cognitive/phase051-authorization.example.json').read_text())
    for k in ('billing_verified','permissions_verified','credit_verified','ceilings_verified','auto_reload_disabled','model_verified'):a[k]=True
    a['valid_until']='2099-01-01T00:00:00+00:00'
    return a

def test_phase_cap_and_prerequisites():
    a=authorization();validate_authorization(a,'gemini-3.5-flash-lite')
    a['limits_usd']['run']=str(CAP_USD+D('.001'))
    with pytest.raises(ValueError):validate_authorization(a,'gemini-3.5-flash-lite')
    a=authorization();a['auto_reload_disabled']=False
    with pytest.raises(ValueError):validate_authorization(a,'gemini-3.5-flash-lite')
    a=authorization();a['valid_until']='2000-01-01T00:00:00+00:00'
    with pytest.raises(ValueError):validate_authorization(a,'gemini-3.5-flash-lite')

def test_invalid_decision_charged_and_next_request_recovers():
    class Fixture(MockCognitiveProvider):
        is_mock=False
        calls=0
        async def stream(self,*args):
            self.calls+=1
            yield Event(text='invalid JSON' if self.calls==1 else '{"action":"wait"}')
    async def go():
        a=authorization();b=Budget(':memory:',Limits(D('.08'),D('.08'),D('.08')))
        g=Gateway(Fixture(),b,a['allowed_models'][0],Price(D('.3'),D('2.5')),a)
        with pytest.raises(ValueError):await g.reason([{'role':'user','content':'hi'}])
        assert b.report()['reserved_usd']=='0' and D(b.report()['charged_or_ceiling_usd'])>0
        audit=json.loads(b.db.execute('SELECT value FROM request_audit').fetchone()[0])
        assert audit['outcome']=='failed' and audit['cost_usd']==b.report()['charged_or_ceiling_usd']
        assert (await g.reason([{'role':'user','content':'again'}])).action=='wait'
        assert g.last_metrics['structured_transport_ttft_s'] is not None
        assert b.report()['requests']==2
    asyncio.run(go())

def test_cancelled_call_retains_liability_and_phase_cap_after_restart(tmp_path):
    class Fixture(MockCognitiveProvider):
        is_mock=False
        async def stream(self,*args):
            yield Event(text='{"action":')
            await asyncio.Event().wait()
    async def go():
        a=authorization();path=tmp_path/'ledger.sqlite'
        limits=Limits(D('.012'),D('.012'),D('.012'))
        b=Budget(path,limits);g=Gateway(Fixture(),b,a['allowed_models'][0],Price(D('.3'),D('2.5')),a)
        task=asyncio.create_task(g.reason([{'role':'user','content':'hi'}]))
        await asyncio.sleep(.01);task.cancel()
        await asyncio.gather(task,return_exceptions=True)
        assert b.report()['requests']==1 and b.report()['reserved_usd']=='0'
        audit=json.loads(b.db.execute('SELECT value FROM request_audit').fetchone()[0])
        assert audit['outcome']=='cancelled' and audit['cost_basis']=='conservative_ceiling'
        b.db.close();g.budget=Budget(path,limits)
        with pytest.raises(BudgetExceeded):await g.reason([{'role':'user','content':'again'}])
    asyncio.run(go())
