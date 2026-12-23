"""Run the Nguyệt worker on an accelerated synthetic stream in temporary storage."""
import argparse
import asyncio
from contextlib import asynccontextmanager
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import tracemalloc

from src.budget import Budget
from src.cognitive.contracts import Event
from src.cognitive.gateway import Gateway
from src.cognitive.nguyet import NguyetRuntime, configuration
from src.cognitive.store import Store
from src.providers import Event as ProviderEvent

TOPICS=(
    'Hôm qua tưởng nghỉ được, cuối cùng vẫn thấy trong đầu còn nguyên chuyện công ty.',
    'Cậu bên đội đỏ hay đội xanh? Mình thấy hai bên cãi mà cùng muốn một thứ.',
    'Tối nay có mưa sao băng. Có hôm đợi mãi chẳng thấy gì mà vẫn thấy đáng.',
    'Cái tựa truyện đó nhìn như kinh dị, đọc vào lại là chuyện hai anh em.',
    'Nãy lỡ nói hơi nặng. Giờ mình thấy ngại, mà chưa biết mở lời thế nào.',
    'Nhạc game boss cuối nghe cuốn, nhưng tập chơi thì toàn chạy vòng vòng.',
    'Rồi mình đổi đề tài nha. Dạo này cậu có để ý mấy tiệm bán băng cũ không?',
    'Mình kể tới đây thôi. Để đoạn còn lại bữa khác nói tiếp.',
)


class RehearsalProvider:
    is_mock = True

    def __init__(self):
        self.requests = 0
        self.waiting = asyncio.Event()

    async def stream(self, messages, model, parameters):
        self.requests += 1
        context = json.loads(messages[-1]['content'].split('\n', 1)[1])
        stimulus = json.loads(context[-1]['value'])
        if stimulus['text'] == 'fixture-invalid':
            yield ProviderEvent(text='{"action":"speak","speech":false}')
        elif stimulus['text'] == 'fixture-disconnect':
            yield ProviderEvent(text='{"action":')
            raise OSError('Synthetic disconnection')
        elif stimulus['text'] == 'fixture-interrupt':
            self.waiting.set()
            await asyncio.Event().wait()
        else:
            yield ProviderEvent(text=json.dumps({'action': 'speak', 'speech': f'Lượt số {self.requests}.'}))


