import dataclasses
import json
import threading

import pytest
import requests
from google.protobuf.message import DecodeError

from conftest import NOW, FakeStatic, alert, alerts_feed, feed, make_clock, trip, url
from subway_clock.core.board import bullet_id
from subway_clock.core.clock import Clock
from subway_clock.core.feeds import ALERTS_URL
from subway_clock.core.settings import Settings


def six(trip_id, minutes, stop="633S"):
    return trip(trip_id, "6", [(stop, minutes)])


def shown(clock):
    return [row.number for row in clock.board(now=NOW).rows]


def test_upcoming_trains_sorted():
    clock = make_clock(six("b", 9), six("a", 3))
    rows = clock.board(now=NOW).rows
    assert [r.destination for r in rows] == ["Dest a", "Dest b"]
    assert [r.minutes for r in rows] == [3, 9]


def test_arriving_train_stays_until_the_feed_drops_it():
    clock = make_clock(six("late", -2), six("next", 6))
    first = clock.board(now=NOW).rows[0]
    assert (first.destination, first.minutes, first.arriving) == ("Dest late", 0, True)


def test_long_overdue_train_dropped():
    clock = make_clock(six("stuck", -6), six("next", 6))
    assert [r.destination for r in clock.board(now=NOW).rows] == ["Dest next"]


def test_departed_seconds_drops_a_train_without_a_refresh():
    clock = make_clock(six("here", 0.2), six("next", 6), six("later", 9), departed_seconds=30)
    assert [r.destination for r in clock.board(now=NOW + 42).rows] == ["Dest here", "Dest next"]
    rows = clock.board(now=NOW + 43).rows
    assert [(r.number, r.destination) for r in rows] == [(1, "Dest next"), (2, "Dest later")]


def test_a_train_has_left_once_the_next_on_its_track_is_arriving():
    # As at Union Sq: a Q and an R still listed at the station when they had gone
    q = trip("q", "Q", [("R20S", -0.5, "track A3")])
    r = trip("r", "R", [("R20S", -0.3, "track A1")])
    n = trip("n", "N", [("R20S", 0.6, "track A3")])
    w = trip("w", "W", [("R20S", 3, "track A1")])
    clock = make_clock(q, r, n, w, stops=["R20S"])
    assert [row.route for row in clock.board(now=NOW).rows] == ["R", "N"]
    # Until the next train is arriving, both can be at the platform
    assert [row.route for row in clock.board(now=NOW - 60).rows] == ["Q", "R"]


def test_trains_with_no_track_are_kept():
    clock = make_clock(trip("a", "6", [("633S", -0.5)]), trip("b", "6", [("633S", 0.5, "track 1")]))
    assert [row.destination for row in clock.board(now=NOW).rows] == ["Dest a", "Dest b"]


def test_max_minutes():
    clock = make_clock(six("a", 3), six("b", 29), six("c", 31), max_minutes=30)
    assert [r.destination for r in clock.board(now=NOW).rows] == ["Dest a", "Dest b"]


def test_second_arriving_train_is_fixed_on_bottom_line():
    clock = make_clock(six("a", 0), six("b", 0.5), six("c", 5), six("d", 9))
    assert not clock.rotate(now=NOW)
    assert shown(clock) == [1, 2]


def test_second_line_rotates_through_remaining_trains_and_wraps():
    clock = make_clock(*[six(str(i), i * 2 + 2) for i in range(4)])
    assert shown(clock) == [1, 2]
    states = []
    for _ in range(4):
        assert clock.rotate(now=NOW)
        states.append(shown(clock))
    assert states == [[1, 3], [1, 4], [1, 2], [1, 3]]


def test_refresh_resets_rotation():
    clock = make_clock(*[six(str(i), i * 2 + 2) for i in range(4)])
    clock.rotate(now=NOW)
    clock.refresh(now=NOW)
    assert shown(clock) == [1, 2]


@pytest.mark.parametrize("count", [0, 1, 2])
def test_nothing_to_rotate_with_two_or_fewer_trains(count):
    clock = make_clock(*[six(str(i), i + 2) for i in range(count)])
    assert not clock.rotate(now=NOW)
    assert len(clock.board(now=NOW).rows) == count


def test_max_trains_limits_rotation():
    clock = make_clock(*[six(str(i), i + 2) for i in range(10)], max_trains=3)
    clock.rotate(now=NOW)
    clock.rotate(now=NOW)
    assert shown(clock) == [1, 2]


# More lines, for taller screens


def test_last_line_rotates_and_the_others_are_fixed():
    clock = make_clock(*[six(str(i), i * 2 + 2) for i in range(6)])
    clock.lines = 4
    states = [shown(clock)]
    for _ in range(3):
        assert clock.rotate(now=NOW)
        states.append(shown(clock))
    assert states == [[1, 2, 3, 4], [1, 2, 3, 5], [1, 2, 3, 4], [1, 2, 3, 5]]


def test_arriving_train_is_fixed_on_the_last_line():
    clock = make_clock(six("a", 0), six("b", 0.2), six("c", 0.5), six("d", 5), six("e", 9))
    clock.lines = 3
    assert not clock.rotate(now=NOW)
    assert shown(clock) == [1, 2, 3]


