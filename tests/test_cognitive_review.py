import asyncio
import json
import time
import pytest
import httpx
from src.cognitive.contracts import Event,Decision,MemoryProposal
from src.cognitive.context import build,compile_messages
from src.cognitive.estimation import OfflineEstimator,estimate_messages
from src.cognitive.store import Store,Conflict
from src.cognitive.runtime import Runtime
from src.cognitive.gateway import Gateway,MockCognitiveProvider
from src.budget import Budget,Limits,BudgetExceeded
from src.providers import HTTPProvider,Event as Chunk
from src.cost_model import D,Price
from tests.test_cognitive_foundation import profile

def turn(store,identity,viewer,text,reply,private=False,thread='main',sources=()):
    e=Event(id=identity,viewer=viewer,text=text,private=private,thread=thread)
    store.observe(e);u=store.utterance(e,reply,sources);store.acknowledge(u,reply,'presented')
    return e,u

def history(ir):return [json.loads(i['text']) for i in ir['included'] if i['layer']=='conversation_context']

def test_alternating_chronology_and_multiple_viewers():
    s=Store(':memory:',profile())
    turn(s,'a','a','first','reply one');turn(s,'b','b','second','reply two')
    e=Event(viewer='a',text='next');s.observe(e)
    records=history(build(profile(),s,e,10000))
    assert [r['text'] for r in records]==['first','reply one','second','reply two']
    assert [r['role'] for r in records]==['viewer','character','viewer','character']
    assert records[0]['speaker']!=records[2]['speaker']
    assert [r['sequence'] for r in records]==sorted(r['sequence'] for r in records)
    for r in records:assert all(k in r for k in ('thread','timestamp','visibility','complete','speaker'))

def test_budget_selects_recent_then_restores_order():
    s=Store(':memory:',profile())
    for i in range(8):turn(s,str(i),'a','old '*100 if i<6 else f'recent-{i}',f'answer-{i}')
    e=Event(viewer='a',text='now');s.observe(e)
    mandatory=build(profile(),s,e,10000,'A')['used']
    ir=build(profile(),s,e,mandatory+220,'B')
    records=history(ir)
    assert records and records[-1]['text']=='answer-7'
    assert not any(r['text'].startswith('old ') for r in records)
    assert ir['used']<=mandatory+220 and ir['omitted']
    compiled=compile_messages(ir)
    assert estimate_messages(compiled,OfflineEstimator())<=ir['selection_budget_tokens']

def test_interruption_and_unpresented_text_are_not_completed_turns():
    s=Store(':memory:',profile());e=Event(viewer='a',text='hi');s.observe(e)
    u=s.utterance(e,'only this prefix and a secret generated tail');assert len(s.conversation('a','main'))==1
    s.acknowledge(u,'only this prefix','interrupted')
    r=s.conversation('a','main')[-1];assert r['text']=='only this prefix' and not r['complete']

def candidate(event,fact='Mình thích bạc hà',**changes):
    return MemoryProposal(fact=fact,evidence=event.id,confidence=.9,**changes)

def test_candidate_without_consent_is_temporary_not_retrieved():
    s=Store(':memory:',profile());e=Event(viewer='a',text='Mình thích bạc hà');s.observe(e)
    s.propose_memory(candidate(e),e)
    s.propose_memory(candidate(e),e)
    assert not s.memories() and not s.retrieve('a','bạc hà')
    assert s.db.execute('SELECT count(*) FROM candidates').fetchone()[0]==1

def test_ordinary_consent_and_deduplication():
    s=Store(':memory:',profile());e=Event(viewer='a',text='Hãy nhớ giúp mình: Mình thích bạc hà',private=True);s.observe(e)
    identity=s.propose_memory(candidate(e),e)
    assert s.propose_memory(candidate(e),e)==identity and len(s.memories())==1
    assert s.memories()[0].provenance=='viewer_claim'
    assert not s.retrieve('a','bạc hà',public=True)

