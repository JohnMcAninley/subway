from google.transit import gtfs_realtime_pb2

from subway_clock.core.clock import Clock
from subway_clock.core.feeds import ROUTE_FEEDS
from subway_clock.core.gtfs import StaticTables
from subway_clock.core.settings import Settings

NOW = 1_000_000.0


def trip(trip_id, route_id, stop_times):
    """A trip update; stop_times is [(stop_id, minutes from NOW), ...].

    Add "departure" to a stop time, as in (stop_id, minutes, "departure"), for a
    stop with only a departure time, like a trip's first stop. Add "track 1" for
    the track the train is on there, and "scheduled 1" for the one it is
    scheduled to use, as the MTA's extension gives them.
    """
    return (trip_id, route_id, stop_times)


def feed(*trips):
    message = gtfs_realtime_pb2.FeedMessage()
    message.header.gtfs_realtime_version = "1.0"
    message.header.timestamp = int(NOW)
    for trip_id, route_id, stop_times in trips:
        entity = message.entity.add(id=trip_id)
        entity.trip_update.trip.trip_id = trip_id
        entity.trip_update.trip.route_id = route_id
        for stop_id, minutes, *kind in stop_times:
            update = entity.trip_update.stop_time_update.add(stop_id=stop_id)
            event = update.departure if "departure" in kind else update.arrival
            event.time = int(NOW + minutes * 60)
            tracks = dict(k.split() for k in kind if " " in k)
            if tracks:
                update.MergeFromString(nyct_stop_time(tracks.get("scheduled", ""), tracks.get("track", "")))
    return message


def alert(alert_id, text, *affects, periods=(), kind="", updated=0, listed=(), period=""):
    """An alert; affects is (route_id, stop_id, direction_id or None), ...; periods is [(start, end), ...].

    kind and updated are the MTA's own alert type and when it last changed the alert; listed is
    the stations it also lists the alert for, (route_id, stop_id, direction_id), ...; period is
    when it is in effect, in words.
    """
    return (alert_id, text, affects, periods, kind, updated, listed, period)


def varint(value):
    """value in protobuf's variable-length encoding."""
    encoded = bytearray()
    while value > 0x7F:
        encoded.append(value & 0x7F | 0x80)
        value >>= 7
    return bytes(encoded) + bytes([value])


def mercury_alert(kind, updated, listed=(), period=""):
    """The MTA's extension to an alert, as it is in the feed: field 1001, a message with these among its fields."""
    kind = kind.encode()
    fields = varint(2 << 3) + varint(int(updated)) + varint(3 << 3 | 2) + varint(len(kind)) + kind
    for route_id, stop_id, direction_id in listed:
        selector = gtfs_realtime_pb2.EntitySelector(agency_id="MTASBWY", route_id=route_id, stop_id=stop_id)
        if direction_id is not None:
            selector.direction_id = direction_id
        data = selector.SerializeToString()
        fields += varint(10 << 3 | 2) + varint(len(data)) + data
    if period:
        translated = gtfs_realtime_pb2.TranslatedString()
        translated.translation.add(language="en", text=period)
        data = translated.SerializeToString()
        fields += varint(8 << 3 | 2) + varint(len(data)) + data
    return varint(1001 << 3 | 2) + varint(len(fields)) + fields


def nyct_stop_time(scheduled, actual):
    """The MTA's extension to a stop time, as it is in the feed: field 1001, a message with the two tracks."""
    fields = b""
    for number, track in ((1, scheduled), (2, actual)):
        if track:
            fields += varint(number << 3 | 2) + varint(len(track)) + track.encode()
    return varint(1001 << 3 | 2) + varint(len(fields)) + fields


def alerts_feed(*alerts):
    message = feed()
    for alert_id, text, affects, periods, kind, updated, listed, period in alerts:
        entity = message.entity.add(id=alert_id)
        if kind or updated or listed or period:
            entity.alert.MergeFromString(mercury_alert(kind, updated, listed, period))
        entity.alert.header_text.translation.add(language="en", text=text)
        entity.alert.header_text.translation.add(language="en-html", text=f"<p>{text}</p>")
        for route_id, stop_id, direction_id in affects:
            selector = entity.alert.informed_entity.add(agency_id="MTASBWY", route_id=route_id)
            if stop_id:
                selector.stop_id = stop_id
            if direction_id is not None:
                selector.direction_id = direction_id
        for start, end in periods:
            period = entity.alert.active_period.add(start=int(start))
            if end:
                period.end = int(end)
    return message


def FakeStatic(stop_routes=None, headsigns=None, stop_names=None, direction_labels=None, stop_boroughs=None):
    """StaticTables for parent stops in stop_routes and their N/S platforms."""
    stop_routes = stop_routes or {"633": ["6", "6X"]}
    parents = {stop + direction: stop for stop in stop_routes for direction in ("", "N", "S")}
    return StaticTables(stop_names or {}, parents, stop_routes, headsigns or {}, direction_labels, stop_boroughs)


def make_clock(*trips, static=None, feeds=None, **settings):
    """A Clock refreshed at NOW.

    Each trip is served by its route's feed, unless feeds maps URL -> FeedMessage
    (feeds left out are empty).
    """
    static = static or FakeStatic(headsigns={t[0]: f"Dest {t[0]}" for t in trips})
    fetched = []

    def fetch(feed_url):
        fetched.append(feed_url)
        if feeds is not None:
            return feeds.get(feed_url, feed())
        return feed(*[t for t in trips if url(t[1]) == feed_url])

    clock = Clock(Settings(**settings), static, fetch_feed=fetch)
    clock.refresh(now=NOW)
    clock.fetched = fetched
    return clock


def url(route):
    return ROUTE_FEEDS[route]
