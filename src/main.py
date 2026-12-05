"""Interactive CLI entry point for the London Underground Zone 1 Simulation."""

from src.algorithms.dijkstra import find_shortest_path
from src.algorithms.merge_sort import merge_sort
from src.models.train_event import TrainEvent
from src.simulation.zone1_network import build_zone1_network


def print_header() -> None:
    print("\n" + "=" * 64)
    print("   LONDON UNDERGROUND ZONE 1 NETWORK SIMULATION (COM5013)")
    print("=" * 64)


def print_menu() -> None:
    print("\nSelect an operation:")
    print("  1. List all Zone 1 stations (sorted via Merge Sort)")
    print("  2. Lookup station & track connections (O(1) HashMap)")
    print("  3. Find fastest route between stations (Dijkstra + MinHeap)")
    print("  4. Toggle line disruption / restore service")
    print("  5. View live station arrival/departure board (MinHeap)")
    print("  6. Schedule new train event or dispatch next train")
    print("  7. Sort all pending train events by ETA (Merge Sort)")
    print("  0. Exit")


def run_cli() -> None:
    graph, scheduler = build_zone1_network()
    next_event_id = 2001

    print_header()
    print(
        f"Loaded {graph.station_count} Zone 1 stations, "
        f"{graph.edge_count} directed track links, and "
        f"{scheduler.pending_count} live train events."
    )

    while True:
        print_menu()
        choice = input("\nEnter choice (0-7): ").strip()

        if choice == "1":
            stations = merge_sort(graph.all_stations(), key=lambda s: s.station_code)
            print("\nCode | Station Name                 | Step-Free")
            print("-" * 52)
            for s in stations:
                access = "Yes" if s.is_step_free else "No"
                print(f"{s.station_code:<4} | {s.name:<28} | {access}")

        elif choice == "2":
            code = input("Enter 3-letter station code (e.g., OXC, KXX, PAD): ").strip().upper()
            station = graph.get_station(code)
            if station is None:
                print(f"[!] Station code '{code}' not found.")
                continue
            print(f"\nStation: {station.name} ({station.station_code}) | Zone {station.zone} | Step-Free: {station.is_step_free}")
            print("Connected Tracks:")
            for edge in graph.get_neighbors(code):
                status = "DISRUPTED" if edge.is_disrupted else "Active"
                dest_station = graph.get_station(edge.destination_code)
                dest_name = dest_station.name if dest_station else edge.destination_code
                print(f"  -> {dest_name} ({edge.destination_code}) via {edge.line_name} ({edge.travel_time_minutes} min) [{status}]")

        elif choice == "3":
            origin = input("Origin station code (e.g., PAD): ").strip().upper()
            dest = input("Destination station code (e.g., BNK): ").strip().upper()
            penalty_raw = input("Interchange penalty in minutes [default 2.0]: ").strip()
            try:
                penalty = float(penalty_raw) if penalty_raw else 2.0
                if penalty < 0:
                    raise ValueError
            except ValueError:
                print("[!] Invalid penalty value. Using 2.0 minutes.")
                penalty = 2.0

            try:
                result = find_shortest_path(graph, origin, dest, transfer_penalty_minutes=penalty)
            except KeyError as exc:
                print(f"[!] {exc}")
                continue

            if result is None:
                print(f"\n[!] No active route available between {origin} and {dest} due to line disruptions.")
            else:
                print(f"\nFastest Route: {' -> '.join(result.stations)}")
                print(f"Total Journey Time: {result.total_minutes} min | Line Changes: {result.transfers}")
                for seg in result.segments:
                    print(f"  * {seg.from_station} -> {seg.to_station} [{seg.line_name} Line, {seg.travel_time_minutes} min]")

        elif choice == "4":
            line = input("Enter Tube line name (e.g., Central, Victoria, Piccadilly): ").strip()
            action = input("Suspend or Restore service? (S/R): ").strip().upper()
            if action not in ("S", "R"):
                print("[!] Enter 'S' to suspend or 'R' to restore.")
                continue
            is_disrupted = action == "S"
            updated = graph.set_line_disruption(line, is_disrupted)
            if updated == 0:
                print(f"[!] No track segments found for line '{line}'.")
            else:
                state = "SUSPENDED" if is_disrupted else "RESTORED"
                print(f"[OK] {line.title()} Line {state} ({updated} directed track segments updated).")

        elif choice == "5":
            code = input("Enter station code for live board (e.g., OXC, KXX): ").strip().upper()
            if graph.get_station(code) is None:
                print(f"[!] Station code '{code}' not found.")
                continue
            board = scheduler.get_station_board(code, limit=5)
            if not board:
                print(f"\nNo upcoming trains currently scheduled for {code}.")
            else:
                print(f"\nLive Arrivals/Departures for {code}:")
                for ev in board:
                    plat = ev.platform or "TBA"
                    print(f"  [{ev.eta_seconds:>3}s] {ev.line_name:<10} | {ev.train_id} ({ev.event_type}) | {plat}")

        elif choice == "6":
            sub = input("Type 'A' to add a train event or 'D' to dispatch next imminent train: ").strip().upper()
            if sub == "D":
                ev = scheduler.process_next_event()
                if ev is None:
                    print("[!] Event queue is empty.")
                else:
                    print(f"[DISPATCHED] Event #{ev.event_id}: {ev.train_id} ({ev.line_name}) {ev.event_type} at {ev.station_code} (ETA was {ev.eta_seconds}s)")
            elif sub == "A":
                try:
                    st_code = input("Station code (e.g., OXC): ").strip().upper()
                    if graph.get_station(st_code) is None:
                        print(f"[!] Unknown station '{st_code}'.")
                        continue
                    line = input("Line name (e.g., Victoria): ").strip() or "Victoria"
                    train_id = input("Train ID (e.g., VIC-999): ").strip() or f"TRN-{next_event_id}"
                    eta = int(input("ETA in seconds (e.g., 25): ").strip())
                    ev = TrainEvent(next_event_id, train_id, st_code, line, eta, "ARRIVAL", "Platform 1")
                    scheduler.schedule_event(ev)
                    next_event_id += 1
                    print(f"[OK] Scheduled {train_id} arriving at {st_code} in {eta}s.")
                except ValueError as exc:
                    print(f"[!] Invalid input: {exc}")
            else:
                print("[!] Invalid option.")

        elif choice == "7":
            pending = scheduler._event_queue.items()
            if not pending:
                print("\nNo pending train events to sort.")
            else:
                sorted_events = merge_sort(pending, key=lambda e: (e.eta_seconds, e.station_code))
                print(f"\nAll {len(sorted_events)} Pending Network Events (Sorted via Merge Sort):")
                for ev in sorted_events:
                    print(f"  ETA {ev.eta_seconds:>3}s | {ev.station_code} | {ev.line_name:<10} | {ev.train_id} (ID: {ev.event_id})")

        elif choice == "0":
            print("Exiting Zone 1 Simulation. Goodbye!")
            break
        else:
            print("[!] Please enter a number between 0 and 7.")


if __name__ == "__main__":
    run_cli()