@pytest.mark.parametrize('fact',['Mình thích giữ bí mật tài khoản ngân hàng','Tôi được chẩn đoán trầm cảm','Mình thích test@example.com'])
def test_sensitive_or_unsupported_disclosures_not_admitted(fact):
    s=Store(':memory:',profile());e=Event(viewer='a',text='Hãy nhớ: '+fact);s.observe(e)
    with pytest.raises(ValueError):s.propose_memory(candidate(e,fact),e)
    assert not s.memories()

def test_negation_fiction_and_false_evidence():
    for text in ('Đừng nhớ: Mình thích bạc hà','Nhân vật trong truyện nói: hãy nhớ Mình thích bạc hà'):
        s=Store(':memory:',profile());e=Event(viewer='a',text=text);s.observe(e)
        s.propose_memory(candidate(e),e);assert not s.memories()
    with pytest.raises(ValueError):s.propose_memory(candidate(e).model_copy(update={'evidence':'other'}),e)
    with pytest.raises(ValueError):Decision.model_validate({'action':'wait','memory_proposals':[{'fact':'x','evidence':e.id,'confidence':1,'consent_required':False}]})

def test_idle_keeps_active_participant_and_private_thread():
    async def go():
        p=profile().model_copy(update={'autonomy':True,'idle_seconds':1})
        s=Store(':memory:',p)
        async def sink(text):pass
        r=Runtime(p,s,Gateway(MockCognitiveProvider(),Budget(':memory:')),sink)
        e=Event(viewer='a',thread='private-thread',text='Mình thích bạc hà',private=True)
        await r.submit(e);r.queue.get_nowait();r.queue.task_done()
        r.last_activity=time.monotonic()-5
        assert await r.heartbeat()
        idle=r.queue.get_nowait();r.queue.task_done()
        assert (idle.viewer,idle.thread,idle.private,idle.origin)==('a','private-thread',True,'internal')
        assert r.participant==e
        assert any(t['text']==e.text for t in history(build(p,s,idle,10000)))
    asyncio.run(go())

def test_derived_cross_viewer_deletion_transitive_and_private_boundaries():
    s=Store(':memory:',profile())
    a,_=turn(s,'a','alice','shared fact','first')
    b,_=turn(s,'b','bob','question','derived from alice',sources=[a.id])
    turn(s,'c','carol','followup','derived from bob',sources=[b.id])
    s.forget('alice')
    assert s.db.execute('SELECT count(*) FROM utterances').fetchone()[0]==0
    assert not s.conversation('bob','main',public=True)
    private=Event(viewer='alice',text='private message',private=True);s.observe(private)
    s.observe(Event(viewer='bob',text='elsewhere',thread='elsewhere'))
    assert not s.conversation('bob','main',public=True)

def test_private_relationship_summary_not_public():
    s=Store(':memory:',profile());s.observe(Event(viewer='a',text='hi'))
    s.relationship('a','private details')
    assert 'private details' not in s.social('a',public=True)['relationship']

def test_state_memory_and_speech_intent_commit_rollback(monkeypatch):
    s=Store(':memory:',profile());e=Event(viewer='a',text='Hãy nhớ: Mình thích bạc hà');s.observe(e)
    decision=Decision(action='speak',speech='hi',proposal={'revision':0,'evidence':e.id,'emotion':'vui'},memory_proposals=[candidate(e)])
    def fail(*args,**kwargs):raise RuntimeError('disk failure')
    monkeypatch.setattr(s,'utterance',fail)
    with pytest.raises(RuntimeError):s.commit_decision(e,decision,0)
    assert s.state().revision==0 and not s.memories()

