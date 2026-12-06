"""Functional and boundary unit tests for the London Underground Zone 1 simulation."""

import pytest

from src.algorithms.dijkstra import find_shortest_path
from src.algorithms.merge_sort import merge_sort
from src.models.station import Station, TrackEdge
from src.models.train_event import TrainEvent
from src.simulation.train_scheduler import TrainScheduler
from src.simulation.zone1_network import build_zone1_network
from src.structures.graph import UndergroundGraph
from src.structures.hash_map import HashMap
from src.structures.min_heap import MinHeap


class TestEdgeCasesEmptyAndNull:
    """Tests empty data structures and zero / None values per brief criteria."""

    def test_empty_hash_map(self) -> None:
        hm: HashMap[str, int] = HashMap()
        assert len(hm) == 0
        assert hm.get("OXC") is None
        assert hm.contains("OXC") is False
        with pytest.raises(KeyError):
         hm.remove("OXC")

    def test_hash_map_with_none_and_zero_values(self) -> None:
        hm: HashMap[str, object] = HashMap()
        hm.put("NULL_STATION", None)
        hm.put("ZERO_DELAY", 0)

        assert len(hm) == 2
        assert hm.contains("NULL_STATION") is True
        assert hm.get("NULL_STATION") is None
        assert hm.get("ZERO_DELAY") == 0

    def test_empty_min_heap_and_scheduler(self) -> None:
        heap: MinHeap[int] = MinHeap()
        assert heap.is_empty() is True
        with pytest.raises(IndexError):
            heap.peek()
        with pytest.raises(IndexError):
            heap.pop()

        scheduler = TrainScheduler()
        assert scheduler.pending_count == 0
        assert scheduler.peek_next_event() is None
        assert scheduler.process_next_event() is None
        assert scheduler.get_station_board("OXC") == []

    def test_empty_and_single_item_merge_sort(self) -> None:
        assert merge_sort([]) == []
        assert merge_sort([42]) == [42]

    def test_zero_travel_time_and_disconnected_graph(self) -> None:
        graph = UndergroundGraph()
        graph.add_station(Station("AAA", "Alpha"))
        graph.add_station(Station("BBB", "Beta"))
        graph.add_station(Station("CCC", "Isolated"))
        graph.add_connection("AAA", "BBB", "TestLine", 0.0)

        same_station = find_shortest_path(graph, "AAA", "AAA")
        assert same_station is not None
        assert same_station.total_minutes == 0.0

        zero_edge = find_shortest_path(graph, "AAA", "BBB")
        assert zero_edge is not None
        assert zero_edge.total_minutes == 0.0

        unreachable = find_shortest_path(graph, "AAA", "CCC")
        assert unreachable is None


class TestDuplicatesAndLargeDataTypes:
    """Tests duplicate keys/ETAs and >64-bit integer identifiers."""

    def test_duplicate_keys_in_hash_map(self) -> None:
        hm: HashMap[str, str] = HashMap()
        hm.put("OXC", "Old Name")
        hm.put("OXC", "Oxford Circus")

        assert len(hm) == 1
        assert hm.get("OXC") == "Oxford Circus"

    def test_duplicate_eta_tie_breaking_in_scheduler(self) -> None:
        scheduler = TrainScheduler()
        ev_later_id = TrainEvent(202, "TRN-B", "OXC", "Victoria", 60, "ARRIVAL")
        ev_earlier_id = TrainEvent(101, "TRN-A", "OXC", "Central", 60, "ARRIVAL")

        scheduler.schedule_event(ev_later_id)
        scheduler.schedule_event(ev_earlier_id)

        first = scheduler.process_next_event()
        second = scheduler.process_next_event()
        assert first is not None and first.event_id == 101
        assert second is not None and second.event_id == 202

    def test_merge_sort_stability_on_duplicates(self) -> None:
        records = [("VIC", 10), ("CEN", 5), ("PIC", 10), ("JUB", 5)]
        sorted_records = merge_sort(records, key=lambda x: x[1])
        assert sorted_records == [("CEN", 5), ("JUB", 5), ("VIC", 10), ("PIC", 10)]

    def test_large_integers_over_64_bits(self) -> None:
        over_64_bit_id_1 = (1 << 80) + 123456789
        over_64_bit_id_2 = (1 << 96) + 987654321

        hm: HashMap[int, str] = HashMap()
        hm.put(over_64_bit_id_1, "Deep Telemetry Node A")
        hm.put(over_64_bit_id_2, "Deep Telemetry Node B")
        assert hm.get(over_64_bit_id_1) == "Deep Telemetry Node A"
        assert hm.get(over_64_bit_id_2) == "Deep Telemetry Node B"

        heap: MinHeap[TrainEvent] = MinHeap()
        heap.push(TrainEvent(over_64_bit_id_2, "T2", "PAD", "Bakerloo", 90, "ARRIVAL"))
        heap.push(TrainEvent(over_64_bit_id_1, "T1", "PAD", "Bakerloo", 30, "ARRIVAL"))
        earliest = heap.pop()
        assert earliest.event_id == over_64_bit_id_1


class TestZone1RoutingAndDisruptions:
    """End-to-end functional tests on the Zone 1 London Underground network."""

    def test_zone1_shortest_path_and_disruption_rerouting(self) -> None:
        graph, _ = build_zone1_network()

        normal_route = find_shortest_path(graph, "OXC", "BNK", transfer_penalty_minutes=2.0)
        assert normal_route is not None
        assert normal_route.stations == ["OXC", "TCR", "HOL", "BNK"]
        assert normal_route.total_minutes == 7.5

        affected = graph.set_line_disruption("Central", True)
        assert affected > 0

        rerouted = find_shortest_path(graph, "OXC", "BNK", transfer_penalty_minutes=2.0)
        assert rerouted is not None
        assert "Central" not in [seg.line_name for seg in rerouted.segments]
        assert rerouted.total_minutes > normal_route.total_minutes

    def test_invalid_model_inputs_raise_value_error(self) -> None:
        with pytest.raises(ValueError):
            Station("", "Empty Code")
        with pytest.raises(ValueError):
            TrackEdge("OXC", "Victoria", -3.0)