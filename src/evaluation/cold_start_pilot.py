"""Bounded two-request orchestration. Frozen cognition is reused unchanged."""
import argparse
import asyncio
from decimal import ROUND_FLOOR
import difflib
from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path
import secrets
import sys
import time
import yaml
from scripts import prepare_character_diagnosis as diagnostic
from src.budget import Budget, Limits, BudgetExceeded
from src.cost_model import D, Price, token_cost
from src.cognitive.contracts import Profile, Event, Decision
from src.cognitive.context import build, compile_messages
from src.cognitive.gateway import Gateway
from src.cognitive.live import load_key
from src.cognitive.runtime import Runtime
from src.cognitive.store import Store
from src.providers import HTTPProvider

ROOT = diagnostic.ROOT
PRIVATE = ROOT / 'artifacts/private/phase0525'
SCOPE = 'cognitive-phase04-total'  # Same lifetime scope as the retained old holds.
RATE = D(60000)
ADDITIONAL_VND = D('1410.05')
COMBINED_VND = D('4230.14')
PRIOR = D('.0470016')
LIABILITY = D('.0117504')
CONDITIONS = ('cold', 'seeded')


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def frozen_sources():
    return {**diagnostic.sources(), Path(__file__).relative_to(ROOT).as_posix(): diagnostic.digest(__file__)}


def validate_auth(auth, fingerprint):
    if auth.get('phase') != '0.5.2.5-A' or auth.get('owner_authorized') is not True:
        raise ValueError('Separate pilot approval required')
    if auth.get('fingerprint') != fingerprint or type(auth.get('max_requests')) is not int or auth.get('max_requests') != 2:
        raise ValueError('Pilot scope/fingerprint mismatch')
    for key, maximum in [('additional_vnd', ADDITIONAL_VND), ('combined_vnd', COMBINED_VND), ('phase_vnd', D(5000))]:
        if not D(auth.get(key, 0)).is_finite() or not 0 < D(auth[key]) <= maximum:
            raise ValueError('Invalid pilot budget')
    expiry = datetime.fromisoformat(auth['valid_until'])
    now = datetime.now(timezone.utc)
    if expiry.tzinfo is None or not now < expiry <= now + timedelta(days=1):
        raise ValueError('Pilot approval expired')
    if not all(auth.get(k) is True for k in ('billing_verified', 'credit_verified', 'pricing_verified',
                                           'ceilings_verified', 'usage_verified', 'key_verified')):
        raise ValueError('Pilot prerequisites missing')


def budget_limit(auth):
    # Round down repeating USD divisions: never round the owner's VND cap up.
    return min(D('.08'), D(auth['combined_vnd']) / RATE,
               D(auth['phase_vnd']) / RATE, PRIOR + D(auth['additional_vnd']) / RATE).quantize(
                   D('0.000000000000000001'), rounding=ROUND_FLOOR)


