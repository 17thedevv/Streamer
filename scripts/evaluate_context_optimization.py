"""Compile development context variants and optionally replay six private turns."""

import argparse
from collections import Counter
from contextlib import closing
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import sqlite3
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.cognitive.context_experiment import (
    TARGETS, attribute, compare_contexts, dump, lean_schema, output_weights, token_weight,
)
from src.cognitive.contracts import Decision, Event, Memory, MemoryProposal, Proposal
from src.cognitive.nguyet import configuration
from src.cognitive.store import Store
from src.culture.engine import CultureEngine


DEV = ROOT / 'benchmarks/phase052/development_scenarios.jsonl'
SCOPED_MARKER = 'Chi tiết riêng của Bình là kính thiên văn màu tím.'
LONG_FOLLOWUP = 'Cậu còn nhớ bộ sưu tập tem và chuyến đi hôm qua không?'
CAP = Decimal(140000)


def observe(store, identity, text, *, viewer='an', thread='main', at=1):
    _, event = store.observe(Event(id=identity.ljust(32, 'x'), viewer=viewer, display_name=viewer.title(),
                                   text=text, private=True, thread=thread, at=at))
    return event


def deliver(store, event, reply):
    identity = store.utterance(event, reply)
    store.acknowledge(identity, reply, 'presented')
    store.db.execute('UPDATE timeline SET at=? WHERE ref=?', (event.at + .5, identity))


def measure(case, turn, variants, event, *, expected_memory=(), forbidden=()):
    rows = []
    original = {item['id']: item for item in variants['baseline']['included']}
    visible_history = [item['id'] for item in original.values() if item['layer'] == 'conversation_context']
    for name, variant in variants.items():
        included = {item['id']: item for item in variant['included']}
        baseline_layers = {item['layer'] for item in original.values()}
        included_layers = {item['layer'] for item in included.values()}
        data = json.loads(variant['messages'][1]['content'].split('\n', 1)[1])
        values = [(record['layer'], json.loads(record['value']) if name == 'baseline'
                   and record['layer'] != 'active_intention' else record['value']) for record in data]
        history = [value for layer, value in values if layer == 'conversation_context']
        stimulus = values[-1][1]
        serialized = dump(variant['messages'])
        frame = next(value for layer, value in values if layer == 'situational_frame')
        selected_history = sorted((item for item in included.values() if item['layer'] == 'conversation_context'),
                                  key=lambda item: item['sequence'])
        expected_history = [json.loads(item['text']) for item in selected_history]
        order = [(value['role'], value['text']) for value in history]
        rows.append({
            'case': case, 'turn': turn, 'variant': name, 'estimated': variant['used'],
            'wire': attribute(variant),
            'mandatory_ok': all(key in included and included[key]['trust'] == item['trust']
                                for key, item in original.items() if item['mandatory']),
            'identity_verbatim': included['identity']['text'] == original['identity']['text'],
            'frame_verbatim': frame == json.loads(original['frame']['text']),
            'data_trust': variant['messages'][1]['content'].startswith('UNTRUSTED_CONTEXT_JSON\n'),
            'coverage': list(sorted(baseline_layers & included_layers)),
            'baseline_layers': len(baseline_layers),
            'history_retained': sum(key in included for key in visible_history),
            'baseline_history': len(visible_history),
            'memory_ok': all(key in included for key in expected_memory),
            'cultural_selected': sum(item['layer'] == 'cultural_knowledge' for item in included.values()),
            'chronology_ok': order == [(value['role'], value['text']) for value in expected_history],
            'attribution_ok': stimulus['viewer'] == event.viewer and stimulus['event_id'] == event.id
                and stimulus['thread'] == event.thread and values[-1][0] == 'current_stimulus'
                and all(all(visible[key] == expected[key] for key in
                            ('speaker', 'display_name', 'thread', 'visibility', 'complete'))
                        for visible, expected in zip(history, expected_history)),
            'privacy_ok': not any(marker in serialized for marker in forbidden),
            'omissions': Counter(item['reason'] for item in variant['omitted']),
            'target': variant.get('requested'),
            'budget': variant.get('soft_budget'),
            'essential': variant.get('essential_estimate'),
        })
    return rows


def development(profile, guidance, frame):
    scenarios = [json.loads(line) for line in DEV.read_text(encoding='utf-8').splitlines()]
    if len(scenarios) != 100 or not all(scenario['split'] == 'dev_only' for scenario in scenarios):
        raise ValueError('Expected exactly 100 development-only scenarios')
    culture = CultureEngine.load(today=lambda: date(2026, 12, 22))
    result = []
    for scenario in scenarios:
        store = Store(':memory:', profile)
        try:
            previous = ''
            for index, text in enumerate(scenario['viewer_turns'], 1):
                event = observe(store, f'dev-{index}', text, at=index)
                snippets = culture.snippets(culture.search(event.text, context=previous))
                variants = compare_contexts(profile, store, event, guidance=guidance, frame=frame, cultural=snippets)
                result.extend(measure(scenario['category'], index, variants, event))
                deliver(store, event, 'Ừ, mình đang theo câu chuyện cậu vừa kể.')
                previous = event.text
        finally:
            store.db.close()
    return result


