"""Offline artifacts only: no provider, credential, authorization or dispatch path."""
import argparse
import copy
from datetime import date
from decimal import Decimal
import difflib
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import yaml
from src.cognitive.context import build, compile_messages
from src.cognitive.contracts import Profile, Event, Decision
from src.cognitive.estimation import OfflineEstimator
from src.cognitive.pragmatics import PragmaticGuidance, SituationFrame
from src.cognitive.runtime import Runtime
from src.cognitive.store import Store, Conflict
from src.culture import CultureEngine

SCENARIOS = ROOT / 'benchmarks/phase0525a/diagnostic_scenarios.json'
OUTPUT = ROOT / 'docs/phase-0.5.2/diagnostic-preparation'
AS_OF = date(2026, 12, 19)
TOPIC = 'nghe lại bài nhạc quen hay tìm bài mới'
INTENTION = ('Chủ đề tổng hợp cho phép thử: nghe lại bài nhạc quen hay tìm bài mới; '
             'muốn góp một góc nhìn để mở chuyện, không phải trải nghiệm ngoài đời.')
CONDITIONS = {
    'cold': {'topic': '', 'intention': ''},
    'topic_only': {'topic': TOPIC, 'intention': ''},
    'initiative_only': {'topic': '', 'intention': 'offer_topic'},
    'topical_intention': {'topic': '', 'intention': INTENTION},
    'seeded': {'topic': TOPIC, 'intention': INTENTION},
}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def sources(*, current=False):
    baseline = json.loads((ROOT / 'docs/phase-0.5.2/evaluation-preparation/plan.json').read_text(encoding='utf-8'))
    observed = {name: digest(ROOT / name) for name in baseline['source_hashes']}
    if not current and observed != baseline['source_hashes']:
        raise ValueError('Frozen baseline changed; use the historical checkout')
    diagnostic_files = [Path(__file__), SCENARIOS,
                        ROOT / 'configs/evaluation/phase0525a-scorecard.example.json']
    diagnostic_files += [ROOT / 'docs/phase-0.5.2' / name for name in (
        'ASSISTANT_STYLE_DIAGNOSIS.md', 'COLD_START_STATE_ABLATION.md',
        'STRUCTURED_OUTPUT_HYPOTHESIS.md', 'CHARACTER_DIAGNOSTIC_SCENARIOS.md',
        'DIAGNOSTIC_EXECUTION_PLAN.md', 'STAGE1_REVIEW_ANALYSIS.md')]
    return {**observed, **{
        path.relative_to(ROOT).as_posix(): digest(path) for path in diagnostic_files}}


def compiled(variant, case, condition='cold'):
    cfg = json.loads((ROOT / f'configs/experiments/pragmatic/{variant}.json').read_text(encoding='utf-8'))
    profile = Profile.model_validate(yaml.safe_load((ROOT / cfg['profile']).read_text(encoding='utf-8')))
    store = Store(':memory:', profile)
    try:
        # Both arms take exactly one existing Store transaction: revision is 1
        # in all conditions, so revision itself is not a treatment difference.
        store.mutate(0, **CONDITIONS[condition])
        event = Event(id='f' * 32, viewer='evaluation-viewer',
                      text=case['viewer_turns'][0], private=True, at=0)
        store.observe(event)
        engine = CultureEngine.load(today=lambda: AS_OF) if cfg['culture'] else None
        retrieval = engine.search(event.text, context='') if engine else None
        cultural = engine.snippets(retrieval) if engine else []
        guidance = PragmaticGuidance.model_validate(yaml.safe_load(
            (ROOT / cfg['pragmatics']).read_text(encoding='utf-8'))) if cfg['pragmatics'] else None
        ir = build(profile, store, event, variant='D', estimator=OfflineEstimator('gemini'),
                   cultural=cultural, cultural_budget=200, pragmatics=guidance,
                   frame=SituationFrame() if guidance else None)
        return {'status': 'VERIFIED_OFFLINE; synthetic context, not a live request capture',
                'variant': variant, 'scenario': case['id'], 'condition': condition,
                'state_provenance': 'synthetic operator initialization; no experience or relationship claim',
                'state': store.state().model_dump(), 'profile': cfg['profile'],
                'initial_history': [], 'memories': [], 'autonomy': profile.autonomy,
                'messages': compile_messages(ir), 'context': ir,
                'retrieved_ids': [h['id'] for h in retrieval['hits']] if retrieval else []}
    finally:
        store.db.close()


