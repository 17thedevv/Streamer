"""Versioned shadow decisions. Nothing here writes to the spending ledger."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from src.providers.gemini_accounting import GeminiUsageEvidence, invalid_totals, token_count


POLICY = 'nguyet-gemini-v1'
MILLION = Decimal(1_000_000)


@dataclass(frozen=True)
class Pricing:
    endpoint: str
    model: str
    service_tier: str
    input_rate: Decimal
    output_and_thinking_rate: Decimal
    cached_input_rate: Decimal | None
    evidence_ref: str


@dataclass(frozen=True)
class ReservationEvidence:
    reservation_id: str
    amount_usd: Decimal
    pricing: Pricing
    input_ceiling: int
    output_ceiling: int


@dataclass(frozen=True)
class ReviewedEnvelope:
    """Offline policy input representing independent review of the exact deployment."""

    pricing: Pricing
    model_version: str
    combined_output_ceiling: int
    contract_ref: str
    count_contract_ref: str | None = None

    def matches(self, original, identity):
        return bool(self.contract_ref and self.model_version and self.pricing.evidence_ref
                    and self.pricing == original.pricing
                    and self.model_version == identity.get('modelVersion')
                    and self.pricing.service_tier == identity.get('serviceTier')
                    and self.combined_output_ceiling == original.output_ceiling)


@dataclass(frozen=True)
class ReviewedPostedCharge:
    """A request-level USD gross charge independently matched by a reviewer."""

    reservation_id: str
    response_id: str
    gross_usd: Decimal
    provider_record_ref: str
    review_ref: str


@dataclass(frozen=True)
class SettlementDecision:
    kind: str
    proposed_usd: Decimal
    reported_token_cost_usd: Decimal | None
    reason: str
    evidence_refs: tuple[str, ...]
    overrun: bool = False
    policy: str = POLICY
    mode: str = 'shadow'


def price_reported(usage, pricing):
    """Price known categories only, conservatively valuing unclassified input."""
    if not all(token_count(usage, key) for key in ('input', 'output')) or invalid_totals(usage):
        return None
    input_cost = usage['input'] * pricing.input_rate
    if token_count(usage, 'cached') and pricing.cached_input_rate is not None:
        input_cost -= usage['cached'] * (pricing.input_rate - pricing.cached_input_rate)
    output_cost = usage['output'] * pricing.output_and_thinking_rate
    if token_count(usage, 'reasoning'):
        output_cost += usage['reasoning'] * pricing.output_and_thinking_rate
    return (input_cost + output_cost) / MILLION


def assess_settlement(original, provider: GeminiUsageEvidence, *, evidence_ref, decision_validated,
                      review=None, posted=None):
    price = original.pricing
    usage = provider.final_usage
    identity = provider.identity
    refs = (evidence_ref, price.evidence_ref)
    reported = None
    if usage is not None and not provider.problems and identity.get('serviceTier') in (None, price.service_tier):
        reported = price_reported(usage, price)

    def decision(kind, reason, amount=None, extra=()):
        return SettlementDecision(kind, original.amount_usd if amount is None else amount,
                                  reported, reason, refs + extra,
                                  amount is not None and amount > original.amount_usd)

    if posted is not None:
        if (posted.reservation_id == original.reservation_id and posted.response_id
                and posted.response_id == identity.get('responseId')
                and posted.provider_record_ref and posted.review_ref
                and posted.gross_usd.is_finite() and posted.gross_usd >= 0):
            return decision('verified_provider_charge', 'matched_posted_charge', posted.gross_usd,
                            (posted.provider_record_ref, posted.review_ref))
        return decision('unknown_liability', 'unmatched_posted_charge')

    if (not decision_validated or not provider.completed or provider.status != 200
            or provider.finish_reasons != {0: 'STOP'} or provider.block_reason or provider.problems):
        return decision('unknown_liability', 'incomplete_or_unreliable_completion')
    if usage is None or not token_count(usage, 'input') or invalid_totals(usage):
        return decision('unknown_liability', 'missing_or_invalid_final_usage')
    if token_count(usage, 'tool_input') and usage['tool_input'] > 0:
        return decision('unknown_liability', 'unpriced_tool_usage')
    if usage['input'] > original.input_ceiling or (reported is not None and reported > original.amount_usd):
        return SettlementDecision('unknown_liability', original.amount_usd, reported,
                                  'observed_reservation_overrun', refs, overrun=True)
    if review is None:
        return decision('full_conservative', 'combined_output_contract_unverified')
    if not identity.get('responseId') or not review.matches(original, identity):
        return decision('full_conservative', 'unverified_response_or_pricing_identity')

    output = sum(usage[key] for key in ('output', 'reasoning') if token_count(usage, key))
    if (output > original.output_ceiling
            or (token_count(usage, 'total') and usage['total'] > usage['input'] + original.output_ceiling)):
        return SettlementDecision('unknown_liability', original.amount_usd, reported,
                                  'reviewed_output_bound_exceeded', refs + (review.contract_ref,), overrun=True)
    # The total corroborates the explicitly reported billable components.
    if (all(token_count(usage, key) for key in ('input', 'output', 'reasoning', 'cached', 'total'))
            and usage['total'] == usage['input'] + output
            and (usage['cached'] == 0 or price.cached_input_rate is not None)):
        return decision('complete_usage', 'complete_final_usage', reported, (review.contract_ref,))
    upper = (usage['input'] * price.input_rate + original.output_ceiling * price.output_and_thinking_rate) / MILLION
    return decision('verified_input', 'retain_full_output_and_thinking', upper, (review.contract_ref,))


@dataclass(frozen=True)
class PreflightEvidence:
    endpoint: str
    request_digest: str
    model_version: str
    service_tier: str
    input_tokens: int
    evidence_ref: str
    valid_until: datetime


def shadow_preflight(original, count, *, request_digest, checked_at, review=None):
    """Return a hypothetical reservation for a frozen envelope, with no network I/O."""
    if (not request_digest or count.request_digest != request_digest
            or count.endpoint != 'v1beta:countTokens' or not count.evidence_ref
            or checked_at.utcoffset() is None or count.valid_until.utcoffset() is None
            or checked_at >= count.valid_until
            or type(count.input_tokens) is not int or not 0 <= count.input_tokens <= original.input_ceiling
            or review is None or not review.count_contract_ref
            or not review.matches(original, {'modelVersion': count.model_version,
                                             'serviceTier': count.service_tier})):
        return original.amount_usd
    price = original.pricing
    quote = (count.input_tokens * price.input_rate + original.output_ceiling * price.output_and_thinking_rate) / MILLION
    return min(original.amount_usd, quote)
