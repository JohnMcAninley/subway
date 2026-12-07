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
  `exploded.png`, `cover_inside.png`, `on_desk.png`, `on_desk_back.png`, `on_desk_side.png`, `foot_out.png`,
  `window_corner.png` (a close-up of the window's bevel), `cord_slot.png`
  (the cord's plug going into the Pi through the bottom wall)
- `drilling_template.pdf`: print it at 100% and check its 100 mm bar

The fit check and the renders need Waveshare's STEP file in
`enclosure/vendor/`. That folder is gitignored because the files are
Waveshare's: download them from the 8.8" DSI LCD's wiki page. Without
them, `build.py --no-step` still builds the parts.

## The parts

| Part | Prints | Notes |
|---|---|---|
| `shell` | 1, face down | The lip over the glass, the walls, vents top and bottom, a slot in the bottom wall for the cord's plug, straight into the Pi, pin holes in the bottom wall over the board's three buttons (the backlight on/off and brightness up and down). 247.1 x 82.6 x 37.5; 8.9 mm to spare on the bed, so no brim along its length. |
| `cover` | 1, outside down | Keyholes, eight pads that press the panel forward through foam, and four posts with pins into the driver board's corner stand-offs. |
| `foot` | 2, on its outside face | The desk feet: flaps that fold flush into pockets by the front edge of the wall that is underneath on the desk, and flip down to lean the clock back 12°. Each turns on a 2 mm pin. |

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
- a USB-C power cable whose plug's moulding passes a 14 x 8.5 mm slot
  (most do), and a good 5.1 V, 3 A supply
- for the wall: two #6 or #8 screws and plugs
- for the desk feet: two 2 mm pins 28 mm long (steel, or a length of
  1.75 mm filament)

**Putting it together:** put each foot in its pocket and push its pin in
from the case's end until it is flush (a drop of glue holds a filament
pin). Lay the shell face down. Drop the panel in, glass
first, then put the foam on the pads, and screw the cover on. The cover's
pins go into the driver board's corner stand-offs.

## Choices made

- **Closed back, 40 mm deep.** The Pi's USB/Ethernet stack sets the depth
  (glass face to the top of the USB stack is 34 mm). Those ports face
  sideways (+x, towards the ribbon), not backwards, so cutting the back
  away over them wouldn't let a plug in. It would only save the back wall
  over part of the case and spoil the flat back that the keyholes and the
  wall needs. For setup, take the cover off (six screws), or use SSH.
- **The case holds the glass.** The STEP file shows the driver board on two
  strips of EVA foam on the panel's back. Its corner stand-offs (M2.5 x 1.5)
  point backwards and don't reach the panel. So the panel and board are
  held by foam alone, and the case:
  - presses the glass against the lip with pads;
  - carries the board's (and the Pi's) weight on posts.
- **Cover screws in thick top and bottom walls.** Bosses inside the case
  are impossible because the glass fills the whole inside and goes in from
  the back.
- **The screen is turned over** (`PANEL_TURNED`), so the Pi's USB-C faces
  the bottom wall, and the cord plugs straight into the Pi through a slot
  there.
  - **Why:** the Pi powers the display. As Waveshare draws it, the Pi's
    USB-C faces the top wall 2 mm away, with no room for a plug.
  - **What it costs:** nothing in software. The panel is upright, so the
    picture and the touch turn 270° instead of 90°.
  - **What you get:** any cable, full current, the Pi's own protection,
    and no socket or stub.
- **On the desk, the clock stands upside down on two flip-down feet.** The
  cord then leaves from the top, so nothing is under the clock. A
  right-angle USB-C cable whose plug points backwards drops the cord down
  behind it. The picture and the touch turn 90° on the desk and 270° on
  the wall, so moving it means changing that setting. The board's buttons
  come out on top.
  - **The feet are under the front edge**, not behind, because the case is
    front-heavy: leaning back 12° on its back edge, its centre of mass is
    still about 16 mm in front of that edge, so it needs holding up at the
    front. A leg behind would only work leaning back about 31°.
  - **They flip down 12° past square** and stop against the pocket's front
    edge, so they stand upright and the clock's weight holds them open.
  - **A firm push** near the top of the screen (about 0.6 N) could tip it
    backwards. If that happens in use, add a flip-out leg on the back.

## To measure when the parts arrive (~16 December)

Check each against `params.py`, change the number there, and rebuild.

1. **Glass:** 240.50 x 68.00 (`GLASS_L`, `GLASS_H`), and how deep the stack
   is from the glass face to the board's back (8.50 in the drawing).
   **Where the picture sits:** light the screen with a white picture and
   measure from each edge of the glass to the lit area. The STEP file has
   it centred: 10.31 at each end and 6.14 at the top and bottom. The
   window clears the picture by only 1.29 on each side, so if the picture
   is off-centre, move the window with it.
2. **The cord's plug and the Pi's USB-C.**
   - **The plug's moulding:** it must pass the 14 x 8.5 slot (`CORD_SLOT`).
     Measure the cable that will be used.
   - **The Pi's socket:** how far it stands past the Pi's board
     (`PI_USBC_FACE`, 1.0 guessed).
   - **The fit:** with the panel in, check that the slot lines up with the
     socket and the plug goes fully home.
3. **Which way the Pi sits.** The model has the Pi's USB/Ethernet facing
   +x, the ribbon's end, because the board's DSI socket is by the -x
   stand-offs. If it is the other way round:
   - its ports hit two of the cover's board posts (drop them from
     `BOARD_CORNER_STANDOFFS`);
   - its USB-C is on the other long edge, so it already faces the bottom
     with the panel as Waveshare draws it. Set `PANEL_TURNED = False` and
     move the cord's slot to the USB-C's new place (`PI_USBC_X`, and the
     slot's wall).
4. **The Pi's tallest part** above its board (`PI_TALLEST`, 16.0). This sets
   the depth.
5. **Is the driver board screwed to the panel**, or only stuck by the foam?
   If it is screwed, the posts' pins still do no harm.
6. **The foam:** its thickness (`FOAM_T`), and how hard the pads press.
   Aim for the panel to sit firmly against the lip without bowing.
7. **The three buttons** on the board's top edge (under the case, the
   screen being turned over) are the backlight on/off and brightness up
   and down. Which is which, and does a pin through the wall press them
   cleanly?

Print the shell first and test-fit the bare panel before printing the rest.
