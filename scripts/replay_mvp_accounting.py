"""Replay the six Phase 1.2 owner requests from an existing private export."""

import argparse
from decimal import Decimal
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.budget.settlement import Pricing, ReservationEvidence, ReviewedEnvelope, assess_settlement, price_reported
from src.cognitive.nguyet_mvp_live import MODEL, PHASE_CAP_VND, VND_PER_USD
from src.providers.gemini_accounting import GeminiUsageEvidence, METHOD, TOKEN_FIELDS


def replay(source):
    original_rows = source['requests']
    turns = source['turns']
    cap = PHASE_CAP_VND
    prior = Decimal(source['before_exposure_vnd']['run'])
    booked = Decimal(source['after_exposure_vnd']['run'])
    if len(turns) != 6 or len(original_rows) != 6 or source['claimed_attempts'] != 6:
        raise ValueError('Expected the completed six-request Phase 1.2 evidence')
    if (not source['prior_ledger_rows_preserved'] or source['other_new_ledger_rows']
            or {turn['request_id'] for turn in turns} != set(original_rows)):
        raise ValueError('Evidence does not isolate the six-request owner session')
    # These are the approved historical rates, with no verified cache discount.
    pricing = Pricing(METHOD, MODEL, 'standard', Decimal('.30'), Decimal('2.50'),
                      None, 'phase-1.2:approved-standard-USD-rates')
    simulated_review = ReviewedEnvelope(pricing, 'simulation-only-version', 768,
                                       'simulation-only-combined-cap-assumption')
    rows = []
    for index, turn in enumerate(turns, 1):
        request_id = turn['request_id']
        request = original_rows[request_id]
        audit = request['audit']
        if audit['model'] != MODEL or audit['runtime_outcome'] != 'presented' or request['ledger_state'] != 'settled':
            raise ValueError('Unexpected historical request outcome')
        original = ReservationEvidence(request_id, Decimal(request['reservation_usd']), pricing, 32768, 768)
        recorded = GeminiUsageEvidence()
        estimate = price_reported(audit['usage'], pricing)
        decision = assess_settlement(original, recorded, evidence_ref='historical:normalized-usage',
                                     decision_validated=True)

        # The collector predates terminal frame and identity capture. Supply those
        # as explicit counterfactuals, while retaining the observed missing counters.
        assumed = GeminiUsageEvidence(status=200, completed=True)
        assumed.observe({
            'modelVersion': simulated_review.model_version,
            'serviceTier': pricing.service_tier,
            'responseId': 'simulation-only-response',
            'usageMetadata': {key: audit['usage'][value] for key, value in TOKEN_FIELDS.items()
                              if value in audit['usage']},
        }, [{'finishReason': 'STOP'}])
        conditional = assess_settlement(original, assumed, evidence_ref='simulation-only-paired-evidence',
                                        decision_validated=True, review=simulated_review)
        if estimate is None or decision.kind != 'unknown_liability' or conditional.kind != 'verified_input':
            raise ValueError('Observed usage differs from the reviewed replay case')
        rows.append({
            'turn': index, 'reserved': original.amount_usd, 'reported': estimate,
            'strict_shadow': decision.proposed_usd, 'conditional_input': conditional.proposed_usd,
            'actual_settlement': Decimal(request['settled_usd']),
        })
    totals = {key: sum(row[key] for row in rows) for key in rows[0] if key != 'turn'}
    if prior + totals['actual_settlement'] * VND_PER_USD != booked:
        raise ValueError('The private evidence has inconsistent exposure totals')
    conditional_exposure = prior + totals['conditional_input'] * VND_PER_USD
    return {
        'units': 'VND', 'status': 'OFFLINE SIMULATION',
        'turns': [{key: value if key == 'turn' else str(value * VND_PER_USD) for key, value in row.items()}
                  for row in rows],
        'totals': {key: str(value * VND_PER_USD) for key, value in totals.items()},
        'booked_exposure_vnd': str(booked),
        'booked_headroom_vnd': str(cap - booked),
        'conditional_exposure_vnd': str(conditional_exposure),
        'conditional_headroom_vnd': str(cap - conditional_exposure),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('evidence', type=Path)
    options = parser.parse_args()
    data = json.loads(options.evidence.read_text(encoding='utf-8'))
    print(json.dumps(replay(data), indent=2))


if __name__ == '__main__':
    main()
