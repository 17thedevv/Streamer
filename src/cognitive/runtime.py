import asyncio
from contextlib import asynccontextmanager
import sqlite3
import time
from .contracts import Decision, Event, redact
from .context import build, compile_messages
from .store import Conflict

class Runtime:
    queue_type=asyncio.Queue

    def __init__(self,profile,store,gateway,sink,queue_capacity=32,variant='D',on_error=None,expression_chunk_size=32,culture=None,cultural_budget=200,cultural_creative=False,cultural_communities=(),cultural_topics=(),pragmatics=None,frame=None,clock=None,segment_speech=None,expression_timeout=10,retrieval=None):
        self.profile,self.store,self.gateway,self.sink=profile,store,gateway,sink
        self.queue=self.queue_type(maxsize=queue_capacity)
        self.clock=time.monotonic if clock is None else clock
        self.inference=None;self.closed=False;self.last_spoke=float('-inf');self.last_activity=self.clock()
        self.last_context=None;self.last_text='';self.active_event=None
        self.variant=variant
        self.on_error=on_error
        self.participant=None
        self.expression_chunk_size=expression_chunk_size
        self.segment_speech=segment_speech
        self.expression_timeout=expression_timeout
        self.idle_epoch=-1
        self.viewer_epoch=0
        self.culture=culture;self.cultural_budget=cultural_budget;self.cultural_creative=cultural_creative
        self.retrieval=retrieval
        self.cultural_communities=cultural_communities;self.cultural_topics=cultural_topics
        self.pragmatics=pragmatics;self.frame=frame
        self.mutation=asyncio.Lock()
        self.controls=asyncio.Lock()
        self.ready=asyncio.Event()
        self.available=asyncio.Event()
        if not store.state().paused:self.ready.set()

    def enqueue(self,event):
        self.queue.put_nowait(event)
        self.available.set()

    async def submit(self,event):
        # Receivable during inference; queue overflow rejects without partially journaling.
        async with self.mutation:
            if self.closed: raise RuntimeError('Runtime closed')
            if self.queue.full(): return False
            inserted,safe=self.store.observe(event)
            if not inserted:return False
            self.enqueue(safe)
            if safe.origin=='viewer' and safe.kind=='message':
                self.participant=safe;self.viewer_epoch+=1
            self.last_activity=self.clock()
        if event.kind=='interrupt':self.cancel_active()
        return True

    async def heartbeat(self):
        # Heartbeat only schedules a stimulus under explicit policy. Usually no inference.
        if self.closed or self.store.state().paused or not self.profile.autonomy or self.inference or not self.queue.empty(): return False
        if self.idle_epoch==self.viewer_epoch:return False
        if self.clock()-self.last_activity<self.profile.idle_seconds:return False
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
        if event.kind=='idle' and self.clock()-self.last_spoke<self.profile.cooldown:return
        context_started=time.monotonic()
        cultural=[];retrieval=[];scope='';culture_scope=None
        if self.culture and self.cultural_budget and (self.retrieval is None or self.retrieval.mode!='off'):
            import hashlib,re
            scope=hashlib.sha256((event.viewer+'|'+event.thread+'|'+str(event.private)).encode()).hexdigest()
            context=' '.join(t['text'] for t in self.store.conversation(event.viewer,event.thread,not event.private) if t['role']=='viewer' and t['speaker']==event.viewer and t['event']!=event.id)[-2000:]
            culture_scope=dict(query=event.text,context=context,communities=self.cultural_communities,
                               topics=self.cultural_topics)
            result=self.culture.search(event.text,context=context,communities=self.cultural_communities,topics=self.cultural_topics)
            cultural=self.culture.snippets(result);retrieval.append(result)
            from src.culture.schema import normalize
            serious=state.emotion=='trầm lắng' or bool(re.search(r'\b(buon|khoc|met|tang|dau kho)\b',normalize(event.text,True)))
            if not cultural and self.cultural_creative:
                result=self.culture.creative(topics=[*self.cultural_topics,state.topic,event.text],interests=self.profile.interests,intention=state.intention,communities=self.cultural_communities,serious=serious,scope=scope)
                cultural=self.culture.snippets(result);retrieval.append(result)
        recalled=None
        character=()
        if self.retrieval is not None:
            reactive=next((r for r in retrieval if r['mode']=='reactive'),{'hits':[],'decisions':[]})
            lexical_culture={hit['id'] for hit in reactive['hits']}
            result=await self.retrieval.retrieve(
                event,culture_ids=[hit['id'] for hit in reactive['hits']],
                culture_excluded={item['id'] for item in reactive['decisions']
                                  if item['id'] not in lexical_culture},
                culture_scope=culture_scope,
            )
            if self.store.state().revision!=state.revision:
                raise Conflict('state_changed_during_retrieval')
            recalled,character=result.memories,result.character
            if result.culture is not None:
                cultural=self.culture.snippets({'hits':[{'record':r} for r in result.culture],
                                                'decisions':[],'mode':'reactive'}) if self.culture else []
        ir=build(self.profile,self.store,event,variant=self.variant,estimator=self.gateway.estimator,
                 cultural=cultural,cultural_budget=self.cultural_budget,pragmatics=self.pragmatics,frame=self.frame,
                 retrieved_memories=recalled,character_knowledge=character)
        self.last_context=ir
        if self.retrieval is not None:
            ir['retrieval']=dict(self.retrieval.last)
        ir['build_seconds']=time.monotonic()-context_started
        ir['cultural_retrieval']=[{'mode':r['mode'],'hits':[{k:h[k] for k in ('id','matched_alias','match','score')} for h in r['hits']],'decisions':r['decisions']} for r in retrieval]
        if event.kind=='idle':
            active=self.participant
            if (active is None or self.queue.qsize()
                    or (event.viewer,event.thread,event.private)!=(active.viewer,active.thread,active.private)):
                return
        decision=await self.gateway.reason(compile_messages(ir),metadata={'trigger':event.kind,'origin':event.origin,'purpose':'idle_continuation' if event.kind=='idle' else 'conversation','variant':self.variant,'expected_revision':state.revision,'context_selected':len(ir['included']),'context_omitted':len(ir['omitted'])})
        self.gateway.annotate(cultural_items=sum(i['layer']=='cultural_knowledge' for i in ir['included']),cultural_estimated_tokens=ir['cultural_used_tokens'])
        if self.culture:self.culture.expose([i['id'].removeprefix('culture:') for i in ir['included'] if i['layer']=='cultural_knowledge'],scope)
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
            chunks=(self.segment_speech(decision.speech) if self.segment_speech else
                    (decision.speech[offset:offset+self.expression_chunk_size]
                     for offset in range(0,len(decision.speech),self.expression_chunk_size)))
            for chunk in chunks:
                # Sink returns only after acknowledging presentation.
                async with asyncio.timeout(self.expression_timeout):
                    await self.sink(chunk)
                presented+=chunk
                if first_presented is None:first_presented=time.monotonic()-started
                self.store.acknowledge(utterance,presented,'presenting')
            self.store.acknowledge(utterance,presented,'presented')
            self.last_text=decision.speech;self.last_spoke=self.clock()
        except BaseException:
            try:
                self.store.acknowledge(utterance,presented,'interrupted')
            except sqlite3.Error:
                # A failed write leaves a recoverable generating/presenting row.
                # Preserve the original error and never replay uncertain delivery.
                pass
            raise
        finally:
            self.gateway.annotate(runtime_outcome='presented' if presented==decision.speech else 'interrupted_expression',presented_characters=len(presented),first_presented_s=first_presented,complete_response_s=time.monotonic()-started)
            self.store.trace(event.viewer,{'event':event.id,'outcome':'expression','presented_characters':len(presented),'first_presented_s':first_presented,'complete_response_s':time.monotonic()-started,'inference':self.gateway.last_metrics,'usage':self.gateway.last_usage,'context_included':[i['id'] for i in ir['included']],'context_omitted':ir['omitted']})

    async def worker(self):
        while not self.closed:
            await self.ready.wait()
            await self.available.wait()
            if self.closed:return
            if not self.ready.is_set():
                continue
            if self.queue.empty():
                self.available.clear()
                continue
            event=self.queue.get_nowait()
            if self.queue.empty():self.available.clear()
            self.active_event=event
            try:
                self.inference=asyncio.create_task(self.cycle(event))
                await self.inference
            except asyncio.CancelledError:
                self.gateway.annotate(runtime_outcome='cancelled_no_retry')
                if self.closed:raise
                self.trace_failure(event, 'cancelled_no_retry')
            except Exception as exc:
                code=exc.code if isinstance(exc,Conflict) else type(exc).__name__
                self.gateway.last_decision=None
                self.gateway.annotate(runtime_outcome='failed',failure_code=code)
                self.trace_failure(event, 'failed', code=code, error_type=type(exc).__name__)
                if self.on_error:self.on_error(code)
            finally:
                self.inference=None;self.active_event=None;self.queue.task_done()

    def trace_failure(self,event,outcome,**details):
        try:
            self.store.trace(event.viewer,{'event':event.id,'outcome':outcome,'inference':self.gateway.last_metrics,
                                          'usage':self.gateway.last_usage,**details})
        except sqlite3.Error:
            # A failed trace cannot kill the worker or prevent queue accounting.
            pass

    async def stop_active(self):
        task=self.inference
        if task is not None:
            self.cancel_active()
            await asyncio.gather(task,return_exceptions=True)

    def cancel_active(self):
        if self.inference and not self.inference.done() and not self.inference.cancelling():
            self.inference.cancel()

    async def forget(self,viewer):
        async with self.memory_change():
            tainted=self.store.forget(viewer)
            retained=[]
            while not self.queue.empty():
                event=self.queue.get_nowait();self.queue.task_done()
                if event.viewer!=viewer:retained.append(event)
            self.available.clear()
            for event in retained:
                if event.id not in tainted:self.enqueue(event)
            self.invalidate_context()

    async def correct_preference(self,viewer,identity,fact):
        async with self.memory_change():
            self.store.correct_preference(viewer,identity,fact)
            self.invalidate_context()

    def invalidate_context(self):
        self.last_context=None;self.last_text='';self.participant=None
        self.gateway.last_decision=None
        if self.culture:self.culture.clear()

    @asynccontextmanager
    async def memory_change(self):
        async with self.controls:
            was_paused=self.store.state().paused
            await self.set_pause(True)
            try:
                async with self.mutation:
                    yield
            finally:
                await self.set_pause(was_paused)

    async def pause(self,paused=True):
        async with self.controls:
            await self.set_pause(paused)

    async def set_pause(self,paused):
        async with self.mutation:
            state=self.store.state()
            if state.paused!=paused:self.store.mutate(state.revision,paused=paused)
            if paused:self.ready.clear()
            else:self.ready.set()
        if paused:await self.stop_active()

    async def close(self):
        self.closed=True
        self.ready.set()
        self.available.set()
        await self.stop_active()
