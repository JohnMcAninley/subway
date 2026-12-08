# Roadmap

What is left to do, split into packages that can be worked on separately.
Finished packages are taken out; what they built is described in the README,
`docs/references.md` (how the real clocks look and behave) and
`tests/golden/README.md` (the spec for what the core produces). IDs aren't
reused, so a gap in the numbering is a finished package.

Last updated 2026-12-06.

## Where things stand

- The core (`subway_clock/core`) turns the MTA's feeds into a `Board`: the
  trains for each line, the rotating last line, service alerts, per-train
  headlines, grouped boards for portrait screens, and the station's name. It
  has unit tests and golden cases captured from live data.
- The Qt/QML front end draws three styles: `classic`, `new` (wide and
  portrait) and `led`, each with a loading screen and an optional station
  header.
- The web front end (`subway_clock/web`, `python -m subway_clock.web`) draws
  the same styles and the settings menu in a browser, with HTML and CSS. The
  Python core stays: a small server runs the clock and hands the page its
  `Board` as JSON.
- The core and the settings menu are also ported to JavaScript
  (`subway_clock/web/static/core`), so the same page can run as plain files
  on a static host (`scripts/build_site.py`), fetching the schedules through
  a CORS proxy. It is checked against the Python core in a browser
  (`tests/test_js_core.py`). It is there to compare the three ways of
  running the clock for a while: Qt, the local server, and the static page.
- The first clock is a gift, to be handed over around 2026-12-20, "fairly
  complete and polished", with updates pushed after. See "The gift" below.
- Development is on a PC until the hardware is bought. The Pi Zero 2 W
  can't be had, and the old board on hand is an original Model B, too slow
  to use. The lean is a Pi 4 2 GB with a DSI touch screen, in a 3D-printed
  case; `docs/hardware.md` has the boards, screens and enclosure weighed.
- Settings are a JSON file, read again whenever it is saved, so changes take
  effect without a restart; `scripts/find_station.py` finds a station's stop
  IDs by name. A settings menu, opened with Enter or M or a click, changes
  the usual ones from the keyboard or with a mouse, with a search to choose
  the stations (which still needs a keyboard to type in). There is no
  device image or update mechanism yet.

## Working in parallel

The split between the core and the renderers is what makes this possible.

- **The `Board` is the contract.** A package that adds or changes a field in
  `core/board.py`, or changes which trains appear, also updates
  `tests/golden/README.md` and regenerates the golden cases. Only one such
  package should be in flight at a time; they are marked **core** below.
- **Each style's QML is its own territory.** `Classic*.qml`, `New*.qml` and
  `Led*.qml` don't share code beyond `Styles.js` and `Messages.js`, so
  packages marked **classic**, **new** or **led** can run side by side.
- **The web is assumed (2026-12-06), and the QML is frozen.** The page is
  what the device will run (H5), so how things look is changed in the page
  alone: `web/static/classic.js`, `new.js`, `led.js` and `menu.js`, with
  their parts of `clock.css`, checked with `scripts/capture.py --web`. The
  QML (`Classic*.qml`, `New*.qml`, `Led*.qml`, `SettingsMenu.qml`) gets
  fixes only, and falls behind; if the kiosk test on the Pi fails, it is
  caught up then. `Styles.js`, `Messages.js`
  and `LedFont.js` are served to the page as they are, so a change there
  reaches both, and anything they define at the top level must stay plain
  JavaScript.
- **Two cores, still.** `core/*.py` and `web/static/core/*.js` (with
  `ui/menu.py` and `core/menu.js`) are the same logic twice: a **core**
  package changes both, and `tests/test_js_core.py` runs the golden cases
  on the JavaScript one too. The Python core stays with the web: the golden
  cases come from it, it builds the schedules, and the local server, the
  fallback, runs on it.
- **Shared files to coordinate on:** `Main.qml`, `Styles.js`, `display.py`,
  `settings.py`, `README.md`.
- **Done means:** tests pass, the README and the references or golden spec
  are updated where behaviour changed, UI changes were checked with captures
  at the `--dev` preset sizes (1920x600, 1920x480, 1280x720, 608x1080,
  360x1080), and the package is taken out of this file. `scripts/capture.py`
  draws a golden case to a PNG without the live feeds.
- **Seeing QML errors:** Qt only prints QML warnings and `console.log` to
  the terminal with `QT_FORCE_STDERR_LOGGING=1` set.
- **Standing rules:** nothing personal goes to outside services or into the
  repo, and requests use a plain User-Agent. The code is under the GPL,
  version 3; it may be loosened to a permissive licence later, which stays
  possible as long as outside contributions are either not taken or come
  with permission to relicense.

