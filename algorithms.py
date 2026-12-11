"""Sorting and searching algorithms with Big-O analysis (Day 3).

Implements:
1. merge_sort_transactions: O(n log n) time, O(n) auxiliary space.
2. binary_search_transactions: O(log n) time, O(1) auxiliary space.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional


def _get_sort_key(key: str) -> Callable[[Dict[str, Any]], Any]:
    """Return a key extractor function for 'amount' or 'date'."""
    if key == "amount":
        return lambda tx: float(tx["amount"])
    if key == "date":
        return lambda tx: str(tx["date"])
    raise ValueError(f"Unsupported sort/search key: '{key}'. Use 'amount' or 'date'.")


def merge_sort_transactions(
    transactions: List[Dict[str, Any]],
    key: str = "amount",
    reverse: bool = False,
) -> List[Dict[str, Any]]:
    """Sort transactions using Merge Sort by 'amount' or 'date'.

    Complexity Analysis:
        - Best Case Time:    O(n log n)
        - Average Case Time: O(n log n)
        - Worst Case Time:   O(n log n)
        - Auxiliary Space:   O(n) for temporary merge arrays + O(log n) recursion stack.
        - Stability:         Stable (preserves relative order of equal keys).

    Args:
        transactions: List of transaction dictionaries.
        key: Field to sort by ('amount' or 'date').
        reverse: If True, sort in descending order.

    Returns:
        A new sorted list of transaction dictionaries.
    """
    if len(transactions) <= 1:
        return list(transactions)

    key_fn = _get_sort_key(key)
    mid = len(transactions) // 2
    left = merge_sort_transactions(transactions[:mid], key=key, reverse=reverse)
    right = merge_sort_transactions(transactions[mid:], key=key, reverse=reverse)
    return _merge(left, right, key_fn, reverse)


def _merge(
    left: List[Dict[str, Any]],
    right: List[Dict[str, Any]],
    key_fn: Callable[[Dict[str, Any]], Any],
    reverse: bool,
) -> List[Dict[str, Any]]:
    """Merge two sorted lists into a single sorted list."""
    merged: List[Dict[str, Any]] = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        left_val = key_fn(left[i])
        right_val = key_fn(right[j])
        if (left_val >= right_val) if reverse else (left_val <= right_val):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    if i < len(left):
        merged.extend(left[i:])
    if j < len(right):
        merged.extend(right[j:])
    return merged


def binary_search_transactions(
    sorted_transactions: List[Dict[str, Any]],
    target: Any,
    key: str = "amount",
) -> Optional[int]:
    """Search for a target value in a sorted list of transactions using Binary Search.

    Precondition:
        `sorted_transactions` must be sorted in ascending order by `key`.

    Complexity Analysis:
        - Best Case Time:    O(1) (target is at the middle index)
        - Average Case Time: O(log n)
        - Worst Case Time:   O(log n)
        - Auxiliary Space:   O(1) (iterative implementation)

    Args:
        sorted_transactions: Ascending-sorted list of transaction dictionaries.
        target: Target float/int (for 'amount') or ISO date string (for 'date').
        key: Field to search by ('amount' or 'date').

    Returns:
        Index of a matching transaction if found, otherwise None.
    """
    key_fn = _get_sort_key(key)
    normalized_target = float(target) if key == "amount" else str(target)

    low = 0
    high = len(sorted_transactions) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_val = key_fn(sorted_transactions[mid])
        if mid_val == normalized_target:
            return mid
        if mid_val < normalized_target:
            low = mid + 1
        else:
            high = mid - 1

    return None
