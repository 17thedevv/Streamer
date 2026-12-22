"""Prepare the original-versus-Extended comparison without provider access."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import secrets
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.evaluate_context_optimization import DEV, deliver, observe
from src.cognitive.context_experiment import attribute, compare_contexts, dump, gemini_body
from src.cognitive.contracts import Memory
from src.cognitive.nguyet import configuration
from src.cognitive.nguyet_mvp_live import MODEL
from src.cognitive.store import Store
from src.providers.gemini_accounting import ENDPOINT


CASE = 'dev052-autonomy-03'
CANDIDATES = ('original', 'extended')
PRIVATE = ROOT / 'artifacts/private/phase124'
SEED_MEMORY = 'Mình thích nghe một đoạn chuyện về chiếc ô màu vàng.'
SEED_REPLY = 'Trong chuyện tưởng tượng, chiếc ô vàng vừa nghe tiếng mưa gõ lên mái hiên.'


def prepare_comparison(*, shuffle=None):
    """Freeze both compile results from a single synthetic cognitive snapshot."""
    cases = [json.loads(line) for line in DEV.read_text(encoding='utf-8').splitlines()]
    scenario, = [case for case in cases if case['id'] == CASE and case['split'] == 'dev_only']
    profile, guidance, frame = configuration()
    store = Store(':memory:', profile)
    try:
        consent = observe(store, 'memory-source', SEED_MEMORY, at=1)
        store.admit(Memory(
            id='umbrella-preference', viewer=consent.viewer, evidence=consent.id,
            kind='semantic', fact=SEED_MEMORY, provenance='viewer_claim',
            confidence=1, consent=True, at=1,
        ))
        earlier = observe(store, 'prior-turn', scenario['viewer_turns'][0], at=2)
        deliver(store, earlier, SEED_REPLY)
        event = observe(store, 'comparison-turn', scenario['viewer_turns'][1], at=3)
        store.mutate(0, emotion='tò mò', intention='continue_story')
        snapshot = store.db.serialize()
        branches = compare_contexts(profile, store, event, guidance=guidance, frame=frame)
        if store.db.serialize() != snapshot:
            raise ValueError('Compilation changed the starting snapshot')
    finally:
        store.db.close()

    arms = {}
    for name, compiler in zip(CANDIDATES, ('baseline', 'extended')):
        branch = branches[compiler]
        selected = {item['id']: item['layer'] for item in branch['included']}
        metrics = attribute(branch)
        body = gemini_body(branch['messages'])
        arms[name] = {
            'messages': branch['messages'], 'body_sha256': hashlib.sha256(dump(body).encode()).hexdigest(),
            'selected': selected, 'omitted': branch['omitted'],
            'selector_estimate': branch['used'], 'wire_weight': metrics['wire_weight'],
        }
    if arms['original']['selected'] != arms['extended']['selected']:
        raise ValueError('The paired comparison requires identical selected item IDs')
    if arms['original']['selected'].get('memory:umbrella-preference') != 'relevant_memory':
        raise ValueError('The paired comparison requires the consented recall cue')

    dispatch_order = list(CANDIDATES)
    presentation_order = list(CANDIDATES)
    shuffle = shuffle if shuffle is not None else secrets.SystemRandom().shuffle
    shuffle(dispatch_order)
    shuffle(presentation_order)
    plan = {
        'status': 'NOT RUN', 'authority': 'offline preparation only',
        'case': CASE, 'event_id': event.id, 'viewer': event.viewer,
        'snapshot_sha256': hashlib.sha256(snapshot).hexdigest(),
        'model': MODEL, 'endpoint': f'{ENDPOINT}/models/{MODEL}:streamGenerateContent?alt=sse',
        'generation_config': body['generationConfig'],
        'arms': arms,
        'dispatch_order': dispatch_order, 'presentation_order': presentation_order,
        'review_context': {
            'earlier_viewer_line': scenario['viewer_turns'][0],
            'synthetic_acknowledged_reply': SEED_REPLY, 'current_viewer_line': event.text,
            'consented_preference': SEED_MEMORY, 'setting': frame.description,
        },
    }
    return snapshot, plan


def blind_packet(plan, observations=None):
    """Project review context and acknowledged speech into neutral slots."""
    if observations is not None and set(observations) != set(CANDIDATES):
        raise ValueError('Supply both arm observations or leave the whole packet pending')
    responses = []
    for number, arm in enumerate(plan['presentation_order'], 1):
        slot = {'slot': str(number), 'outcome': 'NOT RUN', 'presented_speech': None}
        if observations is not None:
            record = observations[arm]
            outcome, speech = record['outcome'], record['presented_speech']
            if not isinstance(speech, str) or outcome not in ('presented', 'listen', 'wait'):
                raise ValueError('A completed comparison requires a presentation or explicit silence')
            if bool(speech.strip()) != (outcome == 'presented'):
                raise ValueError('Speech must match the presentation outcome')
            slot.update(outcome=outcome, presented_speech=speech)
        responses.append(slot)
    return {'context': plan['review_context'], 'responses': responses, 'owner_notes': None}


def write_json(path, content):
    with path.open('x', encoding='utf-8') as output:
        json.dump(content, output, ensure_ascii=False, indent=2)
        output.write('\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', help='New private packet directory name')
    options = parser.parse_args()
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,59}', options.name):
        parser.error('Use a simple directory name without path components')
    destination = PRIVATE / options.name
    snapshot, plan = prepare_comparison()
    destination.mkdir(parents=True, exist_ok=False)
    (destination / 'starting-context.sqlite').write_bytes(snapshot)
    write_json(destination / 'operator-plan.json', plan)
    write_json(destination / 'owner-review-template.json', blind_packet(plan))
    print('Prepared 2 offline arms. Keep the operator plan and snapshot private.')
    print(f'Owner review template: {destination / "owner-review-template.json"}')


if __name__ == '__main__':
    main()
