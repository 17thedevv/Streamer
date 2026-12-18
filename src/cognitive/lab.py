"""Terminal Cognitive Lab. Mock default; fresh Phase 0.5.1 authorization for live."""
import argparse
import asyncio
import json
import os
from pathlib import Path
import shlex
import sys
import time
import yaml
from src.budget import Budget, Limits
from src.cost_model import D
from src.cli import load_price
from src.providers import HTTPProvider
from .contracts import Event,Memory,Profile
from .context import build
from .gateway import Gateway,MockCognitiveProvider
from .runtime import Runtime
from .store import Store
from .live import PRIVATE,validate_authorization,load_key
from .terminal import Terminal
from prompt_toolkit.patch_stdout import patch_stdout
from src.culture import CultureEngine
from src.culture.engine import ROOT as CULTURE_ROOT
from .pragmatics import PragmaticGuidance,SituationFrame

HELP='''Type Vietnamese normally to converse. Operator commands:
/viewer ID [display name]  /say ID text  /public on|off  /thread NAME
/state  /context  /trace  /memory  /forget ID  /relationship summary
/remember KIND private|public FACT  /due SECONDS FACT
/pause  /resume  /interrupt  /autonomy on|off  /tick  /cost  /requests  /reset  /exit
Use --ephemeral for no stored conversation; mock has no intelligence guarantee.
Memory proposals may use same-message consent for low-risk preferences.
/remember is explicit operator admission. /forget also invalidates derived records.
Live mode needs verified Phase 0.5.1 authorization; earlier allowances do not apply.'''

async def run(args):
    profile=Profile.model_validate(yaml.safe_load(Path(args.character).read_text(encoding='utf-8')))
    if args.context_target is not None:profile=Profile.model_validate({**profile.model_dump(),'context_target':args.context_target})
    directory=Path(args.directory);directory.mkdir(parents=True,exist_ok=True)
    store=Store(':memory:' if args.ephemeral else directory/'cognitive.sqlite',profile)
    auth={};provider=MockCognitiveProvider();price=None
    if args.provider=='gemini':
        if args.variant!='D':raise ValueError('Phase 0.5.1 requires complete context variant D')
        auth=json.loads(Path(args.authorization).read_text()) if args.authorization else {}
        validate_authorization(auth,args.model)
        key=load_key()
        price=load_price(auth['price'])
        provider=HTTPProvider('gemini','https://generativelanguage.googleapis.com/v1beta',key)
    # Paid accounting always persists, even in ephemeral conversation mode.
    if not provider.is_mock:PRIVATE.mkdir(parents=True,exist_ok=True)
    budget=Budget(':memory:' if provider.is_mock else PRIVATE/'budget.sqlite',Limits(**{k:D(v) for k,v in auth.get('limits_usd',{}).items()}))
    gateway=Gateway(provider,budget,args.model,price,auth)
    def accounting():
        total=budget.report()
        rows=budget.db.execute("SELECT r.state,r.actual,r.amount FROM reservations r JOIN request_audit a ON a.id=r.id WHERE json_extract(a.value,'$.session_id')=?",(gateway.session_id,)).fetchall()
        return {'session_requests':len(rows),'session_charged_or_ceiling_usd':str(sum((D(r[1]) for r in rows if r[0]=='settled'),D(0))),'session_reserved_usd':str(sum((D(r[2]) for r in rows if r[0]=='pending'),D(0))),'phase_total':total}
    terminal=Terminal(not args.script and sys.stdin.isatty() and sys.stdout.isatty())
    culture=None if args.culture_off else CultureEngine.load(args.culture_manifest)
    pragmatics=PragmaticGuidance.model_validate(yaml.safe_load(Path(args.pragmatics).read_text(encoding='utf-8'))) if args.pragmatics else None
    frame=SituationFrame(kind=args.scene,description=args.scene_description) if pragmatics else None
    if not pragmatics and (args.scene!='unspecified' or args.scene_description):raise ValueError('Scene configuration requires --pragmatics')
    runtime=Runtime(profile,store,gateway,terminal.speak,variant=args.variant,expression_chunk_size=3000,culture=culture,cultural_budget=args.cultural_budget,cultural_creative=args.cultural_creative,cultural_communities=args.cultural_community,cultural_topics=args.cultural_topic,pragmatics=pragmatics,frame=frame,on_error=lambda kind:print('\n[Chưa trả lời được: '+kind+'. Bạn có thể thử câu tiếp theo.]'))
    worker=asyncio.create_task(runtime.worker())
    async def heartbeats():
        while not runtime.closed:
            await asyncio.sleep(1);await runtime.heartbeat()
    heartbeat=asyncio.create_task(heartbeats())
    viewer,name,thread,public='local','local','main',False
    print('Mây · '+args.provider+' · Gõ để trò chuyện; /help để xem lệnh, /exit để thoát.')
    lines=iter(Path(args.script).read_text(encoding='utf-8').splitlines()) if args.script else None
    try:
        while True:
            try:line=next(lines) if lines is not None else await terminal.read()
            except (StopIteration,EOFError):break
            if not line.strip():continue
            try:
                if line.startswith('/'):
                    parts=shlex.split(line);command=parts[0];tail=line.partition(' ')[2]
                    if command=='/exit':break
                    if command=='/help':print(HELP)
                    elif command=='/viewer':viewer=parts[1];name=' '.join(parts[2:]) or viewer
                    elif command=='/thread':thread=parts[1]
                    elif command=='/public':public=parts[1]=='on'
                    elif command=='/state':print(store.state().model_dump_json(indent=2))
                    elif command=='/context':
                        inspection=runtime.last_context or build(profile,store,Event(viewer=viewer,text='Inspect current context',private=not public),variant=args.variant)
                        print(json.dumps(inspection,ensure_ascii=False,indent=2))
                    elif command=='/trace':print(json.dumps([json.loads(r[0]) for r in store.db.execute('SELECT value FROM traces ORDER BY rowid DESC LIMIT 10')],ensure_ascii=False,indent=2))
                    elif command=='/memory':print(json.dumps([m.model_dump() for m in store.memories(viewer)],ensure_ascii=False,indent=2))
                    elif command=='/forget':await runtime.forget(parts[1]);print('Forgot viewer records.')
                    elif command=='/relationship':store.relationship(viewer,tail)
                    elif command in ('/remember','/due'):
                        due=time.time()+float(parts[1]) if command=='/due' else None
                        kind='prospective' if due is not None else parts[1]
                        visibility='private' if due is not None else parts[2]
                        fact=' '.join(parts[2:] if due is not None else parts[3:])
                        source=Event(viewer=viewer,display_name=name,text=fact,private=visibility=='private',thread=thread)
                        store.observe(source)
                        store.admit(Memory(viewer=viewer,kind=kind,fact=fact,evidence=source.id,provenance='viewer_claim',confidence=.95,consent=True,visibility=visibility,due=due))
                        print('Admitted claim with explicit consent, not verified experience.')
                    elif command=='/pause':await runtime.pause()
                    elif command=='/interrupt':await runtime.stop_active()
                    elif command=='/resume':await runtime.pause(False)
                    elif command=='/autonomy':
                        runtime.profile=profile.model_copy(update={'autonomy':parts[1]=='on'})
                    elif command=='/tick':print('Idle event queued:',await runtime.heartbeat())
                    elif command=='/cost':print(json.dumps({**accounting(),'latest_usage':gateway.last_usage,'provider':args.provider}))
                    elif command=='/requests':print(json.dumps([json.loads(r[0]) for r in budget.db.execute('SELECT value FROM request_audit ORDER BY rowid DESC LIMIT 20')],indent=2))
                    elif command=='/reset':
                        await runtime.pause()
                        for (identity,) in store.db.execute('SELECT id FROM viewers').fetchall():await runtime.forget(identity)
                        store.reset();await runtime.pause(False)
                        runtime.last_context=None;runtime.last_text='';print('Cognitive state reset; paid budget retained.')
                    elif command=='/say':
                        accepted=await runtime.submit(Event(viewer=parts[1],display_name=parts[1],text=' '.join(parts[2:]),thread=thread,private=not public))
                        if not accepted:print('Queue full or duplicate event.')
                    else:print('Unknown operator command; /help')
                else:
                    if not await runtime.submit(Event(viewer=viewer,display_name=name,text=line,thread=thread,private=not public)):print('Queue full.')
                if lines is not None and not store.state().paused:await runtime.queue.join()
            except (ValueError,IndexError) as exc:print('Rejected:',str(exc))
    finally:
        await runtime.close();worker.cancel();heartbeat.cancel()
        await asyncio.gather(worker,heartbeat,return_exceptions=True)
        print('\nSession accounting:',json.dumps(accounting()))
        store.db.close();budget.db.close()