def test_lines_beyond_max_trains_show_more_trains():
    clock = make_clock(*[six(str(i), i + 2) for i in range(10)], max_trains=3)
    clock.lines = 6
    assert not clock.rotate(now=NOW)
    assert shown(clock) == [1, 2, 3, 4, 5, 6]


def test_changing_lines_restarts_rotation():
    clock = make_clock(*[six(str(i), i * 2 + 2) for i in range(5)])
    clock.rotate(now=NOW)
    clock.lines = 3
    assert shown(clock) == [1, 2, 3]


def test_one_line_shows_only_the_next_train():
    clock = make_clock(six("a", 2), six("b", 4), six("c", 6))
    clock.lines = 1
    assert not clock.rotate(now=NOW)
    assert shown(clock) == [1]


def test_direction_labels():
    static = FakeStatic(headsigns={"down": "Dest down", "up": "Dest up"},
                        direction_labels={"633": {"N": "Uptown", "S": "Downtown"}})
    clock = make_clock(six("down", 3, "633S"), six("up", 4, "633N"), stops=["633"], static=static)
    assert [r.direction for r in clock.board(now=NOW).rows] == ["Downtown", "Uptown"]


def test_missing_direction_label_is_empty():
    clock = make_clock(six("a", 3))
    assert clock.board(now=NOW).rows[0].direction == ""


def station(stops, names, direction_labels=None):
    static = FakeStatic({stop[:3]: ["6"] for stop in stops}, stop_names=names, direction_labels=direction_labels)
    board = make_clock(static=static, stops=stops).board(now=NOW)
    return board.station, board.direction


def test_station_routes_are_those_scheduled_at_the_stops_in_order():
    static = FakeStatic({"R20": ["N", "Q"], "635": ["4", "6", "6X"], "L03": ["L"], "R18": ["N"]})
    board = make_clock(static=static, stops=["R20S", "635S", "L03S", "R18S"]).board(now=NOW)
    assert [(r.route, r.bullet) for r in board.routes] == [
        ("N", "N"), ("Q", "Q"), ("4", "4"), ("6", "6"), ("6X", "6d"), ("L", "L")]


def test_station_and_direction_for_one_platform():
    labels = {"633": {"N": "Uptown", "S": "Downtown"}}
    assert station(["633S"], {"633S": "28 St"}, labels) == ("28 St", "Downtown")


def test_station_has_no_direction_for_a_parent_stop():
    labels = {"633": {"N": "Uptown", "S": "Downtown"}}
    assert station(["633"], {"633": "28 St"}, labels) == ("28 St", "")


def test_station_names_are_listed_once_each():
    names = {"635S": "14 St-Union Sq", "R20S": "14 St-Union Sq", "R18S": "28 St"}
    labels = {stop: {"S": "Downtown & Brooklyn"} for stop in ("635", "R20", "R18")}
    assert station(["635S", "R20S", "R18S"], names, labels) == ("14 St-Union Sq / 28 St", "Downtown & Brooklyn")


def test_station_has_no_direction_when_the_labels_differ():
    names = {"635S": "14 St-Union Sq", "L03S": "14 St-Union Sq"}
    labels = {"635": {"S": "Downtown & Brooklyn"}, "L03": {"S": "Brooklyn"}}
    assert station(["635S", "L03S"], names, labels) == ("14 St-Union Sq", "")


def test_station_without_a_name_or_label_is_empty():
    assert station(["633S"], {}) == ("", "")


def test_arriving_in_the_last_half_minute():
    clock = make_clock(six("a", 0.4), six("b", 0.6))
    assert [(r.minutes, r.arriving) for r in clock.board(now=NOW).rows] == [(0, True), (1, False)]


def test_minutes_are_rounded_to_the_nearest():
    # As the real screens count: ours said 5 and 11 where 33 St's said 6 and 12
    clock = make_clock(six("a", 5.6), six("b", 11.4))
    assert [r.minutes for r in clock.board(now=NOW).rows] == [6, 11]


def test_unknown_headsign():
    clock = make_clock(six("a", 3), static=FakeStatic())
    assert clock.board(now=NOW).rows[0].destination == "Unknown"


def test_express_bullets():
    assert bullet_id("6X") == "6d"
    assert bullet_id("6") == "6"
    assert bullet_id("FX") == "Fd"
    assert bullet_id("GS") == "S"


# Stops and feeds


def test_only_requested_direction_shown():
    clock = make_clock(six("down", 3, "633S"), six("up", 4, "633N"), stops=["633S"])
    assert [r.destination for r in clock.board(now=NOW).rows] == ["Dest down"]


def test_parent_stop_shows_both_directions():
    clock = make_clock(six("down", 3, "633S"), six("up", 4, "633N"), stops=["633"])
    assert [r.destination for r in clock.board(now=NOW).rows] == ["Dest down", "Dest up"]


def test_stop_ids_match_exactly_not_by_prefix():
    clock = make_clock(six("other", 3, "634S"), six("mine", 4, "633S"), stops=["633S"])
    assert [r.destination for r in clock.board(now=NOW).rows] == ["Dest mine"]


