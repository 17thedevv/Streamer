"""Local authorization and durable request limits for Nguyệt's Gemini terminal."""
import asyncio
from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_FLOOR
import hashlib
import json
from pathlib import Path
import sqlite3
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator

from src.budget import Budget, BudgetExceeded, Limits
from src.budget.development_policy import (
    ATTEMPT_RESERVATION_VND, CAPACITY_POLICY, INPUT_CEILING, INPUT_RATE, LEGACY_CAP_VND,
    OUTPUT_AND_THINKING_RATE, OUTPUT_CEILING, REVIEWED_CAP_VND, SCOPES, VND_PER_USD,
)
from src.budget.mvp_accounting import MvpAccounting, PHASE_RUN, encode
from src.budget.settlement import POLICY, Pricing
from src.cost_model import Price
from src.providers.gemini_accounting import AccountingGeminiProvider, GeminiUsageEvidence, METHOD
from .gateway import Gateway
from .live import load_key

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / 'artifacts/private/phase0525/evaluation.sqlite'
MODEL = 'gemini-3.5-flash-lite'
# Historical name used by the Phase 1.2 accounting replay.
PHASE_CAP_VND = LEGACY_CAP_VND
PRICING_SOURCE = 'https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite'
APPROVAL_ID = r'^[a-zA-Z0-9_-]{1,64}$'
SHA256 = r'^[a-f0-9]{64}$'


def fingerprint(record):
    serialized = json.dumps(record.model_dump(mode='json'), sort_keys=True)
    return hashlib.sha256(serialized.encode()).hexdigest()


class Authorization(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)

    phase: Literal['nguyet-mvp']
    approval_id: str = Field(pattern=APPROVAL_ID)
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


class CapacityApproval(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)

    policy: Literal[CAPACITY_POLICY]
    approval_id: str = Field(pattern=APPROVAL_ID)
    owner_authorized: StrictBool
    cumulative_vnd: Decimal

    @model_validator(mode='after')
    def enabled(self):
        if not self.owner_authorized or self.cumulative_vnd != REVIEWED_CAP_VND:
            raise ValueError('Reviewed development capacity requires explicit owner approval')
        return self


class ScopedAuthorization(Authorization):
    scope: Literal['A', 'B', 'C']
    capacity_fingerprint: str = Field(pattern=SHA256)
    issued_at: datetime
    combined_run_vnd: Decimal = Field(gt=0, le=REVIEWED_CAP_VND)
    daily_vnd: Decimal = Field(gt=0, le=REVIEWED_CAP_VND)
    monthly_vnd: Decimal = Field(gt=0, le=REVIEWED_CAP_VND)
    max_new_vnd: Decimal = Field(gt=0)
    packet_sha256: str | None = Field(default=None, pattern=SHA256)

    @model_validator(mode='after')
    def scope_limits(self):
        scope = SCOPES[self.scope]
        if (self.issued_at.utcoffset() is None
                or not self.issued_at <= datetime.now(timezone.utc) < self.valid_until
                or not 0 < (self.valid_until - self.issued_at).total_seconds() <= scope.window.total_seconds()):
            raise ValueError('Invalid scope issuance time or authorization window')
        if (self.max_requests > scope.attempts
                or self.max_new_vnd != self.max_requests * ATTEMPT_RESERVATION_VND):
            raise ValueError('Invalid scope attempt limit or new exposure')
        if (self.input_usd_per_million, self.output_and_thinking_usd_per_million) != (
            INPUT_RATE, OUTPUT_AND_THINKING_RATE,
        ):
            raise ValueError('Pricing changed; review the proposed authorization before launching')
        if self.scope == 'A':
            if self.max_requests != scope.attempts or self.packet_sha256 is None:
                raise ValueError('Scope A requires both attempts and a bound frozen packet')
        elif self.packet_sha256 is not None:
            raise ValueError('Only Scope A uses a frozen packet')
        return self


