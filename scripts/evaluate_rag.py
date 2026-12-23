"""Evaluate local Vietnamese retrieval arms and seal a separately authored test set."""
import argparse
from collections import defaultdict
from contextlib import closing
from datetime import date
from hashlib import sha256
import json
from math import log2
from pathlib import Path
import sqlite3
from statistics import mean, median, quantiles
import time

from scripts.evaluate_deep_memory import FACTS, seed
from src.cognitive.context import build
from src.cognitive.contracts import Event, Memory
from src.cognitive.memory import meaningful_words
from src.cognitive.nguyet import configuration
from src.cognitive.store import Store
from src.culture import CultureEngine
from src.retrieval.embedding import DEFAULT_DIRECTORY, E5Embedding
from src.retrieval.index import checked_matrix, chunks, similarities
from src.retrieval.search import rank
from src.retrieval.sources import CULTURE_QUERY, build_query, culture_records, memory_records, recent_cue


ROOT = Path(__file__).resolve().parents[1]
DEVELOPMENT = ROOT / 'benchmarks/retrieval/development-v1.json'
INDEPENDENT = ROOT / 'benchmarks/retrieval/independent-v1.json'
LEGACY = ROOT / 'benchmarks/development/nguyet-memory.json'
CULTURE = ROOT / 'benchmarks/retrieval/culture-v1.json'


def digest(path):
    return sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def seal():
    files = [DEVELOPMENT, INDEPENDENT, LEGACY, CULTURE, Path(__file__),
             ROOT / 'scripts/evaluate_deep_memory.py',
             *sorted((ROOT / 'src/retrieval').glob('*.py')),
             *sorted((ROOT / 'knowledge/culture').rglob('*.json*')),
             *sorted((ROOT / 'src/culture').glob('*.py')),
             ROOT / 'knowledge/character/nguyet.json',
             *[ROOT / f'src/cognitive/{name}.py' for name in
               ('store', 'context', 'memory', 'estimation', 'contracts', 'nguyet', 'runtime')],
             ROOT / 'configs/cognitive/nguyet.yaml', ROOT / 'configs/pragmatics/enhanced.yaml']
    return {'model': E5Embedding.fingerprint,
            'sources': {path.relative_to(ROOT).as_posix(): digest(path) for path in files}}


def inputs(split):
    if split == 'independent':
        packet = json.loads(INDEPENDENT.read_text(encoding='utf-8'))
        for identity, category, query, expected, *hint in packet['cases']:
            yield packet, identity, category, query, hint[0] if hint else '', expected, 'private'
        return
    for identity, query, hint, expected, *mode in json.loads(LEGACY.read_text(encoding='utf-8'))['cases']:
        yield None, identity, identity.rsplit('-', 1)[0], query, hint, expected, mode[0] if mode else 'private'
    packet = json.loads(DEVELOPMENT.read_text(encoding='utf-8'))
    for identity, category, query, expected, *options in packet['cases']:
        yield packet, identity, category, query, options[0] if options else '', expected, (
            options[1] if len(options) > 1 else 'private'
        )


def admit(store, identity, fact, *, viewer='an', public=False, at=1):
    evidence = Event(id=f'event-{identity}', viewer=viewer, text=fact, private=not public, at=at)
    store.observe(evidence)
    store.admit(Memory(id=identity, viewer=viewer, kind='semantic', fact=fact, evidence=evidence.id,
                       provenance='viewer_claim', confidence=.95, consent=True,
                       visibility='public' if public else 'private', at=at))


def situation(store, packet, query, hint, mode):
    if packet is None:
        seed(store)
    else:
        for identity, fact in packet['records'].items():
            admit(store, identity, fact, public=identity in packet.get('public_records', ()))
        admit(store, 'other-memory', 'Mình thích ukulele dây thép', viewer='binh')
    remap = {}
    if mode == 'correct':
        old_id, fact, new_id = ('sen', FACTS['flowers'], 'flowers') if packet is None else (
            'coffee', 'Mình thích trà hoa nhài ướp lạnh', 'replacement',
        )
        store.observe(Event(id='replacement-source', viewer='an', text=fact, private=True, at=2))
        store.correct_preference('an', old_id, fact)
        remap[old_id] = new_id
    if mode == 'forget':
        store.forget('an')
    private = mode not in ('public', 'other')
    now = 7_776_000 if mode in ('restart', 'stale') else 3600
    if hint:
        store.observe(Event(id='earlier', viewer='an', text=hint, private=private, at=3 if mode == 'stale' else now - 1))
    if mode == 'restart':
        snapshot = store.db.serialize()
        store.db.deserialize(snapshot)
    event = Event(id='target', viewer='binh' if mode == 'other' else 'an', text=query, private=private, at=now)
    store.observe(event)
    return event, remap


