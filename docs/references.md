# Reference notes on the real clocks

What we know about how the MTA's screens look and behave, and where it comes
from. `Clock` and the QML follow these; where we guessed, it says so.

## Sources

- **Adam Fisher-Cox, "Simplifying rider information in the New York City
  Subway"**: https://www.adamfishercox.com/portfolio/mta-platform-screens/
  He consulted on the newest design with the MTA Digital Services team. The
  page has the official designs (1920x480 countdown clock, 1080x1920 portrait
  screen), before and after videos of the rotation, and photos. Most of the
  `new` style comes from here.
- **Photos on Wikimedia Commons** of the LCD clocks (by Ytx21cn, Tdorante10
  and others) and the LED signs (by Adam Moss, Tdorante10, Billie Grace Ward,
  Jim.henderson and others).
- **MTA station list**: `http://web.mta.info/developers/data/nyct/subway/Stations.csv`
  for platform direction labels and boroughs.

## The three kinds of screen

The write-up names them:

- **Countdown clocks**: the horizontal screens hung over platforms. 1920x480.
- **Customer Information Screens**: portrait screens on walls or posts.
  1080x1920.
- **Subway entrance screens**: a strip of arrivals along the bottom of the
  advertising screens at street entrances. Out of scope here.

Since the redesign, all three use the same arrival data and update within
seconds of each other.

## Classic style (the older LCD countdown clocks)

- Two lines over a strip. Each line: `1.` bullet, terminal, `2 min`.
- Colours, from the official design in the write-up: black text on white
  (`#ffffff`), a thin grey (`#808080`) rule between the lines, and a black
  strip with white text whose time box is dark grey (`#555555`). In photos
  the white looks slightly cool and the time box pale blue, but that is the
  panel and the camera.
- The strip has the time and temperature in a box at the left, then a message
  such as "Please stand back from the platform edge".
- **Rotation**: line 1 is the next train. Line 2 goes through trains 2 to 5,
  one every 5 seconds, whatever their routes. (Timed from the write-up's
  "before" video.) So `max_trains` is 5 and `rotation_seconds` is 5.
- **Arriving train**: the line turns black with yellow text and shows `0 min`
  (photo at Union Sq in the write-up).
- On island platforms an arrow before the number points to the train's side.
  We don't show these: they only mean something on the platform. (The feeds
  give each train's track, but not which side of the platform it is on, so
  it would also take a table per station.)
- **Alerts** took over the whole screen: yellow text scrolling slowly on
  black, repeated twice, hiding the arrivals. The write-up calls this out as a
  problem. We scroll alerts in the strip instead, which is our own choice.

## New style (2025 redesign)

- Two lines fill the screen; no strip. Each line: a grey number on black,
  then a dark card with a large bullet, a bold headline over a smaller
  detail line, and bold minutes over a small grey `MIN`. The minutes and
  `MIN` are centred on one fixed line near the right edge, so `MIN` stays
  put whether there are one or two digits.
- **Headline**: "To better match the train announcements, we list the
  direction (i.e. 'Downtown & Brooklyn') instead of the terminal station."
  "Once in the destination borough, the terminal station appears in large
  text. In smaller text below, the complementary information (borough or
  terminal) appears." It varies by train on the same platform: at 49 St an R
  is "Downtown & Brooklyn" and a W is "Downtown".
  The MTA's table of these isn't public. `core/headline.py` works them out
  from boroughs; see below for where that is known to be wrong.
- **Rotation**: "stop displaying trains after the last unique route is
  shown", so the next few trains come round more often. In the "after" video
  the trains are W, N, R, W, R and line 2 alternates between trains 2 and 3,
  about 5.5 seconds each.
- **Rotation animation**: the outgoing line dims while its number rolls
  upwards, then the new one comes in, about a quarter of a second each way.
- **Arriving train**: the card inverts to a pale background with dark text
  (photos of 0-minute trains).
- **Alerts**, in two tiers:
  - changed or delayed service: a white card with a yellow bar at its left
    takes the place of line 2, with two lines of regular-weight text and
    bullets inline;
  - service not running: the same card takes over the whole screen, with a
    bold title ("No uptown [A][C] here") over the advice.
  We do both, the second only when no trains at all are coming to the
  clock's stops and an alert says why (see "What the alerts feed says"). Our
  title is "No [L] trains here", with the routes the alert is about; the
  real one also gives the direction, and its wording isn't in the feed. The
  alert's own text stands in for the advice. Drawn from the description
  above, without a photo of the real screen.
- Track-side arrows sit before the bullet on island platforms. Not shown, as
  above.

### Portrait screens

