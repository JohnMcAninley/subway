"""Regenerate subway_clock/assets/lines.json: each route's stations in order along it.

The settings menu lists a route's stations in the order a rider meets them, so
that choosing a station by tapping its line's bullet reads like the strip map
over the train's doors. The order comes from the schedule: each route's trips
from north to south (direction 1, so the 7 runs from Flushing to Hudson Yards
and the L from 8 Av to Canarsie), the longest first, with the stops of shorter
ones that the longest misses (a branch, such as the A's to Lefferts Blvd)
inserted after the last stop they share with it. A trip that only has new
stops before any shared one has them put before the first it shares.

The order changes only when the MTA opens a station or reroutes a line, so it
is bundled with the code, like the station list, rather than built every
hour. A route or a station missing from it is listed after, by name (see
core/stations.py). From the repo root, after the clock has fetched the
schedules into data/:

    python scripts/update_lines.py
"""
import collections
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GTFS = ROOT / "data" / "gtfs_subway"
OUTPUT = ROOT / "subway_clock" / "assets" / "lines.json"


def read(gtfs, name):
    with open(gtfs / name, encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def line_orders(gtfs):
    """{route ID: [parent stop ID, ...]} from a GTFS directory, north to south."""
    parents = {row["stop_id"]: row["parent_station"] or row["stop_id"] for row in read(gtfs, "stops.txt")}
    trips = {row["trip_id"]: (row["route_id"], row["direction_id"]) for row in read(gtfs, "trips.txt")}
    stops = collections.defaultdict(list)
    for row in read(gtfs, "stop_times.txt"):
        stops[row["trip_id"]].append((int(row["stop_sequence"]), parents.get(row["stop_id"], row["stop_id"])))
    patterns = collections.defaultdict(collections.Counter)
    for trip_id, sequence in stops.items():
        route, direction = trips[trip_id]
        pattern = tuple(dict.fromkeys(stop for _, stop in sorted(sequence)))
        patterns[route][pattern if direction == "1" else pattern[::-1]] += 1

    orders = {}
    for route, counted in patterns.items():
        if route.endswith("X") and route[:-1] in patterns:
            continue  # An express's stations are its local's
        ordered = sorted(counted, key=lambda pattern: (-len(pattern), -counted[pattern]))
        order = list(ordered[0])
        for pattern in ordered[1:]:
            before = []  # new stops met before any shared one
            last = None  # the shared stop met last
            for stop in pattern:
                if stop in order:
                    if before:
                        at = order.index(stop)
                        order[at:at] = before
                        before = []
                    last = stop
                elif last is None:
                    before.append(stop)
                else:
                    order.insert(order.index(last) + 1, stop)
                    last = stop
            if before:
                order += before
        orders[route] = order
    return orders


def main():
    gtfs = Path(sys.argv[1]) if len(sys.argv) > 1 else GTFS
    orders = line_orders(gtfs)
    # One route to a line, so that a change shows as one in a diff
    lines = [f"  {json.dumps(route)}: {json.dumps(stops)}" for route, stops in sorted(orders.items())]
    OUTPUT.write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")
    print(f"{len(orders)} routes written to {OUTPUT}")


if __name__ == "__main__":
    main()
