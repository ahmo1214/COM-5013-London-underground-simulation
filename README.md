# London Underground Zone 1 Network Simulation (COM5013)

An object-oriented Python simulation of the **London Underground Zone 1** rail network built for **COM5013 (Algorithms and Data Structures)**. The system models stations, multi-line track connections, live train arrival/departure boards, disruption-aware shortest-path route planning, and timetable sorting using custom-built data structures and algorithms.

---

## Architecture & Custom Implementations

| Module | File | Custom Data Structure / Algorithm | Time Complexity (Avg / Worst) | Space |
| :--- | :--- | :--- | :--- | :--- |
| **Domain Models** | `src/models/station.py`, `train_event.py` | Immutable `Station`, mutable `TrackEdge`, `TrainEvent` | $O(1)$ | $O(1)$ |
| **Station Registry** | `src/structures/hash_map.py` | **Hash Map** (Separate Chaining + 0.75 dynamic resize) | $O(1)$ / $O(n)$ | $O(n)$ |
| **Rail Network** | `src/structures/graph.py` | **Weighted Directed Graph** (Adjacency List) | Edge add: $O(1)$ | $O(V + E)$ |
| **Event Priority Queue** | `src/structures/min_heap.py` | **Binary Min-Heap** (Array-backed) | Peek: $O(1)$, Push/Pop: $O(\log n)$ | $O(n)$ |
| **Route Planner** | `src/algorithms/dijkstra.py` | **Dijkstra's Algorithm** (with disruption rerouting) | $O((V + E) \log V)$ | $O(V)$ |
| **Timetable Sorter** | `src/algorithms/merge_sort.py` | **Merge Sort** (Recursive divide-and-conquer, stable) | $O(n \log n)$ / $O(n \log n)$ | $O(n)$ |

---

## Empirical Scalability Results (`Faker` Synthetic Dataset)

| Dataset Size ($N$) | `HashMap` (1,000 Lookups) | `MinHeap` ($N$ Push + Pop) | `MergeSort` ($N$ Items) |
| :--- | :--- | :--- | :--- |
| **1,000** | 0.434 ms | 13.927 ms | 11.850 ms |
| **10,000** | 1.719 ms | 181.350 ms | 88.375 ms |
| **100,000** | 1.335 ms | 1,387.139 ms | 791.913 ms |
| **1,000,000** | **1.464 ms** | **19,617.894 ms** | **12,201.760 ms** |

* **Dijkstra Zone 1 Routing Latency:** **0.4277 ms** average per route query (1,000 runs).

---

## Setup & Running Instructions

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt