"""Dijkstra's shortest-path routing algorithm for the London Underground network."""

from dataclasses import dataclass
from typing import List, Optional, Tuple

from src.structures.graph import UndergroundGraph
from src.structures.hash_map import HashMap
from src.structures.min_heap import MinHeap


@dataclass(frozen=True)
class RouteSegment:
    """Represents a single step between adjacent stations on a calculated route."""

    from_station: str
    to_station: str
    line_name: str
    travel_time_minutes: float


@dataclass(frozen=True)
class RouteResult:
    """Encapsulates the optimal path and total travel time between two stations."""

    origin_code: str
    destination_code: str
    total_minutes: float
    stations: List[str]
    segments: List[RouteSegment]

    @property
    def transfers(self) -> int:
        """Number of line changes required along the journey."""
        if len(self.segments) <= 1:
            return 0
        changes = 0
        for i in range(1, len(self.segments)):
            if self.segments[i].line_name != self.segments[i - 1].line_name:
                changes += 1
        return changes


def find_shortest_path(
    graph: UndergroundGraph,
    origin_code: str,
    destination_code: str,
    transfer_penalty_minutes: float = 0.0,
) -> Optional[RouteResult]:
    """Finds the fastest route between two stations using Dijkstra's algorithm.

    Reuses the custom Binary MinHeap and HashMap for O((V + E) log V) time
    complexity and automatically bypasses any disrupted track segments.
    Returns None if no valid route exists between the stations.
    """
    origin = origin_code.strip().upper()
    destination = destination_code.strip().upper()

    if graph.get_station(origin) is None:
        raise KeyError(f"Origin station not found: {origin}")
    if graph.get_station(destination) is None:
        raise KeyError(f"Destination station not found: {destination}")

    if origin == destination:
        return RouteResult(
            origin_code=origin,
            destination_code=destination,
            total_minutes=0.0,
            stations=[origin],
            segments=[],
        )

    distances: HashMap[str, float] = HashMap()
    previous: HashMap[str, Tuple[str, str, float]] = HashMap()
    visited: HashMap[str, bool] = HashMap()
    priority_queue: MinHeap[Tuple[float, str, str]] = MinHeap()

    for station in graph.all_stations():
        distances.put(station.station_code, float("inf"))

    distances.put(origin, 0.0)
    priority_queue.push((0.0, origin, ""))

    while not priority_queue.is_empty():
        current_dist, current_code, current_line = priority_queue.pop()

        if visited.contains(current_code):
            continue
        visited.put(current_code, True)

        if current_code == destination:
            break

        for edge in graph.get_neighbors(current_code):
            if edge.is_disrupted:
                continue

            neighbor_code = edge.destination_code
            if visited.contains(neighbor_code):
                continue

            penalty = (
                transfer_penalty_minutes
                if current_line != "" and edge.line_name != current_line
                else 0.0
            )
            candidate_dist = current_dist + edge.travel_time_minutes + penalty

            best_known = distances.get(neighbor_code, float("inf"))
            if best_known is not None and candidate_dist < best_known:
                distances.put(neighbor_code, candidate_dist)
                previous.put(
                    neighbor_code,
                    (current_code, edge.line_name, edge.travel_time_minutes),
                )
                priority_queue.push((candidate_dist, neighbor_code, edge.line_name))

    final_dist = distances.get(destination, float("inf"))
    if final_dist is None or final_dist == float("inf"):
        return None

    stations: List[str] = []
    segments: List[RouteSegment] = []
    curr = destination

    while curr != origin:
        stations.append(curr)
        step = previous.get(curr)
        if step is None:
            return None
        prev_station, line_name, minutes = step
        segments.append(
            RouteSegment(
                from_station=prev_station,
                to_station=curr,
                line_name=line_name,
                travel_time_minutes=minutes,
            )
        )
        curr = prev_station

    stations.append(origin)
    stations.reverse()
    segments.reverse()

    return RouteResult(
        origin_code=origin,
        destination_code=destination,
        total_minutes=round(final_dist, 2),
        stations=stations,
        segments=segments,
    )