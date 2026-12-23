"""Run the Nguyệt worker on an accelerated synthetic stream in temporary storage."""
import argparse
import asyncio
from contextlib import asynccontextmanager
import json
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


async def rehearse(duration, *, real_time=False):
    profile, guidance, frame = configuration()
    provider = RehearsalProvider()
    now = 0
    errors = []
    presented = []
    metrics = {'submitted': 0, 'rejected_queue_full': 0, 'queue_peak': 0, 'context_estimate_peak': 0}
    started = time.monotonic()
    tracemalloc.start()
    try:
        with TemporaryDirectory(prefix='lunarlive-soak-') as directory:
            database = Path(directory) / 'session.sqlite'
            budget = Budget(':memory:')

            @asynccontextmanager
            async def session():
                store = Store(database, profile)

                async def present(text):
                    event = runtime.active_event
                    presented.append((event.id, event.viewer))
                    metrics['context_estimate_peak'] = max(metrics['context_estimate_peak'],
                                                           runtime.last_context['used'])

                runtime = NguyetRuntime(profile, store, Gateway(provider, budget), present,
                                        pragmatics=guidance, frame=frame, queue_capacity=8,
                                        expression_chunk_size=3000, clock=lambda: now, on_error=errors.append)
                worker = asyncio.create_task(runtime.worker())
                try:
                    yield runtime
                finally:
                    await runtime.close()
                    await asyncio.wait_for(worker, 5)
                    store.db.close()

            async def submit(runtime, event):
                accepted = await runtime.submit(event)
                metrics['submitted'] += int(accepted)
                metrics['rejected_queue_full'] += int(not accepted)
                metrics['queue_peak'] = max(metrics['queue_peak'], runtime.queue.qsize())
                return accepted

            async def run_interval(runtime, start, end):
                nonlocal now
                for now in range(start, end, 30):
                    if real_time:
                        await asyncio.sleep(max(0, started + now - time.monotonic()))
                    viewer = f'viewer-{now // 30 % 6}'
                    event = Event(id=f'turn-{now}', viewer=viewer, at=now,
                                  text=f'Chủ đề hôm nay ở lượt {now}.', private=bool(now % 60))
                    assert await submit(runtime, event)
                    await asyncio.wait_for(runtime.queue.join(), 5)
                    if now % 600 == 0:
                        before = provider.requests
                        assert await submit(runtime, event)
                        await asyncio.wait_for(runtime.queue.join(), 5)
                        assert provider.requests == before

            try:
                middle = max(30, duration // 60 * 30)
                async with session() as runtime:
                    for label in ('fixture-invalid', 'fixture-disconnect', 'fixture-interrupt'):
                        assert await submit(runtime, Event(id=label, viewer='fault-viewer', text=label, private=True))
                        if label == 'fixture-interrupt':
                            await asyncio.wait_for(provider.waiting.wait(), 5)
                            await runtime.stop_active()
                        await asyncio.wait_for(runtime.queue.join(), 5)
                    await runtime.pause()
                    for index in range(12):
                        accepted = await submit(runtime, Event(id=f'burst-{index}', viewer=f'viewer-{index % 6}',
                                                               text='Tin cùng chủ đề.', at=0))
                        assert accepted == (index < 8)
                    await runtime.pause(False)
                    await asyncio.wait_for(runtime.queue.join(), 5)
                    assert [item[0] for item in presented[:8]] == [f'burst-{i}' for i in range(8)]
                    await run_interval(runtime, 0, middle)
                    previous_revision = runtime.store.state().revision
                first_size = database.stat().st_size
                async with session() as runtime:
                    assert runtime.store.state().revision == previous_revision
                    assert provider.requests == len(presented) + 3
                    await run_interval(runtime, middle, duration)
                    if real_time:
                        await asyncio.sleep(max(0, started + duration - time.monotonic()))
                    metrics['final_rows'] = {table: runtime.store.db.execute(
                        f'SELECT count(*) FROM {table}').fetchone()[0]
                        for table in ('events', 'utterances', 'timeline', 'traces')}
                    assert metrics['final_rows']['utterances'] <= 200
                    assert metrics['final_rows']['traces'] <= 100
                metrics['database_bytes_at_restart'] = first_size
                metrics['database_bytes_at_exit'] = database.stat().st_size
                metrics['mock_reservations'] = budget.report()['requests']
            finally:
                budget.db.close()
        assert errors == ['ValidationError', 'OSError']
        assert len({event_id for event_id, _ in presented}) == len(presented)
        assert metrics['mock_reservations'] == 0
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return {**metrics, 'status': 'VERIFIED',
            'clock': 'real-time synthetic arrivals' if real_time else 'accelerated synthetic arrivals',
            'simulated_seconds': duration, 'mock_requests': provider.requests, 'presented': len(presented),
            'faults': errors + ['cancelled_no_retry'], 'restart_verified': True, 'python_allocations_peak_bytes': peak,
            'local_elapsed_seconds': round(time.monotonic() - started, 2)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--duration', type=int, default=7200)
    parser.add_argument('--real-time', action='store_true', help='Pace synthetic arrivals by the wall clock')
    args = parser.parse_args()
    if args.duration < 60:
        parser.error('--duration must be at least 60 seconds')
    print(json.dumps(asyncio.run(rehearse(args.duration, real_time=args.real_time)), indent=2))


if __name__ == '__main__':
    main()
