"""Custom Merge Sort implementation guaranteeing O(n log n) worst-case performance."""

from typing import Any, Callable, List, Optional, Sequence, TypeVar

T = TypeVar("T")


def merge_sort(
    items: Sequence[T],
    key: Optional[Callable[[T], Any]] = None,
    reverse: bool = False,
) -> List[T]:
    """Returns a new sorted list using recursive divide-and-conquer Merge Sort.

    Chosen over Quick Sort because Merge Sort guarantees O(n log n) time
    complexity even on already-sorted or reverse-sorted timetable logs and
    maintains stability for equal keys.
    """
    n = len(items)
    if n <= 1:
        return list(items)

    mid = n // 2
    left_half = merge_sort(items[:mid], key=key, reverse=reverse)
    right_half = merge_sort(items[mid:], key=key, reverse=reverse)

    return _merge(left_half, right_half, key=key, reverse=reverse)


def _merge(
    left: List[T],
    right: List[T],
    key: Optional[Callable[[T], Any]] = None,
    reverse: bool = False,
) -> List[T]:
    """Merges two sorted sublists into a single ordered list in O(n) time."""
    merged: List[T] = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        left_val = key(left[i]) if key is not None else left[i]
        right_val = key(right[j]) if key is not None else right[j]

        if not reverse:
            take_left = left_val <= right_val
        else:
            take_left = left_val >= right_val

        if take_left:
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