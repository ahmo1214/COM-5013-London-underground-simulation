"""Custom Binary Min-Heap priority queue implementation."""

from typing import Generic, List, Protocol, TypeVar


class Comparable(Protocol):
    """Protocol for elements that support less-than comparison."""

    def __lt__(self, other: object) -> bool: ...


T = TypeVar("T", bound=Comparable)


class MinHeap(Generic[T]):
    """Array-backed Binary Min-Heap ensuring O(1) peek and O(log n) push/pop.

    Chosen over an unsorted list (O(n) extract-min) and a sorted list
    (O(n) insertion) to support high-frequency live train event scheduling
    and Dijkstra's shortest-path priority queue operations.
    """

    def __init__(self) -> None:
        self._data: List[T] = []

    def push(self, item: T) -> None:
        """Inserts an item and restores heap order in O(log n) time."""
        self._data.append(item)
        self._sift_up(len(self._data) - 1)

    def pop(self) -> T:
        """Removes and returns the smallest item in O(log n) time."""
        if self.is_empty():
            raise IndexError("Cannot pop from an empty MinHeap.")

        last_index = len(self._data) - 1
        self._swap(0, last_index)
        smallest_item = self._data.pop()

        if not self.is_empty():
            self._sift_down(0)

        return smallest_item

    def peek(self) -> T:
        """Returns the smallest item without removing it in O(1) time."""
        if self.is_empty():
            raise IndexError("Cannot peek at an empty MinHeap.")
        return self._data[0]

    def is_empty(self) -> bool:
        """Returns True if the heap contains no elements."""
        return len(self._data) == 0

    def items(self) -> List[T]:
        """Returns a shallow copy of internal heap elements for read-only inspection."""
        return list(self._data)

    def _sift_up(self, index: int) -> None:
        """Moves the node at index up until the min-heap invariant holds."""
        while index > 0:
            parent_index = (index - 1) // 2
            if self._data[index] < self._data[parent_index]:
                self._swap(index, parent_index)
                index = parent_index
            else:
                break

    def _sift_down(self, index: int) -> None:
        """Moves the node at index down until the min-heap invariant holds."""
        size = len(self._data)
        while True:
            smallest = index
            left_child = 2 * index + 1
            right_child = 2 * index + 2

            if left_child < size and self._data[left_child] < self._data[smallest]:
                smallest = left_child
            if right_child < size and self._data[right_child] < self._data[smallest]:
                smallest = right_child

            if smallest != index:
                self._swap(index, smallest)
                index = smallest
            else:
                break

    def _swap(self, i: int, j: int) -> None:
        """Swaps two elements in the underlying array."""
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def __len__(self) -> int:
        return len(self._data)