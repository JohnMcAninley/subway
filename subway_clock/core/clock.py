import logging
import math
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

import requests
from google.protobuf.message import DecodeError

from .board import Board, Group, Message, Route, Row, bullet_id
from .feeds import ALERTS_URL, ALL_FEED_URLS, feed_urls, fetch_feed, get_alerts, get_predictions
from .gtfs import destination, split_track, terminal
from .headline import headline

log = logging.getLogger(__name__)

# The board is marked stale once any feed it needs hasn't been fetched for this long.
STALE_SECONDS = 90

# Alerts change slowly and their feed is large, so it is fetched less often than the trains.
ALERTS_SECONDS = 120
MAX_MESSAGES = 5
# How soon an alert has to start to be upcoming: 125 St listed two starting the next
# morning, not those starting days later (docs/references.md).
UPCOMING_SECONDS = 24 * 3600

# Styles that show alerts in place of the last line, in rotation with its trains.
# Each alert stays for MESSAGE_ROTATIONS rotations, as it takes longer to read than a train.
MESSAGE_LINE_STYLES = ("new",)
MESSAGE_ROTATIONS = 2

# Styles whose real clocks stop the rotation once every route among the trains has been
# shown (settings.rotation "unique"). The others always go through max_trains ("all").
UNIQUE_ROUTE_STYLES = ("new",)


@dataclass(frozen=True)
class FetchResult:
    fetched_at: float
    feeds: dict  # feed URL -> list of Predictions, or None if fetching that feed failed
    scheduled: tuple  # URLs of the feeds for routes scheduled at the stops
    alerts: list | None = None  # Alerts, or None if they weren't fetched this time or fetching failed
    stops: frozenset = frozenset()  # the stops the predictions are for


def group_heading(label):
    """The heading over a direction's trains: its label, but "Downtown" alone for "Downtown &
    Brooklyn" (and so for "Uptown"), as at 125 St, where not every train goes on to the borough."""
    first = label.split(" & ")[0]
    return first if first in ("Uptown", "Downtown") else label