## The gift

What has to happen before the clock is handed over, around 2026-12-20, split
into lanes that agents can work on side by side. They start once the board
and the screen are bought (H1), except the enclosure, which can start from
the makers' drawings. Each lane owns its files; where two touch the same one,
it is named.

| Lane | Packages | Files | Waits on |
|---|---|---|---|
| 1. **Bring-up** | F1, H5 | `device/` (new): OS setup notes and config | The board and screen in hand |
| 2. **Image** | F2, cut down; S4 if Qt wins | `device/` (the service, watchdog, image build) | Lane 1 booting the clock; the parts that don't care which front end can start earlier |
| 3. **Wi-Fi** | F3, cut down to putting the friend's network on the card | Part of lane 2 | Lane 2 |
| 4. **Enclosure** | F5 | `enclosure/` (new) | Nothing to start; the parts in hand to finish |
| 5. **Touch** | E4 | `ui/menu.py` and `core/menu.js` (**core**), `web/static/menu.js` | The screen chosen, for the sizes |
| 6. **Polish** | B3, C5 | `led.js`, `clock.css`, `scripts/capture.py` | The screen chosen |
| 7. **Web for a device** | G2's rest, G3 | `web/static/` outside the styles and menu (a service worker, `page.js`, `standalone.js`), `build_site.py`, `.github/workflows/pages.yml` | Nothing |

Lane 3 is small for the gift: the friend's network is known, so it goes on
the card when the image is made, from a file kept out of the repo (it is
personal, like everything in `settings.json`). Touch does the rest of what F3
was for: settings on the clock itself. F3's hotspot and phone page stay
wanted for a clock without touch, and for changing networks later.

The web is assumed for H5 (`docs/architecture.md`, "The recommendation"):
lanes 5 and 6 work on the page alone, and lane 7 is needed for the handover.
Lane 1's kiosk test confirms it; if it fails, Qt on the Python core is the
fallback, and the QML is caught up then.

After the handover, by updates: A1, A2, A4, C1, C4, D2, and the rest of F2
and F3. G1 and F4 only matter if the web is given up. S is for later, if ever.

## Packages

Sizes are rough: S is an hour or two, M a day, L several days.

### A. Clock behaviour (core)

| ID | Package | Size | Notes |
|---|---|---|---|
| A1 | **Arriving trains: check against a real clock** | S | The clock drops a train when the feeds stop listing it at the stop; see "When a train has left" in `docs/references.md` for what was measured. It also takes a train as gone once the next on its track is arriving, after Union Sq showed three at 0 min on two tracks. Open: compare with a real clock at a station (H2), and change the rule or the default `departed_seconds` if they disagree. |
| A2 | **Headline override table** | M | What the borough rule still gets wrong or can't know: the F at 75 Av ("Manhattan", not "Manhattan & Brooklyn"), the JFK plane, "via Court Square", and the H train ending at Broad Channel. Trains from Brooklyn now say "Manhattan" alone, and the short terminal names are in (`docs/references.md`). Grouped screens are now headed "Uptown" or "Downtown" alone, as twice at 125 St. |
| A4 | **Calibrate `max_minutes`** | S | Compare against real clocks: how far ahead do they list trains? Photos so far show trains up to 26 minutes away, so 30 fits, and one screen with room for more than it listed (`docs/references.md`). Needs a screen with spare rows and the time the next train turned up (P1). |

### B. Starting up and failing well

| ID | Package | Size | Notes |
|---|---|---|---|
| B3 | **Stale indicator for `led`** | S | The other styles show when data is out of date; the LED style doesn't. |

### C. Style polish (one package per style, can run side by side)

| ID | Package | Size | Notes |
|---|---|---|---|
| C1 | **led: check the font and bullets against photos** | S | The sign's width (256 dots), the arriving colour and "Brooklyn Bridge" are in, from photos at 125 St (`docs/references.md`). Still to do: redraw the letters, which are about 15% wider than ours, and the bullets (13 dots tall, not 15; the 6 and the Q are hard to read on a small screen), from a photo taken from straight on (P1); the express diamond; and what the signs show for other long terminals (e.g. Van Cortlandt Park-242 St). |
| C4 | **classic: weather in the strip** | S | The real strip shows the temperature beside the time. Needs a weather source with no key and a location setting; decide whether it is worth it. |
| C5 | **Polish at the chosen screen's size** | S | Add the screen's own size to the `--dev` presets if it isn't one (the 8.8" bar is 1920x480, which is; the Touch Display 2 is 720x1280, which isn't), check every style and the menu there with captures, and fix what looks wrong at that size. |

Out of scope: the arrivals strip under street-entrance ad screens, the
paired strip-map screen, track-side arrows and the MTA logo.