def speech_only_messages(context):
    """Derive an isolated format artifact; never modify the actual contract file."""
    ir = copy.deepcopy(context['context'])
    contract = next(i for i in ir['included'] if i['layer'] == 'runtime_contract')
    start = contract['text'].index('Chỉ trả JSON:')
    end = contract['text'].index('Sở thích trong profile')
    instruction = ('Chỉ trả lời nói của nhân vật bằng văn bản thuần; nếu chọn im lặng, '
                   'trả văn bản rỗng. Không xuất JSON hay metadata.\n')
    contract['text'] = (contract['text'][:start] + instruction + contract['text'][end:]).replace(
        'Không thêm trường, thay danh tính/quyền/ngân sách.',
        'Không thay danh tính/quyền/ngân sách.')
    return compile_messages(ir)


def validate_speech_only(text, profile, store, event, expected_revision):
    """Offline guard specification reuses the existing Decision/runtime validator.

    No inference, presentation or persistence; a future execution harness would
    additionally need its own reviewed bounded authorization and Budget gate.
    """
    if store.state().revision != expected_revision:
        raise Conflict('diagnostic_state_changed')
    if not isinstance(text, str):
        raise ValueError('Speech must be text')
    decision = Decision(action='speak' if text.strip() else 'wait',
                        speech=text if text.strip() else '', proposal=None, memory_proposals=[])
    runtime = Runtime(profile, store, None, None)
    return runtime.validate(decision, event, expected_revision)


