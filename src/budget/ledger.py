"""Durable, transactionally reserved budgets shared across runs and processes."""
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from decimal import Decimal
import sqlite3
import uuid

from src.cost_model import D


class BudgetExceeded(RuntimeError):
    pass


@dataclass(frozen=True)
class Limits:
    run: Decimal = D(0)
    daily: Decimal = D(0)
    monthly: Decimal = D(0)

    def __post_init__(self):
        if any(not D(v).is_finite() or D(v) < 0 for v in self.__dict__.values()):
            raise ValueError("Budget limits must be finite and nonnegative")


class Budget:
    def __init__(self, path, limits=Limits(), now=None):
        self.db = sqlite3.connect(path, timeout=30, isolation_level=None)
        self.limits = limits
        self.now = now or (lambda: datetime.now(timezone(timedelta(hours=7))))
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS reservations (
          id TEXT PRIMARY KEY, run TEXT, day TEXT, month TEXT, amount TEXT,
          state TEXT, actual TEXT, basis TEXT);
        CREATE TABLE IF NOT EXISTS flags (name TEXT PRIMARY KEY);
        """)

    def reserve(self, run, amount):
        amount = D(amount)
        if not amount.is_finite() or amount < 0:
            raise ValueError("Invalid reservation")
        if min(self.limits.run, self.limits.daily, self.limits.monthly) <= 0:
            raise BudgetExceeded("Paid authorization defaults to zero")
        stamp = self.now()
        day, month = stamp.strftime("%Y-%m-%d"), stamp.strftime("%Y-%m")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if self.db.execute("SELECT 1 FROM flags WHERE name='overrun'").fetchone():
                raise BudgetExceeded("Reconciled overrun: operator audit required")
            rows = self.db.execute("SELECT run,day,month,amount,state,actual FROM reservations").fetchall()
            for index, value, cap in ((0, run, self.limits.run), (1, day, self.limits.daily), (2, month, self.limits.monthly)):
                used = sum((D(row[3] if row[4] == 'pending' else row[5]) for row in rows if row[index] == value), D(0))
                # Pending reservations from previous calendar periods remain liabilities.
                carry = sum((D(row[3]) for row in rows if index in (1, 2) and row[4] == 'pending' and row[index] != value), D(0))
                if used + carry + amount > cap:
                    raise BudgetExceeded(f"Budget exhausted: {('run','daily','monthly')[index]}")
            rid = uuid.uuid4().hex
            self.db.execute("INSERT INTO reservations VALUES (?,?,?,?,?,'pending',NULL,NULL)", (rid, run, day, month, str(amount)))
            self.db.execute("COMMIT")
            return rid
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def reconcile(self, rid, actual=None, basis="reported_usage_estimated_price"):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            row = self.db.execute("SELECT amount,state FROM reservations WHERE id=?", (rid,)).fetchone()
            if not row or row[1] != 'pending':
                raise ValueError("Unknown or already settled reservation")
            charge = D(row[0]) if actual is None else D(actual)
            if not charge.is_finite() or charge < 0:
                raise ValueError("Invalid reconciliation")
            self.db.execute("UPDATE reservations SET state='settled',actual=?,basis=? WHERE id=?",
                            (str(charge), "conservative_ceiling" if actual is None else basis, rid))
            if charge > D(row[0]):
                self.db.execute("INSERT OR IGNORE INTO flags VALUES ('overrun')")
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
        if charge > D(row[0]):
            raise BudgetExceeded("Actual cost exceeded reservation; future requests blocked")
        return charge

    def report(self):
        rows = self.db.execute("SELECT amount,state,actual,basis FROM reservations").fetchall()
        return {"reserved_usd": str(sum((D(r[0]) for r in rows if r[1] == 'pending'), D(0))),
                "charged_or_ceiling_usd": str(sum((D(r[2]) for r in rows if r[1] == 'settled'), D(0))),
                "requests": len(rows), "overrun": bool(self.db.execute("SELECT 1 FROM flags").fetchone())}