def test_scheduled_feeds_only():
    # Union Sq: 4/5/6 in the main feed, N/Q/R/W in the NQRW feed, L in the L feed
    static = FakeStatic(stop_routes={"635": ["4", "5", "6"], "R20": ["N", "Q", "R", "W"], "L03": ["L"]},
                        headsigns={"q": "Coney Island", "six": "Brooklyn Bridge"})
    feeds = {
        url("6"): feed(trip("six", "6", [("635S", 2)])),
        url("Q"): feed(trip("q", "Q", [("R20S", 5)])),
        url("L"): feed(),
    }
    clock = make_clock(static=static, feeds=feeds, stops=["635S", "R20S"], fetch_all_feeds=False, show_alerts=False)
    assert sorted(clock.fetched) == sorted([url("6"), url("Q")])
    assert [r.route for r in clock.board(now=NOW).rows] == ["6", "Q"]


# Destinations and times


def test_destination_is_last_named_stop_of_the_trip():
    # Northbound H trips end at H19, which isn't in stops.txt; Broad Channel is the real destination.
    static = FakeStatic(stop_routes={"H15": ["H"]}, headsigns={"h": "Old headsign"},
                        stop_names={"H15N": "Beach 105 St", "H04N": "Broad Channel"})
    clock = make_clock(trip("h", "H", [("H15N", 2), ("H04N", 9), ("H19N", 12)]), static=static, stops=["H15N"])
    assert clock.board(now=NOW).rows[0].destination == "Broad Channel"


def test_destination_names_a_short_terminal_as_the_screens_do():
    # As at Union Sq: N trips cut back to 86 St in Brooklyn are "86 St-Gravesend"
    static = FakeStatic(stop_routes={"R20": ["N"]}, stop_names={"R20S": "14 St-Union Sq", "N10S": "86 St"})
    clock = make_clock(trip("n", "N", [("R20S", 2), ("N10S", 40)]), static=static, stops=["R20S"])
    assert clock.board(now=NOW).rows[0].destination == "86 St-Gravesend"


def test_destination_falls_back_to_headsign():
    static = FakeStatic(headsigns={"a": "Brooklyn Bridge-City Hall"})
    clock = make_clock(six("a", 3), static=static)
    assert clock.board(now=NOW).rows[0].destination == "Brooklyn Bridge-City Hall"


def test_departure_only_first_stop_is_shown():
    # Trains starting at a terminal have only a departure time there.
    clock = make_clock(trip("a", "6", [("640N", 4, "departure"), ("639N", 6)]), stops=["640N"],
                       static=FakeStatic(stop_routes={"640": ["6"]}))
    assert [r.minutes for r in clock.board(now=NOW).rows] == [4]


# Headlines, as on the newer clocks


def headline_of(route, here, stops, label="", boroughs=None):
    """(headline, detail) for a train at stop `here` with the stops it has left, ending at its terminal."""
    names = {stop: f"{stop} name" for stop in stops}
    static = FakeStatic(stop_routes={stop[:-1]: [route] for stop in [here] + stops}, stop_names=names,
                        direction_labels={here[:-1]: {here[-1]: label}} if label else None, stop_boroughs=boroughs)
    clock = make_clock(trip("t", route, [(here, 3)] + [(stop, 5 + i) for i, stop in enumerate(stops)]),
                       static=static, stops=[here])
    row = clock.board(now=NOW).rows[0]
    return row.headline, row.detail


BOROUGHS = {"M1": "M", "M2": "M", "B1": "Bk", "B2": "Bk", "Q1": "Q", "Q2": "Q", "X1": "Bx"}


def test_headline_within_manhattan_is_the_direction():
    assert headline_of("W", "M1S", ["M2S"], "Downtown & Brooklyn", BOROUGHS) == ("Downtown", "M2S name")


def test_headline_leaving_manhattan_adds_the_next_borough():
    assert headline_of("A", "M1S", ["M2S", "B1S", "Q1S"], "Downtown & Brooklyn", BOROUGHS) == (
        "Downtown & Brooklyn", "Q1S name")
    assert headline_of("4", "M1N", ["X1N"], "Uptown & The Bronx", BOROUGHS) == ("Uptown & The Bronx", "X1N name")


def test_group_heading_is_uptown_or_downtown_alone():
    from subway_clock.core.clock import group_heading
    assert group_heading("Downtown & Brooklyn") == "Downtown"
    assert group_heading("Uptown & The Bronx") == "Uptown"
    assert group_heading("The Bronx") == "The Bronx"
    assert group_heading("Manhattan & Brooklyn") == "Manhattan & Brooklyn"


def test_headline_heading_into_manhattan():
    assert headline_of("W", "Q1S", ["Q2S", "M1S"], "Manhattan", BOROUGHS) == ("Manhattan", "M1S name")
    assert headline_of("N", "Q1S", ["M1S", "B1S"], "Manhattan", BOROUGHS) == ("Manhattan & Brooklyn", "B1S name")


def test_headline_elsewhere_is_the_terminal_over_its_borough():
    assert headline_of("C", "B1S", ["B2S"], "Euclid - Lefferts", BOROUGHS) == ("B2S name", "Brooklyn")
    assert headline_of("A", "B1S", ["B2S", "Q1S"], "Euclid - Lefferts", BOROUGHS) == ("Q1S name", "Queens")
    assert headline_of("L", "M1S", ["B1S"], "Brooklyn", BOROUGHS) == ("B1S name", "Brooklyn")


