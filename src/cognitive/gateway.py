"""All cognitive inference passes this gateway; legacy adapters/ledger are reused."""
import asyncio
import json
import time
from src.budget import BudgetExceeded
from src.cost_model import D, token_cost
from src.providers import Event
from .contracts import Decision
from .estimation import OfflineEstimator
from .live import validate_authorization

class MockCognitiveProvider:
    is_mock=True
    async def stream(self,messages,model,parameters):
        yield Event(text=json.dumps({'action':'speak','speech':'Một ý tưởng nhỏ: nếu chiếc ô muốn làm diều, nó sẽ cần học cách buông cán trước.','proposal':None},ensure_ascii=False))

class Gateway:
    def __init__(self,provider,budget,model='mock',price=None,authorization=None):
        self.provider,self.budget,self.model,self.price=provider,budget,model,price
        self.authorization=authorization or {}
        self.active=asyncio.Lock()
        self.last_usage={}
        self.last_metrics={}
        self.last_decision=None
        self.estimator=OfflineEstimator(getattr(provider,'kind','generic'))

    async def reason(self,messages):
        async with self.active:
            reservation=None
            auth=self.authorization
            self.last_usage={};self.last_metrics={};self.last_decision=None
            if not self.provider.is_mock:
                if auth.get('phase')=='0.5.1':validate_authorization(auth,self.model)
                else:
                    required=('phase04_authorized','billing_verified','permissions_verified','credit_verified','ceilings_verified')
                    if not all(auth.get(k) for k in required) or self.model not in auth.get('allowed_models',[]):
                        raise BudgetExceeded('Fresh phase authorization and verified billing/credit/ceilings required')
                if self.price is None: raise BudgetExceeded('Price missing')
                # Highest reviewed rates must include cache writes and all billable reasoning.
                inp=max(p for p in (self.price.input,self.price.cached_input,self.price.cache_write) if p is not None)
                out=max(p for p in (self.price.output,self.price.reasoning) if p is not None)
                amount=(D(auth['input_ceiling'])*inp+D(auth['output_ceiling'])*out)/D(1000000)
                schema_bytes=len(json.dumps(Decision.model_json_schema()).encode()) if getattr(self.provider,'kind',None)=='gemini' else 0
                if sum(len(m['content'].encode())+64 for m in messages)+schema_bytes+512>auth['input_ceiling']: raise BudgetExceeded('Input bound exceeded')
                reservation=self.budget.reserve('cognitive-phase051-total' if auth.get('phase')=='0.5.1' else 'cognitive-phase04-total',amount)
            text='';usage={};start=time.monotonic();first=None
            params={'maxOutputTokens':auth.get('output_ceiling',1024),'responseMimeType':'application/json','responseJsonSchema':Decision.model_json_schema()} if not self.provider.is_mock else {}
            if not self.provider.is_mock and auth.get('thinking_config'):params['thinkingConfig']=auth['thinking_config']
            try:
                async with asyncio.timeout(auth.get('timeout_seconds',30)):
                    async for event in self.provider.stream(messages,self.model,params):
                        if event.text.strip() and first is None:first=time.monotonic()-start
                        text+=event.text;usage.update(event.usage)
                        if len(text)>20000: raise ValueError('Decision buffer limit')
                if reservation:
                    actual=token_cost(self.price,usage['input'],usage['output'],usage.get('reasoning',0),usage.get('cached',0),usage.get('cache_write',0)) if auth.get('usage_verified') and 'input' in usage and 'output' in usage else None
                    identity=reservation;reservation=None
                    self.budget.reconcile(identity,actual)
                self.last_usage=usage
                self.last_metrics={'structured_transport_ttft_s':first,'reason_seconds':time.monotonic()-start,'status':'MOCK' if self.provider.is_mock else 'MEASURED','speech_ttft':'Measured by runtime after validation; not raw JSON TTFT'}
                self.last_decision=Decision.model_validate_json(text)
                return self.last_decision
            finally:
                if reservation: self.budget.reconcile(reservation)
                self.last_usage=usage
                self.last_metrics.update(structured_transport_ttft_s=first,reason_seconds=time.monotonic()-start,estimated_reservation_usd=str(amount) if not self.provider.is_mock else '0',accounting=self.budget.report())
