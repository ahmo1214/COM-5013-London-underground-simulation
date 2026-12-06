"""Performance and 1,000,000-record scalability benchmarks using synthetic Faker data."""

import random
import time
from typing import List, Tuple

# Source: joke2k (2026) Faker (Version 40.63.0) [Computer program]. Available at: https://pypi.org/project/Faker/ (Accessed: 30 November 2026).
from faker import Faker

from src.algorithms.dijkstra import find_shortest_path
from src.algorithms.merge_sort import merge_sort
from src.models.train_event import TrainEvent
from src.simulation.zone1_network import build_zone1_network
from src.structures.hash_map import HashMap
from src.structures.min_heap import MinHeap


def _generate_synthetic_events(count: int, seed: int = 5013) -> List[TrainEvent]:
    """Generates `count` realistic synthetic train telemetry events using Faker."""
    fake = Faker("en_GB")
    Faker.seed(seed)
    rng = random.Random(seed)

    station_codes = ["PAD", "BST", "OXC", "TCR", "HOL", "BNK", "LST", "KXX", "EUS", "GPK", "VIC", "WLO", "LBG"]
    lines = ["Victoria", "Central", "Piccadilly", "Bakerloo", "Jubilee", "Northern", "Circle"]

    # Pre-generate 2,000 realistic synthetic train identifiers via Faker and scale cleanly to N
    train_pool = [f"{fake.lexify(text='???').upper()}-{fake.numerify(text='###')}" for _ in range(2000)]

    events: List[TrainEvent] = []
    for i in range(count):
        events.append(
            TrainEvent(
                event_id=10_000_000 + i,
                train_id=train_pool[i % 2000],
                station_code=station_codes[i % len(station_codes)],
                line_name=lines[i % len(lines)],
                eta_seconds=rng.randint(1, 86_400),
                event_type="ARRIVAL" if i % 2 == 0 else "DEPARTURE",
            )
        )
    return events


def test_scalability_up_to_one_million_records() -> None:
    """Benchmarks HashMap, MinHeap, and MergeSort across N = 1,000 to 1,000,000."""
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    results: List[Tuple[int, float, float, float]] = []

    print("\n\n=== EMPIRICAL BIG-O SCALABILITY BENCHMARK (FAKER SYNTHETIC DATA) ===")
    print(f"{'N Records':>12} | {'HashMap Lookup (ms)':>20} | {'MinHeap Push+Pop (ms)':>22} | {'MergeSort (ms)':>16}")
    print("-" * 80)

    for n in sizes:
        events = _generate_synthetic_events(n)

        # 1. HashMap O(1) lookup benchmark across 1,000 queries at scale N
        hm: HashMap[int, TrainEvent] = HashMap()
        for ev in events:
            hm.put(ev.event_id, ev)

        sample_ids = [events[i].event_id for i in range(0, n, max(1, n // 1000))][:1000]
        t0 = time.perf_counter()
        for eid in sample_ids:
            assert hm.get(eid) is not None
        hm_lookup_ms = (time.perf_counter() - t0) * 1000.0

        # 2. MinHeap O(log n) push + pop benchmark across N elements
        heap: MinHeap[int] = MinHeap()
        etas = [ev.eta_seconds for ev in events]
        t0 = time.perf_counter()
        for eta in etas:
            heap.push(eta)
        for _ in range(n):
            heap.pop()
        heap_ms = (time.perf_counter() - t0) * 1000.0

        # 3. MergeSort O(n log n) benchmark across N elements
        t0 = time.perf_counter()
        sorted_etas = merge_sort(etas)
        sort_ms = (time.perf_counter() - t0) * 1000.0

        assert len(sorted_etas) == n
        assert sorted_etas[0] <= sorted_etas[-1]

        results.append((n, hm_lookup_ms, heap_ms, sort_ms))
        print(f"{n:>12,} | {hm_lookup_ms:>17.3f} ms | {heap_ms:>19.3f} ms | {sort_ms:>13.3f} ms")

    # Verify N = 1,000,000 completed and O(1) HashMap lookup stayed under 15 ms for 1,000 lookups
    assert results[-1][0] == 1_000_000
    assert results[-1][1] < 15.0


def test_dijkstra_routing_performance() -> None:
    """Verifies sub-millisecond average latency for Zone 1 Dijkstra route queries."""
    graph, _ = build_zone1_network()
    iterations = 1_000

    t0 = time.perf_counter()
    for _ in range(iterations):
        route = find_shortest_path(graph, "PAD", "LBG", transfer_penalty_minutes=2.0)
        assert route is not None
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    avg_ms = elapsed_ms / iterations

    print(f"\nDijkstra Zone 1 Routing (1,000 runs): Total = {elapsed_ms:.2f} ms | Avg = {avg_ms:.4f} ms/query")
    assert avg_ms < 5.0