### D. Home views

Layouts that make sense on someone's wall rather than in a station. The
first step, the `show_station` header, is in.

| ID | Package | Size | Notes |
|---|---|---|---|
| D2 | **A home style of its own** | M | Wants a sketch or a description from John first (H3). Ideas: a station-sign header in the black-band Helvetica style with the route bullets; several stations on one screen, each under its own heading (the grouped board already does this by direction); "leave by" times that allow for the walk to the station. |

### E. Settings without editing JSON

| ID | Package | Size | Notes |
|---|---|---|---|
| E4 | **Touch settings** | M | Both screens leaned towards have touch (`docs/hardware.md`), so this is in, for the gift. A touchscreen would let the settings menu do without a keyboard and mouse, and perhaps without the phone page in F3. The menu already takes taps, as they arrive as clicks: tap the clock to open it, a row to change it, Back to go back. What is missing is typing a station's name. Two ways: a keyboard drawn in the menu, feeding it the characters a real one does, which is simple but leaves little room for the results on a bar 480 high; or browsing instead of typing: tap a route's bullet, then a station from that line's list. Browsing first, probably. Also to check on the real screen: that the rows are big enough for a finger (about 52 px high at 1920x480), and dragging a long list to scroll it. |

### F. The device

Blocked on hardware (H1) except where noted. For the gift, see the lanes
under "The gift" and `docs/hardware.md`.

| ID | Package | Size | Notes |
|---|---|---|---|
| F1 | **Run on a Pi** | M | Bring up the screen and its touch first: the 8.8" bar is an upright panel, and the case turns it over (F5), so the picture and the touch both turn 270° in the Pi's display settings; the Touch Display 2 needs no turning. Then the H5 test, and whichever wins full screen at boot. For Qt: apt PySide6 with eglfs, full screen, check frame rate. The LED style's layer and the classic ticker are the likeliest trouble. Also adjust the loading screen's percentage (`DOWNLOADS_SHARE` in `core/gtfs.py`), which gives the downloads 60% and the indexing 40%: a guess from a PC with a fast connection. |
| F2 | **Image** | L | Pi OS Lite, a systemd service, read-only root, a watchdog. For the gift, cut down: the service, restart on failure, the watchdog, and pulling the power many times to check it comes back; the read-only root if there is time. A card that can be rebuilt from the repo with a script, so the gift's card can be remade. |
| F3 | **Wi-Fi setup and phone settings** | L | Provisioning for a device with no keyboard, then a settings page at `subway.local`. The web front end is the start of that page: it serves the settings menu, which takes taps, to any browser that can reach it. Missing for a phone: typing a station's name without a keyboard (E4's question too), a layout for the menu on a small upright screen, and some thought about who on the network may change the settings. For the gift, only the friend's network put on the card when it is made, from a file kept out of the repo; with touch, the settings are changed on the clock. The rest is for a clock without touch, or a new network later: finding no known network, the clock opens a hotspot of its own with a page to choose one, and says so on the screen; and the settings page for a phone. |
| F5 | **Enclosure** | L | A 3D-printed case holding the bare panel and the Pi, from a parametric model in the repo (build123d, in `enclosure/`) that a machined version can come from later. Two keyholes and a printed drilling template for the wall, flip-down feet for the desk, vents, the cord out of the bottom straight into the Pi (the screen turned over, so the picture turns 270°, not 90°; on the desk the clock stands upside down, the cord out of the top, and the picture turns 90°); VESA 75 on the portrait case only. `docs/hardware.md` has the reasoning. Modelled from Waveshare's STEP file, checked for fit and bed size, exportable (2026-12-06); finished once the parts can be measured and test-fitted (`enclosure/README.md` lists what to measure). Nothing to do with the code, so it runs beside everything. |
| F4 | **Updates** | L | From GitHub Releases, with rollback if the new version fails to start. The update check and version logic can be written and tested on a PC now. |

### G. Web version