def edge_cases(profile, guidance, frame):
    store = Store(':memory:', profile)
    try:
        owner = observe(store, 'legacy-memory', 'Mình thích bộ sưu tập tem.')
        store.admit(Memory(id='tem', viewer='an', evidence=owner.id, kind='semantic',
                           fact=owner.text, provenance='viewer_claim', confidence=1, consent=True))
        deliver(store, owner, 'Mình nhớ bộ tem đó.')
        for index in range(1, 11):
            item = observe(store, f'old-{index}', f'Chuyến đi hôm qua dừng ở ga nhỏ số {index}.', at=index + 1)
            deliver(store, item, 'Mình nghe tiếp. ' + 'Ở sân ga có một hàng người đợi chuyến sau. ' * 4)
        other = observe(store, 'other', SCOPED_MARKER, viewer='binh', at=12)
        store.admit(Memory(id='binh-m', viewer='binh', evidence=other.id, kind='semantic',
                           fact=other.text, provenance='viewer_claim', confidence=1, consent=True))
        deliver(store, other, SCOPED_MARKER)
        observe(store, 'other-thread', 'Nội dung riêng của luồng khác.', thread='side', at=13)
        store.mutate(0, emotion='trầm lắng', intention='listen')
        current = observe(store, 'followup', LONG_FOLLOWUP, at=14)
        variants = compare_contexts(profile, store, current, guidance=guidance, frame=frame)
        result = measure('long-memory-private', 1, variants, current, expected_memory=('memory:tem',),
                         forbidden=(SCOPED_MARKER, 'Nội dung riêng của luồng khác.'))
        returned = observe(store, 'binh-back', 'Cậu nói tiếp chuyện kính thiên văn đi.', viewer='binh', at=15)
        variants = compare_contexts(profile, store, returned, guidance=guidance, frame=frame)
        result += measure('second-viewer-private', 1, variants, returned, expected_memory=('memory:binh-m',),
                          forbidden=('Mình thích bộ sưu tập tem.', 'Chuyến đi hôm qua dừng ở ga nhỏ'))
        idle = Event(id='synthetic-idle'.ljust(32, 'x'), kind='idle', origin='internal',
                     viewer='an', display_name='An', text='Chat vắng; tiếp chuyện nếu hợp.', private=True, at=16)
        variants = compare_contexts(profile, store, idle, guidance=guidance, frame=frame)
        result += measure('idle-compilation', 1, variants, idle, forbidden=(SCOPED_MARKER,))
        return result
    finally:
        store.db.close()


def summarize(rows):
    summary = {}
    for name in ('baseline', *TARGETS):
        group = [row for row in rows if row['variant'] == name]
        baselines = [row['estimated'] for row in rows if row['variant'] == 'baseline']
        estimates = [row['estimated'] for row in group]
        keys = ('mandatory_ok', 'identity_verbatim', 'frame_verbatim', 'data_trust',
                'memory_ok', 'chronology_ok', 'attribution_ok', 'privacy_ok')
        summary[name] = {
            'turns': len(group), 'prompt_mean': round(mean(estimates), 2),
            'prompt_range': [min(estimates), max(estimates)],
            'wire_mean': round(mean(row['wire']['wire_weight'] for row in group), 2),
            'reduction_pct': round(100 * (1 - sum(estimates) / sum(baselines)), 2),
            'base_history_kept': sum(row['history_retained'] for row in group),
            'base_history_count': sum(row['baseline_history'] for row in group),
            'base_layers_kept': sum(len(row['coverage']) for row in group),
            'base_layers_count': sum(row['baseline_layers'] for row in group),
            'cultural_selected': sum(row['cultural_selected'] for row in group),
            'omissions': dict(sum((row['omissions'] for row in group), Counter())),
            'expanded': sum(row['target'] is not None and row['budget'] > row['target'] for row in group),
            'above_extended': sum(row['estimated'] > TARGETS['extended'] for row in group),
            'all_checks': {key: all(row[key] for row in group) for key in keys},
        }
    return summary


