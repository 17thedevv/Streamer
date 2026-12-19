"""Evaluation orchestration checks. Every transport is mock or a local fixture."""
import argparse
import asyncio
from datetime import datetime,timezone,timedelta
import json
import pytest
from src.budget import Budget,Limits,BudgetExceeded
from src.cost_model import D
from src.evaluation import live_runner as e
from src.providers import Event as ProviderEvent


def approval(frozen):
    flags=('pricing_verified','credit_verified','auto_reload_disabled','billing_verified','permissions_verified','model_verified','ceilings_verified','fx_tax_allowance_verified','usage_verified')
    return dict(phase='0.5.2.5',owner_authorized=True,plan_fingerprint=frozen['fingerprint'],valid_until=(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat(),allowed_stages=['smoke'],reviewed_stages=[],max_attempts=4,max_vnd=5000,limits_usd=dict(run='.08',daily='.08',monthly='.08'),**dict.fromkeys(flags,True))


def test_frozen_plan_and_fresh_authorization():
    p=e.plan()
    assert {s:sum(len(c['variants']) for c in cases) for s,cases in p['stages'].items()}=={'smoke':4,'cd':24,'ab':16}
    assert p['maximum_attempts']==sum(p['stage_caps'].values())==84
    assert p['generation']['model']=='gemini-3.5-flash-lite'
    assert len(p['stages']['cd'])==12 and len(p['stages']['ab'])==8
    assert all('heldout' not in path for path in p['source_hashes'])
    a=approval(p);e.validate_approval(a,p,'smoke')
    for change in ({'owner_authorized':False},{'phase':'0.5.1'},{'plan_fingerprint':'changed'},{'credit_verified':False},{'max_attempts':True},{'limits_usd':dict.fromkeys(('run','daily','monthly'),'.09')},{'valid_until':(datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat()}):
        with pytest.raises(ValueError):e.validate_approval({**a,**change},p,'smoke')
    with pytest.raises(ValueError):e.validate_approval(a,p,'cd')


def test_unapproved_run_never_reads_key_or_creates_ledger(tmp_path,monkeypatch):
    monkeypatch.setattr(e,'PRIVATE',tmp_path/'private')
    def forbidden():pytest.fail('Credential access before authorization')
    monkeypatch.setattr(e,'load_key',forbidden)
    args=argparse.Namespace(execute=True,authorization=None,stage='smoke',variant=None,mock_session='test')
    with pytest.raises(ValueError):asyncio.run(e.execute(args,e.plan()))
    assert not (tmp_path/'private').exists()
    with pytest.raises(ValueError):e.mock_directory('../escape')


def test_durable_attempts_and_stage_review_gates(tmp_path):
    b=Budget(tmp_path/'budget.sqlite');j=e.Journal(b);j.bind('frozen','LIVE')
    j.claim('smoke:case:A','smoke','A',4)
    b.db.close()
    b=Budget(tmp_path/'budget.sqlite');j=e.Journal(b);j.bind('frozen','LIVE')
    with pytest.raises(BudgetExceeded):j.claim('smoke:case:A','smoke','A',4)
    with pytest.raises(ValueError):j.bind('changed','LIVE')
    with pytest.raises(ValueError):j.bind('frozen','MOCK SOFTWARE CHECK')
    with pytest.raises(ValueError):j.preceding('cd',['smoke'])
    for v in 'BCD':j.claim('smoke:case:'+v,'smoke',v,4)
    b.db.execute("UPDATE evaluation_attempts SET status='valid'")
    with pytest.raises(ValueError):j.preceding('cd',[])
    j.preceding('cd',['smoke'])
    with pytest.raises(BudgetExceeded):j.claim('smoke:extra:A','smoke','A',84)
    b.db.close()


def test_mock_runtime_isolation_and_preserved_blind_reviews(tmp_path,monkeypatch):
    monkeypatch.setattr(e,'load_key',lambda:pytest.fail('Mock must never read credentials'))
    b=Budget(tmp_path/'budget.sqlite');j=e.Journal(b);p=e.plan();j.bind(p['fingerprint'],'MOCK SOFTWARE CHECK')
    async def run(v):
        await e.session(p,v,{'id':'pair','prior':'Mình vừa tan làm.','text':'Hôm nay mệt thật.','frame':'unspecified'},'smoke',b,j,e.MockCognitiveProvider(),{},lambda:None,84)
    asyncio.run(run('A'));out=tmp_path/'exports';assert e.export(j,out)==1
    cards=[json.loads(x) for x in (out/'human-scorecards.jsonl').read_text(encoding='utf-8').splitlines()]
    identity=cards[0]['response_id'];cards[0]['reviewer']='human-1';cards[0]['scores']['continuity']=3
    (out/'human-scorecards.jsonl').write_text(e.encode(cards[0])+'\n',encoding='utf-8')
    asyncio.run(run('B'));assert e.export(j,out)==2
    cards=[json.loads(x) for x in (out/'human-scorecards.jsonl').read_text(encoding='utf-8').splitlines()]
    assert next(c for c in cards if c['response_id']==identity)['scores']['continuity']==3
    blind=(out/'blind-transcripts.jsonl').read_text(encoding='utf-8')
    assert 'configuration_fingerprint' not in blind and 'variant' not in blind
    assert 'MOCK SOFTWARE CHECK' in blind
    packets=[json.loads(r[0]) for r in b.db.execute('SELECT payload FROM evaluation_packets')]
    assert all(len(r['prior_history'])==1 and r['prior_history'][0]['role']=='viewer' for r in packets)
    assert all(r['cost_usd']=='0' and r['first_presented_usable_response_s'] is not None for r in packets)
    assert b.report()['requests']==0
    assert e.score_summary(out)['rated_scorecards']==1
    assert set(e.score_summary(out,True)['means'])=={'A','B'}
    cards[0]['scores']['continuity']=True
    (out/'human-scorecards.jsonl').write_text(''.join(e.encode(c)+'\n' for c in cards),encoding='utf-8')
    with pytest.raises(ValueError):e.score_summary(out)
    b.db.close()


def test_cancelled_fixture_keeps_full_liability_and_request_link(tmp_path):
    """is_mock=False exercises paid guards, but stream is an in-process fixture."""
    b=Budget(tmp_path/'budget.sqlite',Limits(e.CAP,e.CAP,e.CAP));j=e.Journal(b);p=e.plan();j.bind(p['fingerprint'],'FIXTURE')
    started=asyncio.Event()
    class LocalTransport:
        is_mock=False
        kind='gemini'
        async def stream(self,*args):
            started.set()
            await asyncio.Event().wait()
            yield None
    async def run():
        task=asyncio.create_task(e.session(p,'D',{'id':'cancel','prior':'','text':'Xin chào.','frame':'unspecified'},'smoke',b,j,LocalTransport(),approval(p),lambda:None,84))
        await asyncio.wait_for(started.wait(),5)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):await task
    asyncio.run(run())
    packet=json.loads(b.db.execute('SELECT payload FROM evaluation_packets').fetchone()[0])
    assert packet['status']=='cancelled' and packet['cost_basis']=='conservative_ceiling'
    assert packet['request_id']==b.db.execute('SELECT request_id FROM evaluation_attempts').fetchone()[0]
    assert D(packet['cost_usd'])==D('.0117504')
    assert packet['request_audit']['retry_status']=='no_retry'
    assert b.report()['requests']==1
    b.db.close()


def test_uncertain_liabilities_cannot_reset_on_restart_or_variant(tmp_path):
    path=tmp_path/'budget.sqlite'
    liability=D('.0117504')
    for _ in range(6):
        b=Budget(path,Limits(e.CAP,e.CAP,e.CAP))
        b.reserve('cognitive-phase04-total',liability)
        b.db.close()
    b=Budget(path,Limits(e.CAP,e.CAP,e.CAP))
    assert b.report()['requests']==6
    with pytest.raises(BudgetExceeded):b.reserve('cognitive-phase04-total',liability)
    j=e.Journal(b);j.bind('frozen','LIVE');j.claim('smoke:crash:C','smoke','C',4)
    rid=b.db.execute('SELECT id FROM reservations LIMIT 1').fetchone()[0]
    b.db.execute('UPDATE evaluation_attempts SET request_id=?',(rid,))
    out=tmp_path/'exports';assert e.export(j,out)==1
    packet=json.loads((out/'blind-transcripts.jsonl').read_text(encoding='utf-8'))
    assert not packet['complete'] and packet['candidates'][0]['status']=='uncertain'
    b.db.close()


def test_free_conversation_reuses_runtime_and_records_native_usage(tmp_path):
    b=Budget(tmp_path/'budget.sqlite',Limits(e.CAP,e.CAP,e.CAP));j=e.Journal(b);p=e.plan();j.bind(p['fingerprint'],'FIXTURE')
    calls=[]
    class LocalTransport:
        is_mock=False
        kind='gemini'
        async def stream(self,messages,model,params):
            calls.append((messages,model,params))
            yield ProviderEvent(text=json.dumps(dict(action='speak',speech='Lượt trò chuyện '+str(len(calls)),proposal=None),ensure_ascii=False))
            yield ProviderEvent(usage=dict(input=1000,output=20,reasoning=5,cached=0))
    async def run():
        presented=asyncio.Queue()
        class LocalTerminal:
            step=0
            async def read(self):
                self.step+=1
                if self.step==1:return 'Mình tên Lan.'
                await asyncio.wait_for(presented.get(),5)
                return 'Mình vừa nói gì?' if self.step==2 else '/exit'
            async def speak(self,text):await presented.put(text)
        await e.session(p,'B',dict(id='free',prior='',text='',frame='unspecified'),'free',b,j,LocalTransport(),{},lambda:None,84,LocalTerminal())
    asyncio.run(run())
    assert len(calls)==b.report()['requests']==2
    assert all(c[1]==p['generation']['model'] and c[2]['maxOutputTokens']==768 and c[2]['thinkingConfig']=={'thinkingLevel':'minimal'} for c in calls)
    assert 'temperature' not in calls[0][2]
    assert any('Mình tên Lan.' in m['content'] for m in calls[1][0])
    packets=[json.loads(r[0]) for r in b.db.execute('SELECT payload FROM evaluation_packets')]
    assert len({r['key'] for r in packets})==2
    assert all(r['usage_reported']['reasoning']==5 and D(r['cost_usd'])==D('.0003625') for r in packets)
    assert all(r['request_audit']['experimental_variant']=='B' for r in packets)
    assert all(r['transport_ttft_s'] is not None and r['first_presented_usable_response_s'] is not None for r in packets)
    assert sorted(len(r['prior_history']) for r in packets)==[0,2]
    b.db.close()
