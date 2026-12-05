"""Zone 1 London Underground network dataset and initial live train schedule."""

from typing import Tuple

from src.models.station import Station
from src.models.train_event import TrainEvent
from src.simulation.train_scheduler import TrainScheduler
from src.structures.graph import UndergroundGraph


def build_zone1_network() -> Tuple[UndergroundGraph, TrainScheduler]:
    """Constructs a realistic Zone 1 Underground graph and seeds live train events."""
    graph = UndergroundGraph()

    stations = [
        Station("PAD", "Paddington", zone=1, is_step_free=True),
        Station("BST", "Baker Street", zone=1, is_step_free=False),
        Station("OXC", "Oxford Circus", zone=1, is_step_free=False),
        Station("TCR", "Tottenham Court Road", zone=1, is_step_free=True),
        Station("HOL", "Holborn", zone=1, is_step_free=False),
        Station("BNK", "Bank", zone=1, is_step_free=True),
        Station("LST", "Liverpool Street", zone=1, is_step_free=True),
        Station("KXX", "King's Cross St. Pancras", zone=1, is_step_free=True),
        Station("EUS", "Euston", zone=1, is_step_free=False),
        Station("WST", "Warren Street", zone=1, is_step_free=False),
        Station("GPK", "Green Park", zone=1, is_step_free=True),
        Station("PIC", "Piccadilly Circus", zone=1, is_step_free=False),
        Station("LSQ", "Leicester Square", zone=1, is_step_free=False),
        Station("VIC", "Victoria", zone=1, is_step_free=True),
        Station("WLO", "Waterloo", zone=1, is_step_free=True),
        Station("LBG", "London Bridge", zone=1, is_step_free=True),
    ]

    for station in stations:
        graph.add_station(station)

    connections = [
        # Victoria Line
        ("KXX", "EUS", "Victoria", 2.0),
        ("EUS", "WST", "Victoria", 1.5),
        ("WST", "OXC", "Victoria", 2.0),
        ("OXC", "GPK", "Victoria", 2.0),
        ("GPK", "VIC", "Victoria", 2.5),
        # Central Line
        ("OXC", "TCR", "Central", 1.5),
        ("TCR", "HOL", "Central", 2.0),
        ("HOL", "BNK", "Central", 4.0),
        ("BNK", "LST", "Central", 2.0),
        # Piccadilly Line
        ("KXX", "HOL", "Piccadilly", 4.0),
        ("HOL", "LSQ", "Piccadilly", 2.0),
        ("LSQ", "PIC", "Piccadilly", 1.5),
        ("PIC", "GPK", "Piccadilly", 1.5),
        # Bakerloo Line
        ("PAD", "BST", "Bakerloo", 4.0),
        ("BST", "OXC", "Bakerloo", 3.5),
        ("OXC", "PIC", "Bakerloo", 2.0),
        ("PIC", "WLO", "Bakerloo", 4.5),
        # Jubilee Line
        ("BST", "GPK", "Jubilee", 4.5),
        ("GPK", "WLO", "Jubilee", 3.5),
        ("WLO", "LBG", "Jubilee", 3.0),
        # Northern Line
        ("EUS", "WST", "Northern", 1.5),
        ("WST", "TCR", "Northern", 2.0),
        ("TCR", "LSQ", "Northern", 1.5),
        ("LSQ", "WLO", "Northern", 3.5),
        ("BNK", "LBG", "Northern", 2.5),
        # Circle / District / Metropolitan Links
        ("PAD", "BST", "Circle", 4.5),
        ("BST", "KXX", "Circle", 6.0),
        ("KXX", "LST", "Circle", 7.5),
        ("VIC", "WLO", "District", 5.0),
    ]

    for origin, dest, line, minutes in connections:
        graph.add_connection(origin, dest, line, minutes, bidirectional=True)

    scheduler = TrainScheduler()
    initial_events = [
        TrainEvent(1001, "VIC-402", "OXC", "Victoria", 45, "ARRIVAL", "Platform 3"),
        TrainEvent(1002, "CEN-118", "OXC", "Central", 90, "ARRIVAL", "Platform 1"),
        TrainEvent(1003, "PIC-709", "KXX", "Piccadilly", 30, "ARRIVAL", "Platform 5"),
        TrainEvent(1004, "JUB-315", "WLO", "Jubilee", 60, "DEPARTURE", "Platform 2"),
        TrainEvent(1005, "BAK-210", "PAD", "Bakerloo", 120, "ARRIVAL", "Platform 4"),
        TrainEvent(1006, "NOR-512", "BNK", "Northern", 75, "ARRIVAL", "Platform 6"),
        TrainEvent(1007, "CIR-804", "LST", "Circle", 150, "DEPARTURE", "Platform 1"),
        TrainEvent(1008, "VIC-409", "GPK", "Victoria", 45, "ARRIVAL", "Platform 2"),
    ]

    for event in initial_events:
        scheduler.schedule_event(event)

    return graph, scheduler