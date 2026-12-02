"""Custom Hash Map implementation using separate chaining and dynamic resizing."""

from typing import Generic, Iterator, List, Optional, Tuple, TypeVar

K = TypeVar("K")
V = TypeVar("V")


class HashMap(Generic[K, V]):
    """Hash table resolving collisions via separate chaining.

    Automatically doubles capacity and rehashes entries when the load factor
    exceeds 0.75 to preserve O(1) average-case lookup, insertion, and deletion.
    """

    def __init__(self, initial_capacity: int = 16, max_load_factor: float = 0.75) -> None:
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be at least 1.")
        if not (0.1 <= max_load_factor <= 1.0):
            raise ValueError("max_load_factor must be between 0.1 and 1.0.")

        self._capacity: int = initial_capacity
        self._max_load_factor: float = max_load_factor
        self._size: int = 0
        self._buckets: List[List[Tuple[K, V]]] = [[] for _ in range(self._capacity)]

    def _bucket_index(self, key: K) -> int:
        """Computes a valid bucket index for any hashable key (including >64-bit ints)."""
        return hash(key) % self._capacity

    def _resize(self, new_capacity: int) -> None:
        """Rehashes all existing key-value pairs into a larger bucket array."""
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

        for bucket in old_buckets:
            for key, value in bucket:
                self.put(key, value)

    def put(self, key: K, value: V) -> None:
        """Inserts a new key-value pair or updates an existing key's value."""
        if (self._size + 1) / self._capacity > self._max_load_factor:
            self._resize(self._capacity * 2)

        index = self._bucket_index(key)
        bucket = self._buckets[index]

        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[i] = (key, value)
                return

        bucket.append((key, value))
        self._size += 1

    def get(self, key: K, default: Optional[V] = None) -> Optional[V]:
        """Retrieves the value associated with key, or default if not found."""
        index = self._bucket_index(key)
        for existing_key, value in self._buckets[index]:
            if existing_key == key:
                return value
        return default

    def remove(self, key: K) -> V:
        """Removes key and returns its value. Raises KeyError if missing."""
        index = self._bucket_index(key)
        bucket = self._buckets[index]

        for i, (existing_key, value) in enumerate(bucket):
            if existing_key == key:
                del bucket[i]
                self._size -= 1
                return value

        raise KeyError(f"Key not found: {key!r}")

    def contains(self, key: K) -> bool:
        """Returns True if key exists in the map (even if its value is None)."""
        index = self._bucket_index(key)
        return any(existing_key == key for existing_key, _ in self._buckets[index])

    def keys(self) -> List[K]:
        """Returns a list of all keys stored in the hash map."""
        return [key for bucket in self._buckets for key, _ in bucket]

    def values(self) -> List[V]:
        """Returns a list of all values stored in the hash map."""
        return [value for bucket in self._buckets for _, value in bucket]

    def items(self) -> List[Tuple[K, V]]:
        """Returns a list of all (key, value) pairs stored in the hash map."""
        return [pair for bucket in self._buckets for pair in bucket]

    @property
    def load_factor(self) -> float:
        """Current ratio of stored elements to bucket capacity."""
        return self._size / self._capacity

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: K) -> bool:
        return self.contains(key)

    def __getitem__(self, key: K) -> V:
        index = self._bucket_index(key)
        for existing_key, value in self._buckets[index]:
            if existing_key == key:
                return value
        raise KeyError(f"Key not found: {key!r}")

    def __setitem__(self, key: K, value: V) -> None:
        self.put(key, value)

    def __iter__(self) -> Iterator[K]:
        for bucket in self._buckets:
            for key, _ in bucket:
                yield key