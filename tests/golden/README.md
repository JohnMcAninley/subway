# Golden test cases

Each folder here is a test case built from real MTA data: captured realtime
feeds, the static tables they need, a script of steps, and the boards (screen
descriptions) the clock must produce. Every implementation of the clock core
(Python now; web or ESP32 later) should reproduce `expected.json` exactly from
the other files.

## Files

```
<case>/
  case.json      description, settings, and the steps to run
  static.json    static GTFS tables for this case
  feeds/*.pb     captured GTFS-realtime feeds (protobuf), one per MTA feed, and the alerts feed
  expected.json  the board at each "board" step
```

### case.json

```json
{
  "description": "...",
  "captured_at": "2026-10-10T20:47:17+00:00",
  "settings": {"stops": ["635S", "R20S", "L03S"]},
  "steps": [
    {"action": "refresh", "now": 1791668837},
    {"action": "board", "now": 1791668837},
    {"action": "rotate", "now": 1791668842},
    {"action": "refresh", "now": 1791669167, "fail": ["gtfs-nqrw"]}
  ]
}
```

`settings` uses the same keys as `settings.json`, with the same defaults for
anything left out. `now` is POSIX seconds. Steps run in order:

- `refresh`: fetch and apply the feeds the settings call for. A feed's data is
  `feeds/<name>.pb`, where the name is the end of its URL (`gtfs`, `gtfs-ace`,
  `gtfs-bdfm`, `gtfs-g`, `gtfs-jz`, `gtfs-l`, `gtfs-nqrw`, `gtfs-si`). Feeds
  listed in `fail` fail to fetch for this step. If `show_alerts` is on, the
  alerts feed (`feeds/subway-alerts.pb`) is fetched too, unless it was last
  fetched successfully less than 120 seconds before `now`.
- `lines`: set how many lines the board has (`"lines": 4`). Cases start with 2.
- `grouped`: set whether the board is grouped by direction (`"grouped": true`).
  Cases start ungrouped.
- `rotate`: advance the last line.
- `board`: record the board at `now`.

### static.json

Only the entries the case can look up:

- `stop_names`: stop ID (parent or directional) to name, for the settings
  stops and the stops of the captured trips
- `stop_parents`: stop ID to parent stop ID
- `stop_routes`: parent stop ID to the sorted routes scheduled there
- `headsigns`: realtime trip ID to scheduled headsign
- `direction_labels`: parent stop ID to its direction labels, e.g.
  `{"N": "Uptown", "S": "Downtown"}`. Either direction may be missing.
- `stop_boroughs`: parent stop ID to borough code: `M`, `Bk`, `Q`, `Bx` or `SI`
- `platforms` (only where a case needs it): directional stop ID to its
  platforms, `[{"track": "1", "routes": ["2", "3"]}, ...]`, for the stops whose
  platforms in one direction are told apart by track

### feeds/*.pb

Real feeds trimmed to the trips that stop at the case's stops, and the alerts
for those stops or for whole routes there. Headers and the MTA's extension
fields are kept as captured.

### expected.json

One entry per `board` step:

```json
{
  "now": 1791668837,
  "style": "classic",
  "rows": [
    {"number": 1, "route": "6", "bullet": "6", "destination": "Brooklyn Bridge-City Hall",
     "direction": "Downtown & Brooklyn", "headline": "Downtown", "detail": "Brooklyn Bridge",
     "minutes": 0, "arriving": true}
  ],
  "stale": false,
  "messages": [{"text": "Downtown [4][6] trains are running with delays after ...", "planned": false,
                "title": "Delays", "updated_minutes": 3, "no_service": false,
                "routes": [{"route": "4", "bullet": "4"}, {"route": "6", "bullet": "6"}], "period": ""}],
  "message": "",
  "takeover": false,
  "groups": [],
  "station": "28 St",
  "direction": "Downtown",
  "routes": [{"route": "6", "bullet": "6"}, {"route": "6X", "bullet": "6d"}],
  "upcoming": []
}
```

On a grouped board showing more than one direction, `groups` splits the same
rows by direction: `[{"heading": "Uptown", "rows": [...]}, ...]`.

## Rules

What the cases test, for anyone implementing the core:

**Which trains**
- A stop time matches a settings stop if its stop ID equals it, or equals it
  without the final `N`/`S` (so a parent stop matches both directions).