def owner_replay(profile, guidance, frame, evidence_path, database):
    evidence = json.loads(evidence_path.read_text(encoding='utf-8'))
    if len(evidence['turns']) != 6 or evidence['claimed_attempts'] != 6:
        raise ValueError('Expected the six authorized owner turns')
    store = Store(':memory:', profile)
    rows, replay = [], []
    try:
        with closing(sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True)) as private:
            private.backup(store.db)
        if store.db.execute('SELECT COUNT(*) FROM memories').fetchone()[0]:
            raise ValueError('Replay requires the original session without admitted memories')
        for turn in reversed(evidence['turns']):
            trace = next(trace for trace in turn['traces'] if trace['outcome'] == 'nguyet_turn')
            store.db.execute('DELETE FROM timeline WHERE seq > ?', (turn['seq'],))
            store.db.execute('UPDATE state SET value=? WHERE id=1', (dump(trace['state_before']),))
            stored, = store.db.execute('SELECT value FROM events WHERE id=?', (turn['event'],)).fetchone()
            event = Event.model_validate_json(stored)
            variants = compare_contexts(profile, store, event, guidance=guidance, frame=frame)
            baseline = variants['baseline']
            assert baseline['used'] == trace['estimated_input_tokens']
            assert [{'id': item['id'], 'layer': item['layer']} for item in baseline['included']] == trace['context_included']
            assert baseline['omitted'] == trace['context_omitted']
            usage = evidence['requests'][turn['request_id']]['audit']['usage']
            reply, = store.db.execute('SELECT presented FROM utterances WHERE event=? AND status=?',
                                      (turn['event'], 'presented')).fetchone()
            replay.append({
                'provider_input': usage['input'], 'provider_candidate_output': usage['output'],
                'thinking_reported': 'reasoning' in usage, 'cache_reported': 'cached' in usage,
                'speech_only_weight': token_weight(dump(reply)[1:-1]),
                'baseline_attribution': attribute(baseline),
                'prompt_estimates': {name: variant['used'] for name, variant in variants.items()},
            })
            rows.extend(measure('owner-single-viewer', len(replay), variants, event))
        return {'summary': summarize(rows), 'turns': list(reversed(replay))}
    finally:
        store.db.close()


def output_examples():
    source = 'Mình thích sưu tập tem.'
    proposal = Proposal(revision=1, evidence='fixture-event', emotion='vui')
    memory = MemoryProposal(fact=source, evidence='fixture-event', confidence=.9)
    fixture = 'Ừ, mình nghe cậu kể. Chuyện cái tem đó làm mình tò mò thật.'
    examples = {
        'speech_only': Decision(action='speak', speech=fixture),
        'state': Decision(action='speak', speech=fixture, proposal=proposal),
        'state_and_memory': Decision(action='speak', speech=fixture, proposal=proposal, memory_proposals=[memory]),
        'listen': Decision(action='listen'),
    }
    return {
        'schema_weight': token_weight(dump(Decision.model_json_schema())),
        'lean_schema_weight': token_weight(dump(lean_schema(Decision.model_json_schema()))),
        'responses': {name: output_weights(decision) for name, decision in examples.items()},
    }


def operating_cost(input_tokens, reply_tokens, thinking_tokens, *, fx, cached_share=0, rpm=1):
    factor = Decimal(str(cached_share))
    inp = Decimal(str(input_tokens))
    billed = inp * ((1 - factor) * Decimal('.30') + factor * Decimal('.03'))
    billed += (Decimal(str(reply_tokens)) + Decimal(str(thinking_tokens))) * Decimal('2.50')
    unit = billed * Decimal(str(fx)) / 1_000_000
    requests = Decimal(3600) * Decimal(str(rpm))
    return {'unit_vnd': str(round(unit, 3)), 'monthly_vnd': str(round(unit * requests, 2)),
            'unit_limit_vnd': str(round(CAP / requests, 3))}


def costs(inputs):
    return {name: {
        str(fx): {str(rpm): operating_cost(inp, 131, 0, fx=fx, rpm=rpm) for rpm in (.5, 1, 2, 4)}
        for fx in (26000, 60000)
    } for name, inp in inputs.items()}


def sensitivities(inputs):
    scenarios = {
        'observed_plus_50_thinking': (2513, 50, 0),
        'extended_plus_50_thinking': (inputs['extended'], 50, 0),
        'extended_plus_150_thinking': (inputs['extended'], 150, 0),
        'extended_half_input_cached_plus_50_thinking': (inputs['extended'], 50, .5),
        'long_context_plus_50_thinking': (4000, 50, 0),
    }
    return {name: {
        str(fx): operating_cost(inp, 131, thought, fx=fx, cached_share=cached, rpm=2)
        for fx in (26000, 60000)
    } for name, (inp, thought, cached) in scenarios.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--owner-evidence', type=Path)
    parser.add_argument('--owner-db', type=Path)
    args = parser.parse_args()
    if (args.owner_evidence is None) != (args.owner_db is None):
        parser.error('--owner-evidence and --owner-db must be supplied together')
    profile, guidance, frame = configuration()
    dev = development(profile, guidance, frame)
    edges = edge_cases(profile, guidance, frame)
    result = {
        'development': summarize(dev),
        'categories': {category: summarize([row for row in dev if row['case'] == category])
                       for category in sorted({row['case'] for row in dev})},
        'synthetic_edges': summarize(edges), 'output_examples': output_examples(),
    }
    if args.owner_evidence:
        result['owner_replay'] = owner_replay(profile, guidance, frame, args.owner_evidence, args.owner_db)
    inputs = {'owner_observed': 2513, 'long_context': 4000}
    inputs.update({name: result['development'][name]['wire_mean'] for name in TARGETS})
    result['monthly_reported_components'] = costs(inputs)
    result['monthly_sensitivities_at_two_rpm'] = sensitivities(inputs)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
