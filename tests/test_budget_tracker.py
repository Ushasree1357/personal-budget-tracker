"""Comprehensive unittest suite for Personal Budget Tracker (Days 1-5)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from algorithms import binary_search_transactions, merge_sort_transactions
from app import load_transactions_csv, save_budget_state, save_transactions_csv
from data_structures import CategoryHashMap, TopNExpenseTracker
from database import BudgetDatabase
from oop_engine import (
    Account,
    BudgetTrackerEngine,
    CSVReportExporter,
    FiftyThirtyTwentyRule,
    JSONReportExporter,
    StrictCategoryCapRule,
    Transaction,
)


class TestDay1FileIO(unittest.TestCase):
    def test_csv_and_json_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "transactions.csv"
            json_path = Path(tmp) / "budget_state.json"
            sample = [
                {
                    "tx_id": "TX-1",
                    "date": "2026-12-01",
                    "category": "Salary",
                    "tx_type": "income",
                    "amount": 1000.0,
                    "description": "Paycheck",
                },
                {
                    "tx_id": "TX-2",
                    "date": "2026-12-02",
                    "category": "Food",
                    "tx_type": "expense",
                    "amount": 250.0,
                    "description": "Groceries",
                },
            ]
            save_transactions_csv(sample, csv_path)
            loaded = load_transactions_csv(csv_path)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[1]["amount"], 250.0)

            state = save_budget_state(loaded, json_path)
            self.assertEqual(state["total_income"], 1000.0)
            self.assertEqual(state["total_expense"], 250.0)
            self.assertEqual(state["net_balance"], 750.0)
            self.assertTrue(json_path.exists())


class TestDay2DataStructures(unittest.TestCase):
    def test_category_hash_map_chaining_and_resize(self) -> None:
        cmap = CategoryHashMap(initial_capacity=4)
        for i in range(12):
            cmap.add_transaction(f"cat_{i}", {"amount": 10.0 * (i + 1)})
        self.assertEqual(len(cmap), 12)
        self.assertEqual(cmap.get_total("CAT_0"), 10.0)
        self.assertIn("cat_5", cmap)
        self.assertTrue(cmap.remove("cat_5"))
        self.assertNotIn("cat_5", cmap)

    def test_top_n_expense_tracker(self) -> None:
        tracker = TopNExpenseTracker(n=3)
        for amt in [15.0, 200.0, 45.0, 500.0, 120.0]:
            tracker.push({"amount": amt, "category": "misc"})
        top3 = [tx["amount"] for tx in tracker.get_top_n()]
        self.assertEqual(top3, [500.0, 200.0, 120.0])


class TestDay3Algorithms(unittest.TestCase):
    def test_merge_sort_and_binary_search(self) -> None:
        txs = [
            {"amount": 300.0, "date": "2026-12-05"},
            {"amount": 50.0, "date": "2026-12-01"},
            {"amount": 150.0, "date": "2026-12-03"},
        ]
        sorted_amt = merge_sort_transactions(txs, key="amount")
        self.assertEqual([t["amount"] for t in sorted_amt], [50.0, 150.0, 300.0])

        idx = binary_search_transactions(sorted_amt, 150.0, key="amount")
        self.assertEqual(idx, 1)
        self.assertIsNone(binary_search_transactions(sorted_amt, 999.0, key="amount"))

        sorted_date = merge_sort_transactions(txs, key="date")
        self.assertEqual(
            binary_search_transactions(sorted_date, "2026-12-05", key="date"),
            2,
        )


class TestDay4Database(unittest.TestCase):
    def test_3nf_joins_and_explicit_commit_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = BudgetDatabase(Path(tmp) / "test.db")
            db.init_db()
            db.seed_sample_data()

            self.assertGreaterEqual(len(db.query_budget_vs_actual()), 1)
            self.assertGreaterEqual(len(db.query_account_balances()), 1)
            self.assertGreaterEqual(len(db.query_upcoming_bills()), 1)
            self.assertGreaterEqual(len(db.query_category_breakdown_per_user()), 1)
            self.assertGreaterEqual(len(db.query_transactions_with_details()), 1)
            self.assertGreaterEqual(len(db.query_unused_categories()), 1)

            # Successful COMMIT
            tx_id = db.record_expense_transaction(
                account_id=1,
                category_id=2,
                amount=25.0,
                tx_date="2026-12-10",
                description="Coffee",
            )
            self.assertGreater(tx_id, 0)

            # Failed ROLLBACK (insufficient funds)
            before = db.query_account_balances()[0]["balance"]
            with self.assertRaises(ValueError):
                db.record_expense_transaction(
                    account_id=1,
                    category_id=2,
                    amount=999999.0,
                    tx_date="2026-12-10",
                    description="Too expensive",
                )
            after = db.query_account_balances()[0]["balance"]
            self.assertEqual(before, after)


class TestDay5OOPAndThreading(unittest.TestCase):
    def test_thread_safe_batch_and_exporters(self) -> None:
        account = Account("Checking", balance=1000.0)
        rule = FiftyThirtyTwentyRule()
        engine = BudgetTrackerEngine(account=account, rule_strategy=rule)

        batch1 = [
            Transaction(f"T1-{i}", "2026-12-01", "Groceries", "expense", 10.0)
            for i in range(50)
        ]
        batch2 = [
            Transaction(f"T2-{i}", "2026-12-01", "Salary", "income", 20.0)
            for i in range(50)
        ]
        alerts = engine.process_batch_concurrently([batch1, batch2])
        # Net change: -500 + 1000 = +500 -> 1500.0
        self.assertAlmostEqual(account.balance, 1500.0, places=2)
        self.assertEqual(len(engine.processed_transactions), 100)
        self.assertTrue(len(alerts) >= 1)

        with tempfile.TemporaryDirectory() as tmp:
            csv_out = CSVReportExporter().export(batch1[:2], Path(tmp) / "out.csv")
            json_out = JSONReportExporter().export(batch1[:2], Path(tmp) / "out.json")
            self.assertTrue(csv_out.exists())
            self.assertTrue(json_out.exists())


if __name__ == "__main__":
    unittest.main()