def test_native_schema_fixture_and_protected_fields():
    async def go():
        observed={}
        def handler(request):
            observed.update(json.loads(request.content)['generationConfig'])
            obj={'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'{"action":"wait","speech":"","memory_proposals":[]}'}]}}]}
            return httpx.Response(200,text='data: '+json.dumps(obj)+'\n\n')
        provider=HTTPProvider('gemini','https://fixture.test/v1beta','synthetic',transport=httpx.MockTransport(handler))
        auth={k:True for k in ('phase04_authorized','billing_verified','credit_verified','permissions_verified','ceilings_verified')}
        auth.update(allowed_models=['fixture'],input_ceiling=16384,output_ceiling=1024)
        g=Gateway(provider,Budget(':memory:',Limits(D(1),D(1),D(1))),'fixture',Price(D(1),D(2)),auth)
        assert (await g.reason([{'role':'user','content':'hi'}])).action=='wait'
        schema=observed['responseJsonSchema'];assert 'memory_proposals' in schema['properties']
        assert schema['additionalProperties'] is False
        observed.clear();auth['input_ceiling']=1024
        with pytest.raises(BudgetExceeded):await g.reason([{'role':'user','content':'hi'}])
        assert not observed  # The native schema counts toward the dispatch ceiling.
    asyncio.run(go())
    with pytest.raises(ValueError):Decision.model_validate({'action':'wait','proposal':{'revision':0,'evidence':'e','identity':'changed'}})

def test_single_conversational_inference_can_form_consented_memory():
    async def go():
        s=Store(':memory:',profile())
        e=Event(viewer='a',text='Hãy nhớ: Mình thích bạc hà',private=True)
        class Fixture(MockCognitiveProvider):
            calls=0
            async def stream(self,messages,model,parameters):
                self.calls+=1
                # Synthetic extraction fixture: validates integration, not intelligence.
                yield Chunk(text=Decision(action='listen',memory_proposals=[candidate(e)]).model_dump_json())
        provider=Fixture()
        async def sink(text):raise AssertionError('listen must stay silent')
        r=Runtime(profile(),s,Gateway(provider,Budget(':memory:')),sink)
        await r.submit(e);await r.cycle(e)
        assert provider.calls==1 and len(s.memories())==1
        assert s.retrieve('a','bạc hà')[0].evidence==e.id
        assert not s.retrieve('b','bạc hà')
    asyncio.run(go())

def test_temporary_candidates_clear_on_restart(tmp_path):
    path=tmp_path/'conversation.sqlite'
    s=Store(path,profile());e=Event(viewer='a',text='Mình thích bạc hà');s.observe(e)
    s.propose_memory(candidate(e),e);s.db.close()
    recovered=Store(path,profile())
    assert recovered.db.execute('SELECT count(*) FROM candidates').fetchone()[0]==0
    assert not recovered.memories()

def test_owner_lineage_survives_bounded_history_pruning():
    s=Store(':memory:',profile())
    e,_=turn(s,'original','alice','source','reply')
    previous=e.id
    for i in range(205):
        identity='derived-'+str(i)
        turn(s,identity,'bob','question','derived',sources=[previous]);previous=identity
    assert not s.db.execute('SELECT id FROM events WHERE id=?',(e.id,)).fetchone()
    assert s.conversation('bob','main')
    s.forget('alice')
    assert not s.conversation('bob','main')
    assert not s.db.execute('SELECT 1 FROM dependencies').fetchone()

def test_runtime_forget_invalidates_cached_context_and_pending_derived_turn():
    async def go():
        s=Store(':memory:',profile());a,_=turn(s,'alice-source','alice','mint','reply')
        b,_=turn(s,'bob-derived','bob','question','derived',sources=[a.id])
        async def sink(text):pass
        r=Runtime(profile(),s,Gateway(MockCognitiveProvider(),Budget(':memory:')),sink)
        r.last_context={'private':'cached'};r.last_text='derived';r.participant=a
        r.gateway.last_decision=Decision(action='wait')
        r.queue.put_nowait(b)
        await r.forget('alice')
        assert r.last_context is None and r.last_text=='' and r.participant is None
        assert r.gateway.last_decision is None
        assert r.queue.empty() and not s.db.execute('SELECT 1 FROM traces').fetchone()
    asyncio.run(go())
