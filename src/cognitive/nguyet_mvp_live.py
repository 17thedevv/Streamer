"""Local authorization and durable request limits for Nguyệt's Gemini terminal."""
from datetime import datetime, timezone
from decimal import Decimal, ROUND_FLOOR
import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator

from src.budget import Budget, BudgetExceeded, Limits
from src.cost_model import Price
from src.providers import HTTPProvider
from .gateway import Gateway
from .live import load_key

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / 'artifacts/private/phase0525/evaluation.sqlite'
MODEL = 'gemini-3.5-flash-lite'
VND_PER_USD = Decimal(60000)
PHASE_CAP_VND = Decimal(10000)


class Authorization(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)

    phase: Literal['nguyet-mvp']
    approval_id: str = Field(pattern=r'^[a-zA-Z0-9_-]{1,64}$')
    owner_authorized: StrictBool
    valid_until: datetime
    billing_verified: StrictBool
    permissions_verified: StrictBool
    credit_verified: StrictBool
    ceilings_verified: StrictBool
    auto_reload_disabled: StrictBool
    model_verified: StrictBool
    max_requests: int = Field(strict=True, gt=0)
    combined_run_vnd: Decimal = Field(gt=0, le=PHASE_CAP_VND)
    daily_vnd: Decimal = Field(gt=0, le=PHASE_CAP_VND)
    monthly_vnd: Decimal = Field(gt=0, le=PHASE_CAP_VND)
    input_usd_per_million: Decimal = Field(gt=0)
    output_and_thinking_usd_per_million: Decimal = Field(gt=0)

    @model_validator(mode='after')
    def fresh_on_load(self):
        if not all((self.owner_authorized, self.billing_verified, self.permissions_verified,
                    self.credit_verified, self.ceilings_verified, self.auto_reload_disabled, self.model_verified)):
            raise ValueError('MVP live mode requires owner approval and verified prerequisites')
        self.check_expiry()
        return self

    def check_expiry(self):
        if self.valid_until.tzinfo is None or self.valid_until <= datetime.now(timezone.utc):
            raise ValueError('MVP authorization has expired or has no timezone')

    def limits(self):
        def usd(amount):
            return (amount / VND_PER_USD).quantize(Decimal('0.000000000000000001'), rounding=ROUND_FLOOR)

        return Limits(usd(self.combined_run_vnd), usd(self.daily_vnd), usd(self.monthly_vnd))


class AuthorizedGeminiProvider(HTTPProvider):
    def __init__(self, key, approval, *, transport=None):
        super().__init__('gemini', 'https://generativelanguage.googleapis.com/v1beta', key, transport=transport)
        self.approval = approval

    async def stream(self, messages, model, parameters):
        self.approval.check_expiry()
        async for event in super().stream(messages, model, parameters):
            yield event


class MvpGateway(Gateway):
    def __init__(self, provider, budget, approval):
        if budget.limits != approval.limits():
            raise ValueError('Budget must match the MVP authorization')
        price = Price(approval.input_usd_per_million, approval.output_and_thinking_usd_per_million,
                      reasoning=approval.output_and_thinking_usd_per_million)
        super().__init__(provider, budget, MODEL, price, {
            'phase04_authorized': True, 'billing_verified': True, 'permissions_verified': True,
            'credit_verified': True, 'ceilings_verified': True, 'allowed_models': [MODEL],
            'input_ceiling': 32768, 'output_ceiling': 768, 'thinking_config': {'thinkingLevel': 'minimal'},
            'usage_verified': False, 'timeout_seconds': 30,
        })
        self.approval = approval
        serialized = json.dumps(approval.model_dump(mode='json'), sort_keys=True)
        self.fingerprint = hashlib.sha256(serialized.encode()).hexdigest()
        budget.db.execute('''CREATE TABLE IF NOT EXISTS nguyet_mvp_approvals (
            id TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, consumed INTEGER NOT NULL
        )''')

    def claim(self):
        db = self.budget.db
        approval_id = self.approval.approval_id
        db.execute('BEGIN IMMEDIATE')
        try:
            self.approval.check_expiry()
            db.execute('INSERT OR IGNORE INTO nguyet_mvp_approvals VALUES (?, ?, 0)', (approval_id, self.fingerprint))
            changed = db.execute('''UPDATE nguyet_mvp_approvals SET consumed=consumed+1
                WHERE id=? AND fingerprint=? AND consumed<?''',
                                 (approval_id, self.fingerprint, self.approval.max_requests)).rowcount
            if not changed:
                raise BudgetExceeded('MVP approval changed or its request quota is exhausted')
            db.execute('COMMIT')
        except BaseException:
            db.execute('ROLLBACK')
            raise

    @property
    def attempts_left(self):
        row = self.budget.db.execute('SELECT fingerprint, consumed FROM nguyet_mvp_approvals WHERE id=?',
                                     (self.approval.approval_id,)).fetchone()
        if row is None:
            return self.approval.max_requests
        return max(0, self.approval.max_requests - row[1]) if row[0] == self.fingerprint else 0

    async def reason(self, messages, metadata=None):
        self.claim()
        return await super().reason(messages, {**(metadata or {}), 'mvp_approval_id': self.approval.approval_id})


def open_gateway(path):
    approval = Authorization.model_validate_json(path.read_bytes())
    key = load_key()
    if not LEDGER.is_file():
        raise ValueError('The shared Gemini pilot ledger is required for MVP live mode')
    budget = Budget(LEDGER, approval.limits())
    try:
        provider = AuthorizedGeminiProvider(key, approval)
        return MvpGateway(provider, budget, approval)
    except BaseException:
        budget.db.close()
        raise
