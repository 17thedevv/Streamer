"""Decimal costs. All prices are USD per million tokens unless named otherwise."""
from dataclasses import dataclass, replace
from decimal import Decimal
from math import inf


def D(value):
    return Decimal(str(value))


@dataclass(frozen=True)
class Price:
    input: Decimal
    output: Decimal
    cached_input: Decimal | None = None
    cache_write: Decimal | None = None
    reasoning: Decimal | None = None
    subscription: Decimal = D(0)
    gpu_hour: Decimal = D(0)
    minimum_deposit: Decimal = D(0)
    payment_fee_ratio: Decimal = D(0)
    minimum_payment_fee: Decimal = D(0)
    cache_storage_per_million_hour: Decimal = D(0)
    cache_minimum_tokens: int = 0

    def __post_init__(self):
        for key, value in self.__dict__.items():
            if value is not None and (not D(value).is_finite() or D(value) < 0):
                raise ValueError(f"Invalid price: {key}")


@dataclass(frozen=True)
class Workload:
    hours_per_day: Decimal = D(2)
    days: int = 30
    rpm: Decimal = D(2)
    input_tokens: int = 1500
    output_tokens: int = 100
    reasoning_tokens: int = 0
    cached_ratio: Decimal = D(0)
    cache_write_ratio: Decimal = D(0)
    # Extra failed attempts per successful request; do not multiply successes again.
    retry_overhead: Decimal = D(0)
    failed_input_billed_fraction: Decimal = D(1)
    failed_output_billed_fraction: Decimal = D(1)
    stored_cache_tokens: int = 0
    cache_storage_hours: Decimal = D(0)
    gpu_idle_hours: Decimal = D(0)
    usd_vnd: Decimal = D(26000)
    budget_vnd: Decimal = D(70000)

    def __post_init__(self):
        for key, value in self.__dict__.items():
            if not D(value).is_finite() or D(value) < 0:
                raise ValueError(f"Invalid workload: {key}")
        if self.days == 0 or self.hours_per_day == 0 or self.usd_vnd == 0:
            raise ValueError("days, hours_per_day and usd_vnd must be positive")
        for key in ("cached_ratio", "cache_write_ratio", "failed_input_billed_fraction", "failed_output_billed_fraction"):
            if getattr(self, key) > 1:
                raise ValueError(f"{key} must be <= 1")
        if self.cached_ratio + self.cache_write_ratio > 1:
            raise ValueError("Cache read and write partitions overlap")


def token_cost(price: Price, input_tokens, output_tokens, reasoning_tokens=0,
               cached_tokens=0, cache_write_tokens=0):
    """output_tokens EXCLUDES reasoning; adapters normalize provider-inclusive counts."""
    values = [input_tokens, output_tokens, reasoning_tokens, cached_tokens, cache_write_tokens]
    if any(D(v) < 0 or not D(v).is_finite() for v in values):
        raise ValueError("Invalid token usage")
    if cached_tokens + cache_write_tokens > input_tokens:
        raise ValueError("Cache counts exceed total input")
    if cached_tokens and price.cached_input is None:
        raise ValueError("Cached pricing unsupported/unverified")
    if cache_write_tokens and price.cache_write is None:
        raise ValueError("Cache write pricing unsupported/unverified")
    uncached = D(input_tokens) - D(cached_tokens) - D(cache_write_tokens)
    return (uncached * price.input + D(cached_tokens) * (price.cached_input or D(0))
            + D(cache_write_tokens) * (price.cache_write or D(0))
            + D(output_tokens) * price.output
            + D(reasoning_tokens) * (price.reasoning if price.reasoning is not None else price.output)) / D(1_000_000)


def estimate(price: Price, work: Workload):
    if work.cached_ratio and work.input_tokens * work.cached_ratio < price.cache_minimum_tokens:
        raise ValueError("Requested cached prefix is below provider minimum")
    unit = token_cost(price, work.input_tokens, work.output_tokens, work.reasoning_tokens,
                      D(work.input_tokens) * work.cached_ratio,
                      D(work.input_tokens) * work.cache_write_ratio)
    # Failed requests conservatively miss cache; fractions must come from billing evidence.
    failed = token_cost(price, D(work.input_tokens) * work.failed_input_billed_fraction,
                        D(work.output_tokens) * work.failed_output_billed_fraction,
                        D(work.reasoning_tokens) * work.failed_output_billed_fraction)
    unit += work.retry_overhead * failed
    hours = work.hours_per_day * work.days
    requests = hours * 60 * work.rpm
    fixed = (price.subscription + price.gpu_hour * (hours + work.gpu_idle_hours)
             + D(work.stored_cache_tokens) / D(1_000_000)
             * work.cache_storage_hours * price.cache_storage_per_million_hour)
    inference = requests * unit + fixed
    # Model one monthly top-up; balance carry-over, tax and actual bank spread are separate.
    monthly_fee = max(inference * price.payment_fee_ratio, price.minimum_payment_fee) if inference else D(0)
    monthly = inference + monthly_fee
    initial_principal = max(price.minimum_deposit, inference)
    initial_fee = max(initial_principal * price.payment_fee_ratio, price.minimum_payment_fee) if initial_principal else D(0)
    budget = work.budget_vnd / work.usd_vnd
    # total + max(total*fee_ratio, minimum_fee) <= budget requires both inequalities.
    allowed_usage = min(budget / (1 + price.payment_fee_ratio), budget - price.minimum_payment_fee)
    affordable = max(D(0), allowed_usage - fixed) / (hours * 60 * unit) if unit else (inf if monthly <= budget else 0)
    exhaust = D(affordable) * hours / work.rpm if work.rpm and unit else (inf if monthly <= budget else 0)
    return dict(requests=requests, cost_per_inference_usd=unit,
                cost_per_hour_vnd=monthly * work.usd_vnd / hours,
                daily_vnd=monthly * work.usd_vnd / work.days,
                monthly_vnd=monthly * work.usd_vnd, inference_usd=inference,
                payment_fee_usd=monthly_fee, initial_cash_vnd=(initial_principal + initial_fee) * work.usd_vnd,
                max_affordable_rpm=affordable, exhaustion_active_hours=exhaust,
                status="ESTIMATED")


def break_even_requests(subscription_usd, marginal_paygo_usd, subscription_marginal_usd=0):
    difference = D(marginal_paygo_usd) - D(subscription_marginal_usd)
    return D(subscription_usd) / difference if difference > 0 else None
