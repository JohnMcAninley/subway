# NYC Subway Countdown Clock

A recreation of the MTA platform countdown clocks, driven by the MTA's live
GTFS-realtime feeds.

It draws three of the MTA's clocks, for any station or group of stations:

| `classic` | `new` |
|---|---|
| ![The classic style: two numbered lines and a time strip](docs/images/classic.png) | ![The new style: a card for each train](docs/images/new.png) |
| **`led`** | **`new`, on a portrait screen** |
| ![The LED style: green dot-matrix text](docs/images/led.png) | <img src="docs/images/new-portrait.png" alt="The new style in portrait: trains above service alerts" width="300"> |

It runs on a PC today, in a window of its own or [in a browser](#in-a-browser).
The aim is a small screen driven by a Raspberry Pi; see the
[roadmap](docs/roadmap.md) for what is left.

## Quick start

Requires Python 3.10+ and git.

```sh
git clone https://github.com/JohnMcAninley/subway.git
cd subway
python -m venv venv
# Windows: venv\Scripts\activate    macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python -m subway_clock --dev
```

A window opens straight away. The first run downloads the MTA's schedules
into `data/` and indexes them, which can take a minute; the window shows how
far along that is, and "No connection" if they can't be fetched, trying again
every 15 seconds. After that it shows downtown 6 trains at 28 St. Press S to switch styles, 1-5 to try
screen shapes, and Esc to quit.

To show your own station, make a `settings.json` in the directory you run
from, with your station's stop IDs. `python scripts/find_station.py union sq`
lists them for each line and direction:

```json
{
    "stops": ["635S", "R20S", "L03S"],
    "style": "new"
}
```

That is Union Sq, downtown: the 4/5/6, the N/Q/R/W and the L. See
[Settings](#settings) for the rest. No API key or account is needed.

## Run

```sh
python -m subway_clock [--settings settings.json] [--dev | --fullscreen | --size 1920x600 | --width 1920]
```

The schedules in `data/` are refreshed automatically when the MTA publishes a
new version, in the background while the clock runs. Each start shows "Loading
train times" for the second or two until the first trains are in.

By default the window is frameless at the top left of the screen, the screen's
width at a 3.2:1 ratio. `--fullscreen` is for the device. Press Esc to quit,
or Enter (or M), or click the clock, for the [settings menu](#settings).

`--dev` opens a normal, resizable window for working on the display:

- The QML in `subway_clock/ui/qml/` reloads whenever a file there is saved.
- Keys 1-5 resize the window to preview screen shapes: 3.2:1, 4:1, 16:9, 9:16 (like the
  screens in station entrances), and 1:3.
- S switches between the styles.

### In a browser

```sh
python -m subway_clock.web [--settings settings.json] [--host 127.0.0.1] [--port 8000]
```

This serves the same clock as a web page, at `http://127.0.0.1:8000/` unless told otherwise:
the same three styles, loading screens, station header and settings menu, drawn with HTML and
CSS. The page fits its window, so the shape of the clock is the shape you give the browser
(F11 for the whole screen). It needs no Qt, so it also suits a computer with no screen of
its own, shown on another's browser: `--host 0.0.0.0` serves it to the whole network, where
anyone who can open the page can change the settings too.

Python still does the work: it fetches the feeds and decides what is on each line, and the page
asks it for the board about once a second. If the page loses the server it keeps what it had,
and after 15 seconds says the times may be out of date. Several pages can be open at once, of
different shapes; they share the settings (and the menu, which is open on all of them or none).

### As plain files, with the core in the page

The same page can also run the clock itself, with the core ported to JavaScript
(`subway_clock/web/static/core`), so that it needs no server of its own: put it on any static
host and open it on a phone. It is checked against the Python core by the golden cases (see
Development), and is here to be compared with the other two for a while; see
[docs/architecture.md](docs/architecture.md).

```sh
python scripts/build_site.py --schedules data   # writes build/site
python -m http.server -d build/site             # or put build/site on any static host
```

`.github/workflows/pages.yml` publishes it to GitHub Pages on every push to master and every
hour, once Pages is turned on with "GitHub Actions" as its source. This repository's copy is at
<https://johnmcaninley.github.io/subway/>. To try it without building,
the Python server serves it too, at `http://127.0.0.1:8000/standalone.html`.

Settings are kept in the browser, and can be given in the address, which the menu keeps up to
date: `?stops=635S,R20S,L03S&style=new` is a whole clock, so each clock wanted can be a
bookmark. The names are those of `settings.json`. On a phone or a touch screen, tap the clock
for the menu.

The trains come straight from the MTA, which lets a page read its feeds. The schedules don't:
a page can't read the MTA's schedule zips. So `build_site.py --schedules data` reads them in
Python (downloading them into `data/` if they have changed) and writes the tables beside the
page as `schedules.json`, under a megabyte, and less than 100 KB as most hosts send it; the
workflow does this every hour, as the MTA republishes the supplemented schedule about that
often. If GitHub stops running it (it does for a repository with no commits in 60 days), the
page goes on with the last tables published, and says in the browser's console that they are
getting old.

Without `schedules.json`, or if it can't be fetched, the page reads the zips itself, through a
CORS proxy. Give it one once per browser by adding it to the address, `?proxy=https://...` (the schedule's
address is added to the end, encoded, or put where the proxy's address says `{url}`); it is then
kept in the browser and taken out of the address, so a link passed on doesn't carry it.
`?proxy=` with nothing after it forgets it. `build_site.py --proxy` sets a default for everyone
instead, in `config.json`, which is public once hosted (the workflow's is the repository
variable `SCHEDULE_PROXY`). The Python server's own copy of the page uses the server as its
proxy, for the two schedule zips only.

Of the public proxies tried on 2026-10-14, none passed the zips on: corsproxy.io wants an API
key, and its free plan refuses zip files; allorigins, codetabs, cors.eu.org and others refused or timed
out. A proxy of your own is a few lines on Cloudflare Workers' free plan, for example:

```js
export default {
    async fetch(request) {
        const url = new URL(request.url).searchParams.get("url")
        if (!/^https:\/\/rrgtfsfeeds\.s3\.amazonaws\.com\/gtfs_(subway|supplemented)\.zip$/.test(url))
            return new Response("Not found", { status: 404 })
        const response = await fetch(url)
        const headers = new Headers(response.headers)
        headers.set("Access-Control-Allow-Origin", "*")
        return new Response(response.body, { status: response.status, headers })
    },
}
```

and then `?proxy=https://<your worker>.workers.dev/?url=`.

Through a proxy, the first start downloads both zips (about 25 MB) and reads them, which takes a
few seconds on a PC. Either way, what the page has is kept in the browser, so later starts are
immediate, and every hour it looks for new tables, downloading them only when they have changed. Fetching every feed (the default) is about 430 KB every 10 seconds, which on a
phone's data plan may be worth turning off in the menu.

## Settings

The settings menu covers the usual ones: the station, the style, the station
name, alerts, what the last line shows, and whether to fetch every feed.
Changes show at once and are saved to `settings.json` (in a browser, to the
browser). It is made for a finger on the clock's own touch screen, and works
with a mouse and keys too.

Tap (or click) the clock to open it. It fills the screen: the station on the
left, and each setting with all its values beside it, so one tap chooses one.
"Done" closes it, and so does leaving it alone for a minute, as nobody stands at
a clock on a wall to close it. On an upright screen the same parts are stacked.

"Change" leads to the stations. Tap a route's bullet for its stations in order
along the line, north to south (`subway_clock/assets/lines.json`), drag the list
to scroll it, and tap a station to open it beside the list (below it, upright),
with a box to tick for each direction of each of its platforms. Tick as many as
you like, at as many stations as you like; "Yours" lists the stations that have
something ticked. The clock changes stops on leaving the stations, by "Settings",
"Done" or by itself; if nothing is ticked it keeps the stops it had.

With keys: Enter or M opens it, Up and Down move, Left and Right change the
setting selected, Enter opens a page or ticks a box, and Esc goes back a page
and closes it. Typing on the stations page searches every line by name or route
("union", "86 q", "west 4th"), and Backspace takes it back. A mouse can drag a
list, or turn it with the wheel.

For now the panel first made for arrow keys is kept beside it, to compare: the
"Old menu" button changes to it, and its "Touch menu" button back. The browser
remembers which, and `?menu=old` in the address asks for it.

Everything is in `settings.json` (or the `--settings` path), which can also be
edited by hand. Any setting left out uses its default, and the file is
optional. The file is read again whenever it is saved, so changes show up
without a restart (all but `data_dir`); if it can't be read, the clock says so
in its log and carries on as it was.

```json
{
    "stops": ["633S"],
    "style": "classic",
    "max_trains": 5,
    "max_minutes": 30,
    "rotation": "auto",
    "fetch_all_feeds": true,
    "show_alerts": true,
    "show_station": false,
    "departed_seconds": 300,
    "refresh_seconds": 10,
    "rotation_seconds": 5,
    "data_dir": "data"
}
```

- `stops`: GTFS stop IDs (the settings menu shows each direction's beside its box, and
  `python scripts/find_station.py` followed by part of a station's name lists them). What you
  list decides what kind of clock it is:
  - One direction at one stop, like the clock over a side platform: a directional ID,
    `["633S"]`.
  - Both directions, like the clock on an island platform: a parent ID, `["633"]`.
  - A whole station complex: the IDs of each of its platforms, e.g. Union Sq downtown is
    `["635S", "R20S", "L03S"]`.
  - Several stations at once, which no real clock does: the stops nearest a home or office,
    e.g. `["633S", "R18S"]` for downtown trains from either 28 St station.
  - One platform where a direction has several with the same ID, told apart by the track its
    trains use: the ID, a colon and the track. At Atlantic Av the 2 and 3 stop at side
    platforms and the 4 and 5 at an island between, so `["235S:1"]` is the southbound 2/3
    platform and `["235N:3", "235S:2"]` the 4/5 island. The tracks are the MTA's, from its
    feeds; the stations this applies to are listed by hand in
    `subway_clock/assets/platforms.json` (only Atlantic Av so far), and the menu offers their
    platforms as directions of their own. A train the feed gives no track for shows on every
    platform.
- `style`: which MTA clock to look like. `classic` is the LCD clocks with a white screen and a
  time strip; `new` is the newer clocks with a card per train, headed by its direction
  (e.g. "Downtown & Brooklyn") over the destination. In portrait it becomes the screens in station
  entrances: the time, trains under a heading for each direction, and service alerts at the bottom.
  `led` is the LED dot-matrix signs on the numbered lines: green text, an amber line for an
  arriving train, and no alerts. Terminals too long for the sign are abbreviated ("Flatbush Av-Bklyn Col").
- `max_trains`, `max_minutes`: show up to `max_trains` trains, and only those arriving within
  `max_minutes`. The board fits as many lines as the screen's shape allows (2 on a wide bar, 4 at
  16:9, up to 10 in portrait); the last line rotates through the trains that don't fit. A screen
  with more lines than `max_trains` shows more trains.
- `departed_seconds`: an arriving train stays at "0 min" until the feed stops listing it at the
  stop (the nearest thing the data has to "it has left"), or until this long after its arrival
  time if that comes first. The default of 300 just guards against a train stuck in the feed.
  Away from the station, 30 makes room for the next train sooner.
- `refresh_seconds`: how often to fetch the feeds. The MTA republishes them about every 10
  seconds.
- `rotation`: which trains the last line rotates through. `all` is every train up to
  `max_trains`, as the classic and LED clocks do. `unique` stops once every route among them has
  been shown, as the newer clocks do, so the next few trains come round more often. `auto` (the
  default) does whichever the real clocks of the chosen `style` do.
- `fetch_all_feeds`: fetch every realtime feed (about 430 KB per refresh) so rerouted trains always
  appear, including unplanned reroutes. Set to `false` to fetch only the feeds for routes
  scheduled at your stops, including the next week of planned work.
- `show_alerts`: show the MTA's service alerts for your stops and their routes. The classic style
  scrolls them along the bottom strip; the new style shows them in turn with the trains on the
  last line, and gives the screen to one that says why no trains are coming. An alert about a
  whole route's trains in one direction ("Downtown [4] trains are running with delays") is left
  off a clock for the other direction.
- `show_station`: head the screen as the sign over a station entrance does, for a clock that
  isn't in the station: the station's name, the bullets of the routes scheduled to stop at your
  stops, and the direction ("Downtown") when every stop listed is one direction and they share a
  label. Stations with different names are all named ("Jackson Hts-Roosevelt Av / 74 St-Broadway").
  The real clocks have no such thing, so each style does it in its own manner: a black strip
  across the top in `classic`, a line above the cards in `new` (in portrait, the name beside the
  time and the bullets under it), and dots in `led`. The LED sign is narrow: it abbreviates the
  name to fit the bullets beside it, gives them a second line on a screen with room for four, and
  otherwise leaves them out.
- `data_dir`: static GTFS cache. Relative paths are relative to the settings file.

## Development

```sh
pip install -r requirements-dev.txt
pytest
```

PySide6 is pinned to 6.8.2.1 to match the version Debian (and so Raspberry Pi
OS) packages.

`scripts/capture.py` draws a golden case to a PNG, in any style and size
(and with `--station`, the station header), without the live feeds, and with `--loading 42`,
`--no-connection` or `--loading-trains` what a start shows before it has trains; the pictures above were made with it.
`--keys` opens the settings menu first, with keys or taps (`enter enter browse=Q open=10`), and
`--all-stations` gives it every station in `data/` rather than the golden case's few. Qt only prints
QML warnings to the terminal with `QT_FORCE_STDERR_LOGGING=1` set.

With `--web` the picture is of the web page instead, drawn by Chrome, Chromium or Edge without a
window, so the two front ends can be compared screen for screen. Two things it can't show: the
classic style's ticker, which doesn't move there, and a window narrower than about 500 pixels,
which those browsers don't allow.

`tests/test_js_core.py` runs the JavaScript core in the same browser, without a window, on every
golden case, and checks it against the Python core on scripts of keys and taps for the settings
menu, queries for the station search and each route's stations in order; with the schedules in `data/`, also that it reads them into the
same tables. It is skipped if no browser is found. Node isn't needed.

## Layout

- `subway_clock/core/`: data and display logic, with no UI code. `Clock` produces a `Board` (the screen description) that renderers draw as-is.
- `subway_clock/ui/`: the Qt Quick front end. `display.py` runs the clock's timers and passes the
  `Board` to `qml/Main.qml`, which only draws it.
- `subway_clock/web/`: the web front end. `server.py` runs the clock's timers without Qt and serves
  the `Board` as JSON; the page in `static/` draws it, a file for each style as in `ui/qml/`,
  with the same proportions. The colours, the alerts' text and the LED lettering are not copies:
  the page is served `ui/qml/Styles.js`, `Messages.js` and `LedFont.js` themselves. `page.js`
  draws whatever core it is given: the server's (`main.js`), or the JavaScript port in
  `static/core` (`standalone.js`), a module for each of the Python core's and the menu's.
- `subway_clock/assets/`: route bullets, the Roboto font, the direction labels,
  boroughs and complexes (`stations.json`, regenerated by `scripts/update_stations.py`), and
  each route's stations in order (`lines.json`, regenerated from the schedules in `data/` by
  `scripts/update_lines.py`).
- `tests/`: run with `pytest`. `tests/golden/` holds golden cases (captured live feeds and the
  boards they must produce), which double as the spec for other implementations of the core; see
  [tests/golden/README.md](tests/golden/README.md).

## Design

[docs/references.md](docs/references.md) records how the real clocks look and behave, and where
each fact comes from. [tests/golden/README.md](tests/golden/README.md) is the spec for which
trains the board shows and when.

## Data sources

- Realtime: `https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/nyct%2Fgtfs*` (no API key required)
- Alerts: `https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/camsys%2Fsubway-alerts`
- Static: `https://rrgtfsfeeds.s3.amazonaws.com/gtfs_subway.zip` and `gtfs_supplemented.zip`
- Direction labels: the MTA's station list, `http://web.mta.info/developers/data/nyct/subway/Stations.csv`

The feeds are used under the MTA's
[terms for its data feeds](https://www.mta.info/developers/terms-and-conditions). This project
isn't affiliated with, licensed by or endorsed by the MTA, and the times it shows may not be
accurate, complete or timely.

## Licence

Copyright John McAninley. Licensed under the GNU General Public License, version 3; see
[LICENSE](LICENSE). The bundled bullets and font keep their own terms, below.

## Credits

- Route bullets are the public domain `NYCS-bull-trans-*.svg` files on
  [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:New_York_City_Subway_bullets),
  by Flamurai and others. The bullets are MTA trademarks.
- [Roboto](https://github.com/googlefonts/roboto-classic) is licensed under the SIL Open Font License
  (`subway_clock/assets/fonts/OFL.txt`).
- The new style follows Adam Fisher-Cox's
  [write-up of its design](https://www.adamfishercox.com/portfolio/mta-platform-screens/).
- The styles are based on photos of the MTA's platform countdown clocks on Wikimedia
  Commons by Ytx21cn, Tdorante10, and others (CC BY-SA 4.0).