class PilotGateway(Gateway):
    def __init__(self, provider, budget, generation, condition, expected, check):
        envelope = {'phase04_authorized': True, 'billing_verified': True, 'permissions_verified': True,
                    'credit_verified': True, 'ceilings_verified': True,
                    # Initially retain full liability; refine only known INPUT below.
                    'usage_verified': False, 'allowed_models': [generation['model']],
                    **{k: generation[k] for k in ('input_ceiling', 'output_ceiling', 'thinking_config', 'timeout_seconds')}}
        super().__init__(provider, budget, generation['model'], Price(D('.30'), D('2.50'), D('.03'), reasoning=D('2.50')), envelope)
        self.condition, self.expected, self.check = condition, expected, check
        self.dispatch_context = None
        self.wire_record = None
        gateway = self
        class AuditedTransport:
            is_mock = provider.is_mock
            kind = provider.kind
            async def stream(self, messages, model, parameters):
                required = {'maxOutputTokens': generation['output_ceiling'],
                            'thinkingConfig': generation['thinking_config'], 'responseMimeType': 'application/json',
                            'responseJsonSchema': Decision.model_json_schema()}
                if model != generation['model'] or parameters != required or messages != expected['messages']:
                    raise ValueError('Actual dispatch envelope changed')
                budget.db.execute('UPDATE cold_pilot_attempts SET request_id=? WHERE condition=?', (gateway.request_id, condition))
                if gateway.wire_record:
                    write(gateway.wire_record, {'model': model, 'messages': messages, 'generationConfig': parameters})
                async for chunk in provider.stream(messages, model, parameters):
                    yield chunk
        self.provider = AuditedTransport()

    async def reason(self, messages, metadata=None):
        self.check()
        if messages != self.expected['messages']:
            raise ValueError('Actual compiled context differs from verified preflight')
        self.dispatch_context = messages
        db = self.budget.db
        db.execute('BEGIN IMMEDIATE')
        try:
            if db.execute('SELECT count(*) FROM cold_pilot_attempts').fetchone()[0] >= 2:
                raise BudgetExceeded('Two pilot attempts already consumed')
            db.execute('INSERT INTO cold_pilot_attempts(condition,status) VALUES(?,?)', (self.condition, 'claimed'))
            db.execute('COMMIT')
        except BaseException:
            db.execute('ROLLBACK'); raise
        try:
            decision = await super().reason(messages, {**(metadata or {}), 'purpose': 'cold_start_diagnostic',
                                                       'pilot_condition': self.condition, 'retry_status': 'no_retry'})
            self.retain_output_bound()
            return decision
        finally:
            db.execute('UPDATE cold_pilot_attempts SET request_id=? WHERE condition=?', (self.request_id, self.condition))

    def retain_output_bound(self):
        """Only new request: known final input + all 768 output/thinking tokens.

        This never interprets missing thinking as zero and never touches old holds.
        If usage is incomplete, keep the original full request ceiling.
        """
        usage = self.last_usage
        for name in ('input', 'output', 'reasoning', 'cached'):
            if name in usage and (type(usage[name]) is not int or usage[name] < 0):
                raise ValueError('Invalid usage metadata; retain full liability and stop')
        if usage.get('output', 0) + usage.get('reasoning', 0) > self.authorization['output_ceiling']:
            raise BudgetExceeded('Provider reported output above reviewed ceiling; stop')
        count = usage.get('input')
        if type(count) is not int or not 0 <= count <= self.authorization['input_ceiling']:
            return
        bound = (D(count) * self.price.input + D(self.authorization['output_ceiling']) * self.price.output) / 1000000
        db = self.budget.db
        db.execute('BEGIN IMMEDIATE')
        try:
            row = db.execute('SELECT amount,actual,state FROM reservations WHERE id=?', (self.request_id,)).fetchone()
            if row is None or row[2] != 'settled' or bound > D(row[0]):
                raise ValueError('Unexpected accounting state; retain liability')
            db.execute('UPDATE reservations SET actual=?,basis=? WHERE id=?',
                       (str(bound), 'reported_input_full_output_thinking_ceiling', self.request_id))
            db.execute('COMMIT')
        except BaseException:
            db.execute('ROLLBACK'); raise
        self.annotate(cost_usd=str(bound), cost_basis='reported_input_full_output_thinking_ceiling')


def create_sessions(budget, provider, check):
    generation = json.loads((ROOT / 'configs/experiments/pragmatic/common-generation.json').read_text())
    case = json.loads(diagnostic.SCENARIOS.read_text(encoding='utf-8'))['cases'][0]
    profile = Profile.model_validate(yaml.safe_load((ROOT / 'configs/cognitive/may-v2.yaml').read_text(encoding='utf-8')))
    sessions = {}
    for condition in CONDITIONS:
        store = Store(':memory:', profile)
        store.mutate(0, **diagnostic.CONDITIONS[condition])
        event = Event(id='f' * 32, viewer='evaluation-viewer', text=case['viewer_turns'][0], private=True, at=0)
        store.observe(event)
        expected = diagnostic.compiled('B', case, condition)
        gateway = PilotGateway(provider, budget, generation, condition, expected, check)
        parts = []
        timing = {'started': None, 'first_presented_s': None}
        async def sink(text, parts=parts, timing=timing):
            parts.append(text)
            if timing['first_presented_s'] is None:
                timing['first_presented_s'] = time.monotonic() - timing['started']
        runtime = Runtime(profile, store, gateway, sink, variant='D', expression_chunk_size=3000)
        ir = build(profile, store, event, variant='D', estimator=gateway.estimator)
        if compile_messages(ir) != expected['messages'] or ir['omitted']:
            raise ValueError('Actual session preflight failed')
        sessions[condition] = dict(runtime=runtime, store=store, event=event, gateway=gateway,
                                   parts=parts, timing=timing, context=ir, expected=expected)
    return sessions


