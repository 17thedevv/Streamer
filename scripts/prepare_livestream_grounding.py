"""Pure offline context preparation; no live runner, credentials or private inputs."""
import argparse
import difflib
import hashlib
import json
from decimal import Decimal
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import yaml
from src.cognitive.context import build, compile_messages
from src.cognitive.contracts import Event, Profile
from src.cognitive.estimation import OfflineEstimator
from src.cognitive.pragmatics import PragmaticGuidance, SituationFrame
from src.cognitive.store import Store

CONFIG = ROOT / 'configs/experiments/livestream-grounding.json'
SCENARIOS = ROOT / 'benchmarks/phase0526/livestream_scenarios.json'
OUTPUT = ROOT / 'docs/phase-0.5.2/livestream-preparation'
DOCS = ('LIVESTREAM_GROUNDING_AUDIT.md', 'LIVESTREAM_CONTEXT_DESIGN.md',
        'SPOKEN_EXPRESSION_AUDIT.md', 'LIVESTREAM_DIAGNOSTIC_PLAN.md')


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def settings():
    cfg = load(CONFIG)
    generation = load(ROOT / cfg['generation'])
    profile = Profile.model_validate(yaml.safe_load((ROOT / cfg['profile']).read_text(encoding='utf-8')))
    guidance = PragmaticGuidance.model_validate(yaml.safe_load((ROOT / cfg['pragmatics']).read_text(encoding='utf-8')))
    return cfg, generation, profile, guidance


def initialize(condition, text):
    """Existing Store contract, identical revision/emotion and private scope in every arm."""
    cfg, generation, profile, guidance = settings()
    arm = cfg['conditions'][condition]
    frame = SituationFrame(kind=arm['frame_kind'], description=(
        cfg['frame_description'] if arm['frame_kind'] == 'simulated_livestream' else ''))
    store = Store(':memory:', profile)
    store.mutate(0, topic='', intention=cfg['synthetic_intention'] if arm['seed_intention'] else '')
    event = Event(id='f' * 32, viewer='synthetic-viewer', display_name='synthetic-viewer',
                  text=text, private=True, at=0)
    store.observe(event)
    return profile, store, event, guidance, frame, generation


def compiled(condition, case):
    profile, store, event, guidance, frame, generation = initialize(condition, case['viewer_turns'][0])
    try:
        ir = build(profile, store, event, variant=generation['context_variant'],
                   estimator=OfflineEstimator('gemini'), pragmatics=guidance, frame=frame,
                   cultural=(), cultural_budget=generation['cultural_budget'])
        return {'status': 'VERIFIED_OFFLINE', 'condition': condition, 'scenario': case['id'],
                'provenance': 'synthetic operator initialization; not live request evidence',
                'event': event.model_dump(), 'state': store.state().model_dump(),
                'initial_history': [], 'initial_memories': [], 'autonomy': profile.autonomy,
                'context': ir, 'messages': compile_messages(ir)}
    finally:
        store.db.close()


def layer_summary(context):
    return [{k: i[k] for k in ('layer', 'priority', 'mandatory', 'trust')}
            for i in context['context']['included']]


def wire_layers(context):
    return [x['layer'] for x in json.loads(context['messages'][1]['content'].split('\n', 1)[1])]


def compare(left, right):
    a = {i['layer']: i for i in left['context']['included']}
    b = {i['layer']: i for i in right['context']['included']}
    return {'changed_layer_fields': {name: [k for k in a[name] if a[name][k] != b[name][k]]
                                    for name in sorted(a.keys() & b.keys()) if a[name] != b[name]},
            'selected_only_left': sorted(a.keys() - b.keys()),
            'selected_only_right': sorted(b.keys() - a.keys()),
            'selection_left': layer_summary(left), 'selection_right': layer_summary(right),
            'wire_data_order_left': wire_layers(left), 'wire_data_order_right': wire_layers(right),
            'omitted_left': left['context']['omitted'], 'omitted_right': right['context']['omitted'],
            'estimated_token_delta': right['context']['used'] - left['context']['used'],
            'system_messages_identical': left['messages'][0] == right['messages'][0]}