class AuthorizedGeminiProvider(AccountingGeminiProvider):
    def __init__(self, key, approval, *, transport=None):
        super().__init__(key, transport=transport)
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
            'input_ceiling': INPUT_CEILING, 'output_ceiling': OUTPUT_CEILING,
            'thinking_config': {'thinkingLevel': 'minimal'},
            'usage_verified': False, 'timeout_seconds': 30,
        })
        self.approval = approval
        self.fingerprint = fingerprint(approval)
        self.accounting = MvpAccounting(budget)
        self.accounting_lock = asyncio.Lock()
        provenance = f'authorization:{approval.approval_id}:{self.fingerprint}'
        # Cache discounts are outside this approval. Price the reported input at the full rate.
        pricing = Pricing(METHOD, MODEL, 'standard', price.input, price.output, None, provenance)
        origin = {
            'policy': POLICY, 'approval_id': approval.approval_id, 'approval_fingerprint': self.fingerprint,
            'valid_until': approval.valid_until.isoformat(), 'pricing': asdict(pricing),
            'pricing_reference': PRICING_SOURCE, 'pricing_currency': 'USD',
            'limit_usd': asdict(budget.limits), 'vnd_per_usd_allowance': VND_PER_USD,
            'input_ceiling': self.authorization['input_ceiling'],
            'output_ceiling': self.authorization['output_ceiling'],
            'thinking_config': self.authorization['thinking_config'],
        }
        if isinstance(approval, ScopedAuthorization):
            origin.update(capacity_policy=CAPACITY_POLICY, capacity_fingerprint=approval.capacity_fingerprint,
                          scope=approval.scope, max_new_vnd=approval.max_new_vnd,
                          packet_sha256=approval.packet_sha256)
        self.reservation_origin = encode(origin)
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
        async with self.accounting_lock:
            self.request_id = None
            self.claim()
            if isinstance(self.provider, AccountingGeminiProvider):
                self.provider.evidence = GeminiUsageEvidence()
            self.accounting.origin = self.reservation_origin
            validated = False
            try:
                decision = await super().reason(
                    messages, {**(metadata or {}), 'mvp_approval_id': self.approval.approval_id},
                )
                validated = True
                return decision
            finally:
                self.accounting.origin = None
                if self.request_id and not self.provider.is_mock:
                    evidence = getattr(self.provider, 'evidence', GeminiUsageEvidence())
                    self.accounting.record_shadow(self.request_id, evidence, decision_validated=validated)

    def cost_report(self):
        report = self.accounting.report()
        try:
            self.approval.check_expiry()
        except ValueError:
            report['remaining_attempts'] = 0
        else:
            report['remaining_attempts'] = self.attempts_left
        return report


def load_approval(path, *, capacity_path=None, scope=None, packet_sha256=None):
    if capacity_path is None and scope is None:
        return Authorization.model_validate_json(path.read_bytes())
    if capacity_path is None or scope not in SCOPES:
        raise ValueError('Both reviewed capacity and an explicit scope are required')
    capacity = CapacityApproval.model_validate_json(capacity_path.read_bytes())
    approval = ScopedAuthorization.model_validate_json(path.read_bytes())
    if (approval.approval_id == capacity.approval_id or approval.capacity_fingerprint != fingerprint(capacity)
            or approval.scope != scope or approval.packet_sha256 != packet_sha256):
        raise ValueError('Approval does not match the capacity, scope and packet being launched')
    return approval


def open_gateway(path, *, capacity_path=None, scope=None, packet_sha256=None, gateway_class=MvpGateway):
    approval = load_approval(path, capacity_path=capacity_path, scope=scope, packet_sha256=packet_sha256)
    if not LEDGER.is_file():
        raise ValueError('The shared Gemini pilot ledger is required for MVP live mode')
    if isinstance(approval, ScopedAuthorization):
        check_scope_headroom(LEDGER, approval)
    key = load_key()
    budget = Budget(LEDGER, approval.limits())
    try:
        provider = AuthorizedGeminiProvider(key, approval)
        return gateway_class(provider, budget, approval)
    except BaseException:
        budget.db.close()
        raise


def development_exposure(path, now=None, approval=None):
    """Read a consistent snapshot using Budget's run and UTC+07 carry rules."""
    local = timezone(timedelta(hours=7))
    now = datetime.now(local) if now is None else now.astimezone(local)
    day, month = now.strftime('%Y-%m-%d'), now.strftime('%Y-%m')
    with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as db:
        db.execute('BEGIN')
        rows = db.execute('SELECT run,day,month,amount,state,actual FROM reservations').fetchall()
        overrun = bool(db.execute("SELECT 1 FROM flags WHERE name='overrun'").fetchone())
        claimed = None
        if approval is not None:
            claimed = db.execute('SELECT fingerprint, consumed FROM nguyet_mvp_approvals WHERE id=?',
                                 (approval.approval_id,)).fetchone()
    used = dict(combined_run_vnd=Decimal(0), daily_vnd=Decimal(0), monthly_vnd=Decimal(0))
    for run, row_day, row_month, amount, state, actual in rows:
        pending = state == 'pending'
        vnd = Decimal(amount if pending else actual) * VND_PER_USD
        if run == PHASE_RUN:
            used['combined_run_vnd'] += vnd
        if row_day == day or pending:
            used['daily_vnd'] += vnd
        if row_month == month or pending:
            used['monthly_vnd'] += vnd
    return used, overrun, claimed


def check_scope_headroom(path, approval):
    used, overrun, claimed = development_exposure(path, approval=approval)
    if overrun:
        raise BudgetExceeded('Reconciled overrun: operator audit required')
    remaining = approval.max_requests
    if claimed:
        previous_fingerprint, consumed = claimed
        if previous_fingerprint != fingerprint(approval) or consumed >= remaining or approval.scope == 'A':
            raise BudgetExceeded('Prior claim is incompatible with this launch or attempts are exhausted')
        remaining -= consumed
    if any(exposure + remaining * ATTEMPT_RESERVATION_VND > getattr(approval, cap)
           for cap, exposure in used.items()):
        raise BudgetExceeded('Reviewed scope does not fit the current cumulative, daily or monthly cap')