- Header: MTA logo at the left, the time with dimmer seconds at the right.
- Arrival cards in the top half at eye level, the same as the clock's lines
  without numbers; alerts in the bottom half. Six cards when there are no
  alerts (33 St), five over two alerts (Union Sq); ours does the same,
  scaled to the screen's shape. A phone's window is shorter for its width
  than the 9:16 screens, but alerts are often short: there ours fits as many
  lines as there is room for above the alerts, up to the real screens' five
  (or six), so Union Sq shows five on John's phone too, not four.
- With no alerts, "Happening now" has a check mark and "No active alerts"
  over the station's bullets (a 6 and a 6 express at 33 St), beside "Visit
  mta.info for service information for other lines or to plan your trip".
  Ours says so too, when it is showing alerts at all.
- A screen covering both directions has been photographed two ways: one list
  sorted by time with track-side arrows (the official design), and split
  under a heading per direction with two trains each (Franklin Av). We do the
  second.
- Alerts are under "Happening now" or "Upcoming alerts". Each has small
  bullets, a bold title ("Delays", "Planned work", "Stops Skipped") and the
  text beside it, which starts about halfway across. The description also
  mentions a line such as "Updated 15 mins ago", but John's photo at Union Sq
  (December 2026) has none: there a "Part Suspended" N had a red "!" on the
  lower right of its bullet, with the title beside it, and "Delays" for the
  N, Q, R and W had no badge, its bullets in a row over a yellow warning sign
  and the title. The list ends "Visit mta.info for more", and "All elevators
  operational" is at the right of the heading. We show the alerts in effect
  under "Happening now", drawn as at Union Sq: the warning sign for
  "Delays", the red badge for every other title. A second photo there (8
  December) had the "Part Suspended" N as planned work: a small blue badge, as
  on upcoming alerts at 125 St, and a smaller title over when it is in effect
  ("Dec 8, Tuesday, 9:45 AM to 3:00 PM"). So ours gives planned work in
  effect the blue badge and the dates, and keeps the red badge for unplanned
  alerts other than delays (not yet seen on a screen). Not the elevators, which aren't in the feeds we read. With no
  trains coming, the alert saying why has the trains' place at the top.
