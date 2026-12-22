"""Run the frozen Phase 1.2.5 Scope A comparison under two owner approvals."""

import argparse
import asyncio
from contextlib import closing
from datetime import timedelta
import hashlib
import json
from pathlib import Path
import re
import sys

from scripts.prepare_extended_validation import CANDIDATES, PRIVATE, blind_packet, write_json
from src.budget import BudgetExceeded
from src.budget.development_policy import LEGACY_CAP_VND, REVIEWED_CAP_VND, SCOPES
from src.budget.mvp_accounting import encode
from src.budget.settlement import POLICY
from src.cognitive.context_experiment import compare_contexts, dump, gemini_body
from src.cognitive.contracts import Event
from src.cognitive.nguyet import configuration
from src.cognitive.nguyet_mvp_live import (
    LEDGER, MODEL, CapacityApproval, MvpGateway, development_exposure, fingerprint, open_gateway,
)
from src.cognitive.runtime import Runtime
from src.cognitive.store import Store
from src.providers.api import ProviderError
from src.providers.gemini_accounting import ENDPOINT, token_count


def digest(content):
    return hashlib.sha256(content).hexdigest()


def starting_event(store, plan):
    row = store.db.execute('SELECT value FROM events WHERE id=?', (plan['event_id'],)).fetchone()
    if row is None:
        raise ValueError('Frozen event is absent')
    event = Event.model_validate_json(row[0])
    if event.viewer != plan['viewer'] or event.text != plan['review_context']['current_viewer_line']:
        raise ValueError('Frozen event or viewer differs from the review packet')
    return event


def validate_packet(directory, config):
    raw_plan = (directory / 'operator-plan.json').read_bytes()
    plan = json.loads(raw_plan)
    snapshot = (directory / 'starting-context.sqlite').read_bytes()
    if (plan['snapshot_sha256'] != digest(snapshot) or plan['model'] != MODEL
            or plan['endpoint'] != f'{ENDPOINT}/models/{MODEL}:streamGenerateContent?alt=sse'
            or sorted(plan['dispatch_order']) != sorted(CANDIDATES)
            or sorted(plan['presentation_order']) != sorted(CANDIDATES)):
        raise ValueError('Frozen Scope A envelope does not match this launcher')

    profile, guidance, frame = config
    store = Store(':memory:', profile)
    with closing(store.db):
        store.db.deserialize(snapshot)
        event = starting_event(store, plan)
        branches = compare_contexts(profile, store, event, guidance=guidance, frame=frame)
    if plan['arms']['original']['selected'] != plan['arms']['extended']['selected']:
        raise ValueError('Frozen arms must contain the same selected context IDs')
    for name, compiler in zip(CANDIDATES, ('baseline', 'extended')):
        arm, branch = plan['arms'][name], branches[compiler]
        body = gemini_body(branch['messages'])
        selected = {item['id']: item['layer'] for item in branch['included']}
        if (arm['messages'] != branch['messages'] or arm['body_sha256'] != digest(dump(body).encode())
                or arm['selected'] != selected or arm['omitted'] != branch['omitted']
                or plan['generation_config'] != body['generationConfig']):
            raise ValueError('Current compilation differs from the frozen Scope A packet')
    return plan, snapshot, digest(raw_plan)


class PairGateway(MvpGateway):
    def begin_pair(self):
        """Claim this packet once across processes, restarts and approval IDs."""
        db = self.budget.db
        db.execute('BEGIN IMMEDIATE')
        try:
            self.approval.check_expiry()
            if self.attempts_left != SCOPES['A'].attempts:
                raise BudgetExceeded('Scope A requires a fresh two-attempt authorization')
            db.execute('''CREATE TABLE IF NOT EXISTS nguyet_mvp_pairs (
                packet_sha256 TEXT PRIMARY KEY, approval_id TEXT UNIQUE NOT NULL,
                approval_fingerprint TEXT NOT NULL
            )''')
            claimed = db.execute('INSERT OR IGNORE INTO nguyet_mvp_pairs VALUES (?, ?, ?)',
                                 (self.approval.packet_sha256, self.approval.approval_id,
                                  self.fingerprint)).rowcount
            if not claimed:
                raise BudgetExceeded('Scope A packet or approval was already launched')
            db.execute('COMMIT')
        except BaseException:
            db.execute('ROLLBACK')
            raise

    async def reason(self, messages, metadata=None):
        if messages != self.original_messages:
            raise ValueError('Runtime input differs from the frozen Original arm')
        return await super().reason(
            self.arm['messages'],
            {**(metadata or {}), 'purpose': 'scope_a_comparison', 'comparison_arm': self.arm_name,
             'packet_sha256': self.approval.packet_sha256, 'body_sha256': self.arm['body_sha256']},
        )


