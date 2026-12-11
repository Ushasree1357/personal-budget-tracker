"""Core data structures for the Personal Budget Tracker (Day 2).

Implements:
1. CategoryHashMap: A custom bucketed hash map using separate chaining for
   O(1) average-case category lookup, transaction storage, and running totals.
2. TopNExpenseTracker: A min-heap (heapq) tracker for efficiently maintaining
   the top N largest expenses.
"""

from __future__ import annotations

import heapq
from typing import Any, Dict, List, Optional, Tuple


class CategoryBucketEntry:
    """Stores transaction records and running total for a single category."""

    def __init__(self, category: str) -> None:
        self.category: str = category
        self.transactions: List[Dict[str, Any]] = []
        self.total: float = 0.0

    def add(self, transaction: Dict[str, Any]) -> None:
        self.transactions.append(transaction)
        self.total += float(transaction.get("amount", 0.0))


class CategoryHashMap:
    """Bucketed Hash Map with separate chaining for expense categories.

    Maps category names (case-insensitive normalized) to CategoryBucketEntry
    objects containing all transaction records and a running total.

    Time Complexity:
        - put / get / add_transaction: O(1) average, O(n) worst-case
        - resize (when load factor > 0.75): O(n) amortized O(1)
    Space Complexity:
        - O(n + b) where n is number of categories and b is bucket count.
    """

    def __init__(self, initial_capacity: int = 16) -> None:
        if initial_capacity < 4:
            initial_capacity = 4
        self._capacity: int = initial_capacity
        self._buckets: List[List[Tuple[str, CategoryBucketEntry]]] = [
            [] for _ in range(self._capacity)
        ]
        self._size: int = 0
        self._load_factor_threshold: float = 0.75

    def _hash(self, key: str) -> int:
        """Compute bucket index using polynomial rolling hash."""
        normalized = key.strip().lower()
        h = 0
        for ch in normalized:
            h = (h * 31 + ord(ch)) & 0xFFFFFFFF
        return h % self._capacity

    def _resize(self) -> None:
        """Double bucket capacity and rehash all existing entries."""
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0
        for bucket in old_buckets:
            for key, entry in bucket:
                self._insert_entry(key, entry)

    def _insert_entry(self, key: str, entry: CategoryBucketEntry) -> None:
        normalized = key.strip().lower()
        idx = self._hash(normalized)
        bucket = self._buckets[idx]
        for i, (k, _) in enumerate(bucket):
            if k == normalized:
                bucket[i] = (normalized, entry)
                return
        bucket.append((normalized, entry))
        self._size += 1

    def add_transaction(self, category: str, transaction: Dict[str, Any]) -> None:
        """Add a transaction under the given category and update its running total."""
        normalized = category.strip().lower()
        if (self._size + 1) / self._capacity > self._load_factor_threshold:
            self._resize()

        idx = self._hash(normalized)
        bucket = self._buckets[idx]
        for _, entry in bucket:
            if entry.category == normalized:
                entry.add(transaction)
                return

        new_entry = CategoryBucketEntry(normalized)
        new_entry.add(transaction)
        bucket.append((normalized, new_entry))
        self._size += 1

    def get_entry(self, category: str) -> Optional[CategoryBucketEntry]:
        """Return the CategoryBucketEntry for a category, or None if absent."""
        normalized = category.strip().lower()
        idx = self._hash(normalized)
        for k, entry in self._buckets[idx]:
            if k == normalized:
                return entry
        return None

    def get_total(self, category: str) -> float:
        """Return the running total for a category in O(1) average time."""
        entry = self.get_entry(category)
        return round(entry.total, 2) if entry else 0.0

    def get_transactions(self, category: str) -> List[Dict[str, Any]]:
        """Return a copy of transactions for a category."""
        entry = self.get_entry(category)
        return list(entry.transactions) if entry else []

    def remove(self, category: str) -> bool:
        """Remove a category from the hash map. Returns True if removed."""
        normalized = category.strip().lower()
        idx = self._hash(normalized)
        bucket = self._buckets[idx]
        for i, (k, _) in enumerate(bucket):
            if k == normalized:
                bucket.pop(i)
                self._size -= 1
                return True
        return False

    def keys(self) -> List[str]:
        """Return all stored category keys."""
        result: List[str] = []
        for bucket in self._buckets:
            for k, _ in bucket:
                result.append(k)
        return result

    def items(self) -> List[Tuple[str, CategoryBucketEntry]]:
        """Return all (category, CategoryBucketEntry) pairs."""
        result: List[Tuple[str, CategoryBucketEntry]] = []
        for bucket in self._buckets:
            result.extend(bucket)
        return result

    def __len__(self) -> int:
        return self._size

    def __contains__(self, category: str) -> bool:
        return self.get_entry(category) is not None


class TopNExpenseTracker:
    """Tracks the top N largest expenses using a min-heap (heapq).

    Maintains a min-heap of size at most N keyed by (amount, seq, transaction)
    so the smallest of the top-N items is always at index 0.

    Time Complexity:
        - push: O(log N)
        - get_top_n: O(N log N)
    Space Complexity:
        - O(N)
    """

    def __init__(self, n: int = 5) -> None:
        if n <= 0:
            raise ValueError("N must be a positive integer.")
        self.n: int = n
        self._heap: List[Tuple[float, int, Dict[str, Any]]] = []
        self._seq: int = 0

    def push(self, transaction: Dict[str, Any]) -> None:
        """Add an expense transaction to the tracker."""
        amount = float(transaction.get("amount", 0.0))
        item = (amount, self._seq, transaction)
        self._seq += 1
        if len(self._heap) < self.n:
            heapq.heappush(self._heap, item)
        elif amount > self._heap[0][0]:
            heapq.heapreplace(self._heap, item)

    def get_top_n(self) -> List[Dict[str, Any]]:
        """Return the top N expenses sorted from largest to smallest."""
        sorted_items = sorted(self._heap, key=lambda x: x[0], reverse=True)
        return [item[2] for item in sorted_items]

    def __len__(self) -> int:
        return len(self._heap)
