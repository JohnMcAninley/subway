# The enclosure

A 3D-printed case for Waveshare's 8.8" DSI LCD (used wide, 1920x480) with
the Raspberry Pi 4 on its back. Roadmap package F5; the reasoning is in
`docs/hardware.md` ("The enclosure").

The model is [build123d](https://github.com/gumyr/build123d) (Python, on
the OpenCascade kernel). It reads Waveshare's STEP file, so the panel and
the board drop into the model where they will really sit, and `build.py`
checks that nothing of ours touches them. Every dimension is in
`params.py`.

## Building

From the repo root, once:

```powershell
venv\Scripts\pip install -r enclosure\requirements.txt
```

Then:

```powershell
venv\Scripts\python enclosure\build.py
```

It checks that each part fits the 256 x 256 bed and that the case clears
the panel, the driver board and a stand-in for the Pi. Then it writes these
to `enclosure/build/`, which git ignores:

- `shell`, `cover`, `foot`: `.stl` and `.3mf` files, each lying as it should print
- renders: `case_front.png`, `case_back.png`, `inside_cover_off.png`,
  `exploded.png`, `cover_inside.png`, `on_desk.png`, `on_desk_back.png`,
  `window_corner.png` (a close-up of the window's bevel), `usbc_pocket.png`
  (the plug in the Pi's USB-C, seen from behind with the cover off)
- `drilling_template.pdf`: print it at 100% and check its 100 mm bar

The fit check and the renders need Waveshare's STEP file in
`enclosure/vendor/`. That folder is gitignored because the files are
Waveshare's: download them from the 8.8" DSI LCD's wiki page. Without
them, `build.py --no-step` still builds the parts.

## The parts

| Part | Prints | Notes |
|---|---|---|
| `shell` | 1, face down | The lip over the glass, the walls, vents top and bottom, the USB-C socket's cut-out in the bottom wall, a pocket in the top wall for the plug in the Pi's USB-C, pin holes over the board's three buttons. 247.1 x 82.6 x 37.5; 8.9 mm to spare on the bed, so no brim along its length. |
| `cover` | 1, outside down | Keyholes, eight pads that press the panel forward through foam, and four posts with pins into the driver board's corner stand-offs. |
| `foot` | 2, on its side | Desk brackets. Each hangs on a keyhole with an M4 x 12 (or #8 x ½") bolt and nut, and the case's bottom edge rests on its ledge. |

The case is 247.1 x 82.6 x 40.0 mm. Its window follows the picture, not
the glass. At the glass it is 1.29 mm outside the picture's edge on every
side. That is the margin a pixel's edge needs to be seen 45° off-axis
through the glass, plus the panel's play. From there it is bevelled at
45° (`VIEW_ANGLE`) out to the case's face, so the lip shades no pixel up
to 45° off-axis. A steeper bevel would sag when printed face down. So the
front shows an even face of about 10.6 mm, the bevel, and a 1.3 mm strip
of black glass round the picture.

The top and bottom walls are 7 mm thick to take the cover's screws. The
ends are 3 mm thick so that the case fits the bed.

**Hardware:**
- six M3 x 10 screws for the cover, self-tapping into the walls (or M3
  heat-set inserts: set `COVER_SCREW_PILOT_D = 4.0`)
- foam for the pads: about 3 mm thick, 8 mm squares (EVA or neoprene)
- the panel-mount USB-C socket and its two screws, and a right-angle
  USB-C extension to the Pi whose head fits the pocket (see below)
- for the wall: two #6 or #8 screws and plugs
- for the desk: two M4 x 12 bolts with nuts

**Putting it together:** lay the shell face down. Drop the panel in, glass
first, then put the foam on the pads, and screw the cover on. The cover's
pins go into the driver board's corner stand-offs.

## Choices made

- **Closed back, 40 mm deep.** The Pi's USB/Ethernet stack sets the depth
  (glass face to the top of the USB stack is 34 mm). Those ports face
  sideways (+x, towards the ribbon), not backwards, so cutting the back
  away over them wouldn't let a plug in. It would only save the back wall
  over part of the case and spoil the flat back that the keyholes and the
  feet need. For setup, take the cover off (six screws), or use SSH.
- **The case holds the glass.** The STEP file shows the driver board on two
  strips of EVA foam on the panel's back. Its corner stand-offs (M2.5 x 1.5)
  point backwards and don't reach the panel. So the panel and board are
  held by foam alone, and the case:
  - presses the glass against the lip with pads;
  - carries the board's (and the Pi's) weight on posts.
- **Cover screws in thick top and bottom walls.** Bosses inside the case
  are impossible because the glass fills the whole inside and goes in from
  the back.
- **The cord leaves at the bottom**, from a socket at x = -65, between the
  driver board and the left keyhole. The feet lift the case 24 mm, so a
  straight plug fits under it on a desk.

## To measure when the parts arrive (~16 December)

Check each against `params.py`, change the number there, and rebuild.

1. **Glass:** 240.50 x 68.00 (`GLASS_L`, `GLASS_H`), and how deep the stack
   is from the glass face to the board's back (8.50 in the drawing).
   **Where the picture sits:** light the screen with a white picture and
   measure from each edge of the glass to the lit area. The STEP file has
   it centred: 10.31 at each end and 6.14 at the top and bottom. The
   window clears the picture by only 1.29 on each side, so if the picture
   is off-centre, move the window with it.
2. **Power.** The Pi powers the display, so the stub must power the Pi,
   through a right-angle plug in the Pi's own USB-C. That socket faces the
   top wall, so the plug's head sits in a pocket inside the top wall, and
   its cable turns towards the back and runs inside to the bottom socket.
   - **Buying the plug:** the build prints how much room there is; now
     6.6 mm past the socket's face, 12.5 wide, 6.5 thick. A low-profile or
     flat (FPC) right-angle extension fits; most moulded ones don't.
   - **Once it's here:** set `PLUG_HEAD`, `PLUG_W`, `PLUG_T`, and
     `PI_USBC_FACE` (how far the Pi's socket stands past its board, 1.0
     guessed).
   - **If it is longer than 6.6:** the pocket has to go through the wall,
     with a printed cap.
3. **Which way the Pi sits.** The model has the Pi's USB/Ethernet facing
   +x, the ribbon's end, because the board's DSI socket is by the -x
   stand-offs. If it is the other way round, the walls and pads still
   clear it, but its ports hit the cover's two -x board posts (drop them
   from `BOARD_CORNER_STANDOFFS`), and they then face the USB-C socket
   (check `SOCKET_X`).
4. **The Pi's tallest part** above its board (`PI_TALLEST`, 16.0). This sets
   the depth.
5. **Is the driver board screwed to the panel**, or only stuck by the foam?
   If it is screwed, the posts' pins still do no harm.
6. **The USB-C socket bought:**
   - the cut-out (`SOCKET_CUT`);
   - the screw pitch (`SOCKET_HOLE_PITCH`, 28 guessed);
   - the panel thickness it wants (`SOCKET_PANEL_T`).
7. **The foam:** its thickness (`FOAM_T`), and how hard the pads press.
   Aim for the panel to sit firmly against the lip without bowing.
8. **The three buttons** on the board's top edge are the backlight on/off
   and brightness up and down. Which is which, and does a pin through the
   wall press them cleanly?

Print the shell first and test-fit the bare panel before printing the rest.
