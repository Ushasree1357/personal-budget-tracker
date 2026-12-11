# Personal Budget Tracker (Banking · Beginner)

A complete, standard-library-only Python repository implementing **Project #5: Personal Budget Tracker** for the Winter Break Training Programme (Days 1–5).

## Features by Day
- **Day 1 (`app.py`)**: Menu-driven CLI, input validation, CSV (`data/transactions.csv`) and JSON (`data/budget_state.json`) persistence.
- **Day 2 (`data_structures.py`)**: Custom **Bucketed Hash Map** (separate chaining, $O(1)$ average lookup) and **Top-N Expense Tracker** (`heapq` min-heap).
- **Day 3 (`algorithms.py`)**: **Merge Sort** ($O(n \log n)$ time, $O(n)$ space) and **Binary Search** ($O(\log n)$ time, $O(1)$ space) with full Big-O docstrings.
- **Day 4 (`schema.sql`, `database.py`)**: **3NF SQLite database** (`data/budget.db`) across 5 tables (`users`, `accounts`, `categories`, `transactions`, `recurring_bills`), 6 `INNER JOIN` / `LEFT JOIN` queries, and explicit `BEGIN` / `COMMIT` / `ROLLBACK` transactions.
- **Day 5 (`oop_engine.py`)**: `abc.ABC` interfaces (`BudgetRuleStrategy`, `ReportExporter`), domain models (`Transaction`, `Account`, `BudgetTrackerEngine`), and thread-safe batch processing with `threading.Thread` and `threading.Lock`.

## Setup & Usage
No external dependencies required (Python 3.10+ standard library only).

```bash
# Run the automated end-to-end demo (Days 1-5)
python app.py --demo

# Run the interactive CLI
python app.py

# Run the unit test suite
python -m unittest discover -s tests -v
```

## 5-Minute Demo Script
1. **Run `python app.py --demo`** (1 min): Showcases CSV/JSON I/O, Hash Map $O(1)$ lookup, Top-3 Min-Heap, Merge Sort + Binary Search, 3NF SQLite `LEFT JOIN`, explicit `ROLLBACK` on overdraft, and multi-threaded batch processing.
2. **Inspect `schema.sql` & `database.py`** (1.5 min): Highlight the 5 3NF tables and `record_expense_transaction` ACID `BEGIN`/`COMMIT`/`ROLLBACK` block.
3. **Inspect `oop_engine.py`** (1.5 min): Show `BudgetRuleStrategy` polymorphism and `threading.Lock` protecting shared balances.
4. **Run `python -m unittest discover -s tests -v`** (1 min): Confirm all unit tests pass.
