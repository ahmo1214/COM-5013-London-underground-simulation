# London Underground Zone 1 Simulation (COM5013)

An object-oriented Python simulation modelling station networks, shortest-path routing, and live train arrival/departure scheduling across Zone 1 of the London Underground.

## Core Data Structures & Algorithms
- **Station Registry:** Custom Hash Map with Separate Chaining (`O(1)` average lookup)
- **Rail Network:** Weighted Directed Graph using Adjacency Lists
- **Live Arrivals Queue:** Custom Binary Min-Heap (`O(log n)` insert/extract)
- **Route Finder:** Dijkstra's Shortest Path Algorithm (`O((V + E) log V)`)
- **Timetable & Log Sorter:** Custom Merge Sort (`O(n log n)` worst-case)