- With nothing in effect, 125 St (December 2026, at 9 pm) listed planned
  work starting the next morning under "Upcoming alerts": each bullet with a
  small blue badge, the title ("Stops Skipped") over when it is in effect
  ("Dec 8 - 11 and Dec 15 - 18, Tue to Fri, 9:45 AM to 3:30 PM"), and the
  text beside. The words for when are in the alerts feed (the MTA's field 8,
  `human_readable_active_period`). It left out alerts for its routes starting
  4 days or more away, so ours lists those starting within a day, soonest
  first, when nothing is in effect. The two it showed were about stops
  further up the line in the Bronx, not 125 St. The feed has a list of
  stations for each alert, besides the stops it is about (field 10 of the
  MTA's extension): "Downtown [1] skips 125 St" lists 96 St to 242 St
  southbound, where riders would be headed there. Both alerts the screen
  showed list 125 St, and are the soonest that do; a 6 express running local,
  which names 125 St itself but starts later, came third and didn't fit.
  Route-wide delays list no stations. With the `line_alerts` setting ("Alerts
  along the line" in the menu) ours counts the list too, and at 125 St then
  shows what the real screen did. Off by default until another station bears
  it out, for alerts in effect as well as upcoming.
- When two screens are paired, the right one shows the next train's stops as
  a strip map. Out of scope here.

### Headlines seen on real screens

John's photos (October 2026), with what each screen showed:

- **125 St (4/5/6)**, a wall screen covering both directions, under the
  headings "The Bronx" and "Downtown": a 5 "Eastchester-Dyre Av" over "The
  Bronx", a 4 "Woodlawn" and a 6 "Parkchester" the same; a 5 "Downtown &
  Brooklyn" over "Flatbush Av-Brooklyn College", a 4 the same over "Crown
  Hts-Utica Av", and a 6 with the express diamond "Downtown" over "Brooklyn
  Bridge". The heading is "Downtown" though the platform's label is
  "Downtown & Brooklyn", and was again in December (a 6 "Downtown" over
  "Brooklyn Bridge" and a 4 "Downtown & Brooklyn" under it). So ours heads a
  group "Uptown" or "Downtown" alone, as not every train under it goes on to
  the borough.
- **DeKalb Av**, southbound, on a portrait screen and on a two-line clock
  (with the track number and an arrow before each bullet): a Q "Coney Island"
  over "Stillwell Av", an R "Bay Ridge" over "95 St", a B "Brighton Beach"
  over "Brooklyn".
- **36 St (Brooklyn)**, Manhattan-bound: a D "Manhattan" over "Norwood-205
  St", an R over "Forest Hills-71 Av" and an N over "Astoria-Ditmars Blvd",
  all "Manhattan" alone.
- **14 St-Union Sq**, downtown N/Q/R/W, on a portrait screen: N and Q
  "Downtown & Brooklyn" over "Coney Island", an R the same over "Bay
  Ridge-95 St" (whole), and a W "Downtown" over "Whitehall St". Five trains,
  a second N after the last new route, so the portrait screens don't stop
  the list there as the two-line clocks do (nor does ours). A second photo
  had an N cut back to 86 St in Brooklyn by planned work, over "86
  St-Gravesend", which the feed calls only "86 St", as several stations are.
- Earlier: at Franklin Av a 2 to Wakefield read "Manhattan"; at Broadway in
  Astoria an N read "Manhattan & Brooklyn"; at 75 Av a Manhattan-bound F read
  "Manhattan" over "Coney Island via Court Square".

So `core/headline.py` says only "Manhattan" for a train from Brooklyn into
Manhattan, wherever it goes after (five trains seen, none otherwise), and
keeps "Manhattan & ..." from Queens (the N in Astoria). It also has a short
table of terminals the screens shorten: "Coney Island" over "Stillwell Av",
"Bay Ridge" over "95 St", and, under a direction, "Brooklyn Bridge", "Coney
Island" and "Whitehall St", but "Bay Ridge-95 St" whole; and `core/gtfs.py`
names the N's 86 St "86 St-Gravesend". "Whitehall St" as a
headline is a guess.

Where we still differ:

- At 75 Av the F reads "Manhattan", where we say "Manhattan & Brooklyn".
- Notes we can't derive: an airplane and "JFK" for trains serving the
  airport, and "via Court Square" for the F's weekday route since the F and
  M swapped in December 2025.

## How far ahead the screens list trains

From John's photos (October 2026): portrait screens at DeKalb Av and 36 St
listed trains up to 16 minutes away (Union Sq, in December, five within 6
minutes, filling the screen). At 36 St five trains filled a screen
with room for a sixth, which suggests a cutoff not far above 16 minutes, but
the next train may simply have been far off. At 33 St (December, at 8:51 pm)
six 6 trains filled the screen, the last 26 minutes away, so any cutoff is
above 26, and `max_minutes` stays 30.

## Counting the minutes

Side by side with ours, the real screens said one minute more for some
trains: 6 and 12 where ours said 5 and 11 at 33 St, 1 where ours said 0 at
Union Sq, with ours a few seconds earlier or later. Rounding to the nearest
minute explains all of it, so the clock now rounds (it took whole minutes
before), and a train is "arriving" at 0 for its last 30 seconds. Two
photos, both of portrait screens; the other styles round the same way
without having been checked.

## When a train has left

The feeds have no door or departure signal. The nearest is a train's list of
stops no longer including the station, so the clock keeps an arriving train
at `0 min` until then, refreshing every 10 seconds (the feeds are republished
about that often).

Measured on 2026-10-11, over 47 trains on the 1 to 6, N/Q/R/W and L: the
feeds list a train for a median of 39 to 51 seconds after its arrival time,
and up to 166. The vehicle "stopped at" reports aren't consistent between the
numbered and lettered lines, so nothing depends on them.

Watched again on 2026-12-07, every 15 seconds for N/Q/R/W trains at 14
St-Union Sq downtown: while a train is at the station the feed keeps moving
its arrival time up to within about 25 seconds of now, so `departed_seconds`
never comes into it. The vehicle position moves on at the same refresh as the
trip drops the station, or up to 15 seconds before, or (a Q) stays "stopped
at" Union Sq 100 seconds after. Each stop also has a scheduled and an actual
track (A1 local, A3 express there).

That morning John's photo of ours showed a Q, an R and an N at `0 min`,
three trains on a two-track platform, where the real screen had the N at 1
and the Q and R gone (he saw them leave). So the feed listed trains at the
station after they had left, and the real clocks know better, perhaps from
signals data the public feeds lag behind.

So the clock also takes a train as gone once the next train on its track at
the same stop is arriving: a platform has room for one train a track. At
12:10 that would have dropped the Q, with the N behind it on the express
track, but not the R, with nothing close behind it.

## What the alerts feed says

The alerts feed is GTFS-realtime with an extension of the MTA's own
("Mercury") that the bindings don't know, so the core reads it from the
unknown fields. As seen on 2026-10-11, in 194 alerts:

- **Type and age.** Each alert has a type and the time it was last changed.
  The types that day: `Delays`, `Expect Delays`, `Planned - Stops Skipped`,
  `Planned - Part Suspended`, `Planned - Suspended`, `Planned - Express to
  Local`, `Planned - Reroute`, `Reduced Service`, `Extra Service`, `Boarding
  Change` and `Station Notice`. A message's `title` is the type without
  `Planned - `.
- **No service.** A suspension or skipped-stops alert names the stops it
  covers, but those include the ends of a suspended stretch, where trains
  still run one way, and some stops where trains still call. So a message is
  only `no_service` when none of the route's trains are on their way as well.
  That check has a gap: a train that ends its run at the stop is still on its
  way there, so at the last stop before a suspended stretch the alert isn't
  marked (Hunts Point Av towards Manhattan, with no 6 from there to 125 St).
  `No Scheduled Service` is taken as a no-service type too; it wasn't in the
  feed that day, and is a guess at how a route that isn't running is marked.
- **Direction.** Alerts for particular stops give a direction. Alerts for a
  whole route, mostly delays, don't: it is only in the text, as in "Downtown
  [4][6] trains are running with delays" or "Woodlawn-bound [4] trains". The
  core reads "uptown", "downtown", "northbound", "southbound" and the place
  before "-bound", and looks places up in the stop's direction labels and the
  route's scheduled terminals. A place in neither still shows both ways:
  "Bronx-bound" for a D in Brooklyn, where the labels are "Manhattan" and
  "Coney Island" and the D ends at Norwood-205 St. "Board from the
  Manhattan-bound platform" says where to board, so it isn't a direction.
- **Not used.** The extension also has what look like the other stations a
  planned alert should be shown at, and how long before it starts to show it
  (an hour). We show an alert only while it is active, at the stops it names.

## Station header (ours)

No platform clock says which station it is in; the signs do that. With
`show_station` each style gets a header of our own, with what the black sign
over a station entrance has: the station's name in white, the bullets of the
routes that stop there, and the direction when the entrance serves only one
("Downtown & Brooklyn"). It is made from what each style already has: the
classic strip's black and white, the new style's bold headline and grey
number, and the LED sign's green dots. The entrance
signs' details are from memory, not from a source checked for this.

## LED style (numbered lines)

Measured from John's photos of the downtown sign at 125 St (October 2026), a
Live Photo frame sharp enough to map the dots of a line; the photo was taken
from below and at an angle, so the counts are to within a few dots.

- A matrix of dots that can each be red, green or amber. A platform sign has
  2 lines of 16 rows each and about 256 dots across (we measured 250 to 260;
  256 by 32 is a usual panel size); mezzanine signs have 4 lines. The page
  draws 256; the QML, frozen, keeps the 192 it was drawn with.
- Each line: an arrow, `1.`, bullet, terminal, `2min` (no space), with the
  minutes against the right edge. The arrow points to the train's side, as on
  the LCD clocks; we leave it out, as there.
- Letters: capitals 11 dots tall, lowercase 8, strokes 2 dots wide, as in our
  font (`ui/qml/LedFont.js`). The real letters are wider than ours, about 15%
  over a name ("Crown Hts-Utica Av" is about 124 dots; ours is 108), and
  round letters such as C and o look 7 or 8 dots wide where ours are 6. Not
  redrawn yet: the photos show too few letters to redraw the set evenly.
- Text is green. The bullet is a filled disc (a diamond for express) with
  the route unlit inside it. The bullet is green like the text, whatever the
  route's colour (John, 2026-10-11; these notes used to say red for 1, 2 and
  3), and stays green for an arriving train (John, 2026-10-15, and seen at
  125 St). The real disc is about 13 dots tall; ours is 15. The express
  diamond is still a guess.
- **Arriving train**: `0min` and the rest of the line, arrow and number
  included, changes colour: to red-orange at 125 St and red at Nevins St,
  amber at Times Sq. We use red-orange.
- Line 2 rotates as on the classic clocks, numbered by its train (`3.`, `4.`).
- Some terminals are shortened, even where the whole name would fit: "Flatbush
  Av-Bklyn Col", and "Brooklyn Bridge" for Brooklyn Bridge-City Hall (125
  St). "Crown Hts-Utica Av", "Eastchester-Dyre Av" and "Parkchester" are
  shown whole. The table of real ones is `terminals` in `LedFont.js`, and
  `docs/photo-coverage.md` tracks the terminals seen so far. For the rest we
  use the MTA's usual short forms ("Bklyn", "Ctr", "Hts") only as far as
  needed, then drop a final "Av" or "St", then the part after the last
  hyphen ("Whitehall St").
- No messages. An idle sign shows the date and time.
