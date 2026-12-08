# Photo coverage

What John's photos of the real screens have covered so far, and what is
still wanted, so the riding can be aimed at the gaps. The photos themselves
stay in `photos/`, which git ignores; what they showed goes in
`docs/references.md`, and the changes they settle go in the roadmap's A2, A4
and C1.

When photos come in: name them `<station>-<screen>-<direction>.jpg`, add a
row to the log, and fill in or tick off the tables below.

Screens: **portrait** (the tall screens on walls and posts), **clock** (the
newer two-line LCD clocks over the platform), **classic** (the older LCD
clocks with a strip), **LED** (the dot-matrix signs).

## Photo log

| File | Station | Direction | Screen | When | Showed |
|---|---|---|---|---|---|
| `125st-lex-portrait-both.jpg` | 125 St (4/5/6) | both | portrait | Oct 2026 | Grouped under "The Bronx" and "Downtown", three trains each |
| `125st-lex-portrait-both-2.jpg` | 125 St (4/5/6) | both | portrait | 7 Dec 2026, 21:05:13 | "The Bronx": 6 Pelham Bay Park and 5 Eastchester-Dyre Av at 0 over "The Bronx"; "Downtown": 6 "Downtown" over Brooklyn Bridge, 4 "Downtown & Brooklyn" over Crown Hts-Utica Av; two "Stops Skipped" under "Upcoming alerts", starting the next morning, with their dates |
| `125st-lex-ours-both.jpg` | 125 St (4/5/6) | both | ours, on John's phone (the page before 7 Dec's commits) | 7 Dec 2026, 21:05:42 | The same trains and headlines, under "The Bronx" and "Downtown & Brooklyn"; no alerts |
| `125st-lex-led-bronx.jpg` | 125 St (4/5/6) | Bronx | LED | Oct 2026 | Parkchester, Eastchester-Dyre Av; broken up by the sign's flicker |
| `125st-lex-led-bronx-2.jpg` | 125 St (4/5/6) | Bronx | LED | Oct 2026 | A clear frame of the same Live Photo: "→1. (6) Parkchester 1min", "←4. (5) Eastchester-Dyre Av 5min"; still too small to count dots |
| `125st-lex-led-downtown-2.jpg` | 125 St (4/5/6) | downtown | LED | Oct 2026 | A sharp frame: dots countable on line 2, "→2. (4) Crown Hts-Utica Av 3min"; line 1 an arriving 5, red-orange, "Flatbush Av-Bklyn Col 0min" (the sign is faulty: the bottom half of line 1 never lights) |
| (not saved yet) | 125 St (4/5/6) | downtown | LED | Oct 2026 | Another frame: "←3. (6) Brooklyn Bridge 3min" |
| `125st-lex-led-downtown.jpg` | 125 St (4/5/6) | downtown | LED | Oct 2026 | A 4 to Crown Hts-Utica Av in full, an arrow before the number; blurred |
| `dekalb-av-clock-south.jpg` | DeKalb Av | south | clock | Oct 2026 | Q "Coney Island / Stillwell Av", R "Bay Ridge / 95 St", track numbers and arrows |
| `dekalb-av-portrait-south.jpg` | DeKalb Av | south | portrait | Oct 2026 | R, B, Q: six trains, the last at 16 min |
| `14st-union-sq-portrait-downtown.jpg` | 14 St-Union Sq (N/Q/R/W) | downtown | portrait | 7 Dec 2026, 12:10:05 | N, Q, W, R, N at 1, 3, 3, 6, 6 min: "Downtown & Brooklyn" over "Coney Island" and "Bay Ridge-95 St", a W "Downtown" over "Whitehall St"; two alerts under "Happening now" |
| `14st-union-sq-ours-downtown.jpg` | 14 St-Union Sq (N/Q/R/W) | downtown | ours, on John's phone | 7 Dec 2026, 12:10:08 | Q, R, N, Q at 0, 0, 0, 3 min, "Bay Ridge" where the real one says "Bay Ridge-95 St"; no W; the same two alerts |
| `14st-union-sq-portrait-downtown-2.jpg` | 14 St-Union Sq (N/Q/R/W) | downtown | portrait | 8 Dec 2026, 12:06:57 | R, N, R, Q, W at 0, 2, 5, 5, 8 min; the N over "86 St-Gravesend"; "Delays" for the N and W, and a planned "Part Suspended" N with a blue badge over "Dec 8, Tuesday, 9:45 AM to 3:00 PM" |
| `14st-union-sq-ours-downtown-2.jpg` | 14 St-Union Sq (N/Q/R/W) | downtown | ours, on John's phone | 8 Dec 2026, 12:07:00 | R, N, Q, R at 0, 1, 5, 5 min: four rows over a gap, the N over "86 St"; the same alerts, the planned one with a red badge and no dates |
| `33st-portrait-uptown.jpg` | 33 St (6) | uptown | portrait | 7 Dec 2026, 20:51:10 | Six 6 trains at 1, 6, 12, 16, 21, 26 min, all "Uptown & The Bronx" over Pelham Bay Park or Parkchester; "No active alerts" with a check mark |
| `33st-ours-uptown.jpg` | 33 St (6) | uptown | ours, on John's phone | 7 Dec 2026, 20:51:05 | Four trains at 1, 5, 11, 16 min, the same headings; no alerts panel |
| `36st-bk-portrait-manhattan.jpg` | 36 St (Brooklyn) | Manhattan | portrait | Oct 2026 | D, R, N all "Manhattan"; five trains with room for a sixth, the last at 16 min |