def test_headline_without_boroughs_is_the_platform_label():
    assert headline_of("6", "M1S", ["M2S"], "Downtown") == ("Downtown", "M2S name")
    assert headline_of("6", "M1S", ["M2S"]) == ("M2S name", "")


def test_headline_at_the_last_stop_is_the_platform_label():
    assert headline_of("6", "M1S", [], "Downtown", BOROUGHS) == ("Downtown", "Unknown")


# The newer clocks stop rotating once every route has been shown


def test_new_style_stops_after_the_last_new_route():
    routes = ["W", "N", "R", "W", "R"]
    clock = make_clock(*[trip(str(i), r, [("R20S", i * 3 + 3)]) for i, r in enumerate(routes)],
                       static=FakeStatic(stop_routes={"R20": ["N", "R", "W"]}), stops=["R20S"], style="new")
    states = [shown(clock)]
    for _ in range(3):
        clock.rotate(now=NOW)
        states.append(shown(clock))
    assert states == [[1, 2], [1, 3], [1, 2], [1, 3]]


def test_new_style_with_one_route_still_fills_the_lines():
    clock = make_clock(*[six(str(i), i * 3 + 3) for i in range(5)], style="new")
    assert not clock.rotate(now=NOW)
    assert shown(clock) == [1, 2]


def test_classic_style_rotates_through_max_trains_whatever_the_routes():
    clock = make_clock(*[six(str(i), i * 3 + 3) for i in range(5)])
    states = []
    for _ in range(4):
        clock.rotate(now=NOW)
        states.append(shown(clock))
    assert states == [[1, 3], [1, 4], [1, 5], [1, 2]]


def test_rotation_setting_overrides_the_style():
    def states(**settings):
        clock = make_clock(six("a", 2), trip("b", "6X", [("633S", 3)]), six("c", 4), six("d", 5), **settings)
        return [shown(clock)] + [clock.rotate(now=NOW) and shown(clock) for _ in range(3)]

    assert states(rotation="unique") == [[1, 2], False, False, False]
    assert states(style="new", rotation="all") == [[1, 2], [1, 3], [1, 4], [1, 2]]
    assert states(style="new") == states(rotation="unique")
    assert states() == states(style="new", rotation="all")
    with pytest.raises(ValueError):
        Settings(rotation="sometimes")


# Grouped boards, for screens with room for a list


def both_ways(*minutes_and_stops, **settings):
    static = FakeStatic(direction_labels={"633": {"N": "Uptown", "S": "Downtown"}})
    trips = [six(f"{stop}{minutes}", minutes, stop) for minutes, stop in minutes_and_stops]
    clock = make_clock(*trips, static=static, stops=["633"], **settings)
    clock.grouped = True
    return clock


def test_grouped_board_splits_the_lines_between_directions():
    clock = both_ways((1, "633S"), (2, "633S"), (3, "633N"), (4, "633S"), (5, "633N"), (6, "633N"), max_trains=2)
    clock.lines = 4
    board = clock.board(now=NOW)
    assert [(g.heading, [(r.number, r.minutes) for r in g.rows]) for g in board.groups] == [
        ("Downtown", [(1, 1), (2, 2)]), ("Uptown", [(1, 3), (2, 5)])]
    assert board.rows == board.groups[0].rows + board.groups[1].rows
    assert not clock.rotate(now=NOW)


def test_grouped_board_gives_spare_lines_to_the_first_direction():
    clock = both_ways((1, "633N"), (2, "633S"), (3, "633N"), (4, "633S"), (5, "633N"), (6, "633S"))
    clock.lines = 5
    assert [(g.heading, len(g.rows)) for g in clock.board(now=NOW).groups] == [("Uptown", 3), ("Downtown", 2)]


def test_grouped_board_with_one_direction_is_a_plain_list():
    clock = both_ways((1, "633S"), (2, "633S"), (3, "633S"), (4, "633S"), max_trains=2)
    clock.lines = 3
    board = clock.board(now=NOW)
    assert board.groups == ()
    assert [r.number for r in board.rows] == [1, 2, 3]


def test_grouped_board_never_replaces_a_line_with_an_alert():
    clock = alert_clock(alert("a", "[6] delays", ("6", "", None)), trips=[six("a", 2), six("b", 4)], style="new")
    clock.grouped = True
    board = clock.board(now=NOW)
    assert (len(board.rows), board.message, texts(board.messages)) == (2, "", ("[6] delays",))
    assert not clock.rotate(now=NOW)


# Alerts


def alert_clock(*alerts, trips=(), **settings):
    settings.setdefault("stops", ["633S"])
    return make_clock(*trips, feeds={ALERTS_URL: alerts_feed(*alerts), url("6"): feed(*trips)}, **settings)


def texts(messages):
    return tuple(m.text for m in messages)


def test_alert_for_a_route_at_the_stop():
    clock = alert_clock(alert("a", "[6] delays", ("6", "", None)), alert("b", "[A] delays", ("A", "", None)))
    assert texts(clock.board(now=NOW).messages) == ("[6] delays",)


def test_alert_for_a_stop_only_in_the_direction_shown():
    alerts = [alert("a", "Uptown [6] skips 28 St", ("6", "633", 0)),
              alert("b", "Downtown [6] skips 28 St", ("6", "633", 1)),
              alert("c", "[6] skips 23 St", ("6", "634", None))]
    assert texts(alert_clock(*alerts).messages(NOW)) == ("Downtown [6] skips 28 St",)
    assert texts(alert_clock(*alerts, stops=["633"]).messages(NOW)) == ("Uptown [6] skips 28 St", "Downtown [6] skips 28 St")


