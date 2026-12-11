"""SQLite 3NF Database layer, JOIN queries, and explicit transactions (Day 4)."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_DB_PATH = Path("data") / "budget.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


class BudgetDatabase:
    """Manages SQLite persistence, 3NF queries, and ACID transactions."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        if str(self.db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self) -> None:
        """Create tables from schema.sql."""
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        with self._connect() as conn:
            conn.executescript(schema_sql)

    def seed_sample_data(self) -> None:
        """Seed realistic sample data if the database is empty."""
        with self._connect() as conn:
            count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            if count > 0:
                return

            conn.execute(
                "INSERT INTO users (username, email, monthly_income, created_at) "
                "VALUES (?, ?, ?, ?)",
                ("alex_chen", "alex@example.com", 5500.00, "2026-12-01"),
            )
            conn.execute(
                "INSERT INTO users (username, email, monthly_income, created_at) "
                "VALUES (?, ?, ?, ?)",
                ("priya_nair", "priya@example.com", 6200.00, "2026-12-01"),
            )

            accounts = [
                (1, "Primary Checking", "checking", 3200.00),
                (1, "Emergency Savings", "savings", 8500.00),
                (2, "Main Checking", "checking", 4100.00),
            ]
            conn.executemany(
                "INSERT INTO accounts (user_id, account_name, account_type, balance) "
                "VALUES (?, ?, ?, ?)",
                accounts,
            )

            categories = [
                ("Salary", "income", 0.00),
                ("Groceries", "expense", 600.00),
                ("Rent", "expense", 1500.00),
                ("Utilities", "expense", 250.00),
                ("Dining", "expense", 300.00),
                ("Travel", "expense", 400.00),
            ]
            conn.executemany(
                "INSERT INTO categories (category_name, category_type, monthly_budget) "
                "VALUES (?, ?, ?)",
                categories,
            )

            transactions = [
                (1, 1, "income", 5500.00, "2026-12-01", "December Salary"),
                (1, 3, "expense", 1500.00, "2026-12-02", "Monthly Apartment Rent"),
                (1, 2, "expense", 185.50, "2026-12-03", "Weekly Supermarket Run"),
                (1, 4, "expense", 120.00, "2026-12-05", "Electricity & Internet"),
                (1, 5, "expense", 64.75, "2026-12-06", "Dinner with Friends"),
                (3, 2, "expense", 210.00, "2026-12-04", "Organic Groceries"),
            ]
            conn.executemany(
                "INSERT INTO transactions "
                "(account_id, category_id, tx_type, amount, tx_date, description) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                transactions,
            )

            bills = [
                (1, 3, "Apartment Rent", 1500.00, 1, 1),
                (1, 4, "Water & Gas", 85.00, 15, 0),
                (2, 4, "Fiber Internet", 70.00, 20, 0),
            ]
            conn.executemany(
                "INSERT INTO recurring_bills "
                "(user_id, category_id, bill_name, amount, due_day, is_paid) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                bills,
            )
            conn.commit()

    # ------------------------------------------------------------------
    # 6 SQL Queries using INNER JOIN and LEFT JOIN
    # ------------------------------------------------------------------

    def query_budget_vs_actual(self) -> List[Dict[str, Any]]:
        """Query 1 (LEFT JOIN): Budget vs. actual spend per expense category."""
        sql = """
            SELECT
                c.category_name,
                c.monthly_budget,
                ROUND(COALESCE(SUM(t.amount), 0.0), 2) AS actual_spend,
                ROUND(c.monthly_budget - COALESCE(SUM(t.amount), 0.0), 2) AS remaining
            FROM categories c
            LEFT JOIN transactions t
                ON c.category_id = t.category_id AND t.tx_type = 'expense'
            WHERE c.category_type = 'expense'
            GROUP BY c.category_id, c.category_name, c.monthly_budget
            ORDER BY actual_spend DESC;
        """
        with self._connect() as conn:
            return [dict(row) for row in conn.execute(sql).fetchall()]

    def query_account_balances(self) -> List[Dict[str, Any]]:
        """Query 2 (INNER JOIN): Account balances per user."""
        sql = """
            SELECT
                u.username,
                a.account_id,
                a.account_name,
                a.account_type,
                ROUND(a.balance, 2) AS balance
            FROM accounts a
            INNER JOIN users u ON a.user_id = u.user_id
            ORDER BY u.username, a.account_id;
        """
        with self._connect() as conn:
            return [dict(row) for row in conn.execute(sql).fetchall()]

    def query_upcoming_bills(self) -> List[Dict[str, Any]]:
        """Query 3 (INNER JOIN): Unpaid upcoming recurring bills."""
        sql = """
            SELECT
                u.username,
                b.bill_name,
                c.category_name,
                b.amount,
                b.due_day
            FROM recurring_bills b
            INNER JOIN users u ON b.user_id = u.user_id
            INNER JOIN categories c ON b.category_id = c.category_id
            WHERE b.is_paid = 0
            ORDER BY b.due_day ASC;
        """
        with self._connect() as conn:
            return [dict(row) for row in conn.execute(sql).fetchall()]

    def query_category_breakdown_per_user(self) -> List[Dict[str, Any]]:
        """Query 4 (INNER JOIN): Expense breakdown per user and category."""
        sql = """
            SELECT
                u.username,
                c.category_name,
                COUNT(t.tx_id) AS tx_count,
                ROUND(SUM(t.amount), 2) AS total_spent
            FROM transactions t
            INNER JOIN accounts a ON t.account_id = a.account_id
            INNER JOIN users u ON a.user_id = u.user_id
            INNER JOIN categories c ON t.category_id = c.category_id
            WHERE t.tx_type = 'expense'
            GROUP BY u.username, c.category_name
            ORDER BY u.username, total_spent DESC;
        """
        with self._connect() as conn:
            return [dict(row) for row in conn.execute(sql).fetchall()]

    def query_transactions_with_details(self) -> List[Dict[str, Any]]:
        """Query 5 (INNER JOIN): Detailed transaction ledger."""
        sql = """
            SELECT
                t.tx_id,
                t.tx_date,
                a.account_name,
                c.category_name,
                t.tx_type,
                t.amount,
                t.description
            FROM transactions t
            INNER JOIN accounts a ON t.account_id = a.account_id
            INNER JOIN categories c ON t.category_id = c.category_id
            ORDER BY t.tx_date DESC, t.tx_id DESC;
        """
        with self._connect() as conn:
            return [dict(row) for row in conn.execute(sql).fetchall()]

    def query_unused_categories(self) -> List[Dict[str, Any]]:
        """Query 6 (LEFT JOIN): Categories with zero recorded transactions."""
        sql = """
            SELECT
                c.category_id,
                c.category_name,
                c.category_type,
                c.monthly_budget
            FROM categories c
            LEFT JOIN transactions t ON c.category_id = t.category_id
            WHERE t.tx_id IS NULL
            ORDER BY c.category_name;
        """
        with self._connect() as conn:
            return [dict(row) for row in conn.execute(sql).fetchall()]

    # ------------------------------------------------------------------
    # Explicit BEGIN / COMMIT / ROLLBACK Transaction
    # ------------------------------------------------------------------

    def record_expense_transaction(
        self,
        account_id: int,
        category_id: int,
        amount: float,
        tx_date: str,
        description: str,
    ) -> int:
        """Record an expense atomically using explicit BEGIN, COMMIT, ROLLBACK.

        Rolls back if amount <= 0, account does not exist, or funds are insufficient.
        Returns the newly inserted tx_id on COMMIT.
        """
        conn = self._connect()
        try:
            conn.execute("BEGIN")
            if amount <= 0:
                raise ValueError("Expense amount must be positive.")

            row = conn.execute(
                "SELECT balance FROM accounts WHERE account_id = ?",
                (account_id,),
            ).fetchone()
            if row is None:
                raise ValueError(f"Account ID {account_id} not found.")

            current_balance = float(row["balance"])
            if current_balance < amount:
                raise ValueError(
                    f"Insufficient funds: balance ${current_balance:.2f} < ${amount:.2f}"
                )

            conn.execute(
                "UPDATE accounts SET balance = balance - ? WHERE account_id = ?",
                (amount, account_id),
            )
            cursor = conn.execute(
                "INSERT INTO transactions "
                "(account_id, category_id, tx_type, amount, tx_date, description) "
                "VALUES (?, ?, 'expense', ?, ?, ?)",
                (account_id, category_id, amount, tx_date, description),
            )
            conn.execute("COMMIT")
            return int(cursor.lastrowid)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()