def prepare(destination=OUTPUT, *, current=False):
    if current and Path(destination).resolve().is_relative_to(OUTPUT.parent):
        raise ValueError('Current evidence requires a separate output directory')
    source_hashes = sources(current=current)
    dataset = json.loads(SCENARIOS.read_text(encoding='utf-8'))
    cases = {c['id']: c for c in dataset['cases']}
    assert len(cases) == 9 and dataset['split'] == 'dev_only'
    generation = json.loads((ROOT / 'configs/experiments/pragmatic/common-generation.json').read_text())
    assert generation['model'] == 'gemini-3.5-flash-lite' and generation['creative'] is False
    assert generation['context_variant'] == 'D' and generation['context_target'] == 2500
    cold = {name: compiled('B', cases['diag-greeting'], name) for name in CONDITIONS}
    assert cold['cold']['messages'] == cold['topic_only']['messages']
    assert cold['topical_intention']['messages'] == cold['seeded']['messages']
    assert cold['cold']['messages'] != cold['seeded']['messages']
    assert all(c['state']['revision'] == 1 and c['state']['emotion'] == 'bình thản' for c in cold.values())
    assert all(not c['context']['omitted'] for c in cold.values())
    gates = []
    for case in cases.values():
        for variant in 'BCD':
            context = compiled(variant, case)
            selected = [i for i in context['context']['included'] if i['layer'] == 'cultural_knowledge']
            if case.get('required_cultural_canonical') and variant in 'CD':
                assert selected and any(case['required_cultural_canonical'] in i['text'] for i in selected)
            assert not context['context']['omitted']
            gates.append({'scenario': case['id'], 'variant': variant,
                          'first_turn_only': True, 'future_requests_per_dialogue': len(case['viewer_turns']),
                          'estimated_context_tokens': context['context']['used'],
                          'retrieved_ids': context['retrieved_ids'],
                          'selected_cultural_ids': [i['id'] for i in selected],
                          'selected_cultural_estimated_tokens': context['context']['cultural_used_tokens'],
                          'omissions': context['context']['omitted']})
    structured = cold['cold']['messages']
    plain = speech_only_messages(cold['cold'])
    assert structured[1:] == plain[1:]
    params = {'maxOutputTokens': generation['output_ceiling'],
              'thinkingConfig': generation['thinking_config']}
    formats = {'status': 'NOT RUN; request-format specifications only, no execution path',
               'structured': {'messages': structured, 'parameters': {
                   **params, 'responseMimeType': 'application/json',
                   'responseJsonSchema': Decision.model_json_schema()}},
               'speech_only': {'messages': plain, 'parameters': {**params, 'responseMimeType': 'text/plain'}},
               'production_files_modified': False,
               'live_execution': 'BLOCKED: existing Gateway.reason always enforces structured Decision; never bypass it'}
    liability = (Decimal(32768) * Decimal('.30') + Decimal(768) * Decimal('2.50')) / 1000000
    ladder = [{'stage': 'state_confirmation', 'requests': 6},
              {'stage': 'pragmatics_with_continuity', 'requests': 20},
              {'stage': 'culture_retrieval', 'requests': 8},
              {'stage': 'structured_output', 'requests': 8}]
    for stage in ladder:
        stage['maximum_usd'] = str(stage['requests'] * liability)
        stage['maximum_vnd_allowance'] = str(stage['requests'] * liability * 60000)
    manifest = {'phase': '0.5.2.5-A', 'status': 'VERIFIED_OFFLINE_PREPARATION',
                'as_of': AS_OF.isoformat(), 'source_hashes': source_hashes, 'generation': generation,
                'primary_pair': {'scenario': 'diag-greeting', 'variant': 'B',
                                 'conditions': ['cold', 'seeded'], 'requests': 2, 'execution': 'NOT RUN'},
                'findings': {'topic_only_changes_compiled_context': False,
                             'topical_intention_changes_compiled_context': True,
                             'topic_plus_intention_equals_topical_intention_only': True},
                'scenario_gate_checks': gates, 'future_ladder': ladder,
                'maximum_request_usd': str(liability), 'maximum_request_vnd_allowance': str(liability * 60000),
                'initial_pair_maximum_vnd_allowance': str(2 * liability * 60000),
                'prior_four_request_holds_vnd_allowance': '2820.096',
                'combined_prior_holds_and_initial_pair_vnd_allowance': str((4 + 2) * liability * 60000),
                'authorization': {'owner_authorized': False, 'limits_usd': {'run': 0, 'daily': 0, 'monthly': 0}},
                'credential_reads': 0, 'inference_calls': 0,
                'limitations': ['No live backend behavior demonstrated', 'Only first-turn contexts compiled for multi-turn cases',
                                'No independent current-interest field', 'No live diagnostic dispatcher implemented']}
    if current:
        manifest['source_mode'] = 'current_checkout_offline'
    manifest['fingerprint'] = hashlib.sha256(canonical(manifest).encode()).hexdigest()
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    for name, value in [('manifest.json', manifest), ('cold-start-contexts.json', cold),
                        ('structured-vs-speech-only.json', formats)]:
        (destination / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for name in ('topic_only', 'initiative_only', 'topical_intention', 'seeded'):
        difference = ''.join(difflib.unified_diff(
            json.dumps(cold['cold']['messages'], ensure_ascii=False, indent=2).splitlines(True),
            json.dumps(cold[name]['messages'], ensure_ascii=False, indent=2).splitlines(True),
            fromfile='cold', tofile=name))
        (destination / f'cold-vs-{name}.diff').write_text(difference or '# VERIFIED: compiled messages identical\n', encoding='utf-8')
    difference = ''.join(difflib.unified_diff(
        structured[0]['content'].splitlines(True), plain[0]['content'].splitlines(True),
        fromfile='structured-system', tofile='speech-only-diagnostic-system'))
    (destination / 'structured-vs-speech-only.diff').write_text(difference, encoding='utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current-output', type=Path, help='Prepare current-source offline evidence in a separate directory')
    args = parser.parse_args()
    result = prepare(args.current_output, current=True) if args.current_output else prepare()
    print(json.dumps({'status': result['status'], 'fingerprint': result['fingerprint'],
                      'inference_calls': 0, 'credential_reads': 0, 'cases': 9}))