def test_alert_only_while_active():
    clock = alert_clock(alert("a", "Later", ("6", "", None), periods=[(NOW + 600, NOW + 1200)]),
                        alert("b", "Open ended", ("6", "", None), periods=[(NOW - 60, 0)]))
    assert texts(clock.messages(NOW)) == ("Open ended",)
    assert texts(clock.messages(NOW + 900)) == ("Later", "Open ended")
    assert texts(clock.messages(NOW + 1200)) == ("Open ended",)


def test_upcoming_alerts_start_within_a_day_soonest_first():
    hour = 3600
    clock = alert_clock(alert("a", "Tomorrow afternoon", ("6", "", None), periods=[(NOW + 16 * hour, NOW + 19 * hour)]),
                        alert("b", "Tomorrow morning", ("6", "", None), periods=[(NOW + 12 * hour, NOW + 18 * hour)]),
                        alert("c", "In four days", ("6", "", None), periods=[(NOW + 96 * hour, NOW + 99 * hour)]),
                        alert("d", "Now", ("6", "", None), periods=[(NOW - 60, NOW + hour)]),
                        alert("e", "[A] tomorrow", ("A", "", None), periods=[(NOW + 12 * hour, NOW + 13 * hour)]))
    board = clock.board(now=NOW)
    assert texts(board.upcoming) == ("Tomorrow morning", "Tomorrow afternoon")
    assert texts(board.messages) == ("Now",)
    assert texts(clock.board(now=NOW + 73 * hour).upcoming) == ("In four days",)
    assert alert_clock(alert("b", "Tomorrow", ("6", "", None), periods=[(NOW + hour, NOW + 2 * hour)]),
                       show_alerts=False).board(now=NOW).upcoming == ()


def test_planned_work_in_effect_says_when():
    # As at Union Sq: "Dec 8, Tuesday, 9:45 AM to 3:00 PM" under "Part Suspended"
    clock = alert_clock(alert("lmm:planned_work:1", "No [6] at 28 St", ("6", "", None), period="Dec 8, 9:45 AM to 3:00 PM"),
                        alert("lmm:alert:2", "[6] delays", ("6", "", None), period="Dec 8"))
    assert [(m.text, m.period) for m in clock.messages(NOW)] == [("[6] delays", ""),
                                                                  ("No [6] at 28 St", "Dec 8, 9:45 AM to 3:00 PM")]


def test_line_alerts_adds_the_alerts_listed_for_the_station():
    # As at 125 St: Bronx stops skipped, listed for 125 St, which the alert doesn't name
    skips = alert("a", "Manhattan-bound [6] skips Buhre Av", ("6", "601", 1), listed=[("6", "633", 1)])
    elsewhere = alert("b", "[6] skips 23 St", ("6", "634", None), listed=[("6", "635", 1)])
    uptown = alert("c", "Uptown [6] skips Buhre Av", ("6", "601", 0), listed=[("6", "633", 0)])
    assert texts(alert_clock(skips, elsewhere, uptown).messages(NOW)) == ()
    assert texts(alert_clock(skips, elsewhere, uptown, line_alerts=True).messages(NOW)) == (
        "Manhattan-bound [6] skips Buhre Av",)


def test_alerts_happening_now_come_before_planned_work_and_repeats_are_dropped():
    clock = alert_clock(alert("lmm:planned_work:1", "Planned", ("6", "", None)),
                        alert("lmm:alert:2:26", "Delays", ("6", "", None)),
                        alert("lmm:alert:2:29", "Delays", ("6X", "", None)))
    assert [(m.text, m.planned) for m in clock.messages(NOW)] == [("Delays", False), ("Planned", True)]


def test_alert_for_a_rerouted_train_on_the_board():
    clock = alert_clock(alert("a", "[2] runs local", ("2", "", None)), trips=[trip("two", "2", [("633S", 4)])])
    assert texts(clock.messages(NOW)) == ("[2] runs local",)


def test_alert_title_and_age_come_from_the_mta_extension():
    clock = alert_clock(alert("a", "[6] delays", ("6", "", None), kind="Delays", updated=NOW - 15 * 60 - 30),
                        alert("b", "[6] runs local", ("6", "", None), kind="Planned - Express to Local", updated=NOW + 60),
                        alert("c", "[6] something", ("6", "", None)))
    assert [(m.title, m.updated_minutes) for m in clock.messages(NOW)] == [
        ("Delays", 15), ("Express to Local", 0), ("", None)]
    assert clock.messages(NOW + 120)[0].updated_minutes == 17


def test_route_alert_for_trains_headed_the_other_way_is_left_out():
    alerts = [alert("a", "Uptown [6] trains are delayed", ("6", "", None)),
              alert("b", "Southbound [6] trains are delayed", ("6", "", None)),
              alert("c", "Uptown and downtown [6] trains are delayed", ("6", "", None)),
              alert("d", "[6] trains are delayed in both directions. Uptown trains skip 23 St", ("6", "", None)),
              alert("e", "All [6] trains board from the uptown platform", ("6", "", None))]
    assert ids(alert_clock(*alerts)) == "bcde"
    assert ids(alert_clock(*alerts, stops=["633N"])) == "acde"
    assert ids(alert_clock(*alerts, stops=["633"])) == "abcde"