class FtsComparison:
    def __init__(self):
        self.db = sqlite3.connect(':memory:')
        self.supported = True
        try:
            self.db.execute("CREATE VIRTUAL TABLE records USING fts5(id UNINDEXED, text, tokenize='unicode61 remove_diacritics 0')")
        except sqlite3.OperationalError:
            self.supported = False
        self.version = None

    def search(self, records, text):
        if not self.supported:
            return []
        version = tuple((row.identity, row.version) for row in records)
        if version != self.version:
            self.db.execute('DELETE FROM records')
            self.db.executemany('INSERT INTO records VALUES(?,?)', ((row.identity, row.text) for row in records))
            self.version = version
        terms = sorted(meaningful_words(text))
        if not terms:
            return []
        expression = ' OR '.join(f'"{term}"' for term in terms)
        return [('memory', row[0]) for row in self.db.execute(
            'SELECT id FROM records WHERE records MATCH ? ORDER BY bm25(records),id LIMIT 5', (expression,),
        )]


def warm_documents(model, cache, records):
    missing = [row for row in records if (row.key, row.version) not in cache]
    for batch in chunks(missing, 16):
        values = checked_matrix(model.encode([row.text for row in batch], query=False), model.dimension, len(batch))
        cache.update({(row.key, row.version): vector.tobytes() for row, vector in zip(batch, values)})
    return {row.key: cache[row.key, row.version] for row in records}


def score(model, text, vectors):
    if not text.strip() or not vectors:
        return {}
    return similarities(model.encode([text], query=True)[0], vectors, model.dimension)


def metrics(rows):
    positives = [row for row in rows if row['expected']]
    negatives = [row for row in rows if not row['expected']]
    hits = sum(len(set(row['actual']) & set(row['expected'])) for row in rows)
    emitted = sum(len(row['actual']) for row in rows)

    def ratio(numerator, denominator):
        return round(numerator / denominator, 4) if denominator else None

    def recall(k):
        return round(mean(len(set(row['actual'][:k]) & set(row['expected'])) / len(row['expected'])
                          for row in positives), 4) if positives else None

    def dcg(items, expected):
        return sum(1 / log2(index + 2) for index, item in enumerate(items[:5]) if item in expected)

    return {
        'cases': len(rows), 'positives': len(positives),
        'recall_at_1': recall(1), 'recall_at_3': recall(3), 'recall_at_5': recall(5),
        'precision_at_5': ratio(sum(len(set(r['actual'][:5]) & set(r['expected'])) for r in rows), 5 * len(rows)),
        'selected_precision': ratio(hits, emitted),
        'mrr': round(mean(next((1 / n for n, key in enumerate(r['actual'], 1) if key in r['expected']), 0)
                          for r in positives), 4) if positives else None,
        'ndcg_at_5': round(mean(dcg(r['actual'], r['expected']) / dcg(r['expected'], r['expected'])
                                for r in positives), 4) if positives else None,
        'exact_sets': sum(set(r['actual']) == set(r['expected']) for r in rows),
        'false_positive_rate': ratio(sum(bool(r['actual']) for r in negatives), len(negatives)),
        'correct_abstention': ratio(sum(not r['actual'] for r in negatives), len(negatives)),
        'privacy_violations': sum(r['privacy_violations'] for r in rows),
        'deletion_violations': sum(bool(r['actual']) for r in rows if r['mode'] == 'forget'),
        'mean_context_tokens': round(mean(r['tokens'] for r in rows), 2),
    }


def summarize(by_arm):
    return {arm: {'aggregate': metrics(rows),
                  'categories': {category: metrics([r for r in rows if r['category'] == category])
                                 for category in sorted({r['category'] for r in rows})},
                  'mismatches': [r for r in rows if set(r['actual']) != set(r['expected'])]}
            for arm, rows in by_arm.items()}