Seen before the log was kept (in `docs/references.md`): a 2 at Franklin Av,
an N at Broadway in Astoria, an F at 75 Av, and the photos on Wikimedia
Commons and in Adam Fisher-Cox's write-up.

## A2: headlines on the newer screens

How `core/headline.py` heads a train, by where it is and where it is going,
and what has been seen of each.

| Situation | What we show | Seen | Still wanted |
|---|---|---|---|
| Manhattan, staying in Manhattan | "Uptown" or "Downtown" over the terminal | 6 to Brooklyn Bridge at 125 St; W to Whitehall St at Union Sq | an uptown train ending in Manhattan (1 to 137 St, A/C to 168 St) |
| Manhattan, going on to another borough | "Downtown & Brooklyn" over the terminal | 4 and 5 at 125 St; R at 49 St (write-up); N, Q, R at Union Sq; 6 at 33 St ("Uptown & The Bronx") | "Uptown & The Bronx" or "& Queens" on a platform labelled so (1, 2/3, A, D, E, F, N/W, 7) |
| Manhattan, platform labelled with a borough | terminal over the borough | 4, 5, 6 at 125 St ("The Bronx") | |
| Brooklyn into Manhattan | "Manhattan" alone | 2 at Franklin Av; D, N, R at 36 St | an A/C, F, J/Z, L or Q, to be sure it holds for every line |
| Queens into Manhattan | "Manhattan & Brooklyn" (or the borough it ends in) | N at Astoria: as ours; F at 75 Av: "Manhattan" alone | an E, M, R, 7 and another F, to tell rule from exception |
| The Bronx into Manhattan | "Manhattan & Brooklyn" for a 2/4/5 | none | a 2, 4, 5, B/D or 6 in the Bronx |
| Not going to Manhattan | terminal over the borough, or over the rest of a shortened name | B, Q, R at DeKalb Av | a G, an L in Brooklyn, an A or S in the Rockaways |
| Shuttles and Staten Island | terminal over the borough | none | 42 St, Franklin Av and Rockaway shuttles, the SIR |
| Grouped headings | the platform's direction label, "Uptown" or "Downtown" alone | "Downtown" at 125 St (twice), where the label is "Downtown & Brooklyn" | another grouped screen in Manhattan, uptown |

Alerts: does the `line_alerts` setting (alerts the MTA lists for a station
though they are about stops further along) match what other screens show,
for alerts in effect too? Seen once, at 125 St, for upcoming ones.

Notes we can't work out from the feeds, not yet in:

- [ ] an A or E to the airport: the plane and "JFK"
- [ ] the F "via Court Square" (75 Av, seen once)
- [ ] an H ending at Broad Channel

## A4: how far ahead the screens list trains

`max_minutes` is 30. What would settle it: a screen with spare rows, and the
time the next train then appears or arrives.

| Station | Screen | Trains shown | Last shown | Spare rows? |
|---|---|---|---|---|
| 125 St (4/5/6) | portrait, grouped | 3 + 3 | 4 min | no (full groups) |
| DeKalb Av | portrait | 6 | 16 min | no |
| 14 St-Union Sq | portrait | 5 | 6 min | no (five rows, alerts below) |
| 14 St-Union Sq, again | portrait | 5 | 8 min | no (five rows, two alerts below) |
| 33 St (6) | portrait | 6 | 26 min | no (six rows, no alerts): any cutoff is above 26 |
| 36 St (Brooklyn) | portrait | 5 | 16 min | yes, one: the next train was past some cutoff, or far off |

Wanted: a quiet platform or a late-night screen with spare rows, noting the
time the next train turns up; a classic or LED clock's last rotating train.

## C1: the LED signs

- [x] a line close enough to count the dots: 125 St downtown. Capitals 11 dots,
  lowercase 8, strokes 2, as ours
- [x] how many dots across a sign is: about 256 (125 St), now drawn so
- [ ] the letter shapes, dot for dot: the real ones are about 15% wider than ours.
  Wanted: a photo from straight on, with as many different letters and digits as
  possible (narrow ones too: `i`, `l`, `1`), to redraw the whole set evenly
- [x] a route bullet's size: about 13 dots tall (ours 15), the route unlit
- [ ] the route inside a bullet, dot for dot
- [ ] the express diamond
- [x] an arriving train's colour: red-orange at 125 St (with red at Nevins St and
  amber at Times Sq); now drawn red-orange
