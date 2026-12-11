# Technical Report: Personal Budget Tracker (Project #5)

## 1. Core Data Structures (Day 2)
- **Bucketed Hash Map (`CategoryHashMap`)**: Uses separate chaining (an array of bucket lists) with a polynomial rolling hash and automatic resizing at load factor $> 0.75$. Each bucket entry stores the category's transaction list and a running total, enabling $O(1)$ average-case category lookup and updates.
- **Top-N Expense Tracker (`TopNExpenseTracker`)**: Uses Python's `heapq` min-heap of size $N$. Maintaining the smallest of the top-$N$ expenses at index `0` allows $O(\log N)$ insertions and $O(N)$ auxiliary space.

## 2. Algorithms & Big-O Analysis (Day 3)
- **Merge Sort (`merge_sort_transactions`)**:
  - **Time Complexity**: $O(n \log n)$ across Best, Average, and Worst cases.
  - **Space Complexity**: $O(n)$ auxiliary space for merging + $O(\log n)$ recursion stack.
  - **Stability**: Stable, preserving relative order of equal amounts or dates.
- **Binary Search (`binary_search_transactions`)**:
  - **Time Complexity**: $O(1)$ Best, $O(\log n)$ Average and Worst.
  - **Space Complexity**: $O(1)$ iterative auxiliary space.

## 3. 3NF Database Design, Joins & Transactions (Day 4)
- **3NF Schema (`schema.sql`)**: Normalized across 5 tables (`users`, `accounts`, `categories`, `transactions`, `recurring_bills`) with `FOREIGN KEY` constraints (`PRAGMA foreign_keys = ON`) and `CHECK` constraints, eliminating transitive dependencies.
- **SQL Joins (`database.py`)**: Implements 6 analytical queries using `INNER JOIN` (account balances, upcoming bills, user-category breakdown, transaction ledger) and `LEFT JOIN` (budget vs. actual spend, unused categories).
- **ACID Transactions**: `record_expense_transaction` uses explicit `BEGIN`, `COMMIT`, and `ROLLBACK` to atomically validate funds, debit the account, and insert the transaction—rolling back cleanly on overdraft or invalid input.

## 4. OOP Design & Multithreading (Day 5)
- **Abstract Interfaces (`oop_engine.py`)**: `BudgetRuleStrategy` (`StrictCategoryCapRule`, `FiftyThirtyTwentyRule`) and `ReportExporter` (`CSVReportExporter`, `JSONReportExporter`) decouple business rules and export formats from the core `BudgetTrackerEngine`.
- **Thread Safety**: `Account.apply_transaction` and `BudgetTrackerEngine.process_transaction` use `threading.Lock` to serialize shared balance and category total mutations across concurrent `threading.Thread` batch workers, preventing race conditions.
