"""Measure CPU E5 and the real retrieval path, plus synthetic exact index scale."""
import argparse
import asyncio
from contextlib import closing
import json
from pathlib import Path
import platform
import sqlite3
from statistics import median, quantiles
from tempfile import TemporaryDirectory
import time

import numpy as np
import onnxruntime as ort
import psutil
import tokenizers

from scripts.evaluate_rag import admit
from src.cognitive.context import build, compile_messages
from src.cognitive.contracts import Event
from src.cognitive.estimation import OfflineEstimator
from src.cognitive.nguyet import configuration
from src.cognitive.store import Store
from src.retrieval.embedding import DEFAULT_DIRECTORY, E5Embedding
from src.retrieval.index import VectorIndex, chunks, similarities
from src.retrieval.search import rank
from src.retrieval.service import DOCUMENT_BATCH, LocalRetrieval
from src.retrieval.sources import Record, memory_records

SIZES = (100, 1_000, 10_000, 50_000, 100_000)


def ms(start):
    return (time.perf_counter() - start) * 1000


def report(values):
    percentiles = quantiles(values, n=100, method='inclusive')
    result = {'n': len(values), 'median_ms': round(median(values), 3), 'p95_ms': round(percentiles[94], 3)}
    if len(values) >= 100:
        result['p99_ms'] = round(percentiles[98], 3)
    return result


def sample(operation, n):
    values = []
    for _ in range(n):
        started = time.perf_counter()
        operation()
        values.append(ms(started))
    return report(values)


def compiler_replay(profile, guidance, frame):
    # Subclassing forces the full serializer while using identical estimates.
    class FullSerializer(OfflineEstimator):
        pass

    store = Store(':memory:', profile)
    with closing(store.db):
        for number in range(80):
            store.observe(Event(viewer='an', text=f'Hôm nay mình xem bản đồ ga tàu lần {number}.', at=number + 1))
        event = Event(viewer='an', text='Chuyến tàu khuya mấy giờ chạy?', at=81)

        def compile_context(estimator):
            return build(profile, store, event, estimator=estimator, pragmatics=guidance, frame=frame)

        full, additive = FullSerializer(), OfflineEstimator()
        left, right = compile_context(full), compile_context(additive)
        assert left['included'] == right['included'] and left['used'] == right['used']
        return {'input_turns': 80, 'selected_items': len(right['included']), 'estimated_tokens': right['used'],
                'additive': sample(lambda: compile_context(additive), 30),
                'full_serializer': sample(lambda: compile_context(full), 30)}


def scale(path, profile, size):
    rng = np.random.default_rng(42)
    records = [Record('memory', f'row-{i}', f'event-{i}', '', 'synthetic-v1', None) for i in range(size)]
    query = rng.normal(size=384).astype('<f4')
    query /= np.linalg.norm(query)
    store = Store(path, profile)
    with closing(store.db):
        started = time.perf_counter()
        index = VectorIndex(store.db)
        with store.transaction():
            for batch in chunks(records, 1000):
                values = rng.normal(size=(len(batch), 384)).astype('<f4')
                values /= np.linalg.norm(values, axis=1)[:, None]
                if batch[0] is records[0]:
                    values[0] = query
                index.put(batch, 'synthetic', {r.key: v.tobytes() for r, v in zip(batch, values)})
        build_ms = ms(started)
        indexed = index.count()
        page_bytes = store.db.execute('PRAGMA page_count').fetchone()[0] * store.db.execute('PRAGMA page_size').fetchone()[0]
    started = time.perf_counter()
    store = Store(path, profile)
    with closing(store.db):
        index = VectorIndex(store.db)
        reopen_ms = ms(started)

        def search():
            scores = similarities(query, index.fetch(records, 'synthetic'), 384)
            assert max(scores, key=scores.get) == records[0].key

        combined = sample(search, 12)
        started = time.perf_counter()
        with store.transaction():
            index.delete([records[0].key])
            index.put(records[:1], 'synthetic', {records[0].key: query.tobytes()})
        mutate_ms = ms(started)
    return {'records': indexed, 'bytes': page_bytes, 'insert_ms': round(build_ms, 2),
            'reopen_ms': round(reopen_ms, 2), 'delete_and_insert_ms': round(mutate_ms, 2),
            'load_and_exact_cosine': combined}


