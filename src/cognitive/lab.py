"""Terminal Cognitive Lab. Mock default; fresh Phase 0.4 authorization for live."""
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

HELP='''Type Vietnamese normally to converse. Operator commands:
/viewer ID [display name]  /say ID text  /public on|off  /thread NAME
/state  /context  /trace  /memory  /forget ID  /relationship summary
/remember KIND private|public FACT  /due SECONDS FACT
/pause  /resume  /autonomy on|off  /tick  /cost  /reset  /exit
Use --ephemeral for no stored conversation; mock has no intelligence guarantee.
Memory proposals may use same-message consent for low-risk preferences.
/remember is explicit operator admission. /forget also invalidates derived records.
Live mode needs a NEW Phase 0.4 authorization file; Phase 0.2 allowance does not apply.'''

async def run(args):
    profile=Profile.model_validate(yaml.safe_load(Path(args.character).read_text(encoding='utf-8')))
    if args.context_target is not None:profile=Profile.model_validate({**profile.model_dump(),'context_target':args.context_target})
    directory=Path(args.directory);directory.mkdir(parents=True,exist_ok=True)
    store=Store(':memory:' if args.ephemeral else directory/'cognitive.sqlite',profile)
    auth={};provider=MockCognitiveProvider();price=None
    if args.provider=='gemini':
        auth=json.loads(Path(args.authorization).read_text()) if args.authorization else {}
        if not auth.get('phase04_authorized') or min(auth.get('limits_usd',{}).values(),default=0)<=0:
            raise ValueError('Live disabled: new Phase 0.4 run/day/month authorization required')
        for required in ('billing_verified','permissions_verified','credit_verified','ceilings_verified'):
            if not auth.get(required):raise ValueError('Unverified live prerequisite: '+required)
        if args.model not in auth.get('allowed_models',[]):raise ValueError('Model not authorized')
        key=os.environ.get('GEMINI_API_KEY')
        if not key:raise ValueError('Set GEMINI_API_KEY in environment; credential never logged')
        price=load_price(auth['price'])
        provider=HTTPProvider('gemini','https://generativelanguage.googleapis.com/v1beta',key)
    # Paid accounting always persists, even in ephemeral conversation mode.
    budget=Budget(':memory:' if provider.is_mock else directory/'phase04-budget.sqlite',Limits(**{k:D(v) for k,v in auth.get('limits_usd',{}).items()}))
    gateway=Gateway(provider,budget,args.model,price,auth)
    async def sink(chunk):print(chunk,end='',flush=True)
    runtime=Runtime(profile,store,gateway,sink,variant=args.variant,on_error=lambda kind:print('\n[Lab cycle rejected: '+kind+'; inspect /trace]'))
    worker=asyncio.create_task(runtime.worker())
    async def heartbeats():
        while not runtime.closed:
            await asyncio.sleep(1);await runtime.heartbeat()
    heartbeat=asyncio.create_task(heartbeats())
    viewer,name,thread,public='local','local','main',False
    print(HELP)
    print('Mode:',args.provider,'; context target:',profile.context_target,'estimated input tokens; store:', 'ephemeral' if args.ephemeral else str(directory))
    lines=iter(Path(args.script).read_text(encoding='utf-8').splitlines()) if args.script else None
    try:
        while True:
            try:line=next(lines) if lines is not None else await asyncio.to_thread(input,'\n> ')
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
                    elif command=='/resume':await runtime.pause(False)
                    elif command=='/autonomy':
                        runtime.profile=profile.model_copy(update={'autonomy':parts[1]=='on'})
                    elif command=='/tick':print('Idle event queued:',await runtime.heartbeat())
                    elif command=='/cost':print(json.dumps({'ledger':budget.report(),'latest_usage':gateway.last_usage,'provider':args.provider}))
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
        print('\nSession accounting:',json.dumps(budget.report()))
        store.db.close();budget.db.close()

def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--character',default='configs/cognitive/reference.yaml')
    parser.add_argument('--directory',default='artifacts/private/cognitive')
    parser.add_argument('--ephemeral',action='store_true')
    parser.add_argument('--provider',choices=['mock','gemini'],default='mock')
    parser.add_argument('--model',default='mock')
    parser.add_argument('--authorization')
    parser.add_argument('--variant',choices=list('ABCD'),default='D')
    parser.add_argument('--context-target',type=int,help='Offline estimated-token selection target, e.g. 1500, 2500, 4000')
    parser.add_argument('--script')
    args=parser.parse_args()
    try:asyncio.run(run(args))
    except (ValueError,KeyboardInterrupt) as exc:print('Lab stopped:',type(exc).__name__);return 1
    return 0

if __name__=='__main__':sys.exit(main())
