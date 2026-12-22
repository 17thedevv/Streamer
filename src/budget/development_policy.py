"""Reviewed ceilings for the shared Nguyệt development ledger."""
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal


LEGACY_CAP_VND = Decimal('10000')
REVIEWED_CAP_VND = Decimal('30000')
CAPACITY_POLICY = 'nguyet-development-v1'
VND_PER_USD = Decimal('60000')
INPUT_RATE = Decimal('0.30')
OUTPUT_AND_THINKING_RATE = Decimal('2.50')
INPUT_CEILING = 32768
OUTPUT_CEILING = 768
ATTEMPT_RESERVATION_VND = (
    (INPUT_CEILING * INPUT_RATE + OUTPUT_CEILING * OUTPUT_AND_THINKING_RATE)
    * VND_PER_USD / Decimal('1000000')
)


@dataclass(frozen=True)
class Scope:
    attempts: int
    window: timedelta

    @property
    def max_new_vnd(self):
        return self.attempts * ATTEMPT_RESERVATION_VND


SCOPES = {
    'A': Scope(2, timedelta(minutes=15)),
    'B': Scope(4, timedelta(minutes=20)),
    'C': Scope(8, timedelta(minutes=30)),
}
