"""OOP Interfaces, Domain Classes, and Thread-Safe Batch Engine (Day 5)."""

from __future__ import annotations

import csv
import json
import threading
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class Transaction:
    """Domain model representing a financial transaction."""

    tx_id: str
    date: str
    category: str
    tx_type: str  # 'income' or 'expense'
    amount: float
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class Account:
    """Domain model representing a user's bank account with thread-safe balance."""

    def __init__(self, name: str, balance: float = 0.0) -> None:
        self.name = name
        self.balance = balance
        self._lock = threading.Lock()

    def apply_transaction(self, tx: Transaction) -> None:
        """Update account balance safely under a lock."""
        with self._lock:
            if tx.tx_type == "income":
                self.balance += tx.amount
            elif tx.tx_type == "expense":
                self.balance -= tx.amount
            else:
                raise ValueError(f"Unsupported transaction type: {tx.tx_type}")


class BudgetRuleStrategy(ABC):
    """Abstract strategy for evaluating budget health and alerts."""

    @abstractmethod
    def evaluate(
        self,
        total_income: float,
        category_totals: Dict[str, float],
    ) -> List[str]:
        """Return a list of budget alert/recommendation messages."""


class StrictCategoryCapRule(BudgetRuleStrategy):
    """Alerts when any expense category exceeds a fixed cap."""

    def __init__(self, caps: Dict[str, float]) -> None:
        self.caps = {k.lower(): v for k, v in caps.items()}

    def evaluate(
        self,
        total_income: float,
        category_totals: Dict[str, float],
    ) -> List[str]:
        alerts: List[str] = []
        for cat, spent in category_totals.items():
            cap = self.caps.get(cat.lower())
            if cap is not None and spent > cap:
                alerts.append(
                    f"[ALERT] '{cat}' exceeded cap: ${spent:.2f} > ${cap:.2f}"
                )
        if not alerts:
            alerts.append("[OK] All categories are within strict caps.")
        return alerts


class FiftyThirtyTwentyRule(BudgetRuleStrategy):
    """Evaluates spending against the 50% Needs / 30% Wants / 20% Savings rule."""

    NEEDS_CATEGORIES = {"rent", "groceries", "utilities"}

    def evaluate(
        self,
        total_income: float,
        category_totals: Dict[str, float],
    ) -> List[str]:
        if total_income <= 0:
            return ["[INFO] Total income is $0.00; 50/30/20 rule skipped."]

        needs = sum(
            amt for cat, amt in category_totals.items()
            if cat.lower() in self.NEEDS_CATEGORIES
        )
        wants = sum(
            amt for cat, amt in category_totals.items()
            if cat.lower() not in self.NEEDS_CATEGORIES
        )
        savings = total_income - (needs + wants)

        alerts: List[str] = []
        if needs > total_income * 0.50:
            alerts.append(
                f"[ALERT] Needs (${needs:.2f}) exceed 50% of income (${total_income * 0.50:.2f})."
            )
        if wants > total_income * 0.30:
            alerts.append(
                f"[ALERT] Wants (${wants:.2f}) exceed 30% of income (${total_income * 0.30:.2f})."
            )
        if savings < total_income * 0.20:
            alerts.append(
                f"[ALERT] Savings (${savings:.2f}) are below 20% of income (${total_income * 0.20:.2f})."
            )
        if not alerts:
            alerts.append("[OK] Spending satisfies the 50/30/20 rule.")
        return alerts


class ReportExporter(ABC):
    """Abstract interface for exporting budget reports."""

    @abstractmethod
    def export(self, transactions: List[Transaction], output_path: Path) -> Path:
        """Export transactions to output_path and return the path."""


class CSVReportExporter(ReportExporter):
    """Exports transactions to a CSV file."""

    def export(self, transactions: List[Transaction], output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fieldnames = ["tx_id", "date", "category", "tx_type", "amount", "description"]
        with output_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for tx in transactions:
                writer.writerow(tx.to_dict())
        return output_path


class JSONReportExporter(ReportExporter):
    """Exports transactions to a formatted JSON file."""

    def export(self, transactions: List[Transaction], output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        payload = [tx.to_dict() for tx in transactions]
        output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return output_path


class BudgetTrackerEngine:
    """Thread-safe engine coordinating accounts, rules, and batch processing."""

    def __init__(
        self,
        account: Account,
        rule_strategy: BudgetRuleStrategy,
    ) -> None:
        self.account = account
        self.rule_strategy = rule_strategy
        self._lock = threading.Lock()
        self.total_income: float = 0.0
        self.total_expense: float = 0.0
        self.category_totals: Dict[str, float] = {}
        self.processed_transactions: List[Transaction] = []

    def process_transaction(self, tx: Transaction) -> None:
        """Thread-safely record a transaction and update shared totals."""
        self.account.apply_transaction(tx)
        with self._lock:
            self.processed_transactions.append(tx)
            if tx.tx_type == "income":
                self.total_income += tx.amount
            elif tx.tx_type == "expense":
                self.total_expense += tx.amount
                key = tx.category.lower()
                self.category_totals[key] = self.category_totals.get(key, 0.0) + tx.amount

    def process_batch_concurrently(
        self,
        batches: List[List[Transaction]],
    ) -> List[str]:
        """Process multiple transaction batches concurrently using threads and locks."""
        threads: List[threading.Thread] = []
        for idx, batch in enumerate(batches):
            t = threading.Thread(
                target=self._worker,
                args=(batch,),
                name=f"BatchWorker-{idx + 1}",
            )
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        return self.evaluate_alerts()

    def _worker(self, batch: List[Transaction]) -> None:
        for tx in batch:
            self.process_transaction(tx)

    def evaluate_alerts(self) -> List[str]:
        """Evaluate current totals against the configured BudgetRuleStrategy."""
        with self._lock:
            income_snapshot = self.total_income
            totals_snapshot = dict(self.category_totals)
        return self.rule_strategy.evaluate(income_snapshot, totals_snapshot)