| ID | Package | Size | Notes |
|---|---|---|---|
| G1 | **Finish checking the page against Qt** | S | The page is in (see "Where things stand"). Compared with Qt's captures so far, and matching but for a pixel or two of text width: each style at 1920x600 or 1920x480, `new` at 1280x720 and 608x1080, the station header, an alert on the last line, the no-service alert wide and in portrait, the loading screens, and the menu's three pages. Still to do: every golden case at every `--dev` preset size; 360x1080, which the headless browsers `capture.py --web` uses can't be made narrow enough for (a real browser window can); and bullets inside an alert's text, which have a full space either side on the page and less in Qt. |
| G2 | **The core in the page: the rest** | M | The port is in, for comparing (see "Where things stand"); the rest if the web wins (H5), which is now the recommendation, and then before the handover. `docs/architecture.md` has the plan. The schedule tables are built by `gtfs.py` every hour and published beside the page (2026-10-15). Left: a service worker so a device starts without the host; a reload when there is a new version. Meanwhile, every change to the core is made in both, and `tests/test_js_core.py` says when they disagree. S2's relay becomes a mirror of the feeds that the page is pointed at. |
| G3 | **A stable release for devices** | S | Every push to master is on the page within minutes, which is right for trying things and wrong for a clock on a friend's wall. Publish a stable copy that devices are pointed at, promoted on purpose (a branch or a tag the workflow builds from, under its own path), with the hourly schedules for both. With G2's reload, this is how a device is updated. |

### S. Selling a prebuilt clock

Nothing here is needed for the open-source project. It is what stands between
it and a product, as read on 2026-10-11; none of it is legal advice.

| ID | Package | Size | Notes |
|---|---|---|---|
| S1 | **MTA licence for the bullets and the look** | ? | The subway route symbols are registered MTA trademarks, and the product imitates the MTA's signs. Product licences go through the MTA's agent, IMG Licensing (`MTALicensingInquiries@img.com`); the MTA charges a fee and may refuse. The Transit Museum is a division of the MTA and sells licensed products, so it is a possible partner, but the licence itself comes through IMG. |
| S2 | **Relay server for the feeds** | M | The [feed terms](https://www.mta.info/developers/terms-and-conditions) say to download the data and host it on a non-MTA server, and prohibit an app that gives the data to others directly from the MTA's servers. One person's clock fetching for itself is one thing; a product whose every unit polls the MTA every 10 seconds looks like what the clause is aimed at. A sold clock should fetch from a server of ours that fetches from the MTA. That server could also trim the feeds to a device's stops, which would help the Pi and the ESP32. Ask the MTA if in doubt. |
| S3 | **Stale data notice** | S | The terms ask that users be told when the data lags real time by more than a minute. `classic` and `new` show this; `led` doesn't until B3. |
| S4 | **Qt's LGPL on a device** | S | Ship the LGPL text and where to get Qt's source, and leave the buyer able to replace the Qt libraries. Using the Pi OS packages on a card the buyer can reach should do. Goes with F2. |

### Later

- **ESP32.**

## Suggested order

1. H1: buy the board and the screen this week (`docs/hardware.md`); F5 can
   start at once from the drawings.
2. The gift's lanes, side by side, once the parts are in. H5 is settled in
   lane 1, early.
3. A few days of running unattended before the handover.
4. After it, by updates: F4, then A1, A2, A4 and C1 as photos and station
   visits come in, then G1 and G2 as H5 decides.
5. S1 if the clock is ever to be sold: the answer decides whether there is a
   product, and it may take a while.

## Waiting on John

| ID | What | Blocks |
|---|---|---|
| H1 | **Hardware.** The old Pi on hand is an original Model B, too slow to use, and the Zero 2 W is sold out until about March. To buy: a board (leaning to a Pi 4 2 GB) and a screen, either the 4:1 Waveshare 8.8" DSI touch bar (leaned towards for wide) or the upright 7" Raspberry Pi Touch Display 2. See `docs/hardware.md`. | F, E4, C5, the gift |
| H2 | **A station visit with the clock running**, to compare when the real clock removes an arriving train and moves line 2 up. | A1 |
| H3 | **What a home view should be**, beyond naming the station. | D2 |
| H4 | **The header's direction at Union Sq downtown.** It is left empty, because the L's platform is labelled "Brooklyn" and the others "Downtown & Brooklyn". Should it pick one instead (the commonest, or the first stop's)? | |
| H5 | **Qt or web on the device.** The web is assumed from 2026-12-06, to be confirmed by the kiosk test. Decided by running the web page in a kiosk browser on the Pi and comparing it with the Qt app; `docs/architecture.md` says what to look at and what follows from each answer. Meanwhile the QML is frozen. | |
| P1 | **Photos**, collected over the next couple of weeks of riding: LED signs from straight on (as many different letters and digits as possible, a bullet, an express diamond if one turns up, and long terminals such as Van Cortlandt Park-242 St); a newer screen with spare rows, with the time the next train turned up; a grouped screen's headings; the newer clocks for a train to JFK or the H; and screens showing alerts, to check the `line_alerts` setting. Keep them in `photos/`, which git ignores; `docs/photo-coverage.md` tracks what has been covered and what is still wanted. | A2, A4, C1 |
| S1 | **Whether to sell it**, and if so, writing to IMG Licensing or the Transit Museum. | S |
