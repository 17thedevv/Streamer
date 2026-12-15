from decimal import Decimal
import pytest
from src.cost_model import Price, Workload, D, token_cost, estimate
from src.cost_model.model import break_even_requests


def test_normal_no_cache_hand_calculation():
    result = estimate(Price(D('.1'), D('.5')), Workload())
    assert result['requests'] == 7200
    assert result['cost_per_inference_usd'] == D('.0002')
    assert result['monthly_vnd'] == D('37440')
    assert result['daily_vnd'] == D('1248')
    assert result['max_affordable_rpm'] == D(70000)/D(26000)/D(3600)/D('.0002')


def test_cache_and_reasoning_partition_no_double_billing():
    p = Price(D(1), D(4), D('.1'), D('1.25'))
    assert token_cost(p, 1000, 80, 20, 500, 100) == D('.000975')


def test_failure_billing_and_retry_overhead():
    w = Workload(retry_overhead=D('.2'), failed_input_billed_fraction=D(1), failed_output_billed_fraction=D(0))
    assert estimate(Price(D('.1'), D('.5')), w)['cost_per_inference_usd'] == D('.00023')


def test_minimum_deposit_is_capital_not_expense():
    result = estimate(Price(D('.1'), D('.5'), minimum_deposit=D(5), minimum_payment_fee=D('.8'), payment_fee_ratio=D('.055')), Workload())
    assert result['initial_cash_vnd'] == D('150800')
    assert result['monthly_vnd'] == D('58240')


def test_fixed_subscription_gpu_storage():
    p = Price(D(0), D(0), subscription=D(12), gpu_hour=D('.27'), cache_storage_per_million_hour=D(1))
    w = Workload(stored_cache_tokens=1000, cache_storage_hours=D(60), gpu_idle_hours=D(2))
    assert estimate(p,w)['inference_usd'] == D('28.80')
    assert estimate(p,w)['max_affordable_rpm'] == 0


def test_break_even():
    assert break_even_requests(12, '.0002') == 60000
    assert break_even_requests(12, 0) is None


@pytest.mark.parametrize('kwargs', [{'cached_ratio': D('1.1')}, {'rpm': D(-1)}, {'usd_vnd': D(0)}, {'days': 0}, {'input_tokens': -1}])
def test_invalid_workload(kwargs):
    with pytest.raises(ValueError):
        Workload(**kwargs)


def test_unverified_cache_not_free():
    with pytest.raises(ValueError):
        estimate(Price(D(1),D(2)), Workload(cached_ratio=D('.5')))
    with pytest.raises(ValueError):
        estimate(Price(D(1),D(2),D('.1'),cache_minimum_tokens=1024), Workload(input_tokens=1500, cached_ratio=D('.5')))


def test_cache_overflow_and_nan():
    with pytest.raises(ValueError):
        token_cost(Price(D(1),D(2)), 2,1,cached_tokens=3)
    with pytest.raises(ValueError):
        Price(D('NaN'), D(1))