async def rehearse(duration, *, real_time=False, interval=30):
    profile, guidance, frame = configuration()
    provider = RehearsalProvider()
    now = 0
    errors = []
    presented = []
    metrics = {'submitted':0,'rejected_backpressure':0,'queue_peak':0,'context_estimate_peak':0,
               'coalesced':0,'reopens':0}
    context_times=[]
    completion_times=[]
    started = time.monotonic()
    cpu_started=time.process_time()
    tracemalloc.start()
    try:
        with TemporaryDirectory(prefix='lunarlive-soak-') as directory:
            database = Path(directory) / 'session.sqlite'
            budget = Budget(':memory:')

            @asynccontextmanager
            async def session():
                store = Store(database,profile,grounded_memory=True)

                async def present(text):
                    event = runtime.active_event
                    presented.append((event.id, event.viewer))
                    metrics['context_estimate_peak'] = max(metrics['context_estimate_peak'],
                                                           runtime.last_context['used'])
                    context_times.append(runtime.last_context['build_seconds'])

                runtime = NguyetRuntime(profile, store, Gateway(provider, budget), present,
                                        pragmatics=guidance, frame=frame, queue_capacity=8,
                                        expression_chunk_size=3000, clock=lambda: now, on_error=errors.append)
                worker = asyncio.create_task(runtime.worker())
                try:
                    yield runtime
                finally:
                    metrics['coalesced']+=runtime.queue.coalesced
                    await runtime.close()
                    await asyncio.wait_for(worker, 5)
                    store.db.close()

            async def submit(runtime, event):
                accepted = await runtime.submit(event)
                metrics['submitted'] += int(accepted)
                metrics['rejected_backpressure'] += int(not accepted)
                metrics['queue_peak'] = max(metrics['queue_peak'], runtime.queue.qsize())
                return accepted

            async def run_interval(runtime, start, end):
                nonlocal now
                for now in range(start,end,interval):
                    if real_time:
                        await asyncio.sleep(max(0, started + now - time.monotonic()))
                    viewer = f'viewer-{now // interval % 6}'
                    event = Event(id=f'turn-{now}', viewer=viewer, at=now,
                                  text=TOPICS[now//interval%len(TOPICS)],private=bool(now//interval%2))
                    sent=time.monotonic()
                    assert await submit(runtime, event)
                    await asyncio.wait_for(runtime.queue.join(), 5)
                    completion_times.append(time.monotonic()-sent)
                    if now % 600 == 0:
                        before = provider.requests
                        assert await submit(runtime, event)
                        await asyncio.wait_for(runtime.queue.join(), 5)
                        assert provider.requests == before

            try:
                segments=max(2,math.ceil(duration/3600))
                middle=(duration//segments//interval)*interval
                async with session() as runtime:
                    for label in ('fixture-invalid', 'fixture-disconnect', 'fixture-interrupt'):
                        assert await submit(runtime, Event(id=label, viewer='fault-viewer', text=label, private=True))
                        if label == 'fixture-interrupt':
                            await asyncio.wait_for(provider.waiting.wait(), 5)
                            await runtime.stop_active()
                        await asyncio.wait_for(runtime.queue.join(), 5)
                    failed=Event(id='fixture-storage',viewer='fault-viewer',text='Tin thử lưu',private=True)
                    runtime.store.db.execute("""CREATE TEMP TRIGGER fail_write BEFORE INSERT ON events
                        WHEN NEW.id='fixture-storage' BEGIN SELECT RAISE(ABORT,'synthetic write fault'); END""")
                    assert await submit(runtime,failed)
                    await asyncio.wait_for(runtime.queue.join(),5)
                    assert not runtime.store.db.execute("SELECT 1 FROM event_receipts WHERE id='fixture-storage'").fetchone()
                    runtime.store.db.execute('DROP TRIGGER fail_write')
                    await runtime.pause()
                    for index in range(12):
                        viewer='flood' if index<8 else f'viewer-{index-8}'
                        accepted=await submit(runtime,Event(id=f'burst-{index}',viewer=viewer,
                                                           text=f'Tin công khai {index}.',at=0))
                        assert accepted==(index<4 or index>=8)
                    assert await submit(runtime,Event(id='burst-repeat',viewer='flood',text='Tin công khai 0.',at=0))
                    await runtime.pause(False)
                    await asyncio.wait_for(runtime.queue.join(), 5)
                    assert [item[0] for item in presented[:8]]==[f'burst-{i}' for i in (*range(4),*range(8,12))]
                    assert await submit(runtime,failed)
                    await asyncio.wait_for(runtime.queue.join(),5)
                    for i in range(24):
                        viewer=f'viewer-{i%6}'
                        fact=f'Mình thích nghe bản nhạc thứ {i}'
                        runtime.store.observe(Event(viewer=viewer,text=fact,private=True))
                        runtime.store.remember_preference(viewer,fact)
                    await run_interval(runtime, 0, middle)
                    previous_revision = runtime.store.state().revision
                first_size = database.stat().st_size
                for part in range(1,segments):
                    async with session() as runtime:
                        metrics['reopens']+=1
                        assert runtime.store.state().revision==previous_revision
                        assert provider.requests==len(presented)+3
                        end=duration if part==segments-1 else middle*(part+1)
                        await run_interval(runtime,middle*part,end)
                        previous_revision=runtime.store.state().revision
                        metrics['final_rows']={table:runtime.store.db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
                                               for table in ('events','utterances','timeline','traces','memories','event_receipts')}
                        assert metrics['final_rows']['utterances']<=200 and metrics['final_rows']['traces']<=100
                        assert metrics['final_rows']['memories']==24
                if real_time:
                    await asyncio.sleep(max(0,started+duration-time.monotonic()))
                metrics['database_bytes_at_restart'] = first_size
                metrics['database_bytes_at_exit'] = database.stat().st_size
                metrics['mock_reservations'] = budget.report()['requests']
            finally:
                budget.db.close()
        assert errors == ['ValidationError','OSError','IntegrityError']
        assert len({event_id for event_id, _ in presented}) == len(presented)
        assert metrics['mock_reservations'] == 0
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    def p95(values):
        return round(1000*sorted(values)[math.ceil(len(values)*.95)-1],2)

    return {**metrics, 'status': 'VERIFIED',
            'clock': 'real-time synthetic arrivals' if real_time else 'accelerated synthetic arrivals',
            'simulated_seconds': duration, 'mock_requests': provider.requests, 'presented': len(presented),
            'faults': errors + ['cancelled_no_retry'], 'restart_verified': True, 'python_allocations_peak_bytes': peak,
            'local_context_p95_ms':p95(context_times),'local_completion_p95_ms':p95(completion_times),
            'local_cpu_seconds':round(time.process_time()-cpu_started,2),
            'local_elapsed_seconds': round(time.monotonic() - started, 2)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--duration', type=int, default=7200)
    parser.add_argument('--real-time', action='store_true', help='Pace synthetic arrivals by the wall clock')
    parser.add_argument('--interval',type=int,default=30,help='Seconds between synthetic audience messages')
    args = parser.parse_args()
    if args.duration<60 or not 1<=args.interval<=args.duration//2:
        parser.error('--duration requires 60 seconds and --interval must fit at least two arrivals')
    print(json.dumps(asyncio.run(rehearse(args.duration,real_time=args.real_time,interval=args.interval)),indent=2))


if __name__ == '__main__':
    main()