class Clock:
    """Upcoming trains for the chosen stops and the rotating last line, independent of any UI.

    The caller drives timing: every settings.refresh_seconds, run fetch() (which
    blocks on the network, so off the UI thread if there is one) and pass its
    result to apply(); every settings.rotation_seconds call rotate(); then draw
    board(). refresh() does fetch and apply in one step. To change the settings
    while running, pass the new ones to apply_settings().

    The board has `lines` lines, set by the renderer to fit its screen. Lines
    1 to lines-1 show the next trains; the last line rotates through the rest
    (and, in some styles, through the service alerts).

    A renderer with room for a list, like a portrait screen, sets `grouped`
    instead: every line shows a train, split evenly between the directions
    when there is more than one, and nothing rotates.
    """

    def __init__(self, settings, static, fetch_feed=fetch_feed):
        self.settings = settings
        self.static = static
        self.fetch_feed = fetch_feed
        self.upcoming = []  # every train within max_minutes at the last fetch, soonest first
        self._lines = 2
        self.grouped = False
        self.rotation_index = 0  # position of the last line in what it rotates through
        self.alerts = []
        self._alerts_at = None  # when the alerts were last fetched successfully
        self._feeds = {}  # feed URL -> (predictions, fetched_at) from the last successful fetch
        self._scheduled = []  # feed URLs for routes scheduled at the chosen stops
        self._static_refresh = None  # the thread checking for new static GTFS, while there is one

    def refresh(self, now=None):
        self.apply(self.fetch(now), now)

    def apply_settings(self, settings):
        """Replace the settings while running. Returns True if the trains need fetching again now.

        With different stops the old trains are dropped at once, and so is a
        fetch for the old stops that is still on its way (see apply). The
        caller restarts its own timers if refresh_seconds or rotation_seconds
        changed. data_dir is only read at startup.
        """
        old, self.settings = self.settings, settings
        self.rotation_index = 0
        if set(settings.stops) != set(old.stops):
            self.upcoming = []
            self._feeds = {}
            self._scheduled = []
            return True
        # More feeds or further ahead needs a fetch; fewer or nearer does too, to drop what
        # no longer belongs. Alerts turned on are fetched with the trains if they are due.
        return ((settings.fetch_all_feeds, settings.max_minutes) != (old.fetch_all_feeds, old.max_minutes)
                or settings.show_alerts and not old.show_alerts)

    def fetch(self, now=None):
        """Download the feeds for the chosen stops. Safe to call from a worker thread."""
        now = time.time() if now is None else now
        settings = self.settings  # apply_settings may replace them while this runs
        stops = frozenset(settings.stops)
        scheduled = feed_urls(self.static.routes_for(stops))
        urls = list(ALL_FEED_URLS if settings.fetch_all_feeds else scheduled)
        due = self._alerts_at is None or now - self._alerts_at >= ALERTS_SECONDS
        alerts_due = settings.show_alerts and due

        def fetch(url):
            try:
                return self.fetch_feed(url)
            except (requests.RequestException, DecodeError) as e:
                log.warning("Fetching %s failed: %s", url, e)
                return None

        self._refresh_static()
        # All at once: one after another, the feeds take several seconds.
        wanted = urls + [ALERTS_URL] * alerts_due
        with ThreadPoolExecutor(max_workers=len(wanted)) as pool:
            fetched = dict(zip(wanted, pool.map(fetch, wanted)))

        feeds = {url: None if fetched[url] is None else get_predictions(fetched[url], stops) for url in urls}
        alerts = get_alerts(fetched[ALERTS_URL]) if fetched.get(ALERTS_URL) is not None else None
        return FetchResult(now, feeds, tuple(scheduled), alerts, stops)

    def _refresh_static(self):
        """Check for new static GTFS on a thread of its own, to take effect from a later fetch.

        The trains don't wait for it: a new copy takes seconds to download and
        index, and the MTA publishes one about every hour.
        """
        if self._static_refresh is not None and self._static_refresh.is_alive():
            return

        def refresh():
            try:
                self.static.refresh()
            except (requests.RequestException, OSError) as e:
                log.warning("Checking for new static GTFS failed, using the cached copy: %s", e)

        self._static_refresh = threading.Thread(target=refresh, name="static-gtfs", daemon=True)
        self._static_refresh.start()

    def apply(self, result, now=None):
        """Update the upcoming trains from a fetch(). Feeds that failed keep their last good data.

        Returns False, changing nothing, if the fetch was for stops that have since been replaced.
        """
        now = time.time() if now is None else now
        if result.stops != frozenset(self.settings.stops):
            return False
        for url, preds in result.feeds.items():
            if preds is not None:
                self._feeds[url] = (preds, result.fetched_at)
        self._scheduled = list(result.scheduled)
        if result.alerts is not None:
            self.alerts = result.alerts
            self._alerts_at = result.fetched_at

        preds = [p for url in result.feeds if url in self._feeds for p in self._feeds[url][0]]
        latest = now + self.settings.max_minutes * 60
        self.upcoming = sorted([p for p in preds if p.time <= latest], key=lambda p: p.time)
        self.rotation_index = 0  # Restart rotation
        return True

    @property
    def lines(self):
        return self._lines

    @lines.setter
    def lines(self, lines):
        if lines < 1:
            raise ValueError(f"lines must be at least 1, not {lines}")
        if lines != self._lines:
            self._lines = lines
            self.rotation_index = 0

    def _waiting(self, now):
        """The upcoming trains that haven't left yet.

        A train has left settings.departed_seconds after its time, or once the next train
        on its track at the same stop is arriving, as a platform has room for one train a
        track. The feeds can go on listing a train at the station after it has gone.
        """
        trains = [p for p in self.upcoming if p.time >= now - self.settings.departed_seconds]
        arriving = {}  # (stop ID, track) -> the time of the last train arriving there
        for p in trains:
            if p.track and p.time - now < 60:
                arriving[p.stop_id, p.track] = p.time
        return [p for p in trains if not p.track or arriving.get((p.stop_id, p.track), p.time) <= p.time]

    def predictions(self, now=None):
        """The trains the board can show: max_trains, or more if there are more lines than that."""
        now = time.time() if now is None else now
        trains = self._waiting(now)[:max(self.settings.max_trains, self.lines)]
        rotation = self.settings.rotation
        if rotation == "unique" or rotation == "auto" and self.settings.style in UNIQUE_ROUTE_STYLES:
            # Stop after the last train that brings a new route, but still fill the lines.
            routes = [p.route_id for p in trains]
            last_new = max((routes.index(route) for route in routes), default=0)
            trains = trains[:max(last_new + 1, self.lines)]
        return trains

    @property
    def _fixed(self):
        """How many lines always show the same train: every line but the rotating last one."""
        return max(1, self.lines - 1)

    def stale(self, now=None):
        """True if any feed for the stops' scheduled routes hasn't been fetched successfully for a while.

        Other feeds (fetched when fetch_all_feeds is on) only matter for
        reroutes, so their failures don't mark the board stale.
        """
        now = time.time() if now is None else now
        return any(url not in self._feeds or now - self._feeds[url][1] > STALE_SECONDS for url in self._scheduled)

    def messages(self, now=None):
        """The active alerts for the stops and their routes.

        Those that leave the stops without a route's trains come first, then
        the others happening now, then planned work.
        """
        now = time.time() if now is None else now
        if not self.settings.show_alerts:
            return ()
        on_board = {p.route_id for p in self.predictions(now)}
        coming = {p.route_id.removesuffix("X") for p in self._waiting(now)}
        stale = self.stale(now)  # Then there is no telling which trains are coming
        messages = []
        for alert in self.alerts:
            routes = self._affected(alert, on_board) if alert.active(now) else ()
            if routes:
                # A suspension often names the stops at its ends too, where trains still run one way.
                no_service = (alert.no_service and not stale
                              and coming.isdisjoint(route.removesuffix("X") for route in routes))
                updated = max(0, int((now - alert.updated) // 60)) if alert.updated else None
                # Planned work says when it is in effect, as at Union Sq
                messages.append(Message(alert.text, alert.planned, alert.title, updated, no_service,
                                        tuple(Route(route, bullet_id(route)) for route in routes),
                                        alert.period_text if alert.planned else ""))
        by_text = {}  # Alerts are often repeated per route
        for message in sorted(messages, key=lambda m: (not m.no_service, m.planned)):
            by_text.setdefault(message.text, message)
        return tuple(by_text.values())[:MAX_MESSAGES]

    def upcoming_alerts(self, now=None):
        """The alerts for the stops and their routes that aren't in effect but will be within
        UPCOMING_SECONDS, soonest first, each with when it is in effect in words."""
        now = time.time() if now is None else now
        if not self.settings.show_alerts:
            return ()
        on_board = {p.route_id for p in self.predictions(now)}
        soon = []
        for alert in self.alerts:
            starts = None if alert.active(now) else alert.starts(now)
            if starts is not None and starts - now <= UPCOMING_SECONDS:
                routes = self._affected(alert, on_board)
                if routes:
                    soon.append((starts, Message(alert.text, alert.planned, alert.title,
                                                 routes=tuple(Route(route, bullet_id(route)) for route in routes),
                                                 period=alert.period_text)))
        by_text = {}  # Alerts are often repeated per route
        for _, message in sorted(soon, key=lambda pair: pair[0]):
            by_text.setdefault(message.text, message)
        return tuple(by_text.values())[:MAX_MESSAGES]

    def _affected(self, alert, on_board):
        """The routes alert is about here, in its own order: empty if it isn't about the stops at all.

        They are the routes it names at one of the stops (in a direction shown),
        or names as a whole when they serve the stops (and it isn't only about
        trains headed the other way).

        With settings.line_alerts, the stations the MTA also lists the alert for count as
        stops it names.

        on_board: the routes of the trains the board can show, which may include rerouted ones
        """
        parents = self.static.stop_parents
        # (parent stop, direction) pairs shown: one for a directional stop, both for a parent stop. Each
        # is given the routes of the platforms shown there, or None for every route if it is all there.
        shown = {}
        for stop in self.settings.stops:
            stop_id, _ = split_track(stop)
            platform = self.static.platform(stop)
            for d in "NS" if parents.get(stop_id, stop_id) == stop_id else stop_id[-1]:
                key = (parents.get(stop_id, stop_id), d)
                before = shown.get(key, set())
                shown[key] = None if before is None or not platform else before | set(platform["routes"])
        routes = set(self.static.routes_for(self.settings.stops)) | on_board
        affected = {}
        for route, stop, direction in alert.affects + (alert.listed if self.settings.line_alerts else ()):
            if stop:
                keys = [(parents.get(stop, stop), d) for d in direction or "NS"]
                if any(key in shown and (shown[key] is None or route in shown[key]) for key in keys):
                    affected[route] = True
            elif route in routes and any(d in (direction or self._headed(alert, route, parent))
                                         for parent, d in shown):
                affected[route] = True
        return tuple(affected)

    def _headed(self, alert, route, parent):
        """The directions at a parent stop, "N" and "S", of the trains a route-wide alert is about.

        Alerts for a whole route rarely give a direction, but their text often
        does: "Downtown [4] trains are running with delays". Both directions,
        unless everywhere the text says its trains are headed (see
        feeds.headings) can be told apart.
        """
        directions = set()
        for heading in alert.toward:
            found = heading if heading in ("N", "S") else self._toward(heading, route, parent)
            if not found:
                return {"N", "S"}
            directions.update(found)
        return directions or {"N", "S"}

    def _toward(self, place, route, parent):
        """The directions in which route's trains at a parent stop are headed for place; empty if unknown.

        place is from an alert's text, like "Woodlawn" or "Manhattan". It is
        looked for in the stop's direction labels ("Manhattan", "Uptown & The
        Bronx") and in the route's terminals ("Woodlawn", "Jamaica-179 St").
        """
        labels = self.static.direction_labels.get(parent, {})
        words = place.split()
        for start in range(len(words)):  # "No Jamaica" is tried whole, then as "Jamaica"
            name = re.compile(rf"(?<!\w){re.escape(' '.join(words[start:]))}(?!\w)", re.IGNORECASE)
            found = {d for d in "NS" if name.search(labels.get(d, ""))
                     or any(name.search(end) for end in self.static.terminals(route, d))}
            if found:
                return found
        return set()

    def _rotation(self, now):
        """What the last line rotates through: ("train", index) and ("message", text) entries."""
        predictions = self.predictions(now)
        count = len(predictions)
        takeover = self._takeover(now)
        if takeover:
            return [("message", m.text) for m in takeover for _ in range(MESSAGE_ROTATIONS)]
        if self.lines < 2:
            return []
        arriving = count > self._fixed and predictions[self._fixed].time - now < 60
        if count > self._fixed and (count <= self.lines or arriving):
            trains = [self._fixed]  # Nothing else to show, or it is arriving and stays put
        else:
            trains = range(self._fixed, count)
        rotation = [("train", i) for i in trains]
        if self.settings.style in MESSAGE_LINE_STYLES and not arriving:
            rotation += [("message", m.text) for m in self.messages(now) for _ in range(MESSAGE_ROTATIONS)]
        return rotation

    def _takeover(self, now):
        """The alerts to fill the screen with, in the styles that put alerts on the last line.

        They are the ones that say why no trains are coming, when none are.
        """
        if self.settings.style not in MESSAGE_LINE_STYLES or self._waiting(now):
            return ()
        return tuple(m for m in self.messages(now) if m.no_service)

    def rotate(self, now=None):
        """Advance the last line to its next train or alert. Returns False if there is nothing to rotate."""
        now = time.time() if now is None else now
        rotation = self._rotation(now)
        if self.grouped or len(rotation) < 2:
            return False
        self.rotation_index = (self.rotation_index + 1) % len(rotation)
        return True

    def board(self, now=None):
        now = time.time() if now is None else now
        if self.grouped:
            return self._grouped_board(now)

        # The fixed lines always show the next trains.
        predictions = self.predictions(now)
        indexes = list(range(min(self._fixed, len(predictions))))

        # The last line cycles through the rest.
        message = ""
        rotation = self._rotation(now)
        if rotation:
            kind, value = rotation[self.rotation_index if self.rotation_index < len(rotation) else 0]
            if kind == "train":
                indexes.append(value)
            else:
                message = value

        rows = tuple(self._row(predictions[i], i + 1, now) for i in indexes)
        return Board(style=self.settings.style, rows=rows, stale=self.stale(now),
                     messages=self.messages(now), message=message, takeover=bool(self._takeover(now)),
                     upcoming=self.upcoming_alerts(now), **self._station())

    def _grouped_board(self, now):
        """Every line shows a train; with more than one direction, each gets an equal share of the lines."""
        waiting = self._waiting(now)
        by_direction = {}  # heading -> its trains, in order of each direction's next train
        for pred in waiting:
            by_direction.setdefault(group_heading(self.static.direction_label(pred.stop_id)), []).append(pred)
        headings = list(by_direction)[:self.lines]

        if len(headings) < 2:
            rows = tuple(self._row(pred, i + 1, now) for i, pred in enumerate(waiting[:self.lines]))
            groups = ()
        else:
            share, extra = divmod(self.lines, len(headings))  # Spare lines go to the first directions
            groups = tuple(
                Group(heading, tuple(self._row(pred, i + 1, now) for i, pred in
                                     enumerate(by_direction[heading][:share + (g < extra)])))
                for g, heading in enumerate(headings))
            rows = tuple(row for group in groups for row in group.rows)
        takeover = self._takeover(now)  # Nothing rotates, so the first of them
        return Board(style=self.settings.style, rows=rows, stale=self.stale(now), messages=self.messages(now),
                     message=takeover[0].text if takeover else "", takeover=bool(takeover), groups=groups,
                     upcoming=self.upcoming_alerts(now), **self._station())

    def _station(self):
        """The Board's station, direction and routes: where the chosen stops are and what stops there."""
        static = self.static
        stops = self.settings.stops
        stop_ids = [split_track(stop)[0] for stop in stops]
        names = dict.fromkeys(static.stop_names[stop] for stop in stop_ids if stop in static.stop_names)
        # A parent stop is both directions, so there is no one label for it.
        directional = all(static.stop_parents.get(stop, stop) != stop for stop in stop_ids)
        labels = {static.direction_label(stop) for stop in stops} if directional else set()
        # Stop by stop, as the bullets on an entrance's sign are grouped by line
        routes = dict.fromkeys(route for stop in stops for route in static.routes_for([stop]))
        return {"station": " / ".join(names), "direction": labels.pop() if len(labels) == 1 else "",
                "routes": tuple(Route(route, bullet_id(route)) for route in routes)}

    def _row(self, pred, number, now):
        seconds = pred.time - now
        static = self.static
        name = destination(static.stop_names, static.headsigns, pred.trip_stops, pred.trip_id)
        label = static.direction_label(pred.stop_id)

        # Boroughs of the stops after this one, up to where the trip ends for riders
        last = terminal(static.stop_names, pred.trip_stops)
        stops = pred.trip_stops[:pred.trip_stops.index(last) + 1] if last else ()
        ahead = [static.borough(s) for s in stops[stops.index(pred.stop_id) + 1:]] if pred.stop_id in stops else []
        # Without the terminal's borough there is nothing to say; other gaps (unnamed stops) don't matter.
        ahead = [b for b in ahead if b] if ahead and ahead[-1] else []
        head, detail = headline(label, static.borough(pred.stop_id), ahead, name)
        return Row(
            number=number,
            route=pred.route_id,
            bullet=bullet_id(pred.route_id),
            destination=name,
            direction=label,
            headline=head,
            detail=detail,
            # To the nearest minute, as the real screens count (docs/references.md), so a
            # train is "arriving" at 0 for its last 30 seconds
            minutes=max(0, math.floor(seconds / 60.0 + 0.5)),
            arriving=seconds < 30,
        )
