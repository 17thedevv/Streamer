import asyncio
import time
from .contracts import Decision, Event, redact
from .context import build, compile_messages
from .store import Conflict

class Runtime:
    def __init__(self,profile,store,gateway,sink,queue_capacity=32,variant='D',on_error=None,expression_chunk_size=32):
        self.profile,self.store,self.gateway,self.sink=profile,store,gateway,sink
        self.queue=asyncio.Queue(maxsize=queue_capacity)
        self.inference=None;self.closed=False;self.last_spoke=0.;self.last_activity=time.monotonic()
        self.last_context=None;self.last_text='';self.active_event=None
        self.variant=variant
        self.on_error=on_error
        self.participant=None
        self.expression_chunk_size=expression_chunk_size
        self.idle_epoch=-1
        self.viewer_epoch=0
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
            if safe.origin=='viewer' and safe.kind=='message':
                self.participant=safe;self.viewer_epoch+=1
            self.last_activity=time.monotonic()
        if event.kind=='interrupt' and self.inference:self.inference.cancel()
        return True

    async def heartbeat(self):
        # Heartbeat only schedules a stimulus under explicit policy. Usually no inference.
        if self.store.state().paused or not self.profile.autonomy or self.inference or not self.queue.empty(): return False
        if self.idle_epoch==self.viewer_epoch:return False
        if time.monotonic()-self.last_activity<self.profile.idle_seconds:return False
        active=self.participant
        if active is None:return False
        self.idle_epoch=self.viewer_epoch
        return await self.submit(Event(viewer=active.viewer if active else 'lab-autonomy',thread=active.thread if active else 'main',private=active.private if active else True,origin='internal',text='Chat vắng; tiếp chủ đề còn dang dở hoặc chọn im lặng.',kind='idle'))

    def validate(self,decision,event,revision):
        decision=Decision.model_validate(decision.model_dump())
        if decision.action!='speak' and decision.speech: raise ValueError('Non-speech decision contains speech')
        if decision.action=='speak' and (not decision.speech.strip() or redact(decision.speech)!=decision.speech):raise ValueError('Empty/sensitive speech')
        if decision.speech.lstrip().startswith(('{','```')):raise ValueError('Metadata cannot be expression')
        proposal=decision.proposal
        if proposal and (proposal.revision!=revision or proposal.evidence!=event.id):raise Conflict('proposal_binding_mismatch',expected_revision=revision,proposed_revision=proposal.revision,evidence_matches=proposal.evidence==event.id)
        return decision

    async def cycle(self,event):
        started=time.monotonic()
        # A pre-dispatch context failure belongs to this event, never to the
        # preceding request's durable audit or usage metrics.
        self.gateway.request_id=None
        self.gateway.last_usage={};self.gateway.last_metrics={};self.gateway.last_decision=None
        if event.kind in ('join','donation','interrupt'):return
        state=self.store.state()
        if state.paused:return
        if event.kind=='idle' and time.monotonic()-self.last_spoke<self.profile.cooldown:return
        ir=build(self.profile,self.store,event,variant=self.variant,estimator=self.gateway.estimator);self.last_context=ir
        if event.kind=='idle' and (self.participant is None or event.viewer!=self.participant.viewer or not self.queue.empty()):return
        decision=await self.gateway.reason(compile_messages(ir),metadata={'trigger':event.kind,'origin':event.origin,'purpose':'idle_continuation' if event.kind=='idle' else 'conversation','variant':self.variant,'expected_revision':state.revision,'context_selected':len(ir['included']),'context_omitted':len(ir['omitted'])})
        try:decision=self.validate(decision,event,state.revision)
        except Conflict as exc:
            # Optional model metadata is not authority. Reject it, without rebinding
            # or issuing another paid request; valid dialogue can still be delivered.
            self.gateway.annotate(validation_code=exc.code,**exc.details)
            self.store.trace(event.viewer,{'event':event.id,'outcome':'proposal_rejected','code':exc.code,**exc.details})
            decision=self.validate(decision.model_copy(update={'proposal':None}),event,state.revision)
        async with self.mutation:
            if self.store.state().revision!=state.revision:
                self.gateway.annotate(validation_code='state_changed_during_inference',expected_revision=state.revision,current_revision=self.store.state().revision)
                raise Conflict('state_changed_during_inference')
            sources={source for item in ir['included'] for source in item.get('sources',[])}
            repeated=decision.speech==self.last_text
            utterance=self.store.commit_decision(event,decision,state.revision,sources,suppress=repeated)
            self.gateway.annotate(action=decision.action,runtime_outcome='repeat_suppressed' if repeated and decision.action=='speak' else decision.action)
            if decision.action!='speak':
                self.store.trace(event.viewer,{'event':event.id,'outcome':decision.action,'inference':self.gateway.last_metrics,'usage':self.gateway.last_usage,'complete_response_s':time.monotonic()-started,'first_presented_s':None,'context_included':[i['id'] for i in ir['included']],'memory_proposals':len(decision.memory_proposals)});return
            if repeated:
                self.store.trace(event.viewer,{'event':event.id,'outcome':'repeat_suppressed'});return
        presented='';first_presented=None
        try:
            for offset in range(0,len(decision.speech),self.expression_chunk_size):
                chunk=decision.speech[offset:offset+self.expression_chunk_size]
                # Sink returns only after acknowledging presentation.
                await asyncio.wait_for(self.sink(chunk),timeout=10)
                presented+=chunk
                if first_presented is None:first_presented=time.monotonic()-started
                self.store.acknowledge(utterance,presented,'presenting')
            self.store.acknowledge(utterance,presented,'presented')
            self.last_text=decision.speech;self.last_spoke=time.monotonic()
        except BaseException:
            self.store.acknowledge(utterance,presented,'interrupted');raise
        finally:
            self.gateway.annotate(runtime_outcome='presented' if presented==decision.speech else 'interrupted_expression',presented_characters=len(presented),first_presented_s=first_presented,complete_response_s=time.monotonic()-started)
            self.store.trace(event.viewer,{'event':event.id,'outcome':'expression','presented_characters':len(presented),'first_presented_s':first_presented,'complete_response_s':time.monotonic()-started,'inference':self.gateway.last_metrics,'usage':self.gateway.last_usage,'context_included':[i['id'] for i in ir['included']],'context_omitted':ir['omitted']})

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
                self.gateway.annotate(runtime_outcome='cancelled_no_retry')
                if self.closed:raise
                self.store.trace(event.viewer,{'event':event.id,'outcome':'cancelled_no_retry','inference':self.gateway.last_metrics,'usage':self.gateway.last_usage})
            except Exception as exc:
                code=exc.code if isinstance(exc,Conflict) else type(exc).__name__
                self.gateway.annotate(runtime_outcome='failed',failure_code=code)
                self.store.trace(event.viewer,{'event':event.id,'outcome':'failed','error_type':type(exc).__name__,'code':code,'inference':self.gateway.last_metrics,'usage':self.gateway.last_usage})
                if self.on_error:self.on_error(code)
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
            tainted=self.store.forget(viewer);self.last_context=None;self.last_text=''
            self.gateway.last_decision=None
            for event in retained:
                if event.id not in tainted:self.queue.put_nowait(event)
            self.participant=None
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
