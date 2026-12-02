"""Domain model for scheduled and live train arrival/departure events."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TrainEvent:
    """Represents a single train arrival or departure event on the network."""

    event_id: int
    train_id: str
    station_code: str
    line_name: str
    eta_seconds: int
    event_type: str = "ARRIVAL"
    platform: Optional[str] = None

    def __post_init__(self) -> None:
        if self.eta_seconds < 0:
            raise ValueError("eta_seconds cannot be negative.")
        if self.event_type not in ("ARRIVAL", "DEPARTURE"):
            raise ValueError("event_type must be 'ARRIVAL' or 'DEPARTURE'.")

    def __lt__(self, other: "TrainEvent") -> bool:
        """Orders events chronologically by ETA, breaking ties by event_id."""
        if self.eta_seconds == other.eta_seconds:
            return self.event_id < other.event_id
        return self.eta_seconds < other.eta_seconds