def main(live=False):
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--character',default='configs/cognitive/reference.yaml')
    parser.add_argument('--directory',default=str(PRIVATE/'conversation') if live else 'artifacts/private/cognitive')
    parser.add_argument('--ephemeral',action='store_true')
    parser.add_argument('--provider',choices=['mock','gemini'],default='gemini' if live else 'mock')
    parser.add_argument('--model',default='gemini-3.5-flash-lite' if live else 'mock')
    parser.add_argument('--authorization',default=str(PRIVATE/'authorization.json') if live else None)
    parser.add_argument('--variant',choices=list('ABCD'),default='D')
    parser.add_argument('--context-target',type=int,help='Offline estimated-token selection target, e.g. 1500, 2500, 4000')
    parser.add_argument('--script')
    parser.add_argument('--culture-off',action='store_true',help='Disable local cultural retrieval for controlled comparisons')
    parser.add_argument('--culture-manifest',default=str(CULTURE_ROOT/'current.json'))
    parser.add_argument('--cultural-budget',type=int,choices=range(0,301),default=200,metavar='0..300')
    parser.add_argument('--cultural-creative',action='store_true',help='Opt into optional topic inspiration with cooldown')
    parser.add_argument('--cultural-community',action='append',default=[])
    parser.add_argument('--cultural-topic',action='append',default=[])
    parser.add_argument('--pragmatics',help='Opt-in operator guidance YAML; omitted preserves baseline')
    parser.add_argument('--scene',choices=['unspecified','simulated_livestream','fictional'],default='unspecified')
    parser.add_argument('--scene-description',default='')
    args=parser.parse_args()
    try:
        if sys.stdin.isatty() and sys.stdout.isatty():
            with patch_stdout():asyncio.run(run(args))
        else:asyncio.run(run(args))
    except (ValueError,OSError,KeyboardInterrupt) as exc:print('Lab stopped:',type(exc).__name__,'; check local authorization and /help.');return 1
    return 0

if __name__=='__main__':sys.exit(main())
