"""Weighted directed graph representation for the London Underground network."""

from typing import List, Optional

from src.models.station import Station, TrackEdge
from src.structures.hash_map import HashMap


class UndergroundGraph:
    """Weighted directed graph implemented via an adjacency list backed by HashMap.

    Chosen over an adjacency matrix (O(V^2) space) because rail networks are
    sparse graphs where each station connects to only a small number of neighbours.
    """

    def __init__(self) -> None:
        self._stations: HashMap[str, Station] = HashMap()
        self._adjacency_list: HashMap[str, List[TrackEdge]] = HashMap()
        self._edge_count: int = 0

    def add_station(self, station: Station) -> None:
        """Registers a new station vertex in the network."""
        if not self._stations.contains(station.station_code):
            self._stations.put(station.station_code, station)
            self._adjacency_list.put(station.station_code, [])
        else:
            self._stations.put(station.station_code, station)

    def add_connection(
        self,
        origin_code: str,
        destination_code: str,
        line_name: str,
        travel_time_minutes: float,
        bidirectional: bool = True,
    ) -> None:
        """Adds a weighted track edge between two registered stations."""
        if not self._stations.contains(origin_code):
            raise KeyError(f"Origin station not found: {origin_code}")
        if not self._stations.contains(destination_code):
            raise KeyError(f"Destination station not found: {destination_code}")

        forward_edge = TrackEdge(
            destination_code=destination_code,
            line_name=line_name,
            travel_time_minutes=travel_time_minutes,
        )
        self._adjacency_list[origin_code].append(forward_edge)
        self._edge_count += 1

        if bidirectional:
            reverse_edge = TrackEdge(
                destination_code=origin_code,
                line_name=line_name,
                travel_time_minutes=travel_time_minutes,
            )
            self._adjacency_list[destination_code].append(reverse_edge)
            self._edge_count += 1

    def get_station(self, station_code: str) -> Optional[Station]:
        """Retrieves Station metadata in O(1) average time."""
        return self._stations.get(station_code)

    def get_neighbors(self, station_code: str) -> List[TrackEdge]:
        """Returns all outgoing track edges from a given station."""
        if not self._adjacency_list.contains(station_code):
            raise KeyError(f"Station not found: {station_code}")
        return list(self._adjacency_list[station_code])

    def set_line_disruption(self, line_name: str, is_disrupted: bool) -> int:
        """Marks all track segments on a specific Underground line as disrupted or active.

        Returns the number of directed track segments updated.
        """
        updated_segments = 0
        for edges in self._adjacency_list.values():
            for edge in edges:
                if edge.line_name.lower() == line_name.lower():
                    edge.is_disrupted = is_disrupted
                    updated_segments += 1
        return updated_segments

    def all_stations(self) -> List[Station]:
        """Returns all registered Station objects in the network."""
        return self._stations.values()

    @property
    def station_count(self) -> int:
        """Total number of stations (vertices) in the graph."""
        return len(self._stations)

    @property
    def edge_count(self) -> int:
        """Total number of directed track links (edges) in the graph."""
        return self._edge_count