def arm_record(gateway, store, event, started, error):
    utterance = store.db.execute('SELECT presented,status FROM utterances WHERE event=? AND viewer=?',
                                 (event.id, event.viewer)).fetchone()
    decision = gateway.last_decision
    row = gateway.budget.db.execute('''SELECT audit.value, shadow.evidence FROM request_audit AS audit
        LEFT JOIN mvp_shadow_settlement AS shadow ON shadow.id = audit.id AND shadow.policy = ?
        WHERE audit.id = ?''', (POLICY, gateway.request_id)).fetchone()
    audit, shadow = (json.loads(value) if value else None for value in (row or (None, None)))
    traces = [json.loads(value) for value, in store.db.execute(
        "SELECT value FROM traces WHERE viewer=? AND json_extract(value,'$.event')=? ORDER BY rowid",
        (event.viewer, event.id),
    )]
    outcome = utterance[1] if utterance else (decision.action if decision else 'failed')
    return {
        'event': event.id, 'viewer': event.viewer, 'request_id': gateway.request_id,
        'outcome': outcome,
        'presented_speech': utterance[0] if utterance else '',
        'error': type(error).__name__ if error else None,
        'provider_error_kind': error.kind if isinstance(error, ProviderError) else None,
        'state_before': started, 'state_after': store.state().model_dump(),
        'selected': gateway.arm['selected'], 'omitted': gateway.arm['omitted'],
        'audit': audit, 'shadow': shadow, 'runtime_traces': traces, 'verified_posted_charge': None,
    }


async def run_arm(gateway, config, snapshot, plan, name, output):
    profile, guidance, frame = config
    store = Store(':memory:', profile)
    with closing(store.db):
        store.db.deserialize(snapshot)
        event = starting_event(store, plan)
        started = store.state().model_dump()
        gateway.arm_name, gateway.arm = name, plan['arms'][name]
        acknowledged = []

        async def present(text):
            acknowledged.append(text)

        runtime = Runtime(profile, store, gateway, present, pragmatics=guidance, frame=frame,
                          expression_chunk_size=3000)
        error = None
        try:
            await runtime.cycle(event)
            evidence = gateway.provider.evidence
            usage = evidence.final_usage or {}
            if (not evidence.completed or evidence.problems or evidence.block_reason
                    or evidence.finish_reasons != {0: 'STOP'}
                    or evidence.identity.get('modelVersion') not in (None, MODEL)
                    or evidence.identity.get('serviceTier') not in (None, 'standard')
                    or not all(token_count(usage, key) for key in ('input', 'output'))):
                raise ValueError('Unexpected provider evidence; comparison stopped')
            record = arm_record(gateway, store, event, started, error)
            if (not record['audit'] or not record['shadow']
                    or record['audit']['cost_basis'] != 'conservative_ceiling'
                    or record['audit']['cost_usd'] != record['audit']['reservation_usd']
                    or record['shadow']['decision']['kind'] != 'full_conservative'
                    or record['outcome'] not in ('presented', 'listen', 'wait')
                    or record['presented_speech'] != ''.join(acknowledged)):
                raise ValueError('Presentation or accounting evidence is incomplete')
        except BaseException as exc:
            error = exc
            raise
        finally:
            write_json(output / f'{name}.json', arm_record(gateway, store, event, started, error))
            (output / f'{name}.sqlite').write_bytes(store.db.serialize())
    return record


async def run_pair(gateway, config, snapshot, plan, directory):
    output = directory / 'comparison-run'
    if output.exists():
        raise ValueError('Scope A already has private execution evidence')
    gateway.begin_pair()
    output.mkdir()
    gateway.original_messages = plan['arms']['original']['messages']
    observations = {}
    for name in plan['dispatch_order']:
        observations[name] = await run_arm(gateway, config, snapshot, plan, name, output)
    write_json(output / 'owner-review.json', blind_packet(plan, observations))


def preflight(plan, packet_sha256, capacity_path):
    used, overrun, _ = development_exposure(LEDGER)
    info = {
        'model': plan['model'], 'endpoint': plan['endpoint'], 'packet_sha256': packet_sha256,
        'ledger_exposure_vnd': used, 'overrun': overrun,
        'legacy_headroom_vnd': LEGACY_CAP_VND - used['combined_run_vnd'],
        'proposed_capacity_vnd': REVIEWED_CAP_VND, 'maximum_attempts': SCOPES['A'].attempts,
        'maximum_new_vnd': SCOPES['A'].max_new_vnd, 'window_minutes': SCOPES['A'].window // timedelta(minutes=1),
        'proposed_minimum_caps_vnd': {key: value + SCOPES['A'].max_new_vnd for key, value in used.items()},
    }
    if capacity_path is not None:
        info['capacity_fingerprint'] = fingerprint(CapacityApproval.model_validate_json(capacity_path.read_bytes()))
    print(encode(info))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packet', help='Existing private comparison directory name')
    parser.add_argument('--preflight', action='store_true', help='Read packet and ledger without provider access')
    parser.add_argument('--development-capacity', type=Path)
    parser.add_argument('--authorization', type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,59}', args.packet):
        parser.error('Use a simple private packet name')
    if args.preflight:
        if args.authorization is not None:
            parser.error('Preflight does not use a live request authorization')
    elif args.authorization is None or args.development_capacity is None:
        parser.error('Scope A requires separate capacity and request authorizations')

    directory = PRIVATE / args.packet
    try:
        config = configuration()
        plan, snapshot, packet_sha256 = validate_packet(directory, config)
        if args.preflight:
            preflight(plan, packet_sha256, args.development_capacity)
        else:
            gateway = open_gateway(args.authorization, capacity_path=args.development_capacity,
                                   scope='A', packet_sha256=packet_sha256, gateway_class=PairGateway)
            with closing(gateway.budget.db):
                asyncio.run(run_pair(gateway, config, snapshot, plan, directory))
            print('Scope A complete. Share only comparison-run/owner-review.json for blind feedback.')
    except (Exception, KeyboardInterrupt) as exc:
        print(f'Scope A stopped ({type(exc).__name__}). Review private evidence before taking further action.',
              file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
