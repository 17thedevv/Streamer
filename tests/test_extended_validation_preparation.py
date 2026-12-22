import hashlib
import sqlite3
from contextlib import closing

import pytest

from scripts.prepare_extended_validation import CASE, CANDIDATES, blind_packet, prepare_comparison
from src.cognitive.context_experiment import dump, gemini_body


def test_both_compilers_share_one_snapshot_and_selected_sources():
    snapshot, plan = prepare_comparison(shuffle=lambda order: order.reverse())
    assert plan['status'] == 'NOT RUN'
    assert plan['case'] == CASE
    assert plan['snapshot_sha256'] == hashlib.sha256(snapshot).hexdigest()
    assert plan['generation_config']['maxOutputTokens'] == 768
    assert plan['generation_config']['thinkingConfig'] == {'thinkingLevel': 'minimal'}
    original = plan['arms']['original']
    extended = plan['arms']['extended']
    assert original['selected'] == extended['selected']
    assert original['selected']['memory:umbrella-preference'] == 'relevant_memory'
    assert original['body_sha256'] != extended['body_sha256']
    assert extended['selector_estimate'] < original['selector_estimate']
    for arm in plan['arms'].values():
        body = gemini_body(arm['messages'])
        assert hashlib.sha256(dump(body).encode()).hexdigest() == arm['body_sha256']
        assert body['generationConfig'] == plan['generation_config']
    with closing(sqlite3.connect(':memory:')) as db:
        db.deserialize(snapshot)
        assert db.execute('SELECT COUNT(*) FROM memories').fetchone() == (1,)
        assert db.execute('SELECT COUNT(*) FROM utterances WHERE status=?', ('presented',)).fetchone() == (1,)


def test_dispatch_and_review_are_shuffled_independently():
    decisions = iter((True, False))

    def shuffle(order):
        if next(decisions):
            order.reverse()

    _, plan = prepare_comparison(shuffle=shuffle)
    assert plan['dispatch_order'] == list(reversed(CANDIDATES))
    assert plan['presentation_order'] == list(CANDIDATES)


def test_review_packet_exposes_only_neutral_slots_and_acknowledged_speech():
    _, plan = prepare_comparison(shuffle=lambda order: order.reverse())
    blank = blind_packet(plan)
    assert all(slot['outcome'] == 'NOT RUN' and slot['presented_speech'] is None for slot in blank['responses'])
    result = blind_packet(plan, {
        'original': {'outcome': 'listen', 'presented_speech': '', 'request_id': 'private-id'},
        'extended': {'outcome': 'presented', 'presented_speech': 'Một câu mẫu.', 'tokens': 2000},
    })
    assert result['responses'] == [
        {'slot': '1', 'outcome': 'presented', 'presented_speech': 'Một câu mẫu.'},
        {'slot': '2', 'outcome': 'listen', 'presented_speech': ''},
    ]
    rendered = dump(result)
    assert all(value not in rendered for value in (*CANDIDATES, 'private-id', 'body_sha256', 'selector_estimate'))


def test_review_packet_rejects_an_incomplete_pair():
    _, plan = prepare_comparison()
    with pytest.raises(ValueError, match='both arm'):
        blind_packet(plan, {'original': {'outcome': 'presented', 'presented_speech': 'Một câu mẫu.'}})
