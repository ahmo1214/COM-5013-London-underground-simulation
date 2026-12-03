"""Live train arrival and departure scheduler powered by a custom MinHeap."""

from typing import List, Optional

from src.models.train_event import TrainEvent
from src.structures.min_heap import MinHeap


class TrainScheduler:
    """Manages real-time Underground train arrivals and departures by ETA.

    Uses a custom Binary MinHeap so the most imminent train event across the
    network is always retrieved in O(1) peek / O(log n) pop time.
    """

    def __init__(self) -> None:
        self._event_queue: MinHeap[TrainEvent] = MinHeap()
        self._processed_events: List[TrainEvent] = []

    def schedule_event(self, event: TrainEvent) -> None:
        """Adds a new train arrival or departure event to the priority queue."""
        self._event_queue.push(event)

    def peek_next_event(self) -> Optional[TrainEvent]:
        """Returns the next imminent train event without removing it."""
        if self._event_queue.is_empty():
            return None
        return self._event_queue.peek()

    def process_next_event(self) -> Optional[TrainEvent]:
        """Dispatches the earliest scheduled train event and logs it as processed."""
        if self._event_queue.is_empty():
            return None
        event = self._event_queue.pop()
        self._processed_events.append(event)
        return event

    def get_station_board(self, station_code: str, limit: int = 5) -> List[TrainEvent]:
        """Returns up to `limit` upcoming train events for a specific station."""
        target_code = station_code.strip().upper()
        matching = [
            event
            for event in self._event_queue.items()
            if event.station_code.upper() == target_code
        ]
        matching.sort()
        return matching[:limit]

    @property
    def pending_count(self) -> int:
        """Number of upcoming train events waiting in the queue."""
        return len(self._event_queue)

    @property
    def processed_events(self) -> List[TrainEvent]:
        """History of dispatched train events."""
        return list(self._processed_events)