async def run_pilot(budget, provider, check, directory):
    directory.mkdir(parents=True, exist_ok=True)
    db = budget.db
    db.execute("CREATE TABLE IF NOT EXISTS cold_pilot_attempts(condition TEXT PRIMARY KEY CHECK(condition IN ('cold','seeded')),status TEXT,request_id TEXT,payload TEXT)")
    if db.execute('SELECT count(*) FROM cold_pilot_attempts').fetchone()[0]:
        raise BudgetExceeded('Pilot already started; no automatic retry or re-run')
    sessions = create_sessions(budget, provider, check)
    for condition, session in sessions.items():
        session['gateway'].wire_record = directory / (condition + '-dispatch-envelope.json')
    # Both ACTUAL sessions are verified and captured before either dispatch.
    contexts = {k: {'state': s['store'].state().model_dump(), 'context': s['context'],
                    'messages': compile_messages(s['context'])} for k, s in sessions.items()}
    write(directory / 'actual-contexts-before-dispatch.json', contexts)
    differences = {'perfect_semantic_isolation': False, 'changed_fields': ['State.topic (not projected)', 'State.intention'],
                   'nonempty_intention_becomes_mandatory': True,
                   'layers': {k: [{'layer': i['layer'], 'priority': i['priority'], 'mandatory': i['mandatory'],
                                   'trust': i['trust']} for i in s['context']['included']] for k, s in sessions.items()},
                   'system_messages_identical': contexts['cold']['messages'][0] == contexts['seeded']['messages'][0],
                   'same_emotion_revision_viewer_greeting_profile_generation': True}
    differences['wire_data_layer_order'] = {k: [i['layer'] for i in json.loads(
        c['messages'][1]['content'].split('\n', 1)[1])] for k, c in contexts.items()}
    differences['estimated_context_tokens'] = {k: c['context']['used'] for k, c in contexts.items()}
    differences['active_intention'] = {k: next(i['text'] for i in c['context']['included']
                                             if i['layer'] == 'active_intention') for k, c in contexts.items()}
    write(directory / 'context-differences.json', differences)
    (directory / 'actual-compiled-context.diff').write_text(''.join(difflib.unified_diff(
        json.dumps(contexts['cold']['messages'], ensure_ascii=False, indent=2).splitlines(True),
        json.dumps(contexts['seeded']['messages'], ensure_ascii=False, indent=2).splitlines(True),
        fromfile='cold-actual', tofile='seeded-actual')), encoding='utf-8')
    order = list(CONDITIONS); secrets.SystemRandom().shuffle(order)
    try:
        for condition in order:
            s = sessions[condition]; g = s['gateway']; start = time.monotonic()
            s['timing']['started'] = start; status = 'valid'; failure = None
            try:
                await s['runtime'].cycle(s['event'])
            except BaseException as exc:
                status = 'cancelled' if isinstance(exc, asyncio.CancelledError) else 'failed'
                failure = getattr(exc, 'code', type(exc).__name__)
                raise
            finally:
                charge = db.execute('SELECT amount,actual,basis FROM reservations WHERE id=?', (g.request_id,)).fetchone()
                audit = db.execute('SELECT value FROM request_audit WHERE id=?', (g.request_id,)).fetchone()
                speech = ''.join(s['parts'])
                packet = {'condition': condition, 'status': status, 'failure': failure,
                          'request_id': g.request_id, 'complete_character_speech': speech,
                          'validated_generated_speech': g.last_decision.speech if g.last_decision else None,
                          'usage_reported': g.last_usage, 'transport_ttft_s': g.last_metrics.get('structured_transport_ttft_s'),
                          'first_presented_s': s['timing']['first_presented_s'], 'total_s': time.monotonic() - start,
                          'reserved_usd': charge[0] if charge else None, 'liability_usd': charge[1] if charge else None,
                          'accounting_basis': charge[2] if charge else None, 'thinking_not_reported': 'reasoning' not in g.last_usage,
                          'request_audit': json.loads(audit[0]) if audit else None,
                          'action': g.last_decision.action if g.last_decision else None,
                          'context_estimated_tokens': s['context']['used'], 'omissions': s['context']['omitted'],
                          'presentation': 'Whole validated speech acknowledged by isolated collector; not human reading time'}
                db.execute('UPDATE cold_pilot_attempts SET status=?,request_id=?,payload=? WHERE condition=?',
                           (status, g.request_id, json.dumps(packet, ensure_ascii=False), condition))
                write(directory / (condition + '-operator-packet.json'), packet)
            if s['parts'] and ''.join(s['parts']) != g.last_decision.speech:
                raise ValueError('Incomplete presented speech; stop')
    finally:
        for s in sessions.values():
            await s['runtime'].close(); s['store'].db.close()
    # Independent review randomization; mapping never enters the review file.
    review_order = list(CONDITIONS); secrets.SystemRandom().shuffle(review_order)
    mapping = {}; candidates = []
    for condition in review_order:
        opaque = 'candidate-' + secrets.token_hex(6)
        mapping[opaque] = condition
        packet = json.loads((directory / (condition + '-operator-packet.json')).read_text(encoding='utf-8'))
        candidates.append({'id': opaque, 'speech': packet['complete_character_speech'], 'status': packet['status']})
    write(directory / 'unblinding.json', mapping)
    write(directory / 'blind-review.json', {'prompt': sessions['cold']['event'].text, 'candidates': candidates,
                                          'human_scores': None, 'owner_review': 'PENDING'})
    template = json.loads((ROOT / 'configs/evaluation/phase0525a-scorecard.example.json').read_text())
    cards = []
    for candidate in candidates:
        card = json.loads(json.dumps(template))
        card.update(response_id=candidate['id'], status='AWAITING_OWNER_REVIEW')
        cards.append(card)
    (directory / 'human-scorecards.jsonl').write_text(''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in cards), encoding='utf-8')
    return budget.report()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true'); parser.add_argument('--authorization')
    args = parser.parse_args()
    if not args.execute:
        print('NOT RUN: explicit --execute and fresh bounded pilot approval required'); return
    if not args.authorization:
        raise ValueError('Pilot authorization path required')
    auth_path = Path(args.authorization)
    auth = json.loads(auth_path.read_text(encoding='utf-8'))
    fingerprint = hashlib.sha256(diagnostic.canonical(frozen_sources()).encode()).hexdigest()
    validate_auth(auth, fingerprint)
    limit = budget_limit(auth)
    budget = Budget(PRIVATE / 'evaluation.sqlite', Limits(limit, limit, limit))
    try:
        old = budget.db.execute('SELECT id,run,amount,state,actual,basis FROM reservations ORDER BY id').fetchall()
        if len(old) != 4 or any(r[1] != SCOPE or r[3] != 'settled' for r in old) or sum((D(r[4]) for r in old), D(0)) != PRIOR:
            raise ValueError('Expected original holds missing/changed; stop')
        directory = PRIVATE / 'cold-start-pilot'
        directory.mkdir(exist_ok=True)
        binding = directory / 'source-binding.json'
        if binding.exists():
            raise ValueError('Pilot binding already exists; preserve prior records, no rerun')
        write(binding, {'fingerprint': fingerprint, 'source_hashes': frozen_sources()})
        def check():
            current = json.loads(auth_path.read_text(encoding='utf-8'))
            if current != auth: raise ValueError('Approval changed during pilot')
            validate_auth(current, hashlib.sha256(diagnostic.canonical(frozen_sources()).encode()).hexdigest())
        provider = HTTPProvider('gemini', 'https://generativelanguage.googleapis.com/v1beta', load_key())
        report = asyncio.run(run_pilot(budget, provider, check, directory))
        assert budget.db.execute('SELECT id,run,amount,state,actual,basis FROM reservations WHERE id IN (?,?,?,?) ORDER BY id', tuple(r[0] for r in old)).fetchall() == old
        assert (D(report['charged_or_ceiling_usd']) - PRIOR) * RATE <= D(auth['additional_vnd'])
        assert D(report['charged_or_ceiling_usd']) * RATE <= D(auth['combined_vnd'])
        write(directory / 'summary.json', {'status': 'MEASURED; human review pending', 'budget': report,
                                          'additional_liability_vnd': str((D(report['charged_or_ceiling_usd']) - PRIOR) * RATE),
                                          'combined_liability_vnd': str(D(report['charged_or_ceiling_usd']) * RATE),
                                          'prior_holds_unchanged': True, 'perfect_semantic_isolation': False})
        print(json.dumps({'pilot_completed': True, 'requests': 2, 'combined_liability_vnd': str(D(report['charged_or_ceiling_usd']) * RATE)}))
    finally:
        # Consumed/failed authorization is closed even after partial execution.
        auth['owner_authorized'] = False
        auth['closed_for_owner_review'] = True
        write(auth_path, auth)
        budget.db.close()


if __name__ == '__main__':
    try:
        main()
    except (ValueError, BudgetExceeded, OSError, KeyboardInterrupt) as exc:
        print('Pilot stopped:', type(exc).__name__, '; no retry. Inspect private records.')
        raise SystemExit(1)
