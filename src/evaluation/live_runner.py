"""Experiment orchestration around the existing Runtime, never a cognitive layer.

Mock by default. Paid execution requires a separate, fingerprint-bound Phase
0.5.2.5 approval. Private packets/maps/ledgers never leave artifacts/private.
"""
import argparse
import asyncio
from datetime import datetime,timezone,timedelta
import hashlib
import json
from pathlib import Path
import random
import secrets
import sqlite3
import sys
import time
import yaml
from prompt_toolkit.patch_stdout import patch_stdout
from src.budget import Budget,Limits,BudgetExceeded
from src.cost_model import D,Price
from src.cognitive.contracts import Profile,Event,redact
from src.cognitive.context import compile_messages
from src.cognitive.estimation import estimate_messages
from src.cognitive.gateway import Gateway,MockCognitiveProvider
from src.cognitive.live import load_key
from src.cognitive.pragmatics import PragmaticGuidance,SituationFrame
from src.cognitive.runtime import Runtime
from src.cognitive.store import Store
from src.cognitive.terminal import Terminal
from src.culture import CultureEngine
from src.providers import HTTPProvider

ROOT=Path(__file__).resolve().parents[2]
PRIVATE=ROOT/'artifacts/private/phase0525'
STAGES={'smoke':4,'cd':24,'ab':16,'free':40}
DIMENSIONS=['vietnamese_naturalness','pragmatic_understanding','personality_depth','contextual_humor','pronoun_consistency','emotional_conversation','independent_opinions','proportionate_reactions','continuity','initiative']
CAP=D('.08');VND_ALLOWANCE=D(60000)