- A settings stop may end in a colon and a track (`235S:1`). Its stop ID is
  the part before the colon, matched as above, and a stop time also has to be
  on that track, or have none given. The track is the MTA's extension to the
  stop time (field 1001): its `actual_track` (field 2), or if that is missing
  or empty, its `scheduled_track` (field 1). Wherever these rules look a
  settings stop up in `static.json`, it is by the stop ID before the colon,
  except that the stop's routes (`stop_routes`, as used for which feeds to
  fetch, the board's `routes` and the alerts) are its platform's in
  `platforms`, when it is listed there.
- An alert naming a stop with a route (`informed_entity` with both) is about
  a settings stop with a track only if the route is its platform's.
- Its time is the arrival time, or the departure time if there is no arrival
  (usual at a trip's first stop). Stop times with neither are ignored.
- Feeds fetched: all of them if `fetch_all_feeds` (the default), otherwise
  the feeds carrying the routes in `stop_routes` for the stops' parents.
  Feeds are processed in sorted URL order.
- Keep trains with `time <= now + max_minutes * 60`, sorted by
  time (ties keep feed order, then entity order within a feed). This happens
  on `refresh`, with that step's `now`.
- A train has left once `time < now - departed_seconds` (default 300), with
  the `now` of the board or rotation being worked out (not the refresh's).
  Of the rest, a train with a track (as above) has also left if a later train
  at the same stop ID on the same track is arriving (`time - now < 60`).
  Trains that have left are skipped everywhere below, and the rest are
  numbered from 1.
- The board shows the first `max(max_trains, lines)` of those: `max_trains`,
  or more if the screen has more lines than that.
- If `rotation` is `unique`, or `auto` (the default) in the `new` style,
  that list is then cut after the last train whose route hasn't appeared
  earlier in it, but never to fewer than `lines` trains. (So the last line
  stops rotating once every route has been shown.)

**Rows**
- `minutes` is `floor((time - now) / 60 + 0.5)`, the nearest minute, but
  never below 0. `arriving` is `time - now < 30`.
- `destination` is the name of the last stop in the trip's stop time updates
  that has a name in `stop_names`, else the trip's headsign, else `Unknown`.
  One stop is named more fully, as the screens name it: `N10S` (the N's
  trips cut back to 86 St in Brooklyn) is `86 St-Gravesend`.
- `bullet`: `GS` is `S`, `FS` is `SF`, `H` is `SR`, `SI` is `SIR`; otherwise
  routes ending in `X` (express) end in `d` instead (`6X` is `6d`); otherwise
  the route ID.
- `direction` is `direction_labels[parent][d]`, where `d` is the last
  character of the matched stop time's stop ID (`N` or `S`) and `parent` is
  that stop ID without it; or `""` if there is no such label.
- `number` is the train's 1-based position in the kept list.
- `headline` and `detail` are how the newer clocks describe the train. Let
  `here` be the borough of the matched stop's parent. Take the trip's stop
  time updates after the matched one, up to and including the destination
  stop (the last with a name); `ahead` is their parents' boroughs in order,
  leaving out stops with no borough. Some terminals have a short name and a
  rest, which the screens use in place of the whole name, and a `name`, which
  is what they show under a direction:

  | destination | short | rest | name |
  |---|---|---|---|
  | Coney Island-Stillwell Av | Coney Island | Stillwell Av | Coney Island |
  | Bay Ridge-95 St | Bay Ridge | 95 St | Bay Ridge-95 St |
  | Brooklyn Bridge-City Hall | Brooklyn Bridge | City Hall | Brooklyn Bridge |
  | Whitehall St-South Ferry | Whitehall St | South Ferry | Whitehall St |

  For any other terminal, `short` and `name` are `destination` and `rest` is
  `""`. If
  `here` is unknown, the destination stop has no borough, or there are no
  such stops: `headline` is `direction` and `detail` is `name`; or, with no
  `direction`, `headline` is `short` and `detail` is `rest`. Otherwise, with
  `crossing` the distinct boroughs in `ahead` other than `here`, in order of
  first appearance, and borough names Manhattan, Brooklyn, Queens, The Bronx
  and Staten Island:
  - if the first word of `direction` is `Uptown` or `Downtown`: `headline`
    is that word, plus ` & ` and the name of the first borough in `crossing`
    if there is one; `detail` is `name`;
  - else if `crossing` includes Manhattan: `headline` is `Manhattan`, plus
    ` & ` and the name of the last borough in `ahead` unless that is
    Manhattan or `here` is Brooklyn; `detail` is `name`;
  - else `headline` is `short` and `detail` is `rest`, or if that is `""`,
    the name of the last borough in `ahead`.

**The lines**

With `lines` = L and n trains shown:
- Lines 1 to L-1 always show trains 1 to L-1 (as many as there are).
- Line L shows train L, unless there are more than L trains and train L
  isn't arriving, in which case `rotate` advances it through trains L to n
  and back to L. `refresh`, and a `lines` step that changes L, reset it to train L. If train L is
  arriving, line L shows train L and `rotate` does nothing.
- With L = 1, the board shows train 1 only, and `rotate` does nothing.

**Grouped boards**

A renderer with room for a list (a portrait screen) asks for a grouped board.
Nothing rotates, `message` is `""` (unless an alert takes over: see "Alerts"),
and `max_trains` doesn't apply:
- Take every train kept on `refresh` (see "Which trains") and its heading:
  its `direction`, but only the part before ` & ` if that is `Uptown` or
  `Downtown` (so "Downtown & Brooklyn" is headed "Downtown"). The headings
  are the distinct ones in order of first appearance, cut to the first L.
- With fewer than two headings, `rows` is the first L trains, numbered from
  1, and `groups` is empty.
- Otherwise each heading gets `floor(L / headings)` lines, and the first
  `L mod headings` headings one more. A group's rows are that many of the
  first trains with its direction, numbered from 1 within the group. `rows`
  is the groups' rows in order.

**Alerts**

`messages` is empty if `show_alerts` is off. Otherwise, from the alerts feed
as last fetched:
- An alert's text is its `header_text` translation with language `en`, with
  each run of whitespace replaced by one space. Alerts without one are ignored.
- The MTA adds to each alert in field 1001, which isn't part of
  GTFS-realtime: a message whose field 2 (a varint) is the time the alert was
  last changed, whose field 3 (a string) is its type, such as `Delays` or
  `Planned - Stops Skipped`, and whose field 8 says when it is in effect in
  words: a message like `header_text`, whose `en` translation, with each run
  of whitespace replaced by one space, is the alert's period text ("Dec 8 -
  11, Tue to Fri, 9:45 AM to 3:30 PM"). Its field 10, repeated, lists the
  stations the MTA also gives the alert for, each an `EntitySelector` like
  those in `informed_entity`. Any of them may be missing.
- An alert is active if it has no `active_period`, or `start <= now` and
  (`end` is 0 or missing, or `now < end`) for one of them.
- Call the settings stops' (parent, direction) pairs the shown platforms: a
  directional stop is one pair, a parent stop is both `N` and `S`. An alert's
  `informed_entity` covers directions `N` for `direction_id` 0, `S` for 1,
  and both if it has none. An alert is relevant if any `informed_entity`:
  - has a `stop_id` whose parent is a shown platform's parent in a direction
    it covers; or
  - has no `stop_id`, and its `route_id` is in `stop_routes` for the stops'
    parents or is the route of a train on the board's kept list (see "Which
    trains"), and it covers the direction of some shown platform. If it has
    no `direction_id`, that goes by the alert's text at that platform: see
    below.
  With `line_alerts` on (it is off by default), the entities listed in field
  10 count too, after the `informed_entity` ones, by the same rules.
  The alert's routes are the `route_id`s of the entities that make it
  relevant, in the order they first appear in the alert.
- A message has the alert's `text`, and:
  - `planned`: false if the alert's ID starts with `lmm:alert:` (it is
    happening now), otherwise true (planned work);
  - `title`: the alert's type without `Planned - ` at its start, or `""` if
    it has no type;
  - `updated_minutes`: `floor((now - changed) / 60)`, but never below 0,
    where `changed` is when the alert was last changed; `null` if it doesn't
    say;
  - `no_service`: true if `title` is `Suspended`, `Part Suspended`, `Stops
    Skipped` or `No Scheduled Service`, the board isn't `stale`, and none of
    the trains kept on `refresh` that haven't left (see "Which trains") is on
    one of the alert's routes, comparing route IDs without a final `X`.
    (Suspensions name the stops at their ends as well, where trains still run
    one way.)
  - `routes`: the alert's routes, each with its `bullet`, as for a row.
  - `period`: the alert's period text if `planned`, else `""`.
- `messages` is the messages of the active, relevant alerts: those with
  `no_service` first, then the rest that are happening now, then the rest
  that are planned work, each in feed order; with repeated texts dropped
  after the first; and cut to the first 5.
- `upcoming` (empty if `show_alerts` is off) is the messages of the relevant
  alerts that aren't active but have an `active_period` starting after `now`
  and no more than 86400 seconds (a day) after it. They are as above, but
  `updated_minutes` is `null`, `no_service` false, and `period` the alert's
  period text. Sorted by the soonest such start (ties in feed order), with
  repeated texts dropped after the first, and cut to the first 5.

An alert for a whole route rarely has a `direction_id`, but its text often
says which way its trains are headed: "Downtown [4][6] trains are running
with delays". For an `informed_entity` with neither `stop_id` nor
`direction_id`:
- If the text contains `both directions` (in any case), it covers both.
- Otherwise find, in the text, each whole word `uptown` or `northbound` (which
  is `N`) and `downtown` or `southbound` (`S`), in any case; and each place
  before `-bound`, which is the longest run of words there that each start
  with a capital letter or a digit, with one space between them. Words are
  letters, digits, `_`, `.`, `/` and `'`, and the last has at least two
  characters. Leave out any of these followed by ` platform` or ` track`
  ("board from the Manhattan-bound platform" is about where to board, not
  which trains). If there are none, it covers both.
- A place is `N`, `S` or both at a shown platform, according to where it is
  found as whole words, in any case: in `direction_labels` for the platform's
  parent, or in the headsign of a trip in `headsigns` on the entity's route.
  A trip ID such as `061200_6..S04X001` has its route and direction after the
  `_`, with dots between them; the route is the entity's `route_id` without a
  final `X`. If the place is found for neither direction, try it without its
  first word, and so on ("No Jamaica", then "Jamaica").
- The entity covers the directions found. If a place is found nowhere, it
  covers both.

In the `new` style, alerts take turns with the trains on the last line. Unless
L = 1 or train L is arriving, the last line goes through trains L to n (or
just train L if there are no more than L trains; or no train if there are
fewer than L), then each message twice, and back to the start; each `rotate`
advances it one place. While it is at a message, `message` is its text and
the last line has no row; otherwise `message` is `""`. If its position is past
the end of that list (the list got shorter), it shows the first entry. In
other styles `message` is always `""`.

Also in the `new` style, when none of the trains kept on `refresh` are left
and some messages have `no_service`, those alerts take over: `takeover` is
true, and the screen is theirs rather than only the last line. The last line
then goes through each of them twice and nothing else, whatever L is, and
`message` is the one it is at. On a grouped board, where nothing rotates,
`message` is the first of them. Otherwise `takeover` is false.

**The station**

For screens that say where they are, as the sign over a station entrance
does. All three come from the settings and the static tables alone, so they
are the same on every board of a case:
- `station` is the settings stops' names in `stop_names`, in order, with
  repeats dropped after the first and stops without a name left out, joined
  by ` / `: `14 St-Union Sq`, or `Jackson Hts-Roosevelt Av / 74 St-Broadway`.
- `direction` is the stops' direction label (as for a row's `direction`) if
  every settings stop is directional, which is to say its parent in
  `stop_parents` is another stop, and they all have the same label.
  Otherwise it is `""`: for a parent stop, which is both directions, and for
  platforms whose labels differ (at 14 St-Union Sq the southbound L is
  `Brooklyn` and the rest are `Downtown & Brooklyn`).
- `routes` is the routes scheduled at the stops: for each settings stop in
  order, `stop_routes` for its parent (already sorted), with repeats dropped
  after the first. Each has its `bullet`, as for a row. Trains rerouted onto
  the stops without being scheduled there don't add to it.

**Failures and staleness**
- A feed that fails keeps its trains from its last successful fetch, and
  the alerts feed its alerts. The alerts feed never makes the board stale.
- The board is `stale` if any feed for the stops' scheduled routes has never
  been fetched, or was last fetched more than 90 seconds before
  `now`.

## Capturing and regenerating

From the repo root:

```sh
python tests/golden_harness.py capture [case ...]   # needs the static GTFS in data/ and a network
python tests/golden_harness.py regenerate           # rewrite every expected.json from the current code
```

Cases are defined in `CASES` in `tests/golden_harness.py`. Captured feeds are
a moment in time, so recapturing changes a case's trains entirely.

Regenerating changes the spec. Do it only for an intended change, and review
the `expected.json` diffs before committing.
