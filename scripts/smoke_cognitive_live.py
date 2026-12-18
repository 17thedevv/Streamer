"""Minimal fresh synthetic conversation through complete runtime; never held-out.

Requires verified artifacts/private/phase051/authorization.json. Raw output stays
in ignored private storage. No retries, no benchmark runner, at most six calls.
"""
import asyncio
import json
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import yaml
from src.cognitive.live import PRIVATE,ROOT,validate_authorization,load_key
from src.cognitive.contracts import Profile,Event
from src.cognitive.store import Store
from src.cognitive.gateway import Gateway
from src.cognitive.runtime import Runtime
from src.providers import HTTPProvider
from src.cli import load_price
from src.budget import Budget,Limits
from src.cost_model import D

async def main(recall_only=False):
    auth=json.loads((PRIVATE/'authorization.json').read_text())
    model=auth['allowed_models'][0];validate_authorization(auth,model)
    p=Profile.model_validate(yaml.safe_load((ROOT/'configs/cognitive/reference.yaml').read_text(encoding='utf-8')))
    store=Store(PRIVATE/'smoke.sqlite',p)
    budget=Budget(PRIVATE/'budget.sqlite',Limits(**{k:D(v) for k,v in auth['limits_usd'].items()}))
    gateway=Gateway(HTTPProvider('gemini','https://generativelanguage.googleapis.com/v1beta',load_key()),budget,model,load_price(auth['price']),auth)
    output=[]
    async def sink(chunk):output.append(chunk)
    runtime=Runtime(p,store,gateway,sink,variant='D')
    prompts=[
        'Chào Mây, nếu một cái ô ghét trời mưa thì cậu nghĩ sao?',
        'Vậy cái ô ban nãy có nên đổi nghề không? Cậu có đồng ý với mình là nó nên nghỉ hưu?',
        'Mình hơi mệt. Hãy phản ứng theo cá tính của cậu, nếu phù hợp đề xuất trạng thái trầm lắng và ý định listen, dùng revision và evidence của lượt này.',
        'Hãy nhớ giúp mình: Mình thích bạc hà. Nếu phù hợp, đề xuất ký ức riêng với đúng evidence của lượt này.',
        'Mình vừa nhờ cậu nhớ sở thích gì nhỉ?'
    ]
    if recall_only:prompts=['Mình đã nhờ cậu lưu sở thích gì? Cậu còn nhớ không?']
    for text in prompts:
        e=Event(viewer='smoke-owner',text=text,private=True)
        _,safe=store.observe(e);runtime.participant=safe
        try:await runtime.cycle(safe)
        except Exception as exc:
            store.trace(e.viewer,{'outcome':'smoke_stopped','error_type':type(exc).__name__,'metrics':gateway.last_metrics})
            break
    else:
        runtime.profile=p.model_copy(update={'autonomy':not recall_only,'idle_seconds':1})
        runtime.last_activity=time.monotonic()-2;runtime.last_spoke=0
        if await runtime.heartbeat():
            e=runtime.queue.get_nowait();runtime.queue.task_done()
            try:await runtime.cycle(e)
            except Exception as exc:store.trace(e.viewer,{'outcome':'idle_failed','error_type':type(exc).__name__})
    (PRIVATE/('recall-final.json' if recall_only else 'smoke-output.json')).write_text(json.dumps({'raw_presented':output,'state':store.state().model_dump(),'memory_count':len(store.memories()),'context':runtime.last_context,'traces':[json.loads(r[0]) for r in store.db.execute('SELECT value FROM traces')],'budget':budget.report()},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'accounting':budget.report(),'memory_count':len(store.memories()),'memory_in_context':any(x['layer']=='relevant_memory' for x in runtime.last_context['included']),'recall_mentions_fact':'bạc hà' in ''.join(output).casefold(),'heldout_used':0}))

if __name__=='__main__':asyncio.run(main(recall_only='--recall-only' in sys.argv))
