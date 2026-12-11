"""Personal Budget Tracker CLI & End-to-End Demo (Days 1-5 Integration)."""

from __future__ import annotations

import argparse
import csv
import json
from datetime import date
from pathlib import Path
from typing import Any, Dict, List

from algorithms import binary_search_transactions, merge_sort_transactions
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

DATA_DIR = Path("data")
CSV_PATH = DATA_DIR / "transactions.csv"
STATE_PATH = DATA_DIR / "budget_state.json"


def load_transactions_csv(path: Path = CSV_PATH) -> List[Dict[str, Any]]:
    """Load transactions from CSV, creating a starter file if missing."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        starter = [
            {
                "tx_id": "TX-1001",
                "date": "2026-12-01",
                "category": "Salary",
                "tx_type": "income",
                "amount": 5500.00,
                "description": "Monthly Salary",
            },
            {
                "tx_id": "TX-1002",
                "date": "2026-12-02",
                "category": "Rent",
                "tx_type": "expense",
                "amount": 1500.00,
                "description": "Apartment Rent",
            },
            {
                "tx_id": "TX-1003",
                "date": "2026-12-03",
                "category": "Groceries",
                "tx_type": "expense",
                "amount": 185.50,
                "description": "Supermarket Run",
            },
            {
                "tx_id": "TX-1004",
                "date": "2026-12-05",
                "category": "Utilities",
                "tx_type": "expense",
                "amount": 120.00,
                "description": "Electricity & Internet",
            },
            {
                "tx_id": "TX-1005",
                "date": "2026-12-06",
                "category": "Dining",
                "tx_type": "expense",
                "amount": 64.75,
                "description": "Dinner with Friends",
            },
        ]
        save_transactions_csv(starter, path)
        return starter

    rows: List[Dict[str, Any]] = []
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["amount"] = float(row["amount"])
            rows.append(row)
    return rows


def save_transactions_csv(
    transactions: List[Dict[str, Any]],
    path: Path = CSV_PATH,
) -> None:
    """Persist transactions to CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["tx_id", "date", "category", "tx_type", "amount", "description"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for tx in transactions:
            writer.writerow(tx)


def save_budget_state(
    transactions: List[Dict[str, Any]],
    path: Path = STATE_PATH,
) -> Dict[str, Any]:
    """Compute summary state and persist to JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    total_income = sum(
        float(tx["amount"]) for tx in transactions if tx["tx_type"] == "income"
    )
    total_expense = sum(
        float(tx["amount"]) for tx in transactions if tx["tx_type"] == "expense"
    )
    state = {
        "total_income": round(total_income, 2),
        "total_expense": round(total_expense, 2),
        "net_balance": round(total_income - total_expense, 2),
        "transaction_count": len(transactions),
        "last_updated": date.today().isoformat(),
    }
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return state


def run_demo() -> None:
    """Run a non-interactive end-to-end showcase of Days 1 through 5."""
    print("=" * 64)
    print("PERSONAL BUDGET TRACKER — END-TO-END DEMO (DAYS 1 TO 5)")
    print("=" * 64)

    # Day 1: File I/O (CSV + JSON)
    print("\n[Day 1] Loading CSV transactions & saving JSON budget state...")
    transactions = load_transactions_csv()
    state = save_budget_state(transactions)
    print(f"Loaded {len(transactions)} transactions. State: {state}")

    # Day 2: Bucketed Hash Map & Top-N Min-Heap
    print("\n[Day 2] Building CategoryHashMap & Top-3 Expense Min-Heap...")
    cat_map = CategoryHashMap()
    top_tracker = TopNExpenseTracker(n=3)
    for tx in transactions:
        if tx["tx_type"] == "expense":
            cat_map.add_transaction(tx["category"], tx)
            top_tracker.push(tx)

    print(f"Groceries total (O(1) avg lookup): ${cat_map.get_total('Groceries'):.2f}")
    print("Top 3 Expenses:")
    for item in top_tracker.get_top_n():
        print(f"  - {item['category']}: ${item['amount']:.2f} ({item['description']})")

    # Day 3: Merge Sort & Binary Search
    print("\n[Day 3] Running Merge Sort (by amount) & Binary Search...")
    sorted_txs = merge_sort_transactions(transactions, key="amount")
    target_amount = 185.50
    idx = binary_search_transactions(sorted_txs, target_amount, key="amount")
    print(f"Sorted {len(sorted_txs)} transactions. Binary search for ${target_amount:.2f} -> index {idx}")

    # Day 4: 3NF SQLite Database, JOINs & Explicit Transactions
    print("\n[Day 4] Initializing 3NF SQLite DB, running JOINs & testing ROLLBACK...")
    db = BudgetDatabase()
    db.init_db()
    db.seed_sample_data()
    budget_vs_actual = db.query_budget_vs_actual()
    print(f"Budget vs Actual (LEFT JOIN) rows: {len(budget_vs_actual)}")
    for row in budget_vs_actual[:3]:
        print(
            f"  - {row['category_name']}: budget=${row['monthly_budget']:.2f}, "
            f"actual=${row['actual_spend']:.2f}"
        )

    try:
        db.record_expense_transaction(
            account_id=1,
            category_id=2,
            amount=999999.00,
            tx_date="2026-12-10",
            description="Overdraft Test",
        )
    except ValueError as exc:
        print(f"Explicit ROLLBACK verified: {exc}")

    # Day 5: OOP Strategies, Exporters & Multi-Threaded Batch Processing
    print("\n[Day 5] Running Multi-Threaded Batch Engine & Strategy Evaluation...")
    account = Account("Demo Checking", balance=0.0)
    rule = StrictCategoryCapRule({"rent": 1600.0, "groceries": 500.0, "dining": 50.0})
    engine = BudgetTrackerEngine(account=account, rule_strategy=rule)

    tx_objs = [
        Transaction(
            tx_id=t["tx_id"],
            date=t["date"],
            category=t["category"],
            tx_type=t["tx_type"],
            amount=float(t["amount"]),
            description=t["description"],
        )
        for t in transactions
    ]
    mid = len(tx_objs) // 2
    alerts = engine.process_batch_concurrently([tx_objs[:mid], tx_objs[mid:]])
    print(f"Final Account Balance (thread-safe): ${account.balance:.2f}")
    for alert in alerts:
        print(f"  {alert}")

    CSVReportExporter().export(tx_objs, DATA_DIR / "demo_export.csv")
    JSONReportExporter().export(tx_objs, DATA_DIR / "demo_export.json")
    print("\nDemo completed successfully!")


def interactive_cli() -> None:
    """Run the interactive menu-driven CLI."""
    transactions = load_transactions_csv()
    db = BudgetDatabase()
    db.init_db()
    db.seed_sample_data()

    while True:
        print("\n--- Personal Budget Tracker CLI ---")
        print("1. View all transactions (CSV)")
        print("2. Add income/expense transaction")
        print("3. Sort transactions (Merge Sort) & Search (Binary Search)")
        print("4. View 3NF SQLite Budget vs Actual (LEFT JOIN)")
        print("5. Run End-to-End Demo (--demo)")
        print("0. Exit")

        choice = input("Select an option: ").strip()
        if choice == "1":
            for tx in transactions:
                print(
                    f"{tx['tx_id']} | {tx['date']} | {tx['tx_type']:7s} | "
                    f"{tx['category']:10s} | ${float(tx['amount']):8.2f} | {tx['description']}"
                )
        elif choice == "2":
            try:
                tx_type = input("Type (income/expense): ").strip().lower()
                if tx_type not in {"income", "expense"}:
                    raise ValueError("Type must be 'income' or 'expense'.")
                category = input("Category: ").strip()
                amount = float(input("Amount: ").strip())
                if amount <= 0:
                    raise ValueError("Amount must be positive.")
                desc = input("Description: ").strip()
                new_tx = {
                    "tx_id": f"TX-{1001 + len(transactions)}",
                    "date": date.today().isoformat(),
                    "category": category,
                    "tx_type": tx_type,
                    "amount": amount,
                    "description": desc,
                }
                transactions.append(new_tx)
                save_transactions_csv(transactions)
                save_budget_state(transactions)
                print("Transaction saved.")
            except ValueError as exc:
                print(f"Input error: {exc}")
        elif choice == "3":
            sorted_txs = merge_sort_transactions(transactions, key="amount")
            for tx in sorted_txs:
                print(f"${float(tx['amount']):8.2f} | {tx['category']} | {tx['date']}")
            try:
                target = float(input("Search exact amount: ").strip())
                idx = binary_search_transactions(sorted_txs, target, key="amount")
                print(f"Found at index: {idx}" if idx is not None else "Not found.")
            except ValueError:
                print("Invalid amount.")
        elif choice == "4":
            for row in db.query_budget_vs_actual():
                print(
                    f"{row['category_name']:12s} | Budget: ${row['monthly_budget']:7.2f} | "
                    f"Actual: ${row['actual_spend']:7.2f} | Remaining: ${row['remaining']:7.2f}"
                )
        elif choice == "5":
            run_demo()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please try again.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Personal Budget Tracker (Days 1-5)")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run a non-interactive end-to-end showcase of Days 1-5.",
    )
    args = parser.parse_args()
    if args.demo:
        run_demo()
    else:
        interactive_cli()


if __name__ == "__main__":
    main()