def test_route_alert_bound_for_a_place_goes_by_direction_labels_and_terminals():
    static = FakeStatic(headsigns={"000100_6..N01R": "Pelham Bay Park", "000200_6..S01R": "Brooklyn Bridge-City Hall"},
                        direction_labels={"633": {"N": "Uptown & The Bronx", "S": "Downtown & Brooklyn"}})
    alerts = [alert("a", "Pelham Bay Park-bound [6] trains are delayed", ("6", "", None)),
              alert("b", "No Brooklyn Bridge-bound [6] trains", ("6", "", None)),
              alert("c", "Bronx-bound [6X] trains are delayed", ("6X", "", None)),
              alert("d", "Queens-bound [6] trains are delayed", ("6", "", None)),  # Nowhere the 6 goes
              alert("e", "In Manhattan, all [6] trains board from the Bronx-bound platform", ("6", "", None)),
              alert("f", "Bronx-bound [6] trains skip 28 St, Brooklyn-bound trains run express", ("6", "", None))]
    assert ids(alert_clock(*alerts, static=static)) == "bdef"
    assert ids(alert_clock(*alerts, static=static, stops=["633N"])) == "acdef"


def ids(clock):
    """The first letters of the clock's messages, which the tests above begin with their alerts' IDs."""
    by_text = {a.text: a.id for a in clock.alerts}
    return "".join(by_text[m.text] for m in clock.messages(NOW))


def test_no_service_alert_only_while_none_of_its_trains_are_coming():
    skipped = alert("a", "Downtown [6] skips 28 St", ("6", "633", 1), kind="Planned - Stops Skipped")
    suspended = alert("b", "No [6] between 125 St and Brooklyn Bridge", ("6", "", None), kind="Part Suspended")
    delays = alert("c", "[6] delays", ("6", "", None), kind="Delays")

    def no_service(*trips):
        return [m.no_service for m in alert_clock(skipped, suspended, delays, trips=trips).messages(NOW)]

    assert no_service() == [True, True, False]
    assert no_service(trip("two", "2", [("633S", 4)])) == [True, True, False]  # Rerouted here, but still no 6
    assert no_service(six("a", 4)) == [False, False, False]
    assert no_service(trip("express", "6X", [("633S", 4)])) == [False, False, False]


def test_no_service_alerts_come_first():
    clock = alert_clock(alert("lmm:alert:1:26", "[6] delays", ("6", "", None), kind="Delays"),
                        alert("lmm:planned_work:2", "No [6] here", ("6", "633", None), kind="Planned - Suspended"))
    assert [(m.text, m.no_service) for m in clock.messages(NOW)] == [("No [6] here", True), ("[6] delays", False)]


def test_no_service_needs_fresh_train_times():
    clock = alert_clock(alert("a", "No [6] here", ("6", "633", None), kind="Suspended"))
    clock.fetch_feed = fail_all(clock.fetch_feed)
    clock.refresh(now=NOW + 120)
    assert [m.no_service for m in clock.messages(NOW + 120)] == [False]


def fail_all(fetch):
    def fetch_feed(feed_url):
        raise requests.ConnectionError("down")
    return fetch_feed


def test_alert_routes_are_those_it_is_about_here_in_its_order():
    clock = alert_clock(alert("a", "[A][6X][6] delays", ("A", "", None), ("6X", "", None), ("6", "", None), ("6", "", None)))
    assert [(r.route, r.bullet) for r in clock.messages(NOW)[0].routes] == [("6X", "6d"), ("6", "6")]


NO_SIX = alert("a", "No [6] here", ("6", "633", None), kind="Suspended")
SIX_DELAYS = alert("b", "[6] delays", ("6", "", None), kind="Delays")


def test_no_service_alert_takes_over_the_new_style_when_no_trains_are_coming():
    clock = alert_clock(NO_SIX, SIX_DELAYS, style="new")
    board = clock.board(now=NOW)
    assert (board.rows, board.message, board.takeover) == ((), "No [6] here", True)
    for _ in range(3):  # Only the no-service alert, however often it rotates
        clock.rotate(now=NOW)
        assert clock.board(now=NOW).message == "No [6] here"


def test_takeover_fits_one_line():
    clock = alert_clock(NO_SIX, style="new")
    clock.lines = 1
    assert clock.board(now=NOW).takeover


def test_no_takeover_while_any_train_is_coming():
    clock = alert_clock(NO_SIX, trips=[trip("two", "2", [("633S", 4)])], style="new")
    board = clock.board(now=NOW)
    assert (len(board.rows), board.takeover, board.messages[0].no_service) == (1, False, True)


def test_no_takeover_without_a_no_service_alert():
    board = alert_clock(SIX_DELAYS, style="new").board(now=NOW)
    assert (board.message, board.takeover) == ("[6] delays", False)


def test_no_takeover_in_the_classic_style():
    assert not alert_clock(NO_SIX).board(now=NOW).takeover


