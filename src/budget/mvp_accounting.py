"""Prospective audit records attached to the existing MVP budget connection."""

from dataclasses import asdict
from decimal import Decimal
import json

from .settlement import POLICY, Pricing, ReservationEvidence, assess_settlement


PHASE_RUN = 'cognitive-phase04-total'


def encode(value):
    return json.dumps(value, sort_keys=True, default=str, allow_nan=False)


class MvpAccounting:
    def __init__(self, budget):
        self.budget = budget
        self.origin = None
        db = budget.db
        db.create_function('mvp_reservation_origin', 0, lambda: self.origin)
        db.executescript("""
            CREATE TABLE IF NOT EXISTS mvp_reservation_evidence (
                id TEXT PRIMARY KEY, run TEXT NOT NULL, day TEXT NOT NULL, month TEXT NOT NULL,
                amount TEXT NOT NULL, origin TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS mvp_booked_settlement (
                id TEXT PRIMARY KEY, policy TEXT NOT NULL, exposure TEXT NOT NULL,
                basis TEXT NOT NULL, evidence_ref TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS mvp_shadow_settlement (
                id TEXT NOT NULL, policy TEXT NOT NULL, evidence TEXT NOT NULL,
                PRIMARY KEY (id, policy)
            );
            -- Temporary trigger scopes reservation capture to this MVP connection.
            CREATE TEMP TRIGGER IF NOT EXISTS mvp_record_reservation
            AFTER INSERT ON main.reservations WHEN mvp_reservation_origin() IS NOT NULL
            BEGIN
                INSERT INTO mvp_reservation_evidence
                VALUES (NEW.id, NEW.run, NEW.day, NEW.month, NEW.amount, mvp_reservation_origin());
            END;
            CREATE TRIGGER IF NOT EXISTS mvp_record_booking
            AFTER UPDATE OF state ON reservations
            WHEN OLD.state = 'pending' AND NEW.state = 'settled'
                AND EXISTS (SELECT 1 FROM mvp_reservation_evidence WHERE id = OLD.id)
            BEGIN
                INSERT INTO mvp_booked_settlement
                VALUES (NEW.id, json_extract((SELECT origin FROM mvp_reservation_evidence WHERE id = NEW.id),
                                             '$.policy'), NEW.actual, NEW.basis,
                        'mvp_reservation_evidence:' || NEW.id);
            END;
            CREATE TRIGGER IF NOT EXISTS mvp_protect_reservation
            BEFORE UPDATE ON reservations
            WHEN EXISTS (SELECT 1 FROM mvp_reservation_evidence WHERE id = OLD.id)
                AND (OLD.id IS NOT NEW.id OR OLD.run IS NOT NEW.run OR OLD.day IS NOT NEW.day
                    OR OLD.month IS NOT NEW.month OR OLD.amount IS NOT NEW.amount
                    OR OLD.state IS NOT 'pending' OR NEW.state IS NOT 'settled'
                    OR NEW.actual IS NOT OLD.amount OR NEW.basis IS NOT 'conservative_ceiling')
            BEGIN SELECT RAISE(ABORT, 'Immutable MVP reservation or booking'); END;
            CREATE TRIGGER IF NOT EXISTS mvp_protect_reservation_delete
            BEFORE DELETE ON reservations
            WHEN EXISTS (SELECT 1 FROM mvp_reservation_evidence WHERE id = OLD.id)
            BEGIN SELECT RAISE(ABORT, 'Immutable MVP reservation'); END;
        """)
        # These are fixed table names, never external SQL identifiers.
        for table in ('mvp_reservation_evidence', 'mvp_booked_settlement', 'mvp_shadow_settlement'):
            for operation in ('UPDATE', 'DELETE'):
                db.execute(f"""
                    CREATE TRIGGER IF NOT EXISTS {table}_no_{operation.lower()}
                    BEFORE {operation} ON {table}
                    BEGIN SELECT RAISE(ABORT, 'Immutable MVP accounting evidence'); END;
                """)
            # SQLite REPLACE can bypass delete triggers with recursive triggers disabled.
            db.execute(f"""
                CREATE TRIGGER IF NOT EXISTS {table}_no_replace
                BEFORE INSERT ON {table} WHEN EXISTS (SELECT 1 FROM {table} WHERE id = NEW.id
                    {"AND policy = NEW.policy" if table == "mvp_shadow_settlement" else ""})
                BEGIN SELECT RAISE(ABORT, 'Immutable MVP accounting evidence'); END;
            """)
        db.execute("""
            CREATE TRIGGER IF NOT EXISTS mvp_protect_reservation_replace
            BEFORE INSERT ON reservations
            WHEN EXISTS (SELECT 1 FROM mvp_reservation_evidence WHERE id = NEW.id)
            BEGIN SELECT RAISE(ABORT, 'Immutable MVP reservation'); END;
        """)

    def record_shadow(self, request_id, provider, *, decision_validated):
        db = self.budget.db
        db.execute('BEGIN IMMEDIATE')
        try:
            row = db.execute('SELECT amount, origin FROM mvp_reservation_evidence WHERE id=?', (request_id,)).fetchone()
            if row is None:
                raise ValueError('Missing original MVP reservation evidence')
            amount, encoded_origin = row
            origin = json.loads(encoded_origin)
            prices = origin['pricing']
            for key in ('input_rate', 'output_and_thinking_rate', 'cached_input_rate'):
                if prices[key] is not None:
                    prices[key] = Decimal(prices[key])
            original = ReservationEvidence(request_id, Decimal(amount), Pricing(**prices),
                                           origin['input_ceiling'], origin['output_ceiling'])
            result = assess_settlement(original, provider, evidence_ref=f'provider_stream:{request_id}',
                                       decision_validated=decision_validated)
            payload = encode({'provider': provider.record(), 'decision_validated': decision_validated,
                              'decision': asdict(result)})
            existing = db.execute('SELECT evidence FROM mvp_shadow_settlement WHERE id=? AND policy=?',
                                  (request_id, POLICY)).fetchone()
            if existing is None:
                db.execute('INSERT INTO mvp_shadow_settlement VALUES (?,?,?)', (request_id, POLICY, payload))
            elif existing[0] != payload:
                raise ValueError('Conflicting MVP shadow settlement evidence')
            db.execute('COMMIT')
        except BaseException:
            db.execute('ROLLBACK')
            raise
        return result

    def report(self):
        db = self.budget.db
        now = self.budget.now()
        amounts = dict.fromkeys(('pending', 'settled', 'unknown', 'reported', 'run', 'daily', 'monthly'), Decimal(0))
        priced = shadow_overruns = 0
        # A single SELECT gives a consistent snapshot even with concurrent launches.
        rows = db.execute("""
            SELECT r.run,r.day,r.month,r.amount,r.state,r.actual,s.evidence,
                   EXISTS(SELECT 1 FROM flags WHERE name='overrun')
            FROM reservations AS r
            LEFT JOIN mvp_shadow_settlement AS s ON s.id=r.id AND s.policy=?
        """, (POLICY,)).fetchall()
        for run, day, month, amount, state, actual, evidence, _ in rows:
            pending = state == 'pending'
            exposure = Decimal(amount if pending else actual)
            amounts['pending' if pending else 'settled'] += exposure
            if run == PHASE_RUN:
                amounts['run'] += exposure
            if pending or day == now.strftime('%Y-%m-%d'):
                amounts['daily'] += exposure
            if pending or month == now.strftime('%Y-%m'):
                amounts['monthly'] += exposure
            decision = json.loads(evidence)['decision'] if evidence else {}
            if not pending and (not decision or decision['kind'] == 'unknown_liability'):
                amounts['unknown'] += exposure
            estimate = decision.get('reported_token_cost_usd')
            if estimate is not None:
                priced += 1
                amounts['reported'] += Decimal(estimate)
            shadow_overruns += bool(decision.get('overrun'))
        overrun = bool(rows[0][-1]) if rows else bool(db.execute("SELECT 1 FROM flags WHERE name='overrun'").fetchone())
        headroom = {scope: max(Decimal(0), getattr(self.budget.limits, scope) - amounts[scope])
                    for scope in ('run', 'daily', 'monthly')}
        return {
            'requests': len(rows), 'overrun': overrun, 'shadow_overruns': shadow_overruns,
            'pending_usd': amounts['pending'], 'settled_exposure_usd': amounts['settled'],
            'unknown_settled_liability_usd': amounts['unknown'],
            'reported_token_cost_usd': amounts['reported'] if priced else None, 'priced_requests': priced,
            # A live receipt import path needs separate approval.
            'verified_posted_charge_usd': None,
            'headroom_usd': headroom,
            'available_headroom_usd': Decimal(0) if overrun else min(headroom.values()),
        }