def check(context):
    ir = context['context']
    layers = {i['layer']: i for i in ir['included']}
    required = {'runtime_contract', 'core_identity', 'current_stimulus', 'pragmatic_guidance',
                'situational_frame', 'current_self', 'social_context'}
    assert required <= layers.keys() and all(layers[n]['mandatory'] for n in required)
    assert ir['used'] <= ir['target'] == 2500 and not ir['omitted']
    frame = json.loads(layers['situational_frame']['text'])
    assert frame['runtime_facts'] == {'interaction': 'text', 'physical_sensors': False,
                                      'external_broadcast_verified': False}
    assert frame['scenario']['status'] == 'operator_assumption_not_external_fact'
    assert frame['unknown'] == ['physical_location', 'physical_activity']
    assert layers['situational_frame']['trust'] == 'data'
    assert json.loads(layers['current_stimulus']['text'])['visibility'] == 'private'
    assert json.loads(layers['social_context']['text'])['relationship'] == 'No closeness inferred'
    assert context['initial_history'] == context['initial_memories'] == []
    assert not context['autonomy'] and context['state']['topic'] == ''
    assert context['state']['revision'] == 1 and context['state']['emotion'] == 'bình thản'
    assert not any(n in layers for n in ('conversation_context', 'relevant_memory', 'cultural_knowledge'))
    return {'scenario': context['scenario'], 'condition': context['condition'],
            'status': 'VERIFIED_OFFLINE', 'first_turn_only': True,
            'estimated_input_tokens': ir['used'], 'minimum_required_tokens': ir['minimum_required_tokens'],
            'omissions': ir['omitted'], 'wire_data_order': wire_layers(context),
            'messages_sha256': hashlib.sha256(canonical(context['messages']).encode()).hexdigest()}


def source_hashes(*, current=False):
    # This frozen manifest explicitly excludes the sealed held-out dataset.
    baseline = load(ROOT / 'docs/phase-0.5.2/evaluation-preparation/plan.json')['source_hashes']
    for name in baseline:
        assert 'heldout' not in name and 'benchmarks/datasets' not in name
    observed = {name: digest(ROOT / name) for name in baseline}
    if not current and observed != baseline:
        raise ValueError('Frozen baseline changed; use the historical checkout')
    paths = [CONFIG, SCENARIOS, Path(__file__), ROOT / 'tests/test_livestream_grounding.py',
             ROOT / 'src/evaluation/cold_start_pilot.py']
    paths += [ROOT / 'docs/phase-0.5.2' / name for name in DOCS]
    return {**observed, **{p.relative_to(ROOT).as_posix(): digest(p) for p in paths}}


def budget_proposal():
    # Historical liability snapshot from read-only accounting audit, not a billing receipt.
    # Pricing/credit/FX eligibility is deliberately NOT reverified in this offline phase.
    per_request = (Decimal(32768) * Decimal('.30') + Decimal(768) * Decimal('2.50')) / 1000000
    allowance = per_request * 60000
    prior = Decimal('3104.154')
    return {'status': 'ESTIMATED; future execution NOT AUTHORIZED',
            'allowance_vnd_per_usd': 60000, 'input_ceiling': 32768, 'output_and_thinking_ceiling': 768,
            'historical_input_usd_per_million': '.30', 'historical_output_usd_per_million': '2.50',
            'maximum_request_usd': str(per_request), 'maximum_request_vnd_allowance': str(allowance),
            'prior_liability_vnd_allowance': str(prior), 'prior_requests': 6,
            'preserved_stage1_holds_vnd_allowance': '2820.096',
            'phase_cap_vnd': 5000, 'previous_closed_combined_cap_vnd': '4230.14',
            'three_arm_one_request_each': {'requests': 3, 'additional_vnd': str(3 * allowance),
                'combined_vnd': str(prior + 3 * allowance), 'status': 'BLOCKED: exceeds absolute phase cap'},
            'possible_first_pair_L0_L1': {'requests': 2, 'additional_vnd': str(2 * allowance),
                'combined_vnd': str(prior + 2 * allowance),
                'status': 'NOT RUN: requires fresh explicit authorization and combined cap; no L2 or retries'},
            'repeated_three_arm_screen': {'requests': 9, 'additional_vnd': str(9 * allowance),
                'combined_vnd': str(prior + 9 * allowance), 'status': 'BLOCKED: unfunded design only'}}