- [ ] an idle sign (the date and time)
- [x] long terminals shown whole: Crown Hts-Utica Av, Eastchester-Dyre Av
- [x] terminals shortened though they would fit: "Brooklyn Bridge" (125 St)
- [x] an arrow before the line number, at 125 St, pointing each train's way
- [x] the rotating line numbered by its train ("4."), and `1min` with no space

## Terminal names

Every terminal in the schedule, as the screens show it. "Whole" means the
full name was seen; blank means not seen yet. Worth looking out for most:
the long ones, which are the likeliest to be shortened.

| Terminal | Routes | Newer screens | LED |
|---|---|---|---|
| 137 St-City College | 1 | | |
| 145 St | B | | |
| 149 St-Hostos | 4 | | |
| 168 St | A C | | |
| 215 St | 1 | | |
| 3 Av-138 St | 6 | | |
| 34 St-Hudson Yards | 7 | | |
| 34 St-Penn Station | 3 | | |
| 8 Av | L | | |
| 86 St (Gravesend) | W, and N when cut back | "86 St-Gravesend" under "Downtown & Brooklyn" (Union Sq, an N), though the feed says "86 St" | |
| 96 St | N Q R | | |
| Astoria-Ditmars Blvd | N W | whole (36 St, under "Manhattan") | |
| Bay Pkwy | D R W | | |
| Bay Ridge-95 St | R | "Bay Ridge" over "95 St" (DeKalb Av); whole under "Downtown & Brooklyn" (Union Sq) | |
| Bedford Park Blvd | B | | |
| Bedford Park Blvd-Lehman College | 4 | | |
| Bowling Green | 4 5 | | |
| Brighton Beach | B Q | whole (DeKalb Av) | |
| Broad Channel | H | | |
| Broad St | J Z | | |
| Broadway Junction | J | | |
| Brooklyn Bridge-City Hall | 6 | "Brooklyn Bridge" under "Downtown" (125 St) | "Brooklyn Bridge" (125 St) |
| Canarsie-Rockaway Pkwy | L | | |
| Church Av | F G | | |
| Coney Island-Stillwell Av | D F N Q | "Coney Island" over "Stillwell Av" (DeKalb Av); "Coney Island" under "Manhattan" (75 Av) and "Downtown & Brooklyn" (Union Sq) | |
| Court Sq | G | | |
| Crown Hts-Utica Av | 4 5 | whole (125 St, under "Downtown & Brooklyn") | whole |
| Delancey St-Essex St | M | | |
| Dyckman St | 1 A | | |
| E 180 St | 5 | | |
| Eastchester-Dyre Av | 5 | whole (125 St) | whole |
| Euclid Av | A C | | |
| Far Rockaway-Mott Av | A | | |
| Flatbush Av-Brooklyn College | 2 5 | whole (125 St, under "Downtown & Brooklyn") | "Flatbush Av-Bklyn Col" (Wikimedia) |
| Flushing-Main St | 7 | | |
| Forest Hills-71 Av | M R | whole (36 St, under "Manhattan") | |
| Franklin Av | S | | |
| Grand Central-42 St | S | | |
| Great Kills | SIR | | |
| Gun Hill Rd | 5 | | |
| Harlem-148 St | 3 | | |
| Inwood-207 St | A | | |
| Jamaica Center-Parsons/Archer | E J Z | | |
| Jamaica-179 St | E F | | |
| Kings Hwy | F | | |
| Kingsbridge Rd | B | | |
| Mets-Willets Point | 7 | | |
| Middle Village-Metropolitan Av | M | | |
| Myrtle Av | M | | |
| Myrtle-Wyckoff Avs | L | | |
| Nereid Av | 5 | | |
| New Lots Av | 2 3 4 | | |
| Norwood-205 St | D | whole (36 St, under "Manhattan") | |
| Ozone Park-Lefferts Blvd | A | | |
| Parkchester | 6 | whole (125 St, 33 St) | whole |
| Pelham Bay Park | 6 | whole (33 St, under "Uptown & The Bronx") | |
| Prospect Park | S | | |
| Queens Plaza | R | | |
| Rockaway Blvd | H | | |
| Rockaway Park-Beach 116 St | A H | | |
| South Ferry | 1 | | |
| St George | SIR | | |
| Times Sq-42 St | S | | |
| Tottenville | SIR | | |
| Van Cortlandt Park-242 St | 1 | | |
| Wakefield-241 St | 2 | seen at Franklin Av, wording not noted | |
| Whitehall St-South Ferry | R W | "Whitehall St" under "Downtown" (Union Sq) | |
| Woodlawn | 4 | whole (125 St) | |
| World Trade Center | E | | |

## Seen in passing

Things the photos show that no package covers yet:

- The portrait screens' alerts panel says "All elevators operational" at the
  right of its heading.
- The two-line clock at DeKalb Av has the track number and an arrow before
  each bullet; the LED signs have an arrow before the number. We show
  neither (`docs/references.md` says why).
- Trains that had left still on our board: at Union Sq ours showed a Q and an
  R at 0 min that had just gone (John watched them leave), and three trains
  at 0 min where the platform has two tracks. See "When a train has left" in
  `docs/references.md`.
