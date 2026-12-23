"""Offline diagnostic preparation; no external inference or credentials."""
import json
from pathlib import Path
import socket
import subprocess
import sys
import pytest
import yaml
from scripts import prepare_character_diagnosis as d
from src.cognitive.contracts import Profile, Event
from src.cognitive.store import Store, Conflict


def greeting():
    return json.loads(d.SCENARIOS.read_text(encoding='utf-8'))['cases'][0]


def test_topic_storage_is_not_topic_projection_and_revision_is_matched():
    contexts = {condition: d.compiled('B', greeting(), condition) for condition in d.CONDITIONS}
    assert contexts['cold']['messages'] == contexts['topic_only']['messages']
    assert contexts['cold']['state']['topic'] != contexts['topic_only']['state']['topic']
    assert contexts['topical_intention']['messages'] == contexts['seeded']['messages']
    assert contexts['initiative_only']['messages'] != contexts['cold']['messages']
    assert contexts['seeded']['messages'] != contexts['cold']['messages']
    assert len({c['messages'][0]['content'] for c in contexts.values()}) == 1
    assert {c['state']['revision'] for c in contexts.values()} == {1}
    assert {c['state']['emotion'] for c in contexts.values()} == {'bình thản'}
    assert all(c['initial_history'] == c['memories'] == [] and not c['autonomy'] for c in contexts.values())
    assert all(not c['context']['omitted'] for c in contexts.values())
    assert len(d.INTENTION) <= 160


def test_preparation_has_real_retrieval_gates_without_network_or_private_reads(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('Offline preparation attempted network access')
    monkeypatch.setattr(socket, 'socket', forbidden)
    original = Path.open
    def guarded(path, *args, **kwargs):
        assert path.name != '.env' and 'private' not in path.parts
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'open', guarded)
    manifest = d.prepare(tmp_path, current=True)
    assert d.prepare(tmp_path, current=True)['fingerprint'] == manifest['fingerprint']
    assert manifest['source_mode'] == 'current_checkout_offline'
    assert manifest['source_hashes']['src/cognitive/runtime.py'] == d.digest(d.ROOT / 'src/cognitive/runtime.py')
    assert manifest['inference_calls'] == manifest['credential_reads'] == 0
    assert not manifest['authorization']['owner_authorized']
    assert set(manifest['authorization']['limits_usd'].values()) == {0}
    assert len(manifest['scenario_gate_checks']) == 27
    slang = [g for g in manifest['scenario_gate_checks'] if g['scenario'].startswith('diag-slang')]
    assert all(g['selected_cultural_ids'] and g['selected_cultural_estimated_tokens'] > 0 for g in slang if g['variant'] in 'CD')
    assert all(not g['selected_cultural_ids'] for g in slang if g['variant'] == 'B')
    assert all(g['future_requests_per_dialogue'] == 3 and g['first_turn_only'] for g in manifest['scenario_gate_checks'] if g['scenario'] == 'diag-continuity')
    assert '# VERIFIED: compiled messages identical' in (tmp_path / 'cold-vs-topic_only.diff').read_text()
    formats = json.loads((tmp_path / 'structured-vs-speech-only.json').read_text(encoding='utf-8'))
    assert formats['structured']['messages'][1:] == formats['speech_only']['messages'][1:]
    assert 'Chỉ trả JSON:' not in formats['speech_only']['messages'][0]['content']
    assert 'responseJsonSchema' not in formats['speech_only']['parameters']
    assert formats['structured']['parameters']['maxOutputTokens'] == formats['speech_only']['parameters']['maxOutputTokens'] == 768


def test_isolated_speech_only_guard_reuses_state_and_privacy_validation():
    profile = Profile.model_validate(yaml.safe_load((d.ROOT / 'configs/cognitive/may-v2.yaml').read_text(encoding='utf-8')))
    store = Store(':memory:', profile)
    try:
        event = Event(id='f' * 32, viewer='synthetic', text='fixture', private=True, at=0)
        assert d.validate_speech_only('fixture', profile, store, event, 0).action == 'speak'
        assert d.validate_speech_only(' ', profile, store, event, 0).action == 'wait'
        for text in ('fixture@example.invalid', '{"speech":"fixture"}', '```fixture', 'x' * 3001):
            with pytest.raises(ValueError): d.validate_speech_only(text, profile, store, event, 0)
        assert store.state().revision == 0
        assert store.db.execute('SELECT count(*) FROM utterances').fetchone()[0] == 0
        store.mutate(0, topic='synthetic topic')
        with pytest.raises(Conflict): d.validate_speech_only('fixture', profile, store, event, 0)
    finally:
        store.db.close()


def test_preparer_cannot_be_invoked_as_live_runner():
    result = subprocess.run([sys.executable, str(Path(d.__file__)), '--execute'],
                            capture_output=True, text=True, cwd=d.ROOT)
    assert result.returncode == 2
    assert 'unrecognized arguments: --execute' in result.stderr