def test_grouped_board_is_taken_over_by_the_first_no_service_alert():
    other = alert("c", "No [6X] here either", ("6X", "633", None), kind="Suspended")
    clock = alert_clock(SIX_DELAYS, NO_SIX, other, style="new")
    clock.grouped = True
    assert not clock.rotate(now=NOW)
    board = clock.board(now=NOW)
    assert (board.message, board.takeover) == ("No [6] here", True)


def test_show_alerts_off():
    clock = alert_clock(alert("a", "[6] delays", ("6", "", None)), show_alerts=False)
    assert ALERTS_URL not in clock.fetched
    assert texts(clock.board(now=NOW).messages) == ()


def test_alerts_fetched_every_two_minutes_and_kept_if_fetching_fails():
    clock = alert_clock(alert("a", "[6] delays", ("6", "", None)))
    clock.refresh(now=NOW + 60)
    assert clock.fetched.count(ALERTS_URL) == 1
    clock.fetch_feed = fail_alerts(clock.fetch_feed)
    clock.refresh(now=NOW + 120)
    assert texts(clock.messages(NOW + 120)) == ("[6] delays",)
    assert not clock.stale(NOW + 120)


def fail_alerts(fetch):
    def fetch_feed(feed_url):
        if feed_url == ALERTS_URL:
            raise requests.ConnectionError("down")
        return fetch(feed_url)
    return fetch_feed


def test_new_style_shows_alerts_in_place_of_the_last_line():
    trips = [six("a", 2), six("b", 4), trip("c", "6X", [("633S", 6)])]
    clock = alert_clock(alert("a", "[6] delays", ("6", "", None)), trips=trips, style="new")
    states = []
    for _ in range(5):
        board = clock.board(now=NOW)
        states.append(([r.number for r in board.rows], board.message))
        assert clock.rotate(now=NOW)
    assert states == [([1, 2], ""), ([1, 3], ""), ([1], "[6] delays"), ([1], "[6] delays"), ([1, 2], "")]


def test_new_style_keeps_an_arriving_train_on_the_last_line():
    trips = [six("a", 0), six("b", 0.5), six("c", 5)]
    clock = alert_clock(alert("a", "[6] delays", ("6", "", None)), trips=trips, style="new")
    assert not clock.rotate(now=NOW)
    assert clock.board(now=NOW).message == ""


def test_classic_style_never_replaces_the_last_line():
    trips = [six(str(i), i * 2 + 2) for i in range(2)]
    clock = alert_clock(alert("a", "[6] delays", ("6", "", None)), trips=trips)
    assert not clock.rotate(now=NOW)
    board = clock.board(now=NOW)
    assert (len(board.rows), board.message, texts(board.messages)) == (2, "", ("[6] delays",))


# Settings


def test_settings_defaults_when_file_missing(tmp_path):
    assert Settings.load(tmp_path / "missing.json") == Settings()


def test_settings_round_trip_and_unknown_keys_ignored(tmp_path):
    path = tmp_path / "settings.json"
    Settings(stops=["R20N"], style="new").save(path)
    values = json.loads(path.read_text())
    values["future_setting"] = True
    path.write_text(json.dumps(values))
    assert Settings.load(path) == Settings(stops=["R20N"], style="new")


def test_settings_single_stop_id_still_loads(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"stop_id": "R20N"}))
    assert Settings.load(path).stops == ["R20N"]


@pytest.mark.parametrize("theme, style", [("light", "classic"), ("dark", "new")])
def test_settings_old_themes_load_as_styles(tmp_path, theme, style):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"theme": theme}))
    assert Settings.load(path).style == style


def test_settings_rejects_unknown_style():
    with pytest.raises(ValueError):
        Settings(style="neon")


# Network failures


def union_sq_clock(feeds):
    """A clock for Union Sq (6 and Q feeds) whose fetches return or raise from feeds[url]."""
    static = FakeStatic(stop_routes={"635": ["6"], "R20": ["Q"]})
    responses = dict(feeds)

    def fetch(feed_url):
        response = responses.get(feed_url, feed())
        if isinstance(response, Exception):
            raise response
        return response

    clock = Clock(Settings(stops=["635S", "R20S"]), static, fetch_feed=fetch)
    return clock, responses


def test_failed_feed_keeps_its_last_good_data():
    clock, responses = union_sq_clock({url("6"): feed(trip("six", "6", [("635S", 4)])),
                                       url("Q"): feed(trip("q", "Q", [("R20S", 6)]))})
    clock.refresh(now=NOW)
    responses[url("Q")] = requests.ConnectionError("down")
    responses[url("6")] = feed(trip("six2", "6", [("635S", 2)]))
    clock.refresh(now=NOW + 30)
    assert [r.route for r in clock.board(now=NOW + 30).rows] == ["6", "Q"]
    assert clock.predictions(NOW)[0].trip_id == "six2"


def test_stale_after_90_seconds_of_failed_refreshes():
    clock, responses = union_sq_clock({url("6"): feed(), url("Q"): feed()})
    clock.refresh(now=NOW)
    responses[url("Q")] = requests.Timeout("slow")
    for seconds in (30, 60, 90):
        clock.refresh(now=NOW + seconds)
        assert not clock.board(now=NOW + seconds).stale
    clock.refresh(now=NOW + 120)
    assert clock.board(now=NOW + 120).stale


