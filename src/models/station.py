"""Domain models representing London Underground Zone 1 stations and track links."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Station:
    """Represents a London Underground station in Zone 1."""

    station_code: str
    name: str
    zone: int = 1
    is_step_free: bool = False

    def __post_init__(self) -> None:
        if not self.station_code or not self.station_code.strip():
            raise ValueError("station_code cannot be empty or whitespace.")
        if not self.name or not self.name.strip():
            raise ValueError("station name cannot be empty or whitespace.")


@dataclass
class TrackEdge:
    """Represents a directed track connection between two stations."""

    destination_code: str
    line_name: str
    travel_time_minutes: float
    is_disrupted: bool = False

    def __post_init__(self) -> None:
        if self.travel_time_minutes < 0:
            raise ValueError("travel_time_minutes cannot be negative.")