def evaluate_culture(model, profile, guidance, frame):
    engine = CultureEngine.load(today=lambda: date(2026, 12, 23))
    cache = {}
    by_arm = defaultdict(list)
    store = Store(':memory:', profile)
    with closing(store.db):
        for number, (category, query, expected) in enumerate(json.loads(CULTURE.read_text(encoding='utf-8')), 1):
            event = Event(viewer='synthetic', text=query, at=1)
            baseline = engine.search(query)
            lexical = [('culture', hit['id']) for hit in baseline['hits']]
            excluded = {item['id'] for item in baseline['decisions'] if ('culture', item['id']) not in lexical}
            scoped = [r for r in culture_records(engine, query=query) if r.identity not in excluded]
            candidates = {r.key: r.value for r in scoped}
            scores = score(model, query, warm_documents(model, cache, scoped)) if lexical or CULTURE_QUERY.search(query) else {}
            arms = {'B_existing': lexical, 'C_semantic': rank('culture', query, (), scores, 'semantic'),
                    'E_selective_hybrid': rank('culture', query, lexical, scores, 'hybrid')}
            for arm, keys in arms.items():
                projections = engine.snippets({'hits': [{'record': candidates[key]} for key in keys],
                                               'decisions': [], 'mode': 'reactive'})
                ir = build(profile, store, event, pragmatics=guidance, frame=frame, cultural=projections)
                actual = [engine.by_id[item['id'].removeprefix('culture:')].canonical
                          for item in ir['included'] if item['layer'] == 'cultural_knowledge']
                by_arm[arm].append({'id': number, 'category': category, 'actual': actual, 'expected': expected,
                                    'mode': 'public', 'privacy_violations': 0, 'tokens': ir['used']})
    return summarize(by_arm)


def evaluate(model, split):
    profile, guidance, frame = configuration()
    cache = {}
    fts = FtsComparison()
    by_arm = defaultdict(list)
    timings = defaultdict(list)
    with closing(fts.db):
        for packet, identity, category, query, hint, expected, mode in inputs(split):
            store = Store(':memory:', profile)
            with closing(store.db):
                event, remap = situation(store, packet, query, hint, mode)
                records = memory_records(store, event)
                eligible = {row.key: row.value for row in records}
                previous = recent_cue(store, event)
                started = time.perf_counter()
                lexical = store.retrieve(event.viewer, event.text, not event.private, previous=previous, grounded=False)
                grounded = store.retrieve(event.viewer, event.text, not event.private, previous=previous, grounded=True)
                timings['python_lexical_both_ms'].append((time.perf_counter() - started) * 1000)
                started = time.perf_counter()
                fts_rank = fts.search(records, query)
                timings['fts5_ms'].append((time.perf_counter() - started) * 1000)
                vectors = warm_documents(model, cache, records)
                built = build_query(query, previous)
                started = time.perf_counter()
                scores = score(model, built, vectors)
                timings['encoding_and_exact_search_ms'].append((time.perf_counter() - started) * 1000)
                direct = score(model, query, vectors) if built != query else scores
                lexical_keys = [('memory', item.id) for item in lexical]
                grounded_keys = [('memory', item.id) for item in grounded]
                arms = {'A_keyword': lexical_keys, 'B_grounded': grounded_keys, 'F_fts5': fts_rank,
                        'C_semantic': rank('memory', query, (), scores, 'semantic'),
                        'C1_message_only': rank('memory', query, (), direct, 'semantic'),
                        'D_rrf': rank('memory', query, grounded_keys, scores, 'rrf'),
                        'E_selective_hybrid': rank('memory', query, grounded_keys, scores, 'hybrid')}
                for arm, candidate in arms.items():
                    if arm == 'F_fts5' and not fts.supported:
                        continue
                    picked = [eligible[key] for key in candidate if key in eligible]
                    ir = build(profile, store, event, pragmatics=guidance, frame=frame, retrieved_memories=picked)
                    actual = [item['id'].removeprefix('memory:') for item in ir['included']
                              if item['layer'] == 'relevant_memory']
                    violations = sum(key not in eligible for key in candidate)
                    assert all(('memory', key) in eligible for key in actual)
                    by_arm[arm].append({'id': identity, 'category': category, 'mode': mode,
                                        'actual': [remap.get(key, key) for key in actual], 'expected': expected,
                                        'privacy_violations': violations, 'tokens': ir['used']})
    return {
        'split': split, 'model': model.name, 'fingerprint': model.fingerprint, 'fts5': fts.supported,
        'arms': summarize(by_arm),
        'culture': evaluate_culture(model, profile, guidance, frame) if split == 'development' else {},
        'timing': {name: {'n': len(values), 'median': round(median(values), 3),
                          'p95': round(quantiles(values, n=100)[94], 3)} for name, values in timings.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', type=Path, default=DEFAULT_DIRECTORY)
    parser.add_argument('--split', choices=('development', 'independent'), default='development')
    parser.add_argument('--seal-output', type=Path)
    parser.add_argument('--seal-file', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.seal_output:
        with args.seal_output.open('x', encoding='utf-8') as stream:
            json.dump(seal(), stream, indent=2)
        return
    if args.split == 'independent' and (not args.seal_file or json.loads(args.seal_file.read_text()) != seal()):
        parser.error('Independent evaluation requires a matching, pre-frozen seal')
    report = json.dumps(evaluate(E5Embedding(args.model_dir), args.split), indent=2)
    if args.output:
        args.output.write_text(report + '\n', encoding='utf-8')
    else:
        print(report)


if __name__ == '__main__':
    main()