def test_stale_if_a_feed_never_loaded():
    clock, _ = union_sq_clock({url("6"): feed(), url("Q"): DecodeError("garbage")})
    clock.refresh(now=NOW)
    assert clock.board(now=NOW).stale


def test_static_refresh_failure_still_fetches_live_data():
    clock, _ = union_sq_clock({url("6"): feed(trip("six", "6", [("635S", 4)])), url("Q"): feed()})

    def offline():
        raise requests.ConnectionError("down")

    clock.static.refresh = offline
    clock.refresh(now=NOW)
    assert [r.route for r in clock.board(now=NOW).rows] == ["6"]


def test_fetch_doesnt_wait_for_new_static_gtfs():
    # Downloading and indexing a new copy takes seconds; the trains shouldn't wait for it.
    clock, _ = union_sq_clock({url("6"): feed(trip("six", "6", [("635S", 4)])), url("Q"): feed()})
    release = threading.Event()
    checks = []
    finished = []

    def slow():
        checks.append(1)
        release.wait(10)
        finished.append(1)

    clock.static.refresh = slow
    clock.refresh(now=NOW)
    clock.refresh(now=NOW + 10)
    assert [r.route for r in clock.board(now=NOW + 10).rows] == ["6"]
    assert len(checks) == 1 and not finished  # and one check at a time
    release.set()


def test_all_feeds_show_unscheduled_reroutes():
    # An A train sent along the F line by an incident isn't in any schedule.
    static = FakeStatic(stop_routes={"D20": ["B", "D", "F", "M"]})
    feeds = {url("F"): feed(trip("f", "F", [("D20S", 4)])),
             url("A"): feed(trip("a", "A", [("D20S", 2)]))}
    assert [r.route for r in make_clock(static=static, feeds=feeds, stops=["D20S"]).board(now=NOW).rows] == ["A", "F"]
    scheduled_only = make_clock(static=static, feeds=feeds, stops=["D20S"], fetch_all_feeds=False)
    assert [r.route for r in scheduled_only.board(now=NOW).rows] == ["F"]


def test_unrelated_feed_failure_is_not_stale():
    clock, responses = union_sq_clock({url("SI"): requests.ConnectionError("down")})
    clock.refresh(now=NOW)
    assert not clock.stale(now=NOW)
    responses[url("SI")] = requests.ConnectionError("still down")
    for seconds in (30, 60, 90, 120):
        clock.refresh(now=NOW + seconds)
    assert not clock.stale(now=NOW + 120)


# Changing the settings while running


def two_station_clock(**settings):
    """A clock at 28 St on the 6, with trains there and at 23 St on the R."""
    static = FakeStatic({"633": ["6"], "R19": ["R"]}, headsigns={"six": "Dest six", "r": "Dest r"})
    feeds = {url("6"): feed(trip("six", "6", [("633S", 4)])), url("R"): feed(trip("r", "R", [("R19S", 2)]))}
    return make_clock(static=static, feeds=feeds, stops=["633S"], **settings)


def changed(clock, **settings):
    return clock.apply_settings(dataclasses.replace(clock.settings, **settings))


def test_new_stops_clear_the_old_trains_and_need_a_fetch():
    clock = two_station_clock()
    assert changed(clock, stops=["R19S"])
    assert clock.board(now=NOW).rows == ()
    assert not clock.stale(now=NOW)  # Nothing has failed: there has been no fetch yet
    clock.refresh(now=NOW)
    assert [r.route for r in clock.board(now=NOW).rows] == ["R"]


def test_a_fetch_for_the_old_stops_is_dropped():
    clock = two_station_clock()
    late = clock.fetch(now=NOW)
    changed(clock, stops=["R19S"])
    assert not clock.apply(late, now=NOW)
    assert clock.board(now=NOW).rows == ()
    assert clock.apply(clock.fetch(now=NOW), now=NOW)


def test_the_same_stops_keep_their_trains():
    clock = two_station_clock()
    assert not changed(clock, stops=["633S"], style="new", refresh_seconds=30, rotation_seconds=8, max_trains=3)
    assert [(r.route, clock.board(now=NOW).style) for r in clock.board(now=NOW).rows] == [("6", "new")]


def test_new_settings_restart_the_rotation():
    clock = make_clock(*[six(str(i), i * 2 + 2) for i in range(5)])
    clock.rotate(now=NOW)
    clock.rotate(now=NOW)
    changed(clock, max_trains=3)
    assert shown(clock) == [1, 2]


@pytest.mark.parametrize("before, after, fetch", [
    ({"max_minutes": 30}, {"max_minutes": 45}, True),
    ({"fetch_all_feeds": True}, {"fetch_all_feeds": False}, True),
    ({"show_alerts": False}, {"show_alerts": True}, True),
    ({"show_alerts": True}, {"show_alerts": False}, False),
    ({"departed_seconds": 300}, {"departed_seconds": 30}, False),
])
def test_which_settings_need_a_fetch(before, after, fetch):
    assert changed(two_station_clock(**before), **after) == fetch


def test_alerts_turned_on_are_fetched_with_the_next_trains():
    clock = two_station_clock(show_alerts=False)
    assert ALERTS_URL not in clock.fetched
    changed(clock, show_alerts=True)
    clock.refresh(now=NOW + 10)
    assert ALERTS_URL in clock.fetched