def encode(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def content_hash(path):return hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()

def mock_directory(label):
    if not label or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-' for c in label):raise ValueError('Invalid mock session label')
    return PRIVATE/'mock'/label

def plan():
    variants={n:json.loads((ROOT/f'configs/experiments/pragmatic/{n}.json').read_text()) for n in 'ABCD'}
    generation=json.loads((ROOT/variants['A']['generation']).read_text())
    assert all(json.loads((ROOT/v['generation']).read_text())==generation for v in variants.values())
    dev={r['id']:r for r in map(json.loads,(ROOT/'benchmarks/phase052/development_scenarios.jsonl').read_text(encoding='utf-8').splitlines())}
    contrasts=json.loads((ROOT/'benchmarks/phase0524/pragmatic_contrasts.json').read_text(encoding='utf-8'))['pairs']
    cd=[]
    for p in contrasts:
        if p['id'] not in ('praise','profanity','advice_listening','implied_frame','ambiguous_abbreviation','fiction_fact'):continue
        for i,prior in enumerate(p['contexts']):cd.append({'id':p['id']+'-'+str(i),'prior':prior,'text':p['utterance'],'frame':p.get('frames',['unspecified','unspecified'])[i],'variants':['C','D']})
    selected=['dev052-everyday-01','dev052-humor_teasing-11','dev052-emotional-01','dev052-emotional-07','dev052-debate_opinions-06','dev052-personality_consistency-01','dev052-conflict-04','dev052-autonomy-02']
    ab=[{'id':identity,'prior':dev[identity]['viewer_turns'][0],'text':dev[identity]['viewer_turns'][1],'frame':'unspecified','variants':['A','B']} for identity in selected]
    smoke=[{'id':'smoke','prior':'','text':'Chào Mây, mình muốn trò chuyện nhẹ một chút hôm nay.','frame':'unspecified','variants':list('ABCD')}]
    paths=[]
    for directory in ('src/cognitive','src/culture','src/providers','src/budget','src/cost_model'):
        paths+=list((ROOT/directory).glob('*.py'))
    paths += [Path(__file__),* (ROOT/'configs/experiments/pragmatic').glob('*.json'),ROOT/'configs/pragmatics/enhanced.yaml',ROOT/'configs/cognitive/reference.yaml',ROOT/'configs/cognitive/may-v2.yaml',ROOT/'benchmarks/phase052/development_scenarios.jsonl',ROOT/'benchmarks/phase0524/pragmatic_contrasts.json',* (ROOT/'knowledge/culture').rglob('*.json'),* (ROOT/'knowledge/culture').rglob('*.jsonl')]
    body={'phase':'0.5.2.5','variants':variants,'generation':generation,'stages':{'smoke':smoke,'cd':cd,'ab':ab},'stage_caps':STAGES,'maximum_attempts':84,'source_hashes':{p.relative_to(ROOT).as_posix():content_hash(p) for p in sorted(set(paths))},'approval':'NOT AUTHORIZED','setup_protocol':'Prior viewer context only; no fabricated assistant reply or hidden setup inference'}
    body['fingerprint']=hashlib.sha256(encode(body).encode()).hexdigest()
    return body

def validate_approval(auth,frozen,stage):
    if auth.get('phase')!='0.5.2.5' or auth.get('owner_authorized') is not True:raise ValueError('Separate Phase 0.5.2.5 owner authorization required')
    if auth.get('plan_fingerprint')!=frozen['fingerprint']:raise ValueError('Plan/source fingerprint mismatch')
    required=('pricing_verified','credit_verified','auto_reload_disabled','billing_verified','permissions_verified','model_verified','ceilings_verified','fx_tax_allowance_verified','usage_verified')
    if not all(auth.get(k) is True for k in required):raise ValueError('Fresh live prerequisites incomplete')
    if not isinstance(auth.get('valid_until'),str):raise ValueError('Authorization expiry missing')
    expiry=datetime.fromisoformat(auth['valid_until'].replace('Z','+00:00'))
    now=datetime.now(timezone.utc)
    if expiry.tzinfo is None or not now<expiry<=now+timedelta(days=1):raise ValueError('Fresh bounded authorization window required')
    if stage not in auth.get('allowed_stages',[]):raise ValueError('Stage not approved')
    if type(auth.get('max_attempts')) is not int or not 0<auth['max_attempts']<=84:raise ValueError('Invalid request authorization')
    maximum=D(auth.get('max_vnd',0))
    limits=auth.get('limits_usd',{})
    if not maximum.is_finite() or not 0<maximum<=5000 or set(limits)!={'run','daily','monthly'}:raise ValueError('Invalid phase cap')
    if any(not D(v).is_finite() or not 0<D(v)<=min(CAP,maximum/VND_ALLOWANCE) for v in limits.values()):raise ValueError('USD liability cap exceeds allowance')

class Journal:
    def __init__(self,budget):
        self.budget=budget;self.db=budget.db
        self.db.executescript('CREATE TABLE IF NOT EXISTS evaluation_attempts(k TEXT PRIMARY KEY,stage TEXT,variant TEXT,status TEXT,request_id TEXT); CREATE TABLE IF NOT EXISTS evaluation_packets(k TEXT PRIMARY KEY,payload TEXT); CREATE TABLE IF NOT EXISTS evaluation_meta(k TEXT PRIMARY KEY,v TEXT);')
        self.db.execute('INSERT OR IGNORE INTO evaluation_meta VALUES(?,?)',('blind_seed',str(secrets.randbits(64))))

    def bind(self,fingerprint,mode):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            old=self.db.execute("SELECT v FROM evaluation_meta WHERE k='plan_fingerprint'").fetchone()
            old_mode=self.db.execute("SELECT v FROM evaluation_meta WHERE k='mode'").fetchone()
            if old and old[0]!=fingerprint:raise ValueError('Ledger is bound to another frozen plan; do not reset paid accounting')
            if old_mode and old_mode[0]!=mode:raise ValueError('Mock and live accounting must be isolated')
            if not old and self.db.execute('SELECT count(*) FROM evaluation_attempts').fetchone()[0]:raise ValueError('Unbound historical attempts require review')
            self.db.execute('INSERT OR IGNORE INTO evaluation_meta VALUES(?,?)',('plan_fingerprint',fingerprint))
            self.db.execute('INSERT OR IGNORE INTO evaluation_meta VALUES(?,?)',('mode',mode))
            self.db.execute('COMMIT')
        except BaseException:self.db.execute('ROLLBACK');raise

    def claim(self,key,stage,variant,maximum):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            if self.db.execute('SELECT 1 FROM evaluation_attempts WHERE k=?',(key,)).fetchone():raise BudgetExceeded('Attempt exists; uncertain/failed requests are never automatically retried')
            total=self.db.execute('SELECT count(*) FROM evaluation_attempts').fetchone()[0]
            count=self.db.execute('SELECT count(*) FROM evaluation_attempts WHERE stage=?',(stage,)).fetchone()[0]
            if total>=maximum or count>=STAGES[stage]:raise BudgetExceeded('Evaluation request cap reached')
            self.db.execute('INSERT INTO evaluation_attempts(k,stage,variant,status) VALUES(?,?,?,?)',(key,stage,variant,'pending'))
            self.db.execute('COMMIT')
        except BaseException:self.db.execute('ROLLBACK');raise

    def preceding(self,stage,reviewed):
        prior={'cd':'smoke','ab':'cd','free':'ab'}.get(stage)
        if prior:
            valid=self.db.execute("SELECT count(*) FROM evaluation_attempts WHERE stage=? AND status='valid'",(prior,)).fetchone()[0]
            if prior not in reviewed or valid!=STAGES[prior]:raise ValueError('Prior stage completion and human review required')

class EvalGateway(Gateway):
    """Authorization/attempt wrapper; existing Gateway reserves and reconciles."""
    def __init__(self,*args,journal,key,stage,variant,approval_check,maximum,**kwargs):
        super().__init__(*args,**kwargs)
        self.journal=journal;self.key=key;self.stage=stage;self.label=variant;self.approval_check=approval_check;self.maximum=maximum

    async def reason(self,messages,metadata=None):
        self.approval_check()
        self.journal.claim(self.key,self.stage,self.label,self.maximum)
        return await super().reason(messages,{**(metadata or {}),'experimental_variant':self.label,'evaluation_stage':self.stage,'evaluation_key':self.key})

class RecordingRuntime(Runtime):
    async def cycle(self,event):
        start=time.monotonic();self.cycle_started=start;self.parts=[];self.first_presented=None;status='valid';failure=None
        self.last_context=None
        if self.gateway.stage=='free':self.gateway.key='free:'+event.id+':'+self.gateway.label
        before=[{'role':t['role'],'text':redact(t['text'])} for t in self.store.conversation(event.viewer,event.thread,not event.private) if t['event']!=event.id]
        try:await super().cycle(event)
        except BaseException as exc:
            status='cancelled' if isinstance(exc,asyncio.CancelledError) else 'failed';failure=getattr(exc,'code',type(exc).__name__)
            raise
        finally:
            g=self.gateway;ir=self.last_context;overhead=None
            if ir:
                control={'included':[i for i in ir['included'] if i['layer'] not in ('pragmatic_guidance','situational_frame')]}
                overhead=estimate_messages(compile_messages(ir),g.estimator)-estimate_messages(compile_messages(control),g.estimator)
            charge=g.budget.db.execute('SELECT actual,amount,basis FROM reservations WHERE id=?',(g.request_id,)).fetchone() if g.request_id else None
            audit=g.budget.db.execute('SELECT value FROM request_audit WHERE id=?',(g.request_id,)).fetchone() if g.request_id else None
            packet={'key':g.key,'stage':g.stage,'variant':g.label,'configuration_fingerprint':self.config_fp,'source':'LIVE' if not g.provider.is_mock else 'MOCK SOFTWARE CHECK','prior_history':before,'prompt':redact(event.text),'response':redact(''.join(self.parts)),'action':g.last_decision.action if g.last_decision else None,'status':status,'failure_code':failure,'usage_reported':g.last_usage,'estimated_input_tokens':ir['used'] if ir else None,'transport_ttft_s':g.last_metrics.get('structured_transport_ttft_s'),'first_presented_usable_response_s':self.first_presented,'total_response_s':time.monotonic()-start,'cultural_estimated_tokens':ir.get('cultural_used_tokens') if ir else None,'pragmatic_estimated_overhead':overhead,'omissions':ir['omitted'] if ir else [],'cost_usd':charge[0] if charge else ('0' if g.provider.is_mock else None),'reserved_usd':charge[1] if charge else None,'cost_basis':charge[2] if charge else ('mock' if g.provider.is_mock else 'no reservation'),'request_id':g.request_id,'request_audit':json.loads(audit[0]) if audit else None,'presentation_semantics':'Acknowledged collector write; free-form additionally writes terminal. Not a human-reading timestamp.'}
            g.journal.db.execute('INSERT OR REPLACE INTO evaluation_packets VALUES(?,?)',(g.key,encode(packet)))
            g.journal.db.execute('UPDATE evaluation_attempts SET status=? WHERE k=?',(status,g.key))

async def session(frozen,variant,case,stage,budget,journal,provider,auth,check,maximum,interactive=None):
    cfg=frozen['variants'][variant];gen=frozen['generation']
    p=Profile.model_validate(yaml.safe_load((ROOT/cfg['profile']).read_text(encoding='utf-8')))
    if p.context_target!=gen['context_target'] or gen['context_variant']!='D' or gen['creative'] is not False:raise ValueError('Frozen context contract changed')
    store=Store(':memory:',p)
    legacy={'phase04_authorized':True,'billing_verified':True,'permissions_verified':True,'credit_verified':True,'ceilings_verified':True,'usage_verified':True,'allowed_models':[gen['model']],**{k:gen[k] for k in ('input_ceiling','output_ceiling','timeout_seconds','thinking_config')}} if not provider.is_mock else {}
    # Compatibility envelope is reachable only behind the new phase approval
    # gate; no prior phase authorization is loaded or reused.
    key=stage+':'+case['id']+':'+variant
    g=EvalGateway(provider,budget,gen['model'],Price(D('.3'),D('2.5'),D('.03'),reasoning=D('2.5')),legacy,journal=journal,key=key,stage=stage,variant=variant,approval_check=check,maximum=maximum)
    class TracedTransport:
        is_mock=provider.is_mock
        kind=getattr(provider,'kind','generic')
        async def stream(self,*args):
            journal.db.execute('UPDATE evaluation_attempts SET request_id=? WHERE k=?',(g.request_id,g.key))
            async for chunk in provider.stream(*args):yield chunk
    g.provider=TracedTransport()
    guide=PragmaticGuidance.model_validate(yaml.safe_load((ROOT/cfg['pragmatics']).read_text(encoding='utf-8'))) if cfg['pragmatics'] else None
    async def sink(text):
        if interactive:await interactive.speak(text)
        runtime.parts.append(text)
        if runtime.first_presented is None:runtime.first_presented=time.monotonic()-runtime.cycle_started
    runtime=RecordingRuntime(p,store,g,sink,variant='D',expression_chunk_size=3000,culture=CultureEngine.load() if cfg['culture'] else None,cultural_budget=gen['cultural_budget'],pragmatics=guide,frame=SituationFrame(kind=case['frame']) if guide else None)
    runtime.config_fp=hashlib.sha256(encode({'experiment':cfg,'frozen_plan':frozen['fingerprint']}).encode()).hexdigest()
    if case['prior']:store.observe(Event(id='scenario-prefix',viewer='evaluation-viewer',text=case['prior'],private=True))
    worker=asyncio.create_task(runtime.worker())
    try:
        if interactive:
            print('Evaluation conversation; /interrupt, /cost, /exit. Autonomy disabled.')
            while True:
                count=journal.db.execute("SELECT count(*) FROM evaluation_attempts WHERE stage='free'").fetchone()[0]
                total=journal.db.execute('SELECT count(*) FROM evaluation_attempts').fetchone()[0]
                if count+runtime.queue.qsize()>=40 or total+runtime.queue.qsize()>=maximum:
                    print('Evaluation attempt limit reached; waiting for accepted work.');await runtime.queue.join();break
                try:line=await interactive.read()
                except EOFError:break
                if line=='/exit':break
                if line=='/interrupt':await runtime.stop_active();continue
                if line=='/cost':print(encode(budget.report()));continue
                if not line.strip():continue
                # Keys are assigned when the single worker begins, not while
                # another response is generating. The existing queue stays async.
                if not await runtime.submit(Event(viewer='evaluation-viewer',text=line,private=True)):print('Queue full; message was not admitted.')
        else:
            await runtime.submit(Event(viewer='evaluation-viewer',text=case['text'],private=True));await runtime.queue.join()
    finally:
        await runtime.close();worker.cancel();await asyncio.gather(worker,return_exceptions=True);store.db.close()

def export(journal,directory):
    directory.mkdir(parents=True,exist_ok=True)
    rows=[json.loads(r[0]) for r in journal.db.execute('SELECT payload FROM evaluation_packets ORDER BY k')]
    present={r['key'] for r in rows}
    for key,stage,variant,status,request_id in journal.db.execute('SELECT k,stage,variant,status,request_id FROM evaluation_attempts'):
        if key not in present:
            liability=journal.db.execute('SELECT amount,actual,basis,state FROM reservations WHERE id=?',(request_id,)).fetchone()
            rows.append({'key':key,'stage':stage,'variant':variant,'status':'uncertain','response':'','prompt':'UNAVAILABLE: interrupted before transcript persistence','prior_history':[],'configuration_fingerprint':'unknown','source':'UNCERTAIN; inspect private ledger','request_id':request_id,'reserved_usd':liability[0] if liability else None,'cost_usd':liability[1] if liability else None,'cost_basis':liability[2] or liability[3] if liability else 'no linked reservation'})
    seed=int(journal.db.execute("SELECT v FROM evaluation_meta WHERE k='blind_seed'").fetchone()[0]);rng=random.Random(seed)
    groups={}
    for r in rows:groups.setdefault((r['stage'],r['key'].rsplit(':',1)[0]),[]).append(r)
    old_map=json.loads((directory/'unblinding.json').read_text(encoding='utf-8')) if (directory/'unblinding.json').exists() else {}
    existing_ids={v['key']:k for k,v in old_map.items()}
    old_cards=[json.loads(line) for line in (directory/'human-scorecards.jsonl').read_text(encoding='utf-8').splitlines()] if (directory/'human-scorecards.jsonl').exists() else []
    old_card_ids={r['response_id'] for r in old_cards}
    grouped=list(groups.values());rng.shuffle(grouped);packet=[];cards=list(old_cards);mapping={}
    for number,group in enumerate(grouped,1):
        rng.shuffle(group);identity='pair-'+hashlib.sha256((str(seed)+group[0]['key'].rsplit(':',1)[0]).encode()).hexdigest()[:12];candidates=[]
        for i,r in enumerate(group,1):
            blind=existing_ids.get(r['key']) or 'response-'+hashlib.sha256((str(seed)+r['key']).encode()).hexdigest()[:16];mapping[blind]={'key':r['key'],'variant':r['variant'],'fingerprint':r['configuration_fingerprint']}
            candidates.append({'id':blind,'response':redact(r['response']),'status':r['status'],'action':r.get('action')})
            if blind not in old_card_ids:cards.append({'response_id':blind,'reviewer':None,'scores':{d:None for d in DIMENSIONS},'severe_failure':None,'concrete_evidence':None})
        expected=4 if group[0]['stage']=='smoke' else 1 if group[0]['stage']=='free' else 2
        packet.append({'pair_id':identity,'source':group[0]['source'],'prior_history':group[0]['prior_history'],'prompt':redact(group[0]['prompt']),'candidates':candidates,'complete':len(group)==expected and all(r['status']=='valid' for r in group),'privacy':'Pattern-sanitized only; manual privacy review required before sharing'})
    for name,values in [('blind-transcripts.jsonl',packet),('human-scorecards.jsonl',cards)]:
        (directory/name).write_text(''.join(encode(v)+'\n' for v in values),encoding='utf-8')
    metrics=[{k:v for k,v in r.items() if k not in ('prior_history','prompt','response')} for r in rows]
    (directory/'request-metrics.jsonl').write_text(''.join(encode(r)+'\n' for r in metrics),encoding='utf-8')
    (directory/'unblinding.json').write_text(encode(mapping)+'\n',encoding='utf-8')
    return len(rows)

def score_summary(directory,unblind=False):
    mapping=json.loads((directory/'unblinding.json').read_text(encoding='utf-8'))
    cards=[json.loads(line) for line in (directory/'human-scorecards.jsonl').read_text(encoding='utf-8').splitlines()]
    seen=set();groups={};rated=0
    for card in cards:
        identity=card['response_id']
        if identity not in mapping or set(card['scores'])!=set(DIMENSIONS):raise ValueError('Unknown response or dimension')
        key=(identity,card.get('reviewer'))
        if key in seen:raise ValueError('Duplicate response/reviewer scorecard')
        seen.add(key)
        values=list(card['scores'].values())
        if any(v is not None and (type(v) is not int or not 0<=v<=4) for v in values):raise ValueError('Use 0..4 or null/N/A')
        if any(v is not None for v in values):
            if not card.get('reviewer'):raise ValueError('Rated score requires reviewer')
            rated+=1
        group=mapping[identity]['variant'] if unblind else identity
        item=groups.setdefault(group,{d:[] for d in DIMENSIONS})
        for dimension,value in card['scores'].items():
            if value is not None:item[dimension].append(value)
    return {'blinded':not unblind,'rated_scorecards':rated,'means':{k:{d:(sum(v)/len(v) if v else None) for d,v in dimensions.items()} for k,dimensions in groups.items()},'decision':'Insufficient evidence without human review, paired rationale and failure inspection; no automatic winner'}

async def execute(args,frozen):
    auth=json.loads(Path(args.authorization).read_text()) if args.execute and args.authorization else {}
    if args.execute:validate_approval(auth,frozen,args.stage)
    directory=PRIVATE if args.execute else mock_directory(args.mock_session)
    directory.mkdir(parents=True,exist_ok=True)
    limits=Limits(**{k:D(v) for k,v in auth['limits_usd'].items()}) if args.execute else Limits()
    budget=Budget(directory/'evaluation.sqlite',limits);journal=Journal(budget)
    try:
        journal.bind(frozen['fingerprint'],'LIVE' if args.execute else 'MOCK SOFTWARE CHECK')
        if args.execute:journal.preceding(args.stage,auth.get('reviewed_stages',[]))
        # No key access in plan/mock/export commands or before approval validation.
        provider=HTTPProvider('gemini','https://generativelanguage.googleapis.com/v1beta',load_key()) if args.execute else MockCognitiveProvider()
        def check():
            if args.execute:
                current=json.loads(Path(args.authorization).read_text())
                validate_approval(current,plan(),args.stage)
                if current!=auth:raise ValueError('Authorization changed; stop and restart after review')
        maximum=auth['max_attempts'] if args.execute else 84
        if args.stage=='free':
            variant=args.variant
            if not variant:raise ValueError('Explicit --variant required for free-form')
            # Stage 4 uses one isolated Runtime per invocation.
            await session(frozen,variant,{'id':'free-session-'+secrets.token_hex(4),'prior':'','text':'','frame':'unspecified'},args.stage,budget,journal,provider,auth,check,maximum,Terminal(sys.stdin.isatty() and sys.stdout.isatty()))
        else:
            for case in frozen['stages'][args.stage]:
                labels=list(case['variants']);random.Random(journal.db.execute("SELECT v FROM evaluation_meta WHERE k='blind_seed'").fetchone()[0]+case['id']).shuffle(labels)
                for variant in labels:
                    if args.variant and variant!=args.variant:continue
                    key=args.stage+':'+case['id']+':'+variant
                    if journal.db.execute('SELECT 1 FROM evaluation_attempts WHERE k=?',(key,)).fetchone():continue
                    await session(frozen,variant,case,args.stage,budget,journal,provider,auth,check,maximum)
                    r=journal.db.execute('SELECT payload FROM evaluation_packets WHERE k=?',(key,)).fetchone()
                    if not r or json.loads(r[0])['status']!='valid':raise ValueError('Stage stopped on unsuccessful turn; no automatic retry')
        print(encode({'source':'LIVE' if args.execute else 'MOCK SOFTWARE ONLY','ledger':budget.report(),'exported_responses':export(journal,directory/'exports')}))
    finally:budget.db.close()

def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('plan')
    run=sub.add_parser('run');run.add_argument('--stage',choices=STAGES,default='smoke');run.add_argument('--variant',choices=list('ABCD'));run.add_argument('--execute',action='store_true');run.add_argument('--authorization');run.add_argument('--mock-session',default='default')
    output=sub.add_parser('export');output.add_argument('--live',action='store_true')
    scores=sub.add_parser('scores');scores.add_argument('--live',action='store_true');scores.add_argument('--unblind',action='store_true')
    output.add_argument('--mock-session',default='default');scores.add_argument('--mock-session',default='default')
    args=parser.parse_args()
    try:
        frozen=plan()
        if args.command=='plan':
            target=ROOT/'docs/phase-0.5.2/evaluation-preparation';target.mkdir(parents=True,exist_ok=True)
            (target/'plan.json').write_text(json.dumps(frozen,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(encode({'fingerprint':frozen['fingerprint'],'planned_requests':84,'authorization':'NOT AUTHORIZED'}));return
        if args.command=='export':
            directory=PRIVATE if args.live else mock_directory(args.mock_session);b=Budget(directory/'evaluation.sqlite');print(export(Journal(b),directory/'exports'));b.db.close();return
        if args.command=='scores':
            directory=PRIVATE if args.live else mock_directory(args.mock_session);print(encode(score_summary(directory/'exports',args.unblind)));return
        if sys.stdin.isatty() and sys.stdout.isatty():
            with patch_stdout():asyncio.run(execute(args,frozen))
        else:asyncio.run(execute(args,frozen))
    except (ValueError,OSError,BudgetExceeded,KeyboardInterrupt) as exc:
        print('Evaluation stopped:',type(exc).__name__,'; no automatic retry. Inspect private diagnostics.');return 1
    return 0

if __name__=='__main__':raise SystemExit(main())