async def warm_path(model, directory, profile, guidance, frame):
    store = Store(directory / 'real.sqlite', profile, grounded_memory=True)
    with closing(store.db):
        docs = [f'Mình thích xem đội bóng giải Anh mùa {year} rồi đọc bình luận chiến thuật.'
                for year in range(1940, 2019)] + ['Mình thích trà hoa sen ướp lạnh mỗi chiều.']
        for i, fact in enumerate(docs):
            admit(store, f'item-{i}', fact, at=i + 1)
        event = Event(viewer='an', text='Mùi trà hoa sen hôm qua gợi mình nhớ mùa hè.', private=True, at=3600)
        store.observe(event)
        engine = LocalRetrieval(store, profile, None, 'hybrid', provider=model)
        started = time.perf_counter()
        await engine.rebuild(event)
        rebuilt = ms(started)
        records = memory_records(store, event)
        vectors = engine.index.fetch(records, model.fingerprint)
        vector = model.encode([event.text], query=True)[0]
        scores = similarities(vector, vectors, model.dimension)
        grounded = [('memory', row.id) for row in store.retrieve('an', event.text, False)]

        def compile_context(memories=None):
            return compile_messages(build(profile, store, event, pragmatics=guidance, frame=frame,
                                          retrieved_memories=memories))

        timings = {
            'lexical': sample(lambda: store.retrieve('an', event.text, False), 120),
            'sqlite_fetch': sample(lambda: engine.index.fetch(records, model.fingerprint), 120),
            'exact_cosine': sample(lambda: similarities(vector, vectors, model.dimension), 120),
            'fusion': sample(lambda: rank('memory', event.text, grounded, scores, 'hybrid'), 120),
            'grounded_context_compile': sample(compile_context, 120),
        }
        elapsed, compilation, total = [], [], []
        cpu = time.process_time()
        wall = time.perf_counter()
        for _ in range(120):
            started = time.perf_counter()
            result = await engine.retrieve(event)
            split = time.perf_counter()
            assert engine.last['status'] == 'ready' and any(row.id == 'item-79' for row in result.memories)
            compile_context(result.memories)
            elapsed.append((split - started) * 1000)
            compilation.append(ms(split))
            total.append(ms(started))
        elapsed_cpu = 100 * (time.process_time() - cpu) / (time.perf_counter() - wall)
        stable_memories = result.memories
        # Run the same compiler with a real batch on the single encoder worker.
        # Each pair finishes before the next starts.
        contended = []
        for _ in range(30):
            pending = asyncio.create_task(asyncio.to_thread(model.encode, docs[:16], query=False))
            await asyncio.sleep(0)
            started = time.perf_counter()
            compile_context(stable_memories)
            contended.append(ms(started))
            await pending
        return {'memory_records': len(records), 'rebuild_ms': round(rebuilt, 2),
                'process_cpu_pct_one_core_100': round(elapsed_cpu, 1),
                **timings, 'retrieval': report(elapsed), 'compile_after_retrieval': report(compilation),
                'compile_with_encoder_batch': report(contended),
                'retrieval_and_compile': report(total)}


def benchmark(directory, model_dir):
    profile, guidance, frame = configuration()
    process = psutil.Process()
    before = process.memory_info().rss
    started = time.perf_counter()
    model = E5Embedding(model_dir)
    cold_ms = ms(started)
    doc = 'Mình muốn trồng một chậu hương thảo ngoài ban công.'
    resident = process.memory_info().rss
    model.encode([doc], query=True)
    stats = {
        'system': platform.platform(), 'logical_cpu_count': psutil.cpu_count(), 'sqlite': sqlite3.sqlite_version,
        'onnxruntime': ort.__version__, 'tokenizers': tokenizers.__version__, 'numpy': np.__version__,
        'available_providers': ort.get_available_providers(), 'device': model.device, 'onnx_threads': 2,
        'model_files_bytes': sum(p.stat().st_size for p in model_dir.iterdir() if p.is_file()),
        'model_cold_ms': round(cold_ms, 3), 'rss_before_model_bytes': before, 'rss_after_model_bytes': resident,
        'query_batch_1': sample(lambda: model.encode(['Ban công nhà mình trồng cây gì?'], query=True), 120),
        'document_batch_1': sample(lambda: model.encode([doc], query=False), 100),
        'document_batch_16': sample(lambda: model.encode([doc] * DOCUMENT_BATCH, query=False), 36),
        'real_path': asyncio.run(warm_path(model, directory, profile, guidance, frame)),
    }
    memory = process.memory_info()
    stats['rss_after_real_path_bytes'] = memory.rss
    stats['peak_working_set_after_real_path_bytes'] = getattr(memory, 'peak_wset', None)
    stats['compiler_replay'] = compiler_replay(profile, guidance, frame)
    stats['synthetic_scale'] = [scale(directory / f'scale-{size}.sqlite', profile, size) for size in SIZES]
    memory = process.memory_info()
    stats['peak_working_set_after_scale_bytes'] = getattr(memory, 'peak_wset', None)
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', type=Path, default=DEFAULT_DIRECTORY)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(prefix='lunarlive-rag-bench-') as directory:
        result = json.dumps(benchmark(Path(directory), args.model_dir), indent=2) + '\n'
    if args.output:
        args.output.write_text(result, encoding='utf-8')
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