def prepare(destination=OUTPUT, *, current=False):
    if current and Path(destination).resolve().is_relative_to(OUTPUT.parent):
        raise ValueError('Current evidence requires a separate output directory')
    hashes = source_hashes(current=current)
    cfg, generation, profile, guidance = settings()
    assert not cfg['owner_authorized'] and cfg['max_live_requests'] == 0
    assert set(cfg['limits_usd'].values()) == {0} and not generation['live_authorized']
    assert not cfg['culture'] and not profile.autonomy and not generation['creative']
    dataset = load(SCENARIOS)
    assert dataset['split'] == 'dev_only' and len(dataset['cases']) == 8
    contexts = {}; gates = []
    for case in dataset['cases']:
        arms = {arm: compiled(arm, case) for arm in cfg['conditions']}
        assert len({c['messages'][0]['content'] for c in arms.values()}) == 1
        for context in arms.values():
            gates.append({**check(context), 'future_requests_per_dialogue': len(case['viewer_turns'])})
        contexts[case['id']] = arms
    primary = contexts['live-enter']
    pairs = [('L0', 'L1'), ('L1', 'L2'), ('L0', 'L2')]
    differences = {a + '-vs-' + b: compare(primary[a], primary[b]) for a, b in pairs}
    manifest = {'phase': '0.5.2.6', 'status': 'VERIFIED_OFFLINE', 'source_hashes': hashes,
                'controls': cfg, 'generation': generation, 'budget_proposal': budget_proposal(),
                'scenario_gate_checks': gates, 'primary_scenario': 'live-enter',
                'compiled_differences': differences, 'inference_calls': 0, 'credential_reads': 0,
                'live_behavior': 'NOT RUN', 'human_quality': 'NOT RUN',
                'limitations': ['Only first-turn contexts compiled; later turns require actual presented responses',
                    'Intention changes mandatory treatment and ordering as well as semantics',
                    'L0 retains unspecified frame layer because fixed pragmatic guidance requires it',
                    'Role and segment are semantic description text, not typed validated role fields',
                    'Token counts are offline estimates, not provider counts or financial bounds',
                    'Separate mock continuity regression drops oldest viewer turn at turn three; not intelligence evidence']}
    if current:
        manifest['source_mode'] = 'current_checkout_offline'
    manifest['fingerprint'] = hashlib.sha256(canonical(manifest).encode()).hexdigest()
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    for name, value in [('manifest.json', manifest), ('compiled-contexts.json', contexts)]:
        (destination / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for a, b in pairs:
        difference = ''.join(difflib.unified_diff(
            json.dumps(primary[a]['messages'], ensure_ascii=False, indent=2).splitlines(True),
            json.dumps(primary[b]['messages'], ensure_ascii=False, indent=2).splitlines(True),
            fromfile=a, tofile=b))
        (destination / f'{a}-vs-{b}.diff').write_text(difference, encoding='utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current-output', type=Path, help='Prepare current-source offline evidence in a separate directory')
    args = parser.parse_args()
    manifest = prepare(args.current_output, current=True) if args.current_output else prepare()
    print(json.dumps({'status': manifest['status'], 'fingerprint': manifest['fingerprint'],
                      'contexts': len(manifest['scenario_gate_checks']), 'inference_calls': 0, 'credential_reads': 0}))
