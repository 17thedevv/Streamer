import asyncio
import time
from .contracts import Decision, Event, redact
from .context import build, compile_messages
from .store import Conflict

class Runtime:
    def __init__(self,profile,store,gateway,sink,queue_capacity=32,variant='D',on_error=None):
        self.profile,self.store,self.gateway,self.sink=profile,store,gateway,sink
        self.queue=asyncio.Queue(maxsize=queue_capacity)
        self.inference=None;self.closed=False;self.last_spoke=0.;self.last_activity=time.monotonic()
        self.last_context=None;self.last_text='';self.active_event=None
        self.variant=variant
        self.on_error=on_error
        self.mutation=asyncio.Lock()
        self.ready=asyncio.Event()
        if not store.state().paused:self.ready.set()

    async def submit(self,event):
        # Receivable during inference; queue overflow rejects without partially journaling.
        if self.closed: raise RuntimeError('Runtime closed')
        if self.queue.full(): return False
        async with self.mutation:
            inserted,safe=self.store.observe(event)
            if not inserted:return False
            self.queue.put_nowait(safe)
            self.last_activity=time.monotonic()
        if event.kind=='interrupt' and self.inference:self.inference.cancel()
        return True

    async def heartbeat(self):
        # Heartbeat only schedules a stimulus under explicit policy. Usually no inference.
        if self.store.state().paused or not self.profile.autonomy or self.inference or not self.queue.empty(): return False
        if time.monotonic()-self.last_activity<self.profile.idle_seconds:return False
        return await self.submit(Event(viewer='lab-autonomy',text='Chat vắng; tiếp chủ đề còn dang dở hoặc chọn im lặng.',kind='idle'))

    def validate(self,decision,event,revision):
        if decision.action!='speak' and decision.speech: raise ValueError('Non-speech decision contains speech')
        if decision.action=='speak' and (not decision.speech.strip() or redact(decision.speech)!=decision.speech):raise ValueError('Empty/sensitive speech')
        if decision.speech.lstrip().startswith(('{','```')):raise ValueError('Metadata cannot be expression')
        proposal=decision.proposal
        if proposal and (proposal.revision!=revision or proposal.evidence!=event.id):raise Conflict('Invalid proposal evidence/revision')
        return decision

    async def cycle(self,event):
        started=time.monotonic()
        if event.kind in ('join','donation','interrupt'):return
        state=self.store.state()
        if state.paused:return
        if event.kind=='idle' and time.monotonic()-self.last_spoke<self.profile.cooldown:return
        ir=build(self.profile,self.store,event,variant=self.variant);self.last_context=ir
        decision=await self.gateway.reason(compile_messages(ir))
        self.validate(decision,event,state.revision)
        async with self.mutation:
            if self.store.state().revision!=state.revision:raise Conflict('State changed during inference')
            if decision.proposal:
                changes={k:v for k,v in decision.proposal.model_dump().items() if k in ('emotion','intention') and v is not None}
                if changes:self.store.mutate(state.revision,**changes)
            if decision.action!='speak':
                self.store.trace(event.viewer,{'event':event.id,'outcome':decision.action});return
            if decision.speech==self.last_text:
                self.store.trace(event.viewer,{'event':event.id,'outcome':'repeat_suppressed'});return
            utterance=self.store.utterance(event,decision.speech)
        presented='';first_presented=None
        try:
            for offset in range(0,len(decision.speech),32):
                chunk=decision.speech[offset:offset+32]
                # Sink returns only after acknowledging presentation.
                await asyncio.wait_for(self.sink(chunk),timeout=10)
                presented+=chunk
                if first_presented is None:first_presented=time.monotonic()-started
                self.store.db.execute("UPDATE utterances SET presented=?,status='presenting' WHERE id=?",(presented,utterance))
            self.store.db.execute("UPDATE utterances SET status='presented' WHERE id=?",(utterance,))
            self.last_text=decision.speech;self.last_spoke=time.monotonic()
        except BaseException:
            self.store.db.execute("UPDATE utterances SET status='interrupted' WHERE id=?",(utterance,));raise
        finally:
            self.store.trace(event.viewer,{'event':event.id,'outcome':'expression','presented_characters':len(presented),'first_presented_s':first_presented,'inference':self.gateway.last_metrics,'usage':self.gateway.last_usage,'context_included':[i['id'] for i in ir['included']],'context_omitted':ir['omitted']})

    async def worker(self):
        while not self.closed:
            await self.ready.wait()
            event=await self.queue.get()
            if self.store.state().paused:
                self.queue.task_done();self.queue.put_nowait(event)
                continue
            self.active_event=event
            try:
                self.inference=asyncio.create_task(self.cycle(event))
                await self.inference
            except asyncio.CancelledError:
                if self.closed:raise
                self.store.trace(event.viewer,{'event':event.id,'outcome':'cancelled_no_retry'})
            except Exception as exc:
                self.store.trace(event.viewer,{'event':event.id,'outcome':'failed','error_type':type(exc).__name__})
                if self.on_error:self.on_error(type(exc).__name__)
            finally:
                self.inference=None;self.active_event=None;self.queue.task_done()

    async def stop_active(self):
        if self.inference:
            self.inference.cancel()
            await asyncio.gather(self.inference,return_exceptions=True)

    async def forget(self,viewer):
        was_paused=self.store.state().paused
        await self.pause(True)
        async with self.mutation:
            retained=[]
            while not self.queue.empty():
                event=self.queue.get_nowait();self.queue.task_done()
                if event.viewer!=viewer:retained.append(event)
            for event in retained:self.queue.put_nowait(event)
            self.store.forget(viewer);self.last_context=None;self.last_text=''
            state=self.store.state();self.store.mutate(state.revision,paused=was_paused)
            if not was_paused:self.ready.set()

    async def pause(self,paused=True):
        async with self.mutation:
            if paused:self.ready.clear()
            state=self.store.state();self.store.mutate(state.revision,paused=paused)
            if not paused:self.ready.set()
        if paused:await self.stop_active()

    async def close(self):
        self.closed=True;await self.stop_active()
