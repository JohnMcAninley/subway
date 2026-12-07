# The device

Notes from 2026-12-06 on the hardware for the first clock, a gift, and its
enclosure: what was weighed and what is leaned towards. Prices and stock are
as read that day. The board and the screen aren't bought yet; once they are,
this records the choice and the roadmap's lanes (see `docs/roadmap.md`) can
start.

## The board

| Board | Memory | For the clock | Notes |
|---|---|---|---|
| Pi 1 Model B, B+, Zero W | 512 MB or less | No | A single ARMv6 core. Raspberry Pi OS offers no Chromium for it, so the web front end can't be tried, and the core's work (430 KB of feeds every 10 seconds, the schedule tables at startup) is a lot for it. The old board on hand is an original Model B. |
| Zero 2 W | 512 MB | Yes, tightly | The original target. Sold out in the US; Digi-Key expected 400 around 22 March 2027. No DSI port. |
| Pi 3 Model A+ | 512 MB | Yes, tightly | The same memory as the Zero 2 W, so the closest stand-in for one. |
| Pi 3 Model B | 1 GB | Yes | 1.2 GHz, Wi-Fi on 2.4 GHz only. |
| Pi 3 Model B+ | 1 GB | Yes | 1.4 GHz, Wi-Fi on 2.4 and 5 GHz. $40 at Pi Shop US, in stock. |
| Pi 4 Model B 2 GB | 2 GB | Yes, with room | $67.50 at Pi Shop US, 789 in stock. Needs a 3 A USB-C supply and micro-HDMI for a monitor. |
| Pi 5 | 1 GB and up | More than needed | Needs a 5 A supply and cooling, and costs the most. |

The lean is a **Pi 4 2 GB**: the screens below are surest on it (the 8.8"
bar's maker names the Pi 4 and 5, not the 3), and the headroom gives a kiosk
browser the best chance, which decides H5 (Qt or web). 1 GB is enough for
either front end; at 512 MB the browser is the open question. Neither front
end's memory use has been measured yet.

## The screen

The shape decides which styles fit: a 4:1 bar is the platform countdown clock
(1920x480, for `classic` and `led`); an upright 9:16 screen is the entrance
screens (1080x1920, for `new` in portrait). The plan is a best choice for
each shape, then to pick one.

### Wide

| Screen | Shape | Touch | Link | Price | For | Against |
|---|---|---|---|---|---|---|
| **Waveshare 8.8" DSI touch** (480x1920, turned on its side) | 4:1, the real clock's | Yes, capacitive | DSI | about $57–60 | The real shape, with touch. One ribbon to the Pi, which powers it. Cheapest. A bare panel, for a case of our own. | Waveshare names the Pi 4 and 5 only; the Pi 3 is claimed by a reseller. No Zero 2 W (no DSI port). The panel is upright, so the picture and the touch both have to be turned 90°. Mounting holes not yet known. May ship from China. |
| Waveshare 8.8" Side Monitor | 4:1 | No | HDMI | about $67–70 | The real shape, in a finished metal case with a speaker. Any Pi. | No touch. The Pi Hut lists it as discontinued. The resolution has to be set by hand. The Pi is a second box with cables between. |
| Waveshare 7.9" HDMI touch (1280x400) | 3.2:1 | Yes, over USB | HDMI | about $79–90 | Any Pi, a Zero 2 W included with an adapter. The shape of the `--dev` 1920x600 preset. | Not the real shape. Three cables (HDMI, USB for touch, power). |
| Unbranded 8.8" 1920x480 HDMI touch bars (Walmart and the like) | 4:1 | Said to | HDMI | varies | HDMI and the real shape. | No datasheet or touch details; not something to build a gift on. |

**Leaning towards the 8.8" DSI touch panel, bare, in a printed case.**

#### Waveshare's, from Amazon, over DFRobot's

The 8.8" bar to be bought is **Waveshare's 8.8" DSI LCD, from Amazon**
(about $100, arriving about 16 December). Raspberry Pi's kernel drives it
with no driver of our own (`dtoverlay=vc4-kms-dsi-waveshare-panel,8_8_inch`),
so kernel updates can't leave the gift's screen dark, and it works with a Pi
5 too. It arrives 3–6 days later than DFRobot's would, which was the case
for DFRobot's while the hand-over was fixed at 20 December; on 2026-12-06
John said it can slip a few days, and that settled it. The bring-up checks
that one line first; the enclosure waits for Waveshare's drawing or the part
itself.

DFRobot's FIT0941, weighed and set aside, for the record: $72, in stock in the US with free shipping in 3–7 days (Waveshare's
own ships slowly from China; Amazon's had it for about $100, arriving 16
December). On 2026-12-06 its page said "Only 2 Left". From its
[page](https://www.dfrobot.com/product-2828.html) and
[wiki](https://wiki.dfrobot.com/fit0941/):

- **Driver, the risk, and smaller than it looked.** It needs DFRobot's own driver, a `.deb` built
  against the kernel's headers, for "6.1.x.x and 6.6.x.x" only, 64-bit
  only, dated March 2024. Raspberry Pi OS is now on 6.18 (Trixie). So
  either the driver builds on 6.18 (untested by anyone that could be found),
  or the Pi runs an older Bookworm image on 6.6 with the kernel held back
  from updates. DFRobot names the Pi 4B, 3B+ and 3B, and its forum says not
  to try a Pi 5. Waveshare's 8.8" panels, by contrast, need no driver of
  their own: `vc4-kms-dsi-waveshare-panel,8_8_inch` and
  `vc4-kms-dsi-waveshare-panel-v2,8_8_inch_a` are in Raspberry Pi's kernel
  (checked in `rpi-6.12.y` and `rpi-6.18.y`).
- **What the driver is** (its package read, not run, on 2026-12-06). It is
  not a Waveshare board underneath: its controller answers at I2C 0x1e with
  its own two registers (0x01 backlight, 0x02 power), where Waveshare's is at
  0x45 with others (0xab, 0xad, 0xc0...); the timings differ (66.3 MHz
  against 83.3 MHz), and the touch chip sits at 0x5d, not 0x14. So
  Waveshare's overlay won't drive it. The glass may be the same; the board
  isn't. The package is source, GPL, two small modules (`panel-dfrobot-dsi`,
  about 250 lines, written after Raspberry Pi's touchscreen driver, and
  `dfrobot_gt911`, a polled touch driver) plus an overlay
  (`vc4-kms-dsi-dfrobot`, on DSI1, two lanes). Every kernel call it makes is
  one Waveshare's driver in `rpi-6.18.y` still makes the same way, so the
  6.6 source should build on 6.18 unchanged. Its installer won't, though:
  - it picks the source by `uname -r` containing "6.1" or "6.6", and
    "6.18" contains "6.1", so it builds the 6.1 source, whose probe
    function has the old two-argument form and won't compile;
  - it depends on `raspberrypi-kernel-headers`, the old name for the
    headers package (now probably `linux-headers-rpi-v8` on a Pi 4);
  - the modules are built once, by hand, so each kernel update leaves the
    screen dark until they are rebuilt.

  So for the gift: build the 6.6 source ourselves, packaged with DKMS so it
  rebuilds itself on kernel updates (the code is GPL, so it can live in
  `device/`), on the current Raspberry Pi OS. Bring-up (lane 1) checks this
  first; the fallback is the Bookworm image on 6.6 with the kernel held.
- **Touch:** a GT911, five points, capacitive. Rotation is set in Screen
  Configuration (DSI-1, with the touchscreen bound to it); the kiosk will
  need the same done without the desktop's tools.
- **Backlight:** 0–255 in `/sys/class/backlight/dfrobot/brightness`, so
  dimming at night is possible.
- **Power:** USB-C on the driver board, about 700 mA, and two spring pins
  that meet the Pi's 5 V and GND pins, so one supply runs both, into either
  board's socket. The pins are rated 1.5 A, less than a Pi 4 may draw, so
  feed the Pi's own socket with a 3 A supply rather than the screen's.
- **Size:** 64.3 x 231.3 x 18 mm; viewing area 54.72 x 218.88 mm (0.114 mm
  pixels, about 220 per inch). The Pi bolts to stand-offs on the driver
  board (58 x 49 mm, the Pi's own pattern); a 50 mm DSI ribbon and eight
  M2.5x6 screws come with it. 278 g.
- **Drawings:** a dimensioned PDF, CAD and STEP files are on the wiki, so the
  enclosure (lane 4) can start before the panel arrives.

At this size the styles are as drawn at 1920x480 (`capture.py`'s default):
the classic style's letters are about 11 mm tall.

### Portrait

| Screen | Shape | Touch | Link | Price | For | Against |
|---|---|---|---|---|---|---|
| **Raspberry Pi Touch Display 2, 7"** (720x1280) | 9:16, upright as made | Yes | DSI | $60 | Raspberry Pi's own, made until at least January 2030, works with the Pi 3, 4 and 5. Four M2.5 stand-offs on the back for the Pi, and printable cases, stands and wall mounts already exist. Sold by US resellers. | Small next to the real screens. No Zero 2 W. 720x1280 isn't one of the `--dev` sizes yet. |
| Touch Display 2, 5" | 9:16 | Yes | DSI | $40 | Cheaper. | Smaller still, and a different hole layout, so the cases for the 7" don't fit. |
| A 1080p HDMI monitor, turned upright | 9:16 | Some | HDMI | more | Big, like the real thing. | Bulky, dearer, and more cables. |

The best portrait choice is the **7" Touch Display 2**.

### HDMI or DSI

DSI for a finished clock: one ribbon carries the picture and the touch, the Pi
powers the screen and sits on its back, and the whole clock has one power
cord. HDMI works with any Pi and doubles as a monitor for the PC, but needs
an HDMI cable, a USB cable for touch, and often power of its own. The price
of DSI is that a Zero 2 W, which has no DSI port, can't replace the Pi later.

### Touch

Worth having. The settings menu already takes taps as clicks; what touch
lacks is a way to choose a station without typing (E4). That is a smaller
job than the phone settings page (F3), and lets the owner change things on
the clock itself.

## The enclosure

3D printed for the gift; perhaps machined later. A bare panel and the Pi in
one case, with one cord, rather than a finished monitor with the Pi as a
second box behind it. The case can't be finished until the parts are in hand
to measure and test-fit, so the screen's delivery is the critical path.

- **A parametric model in the repo** (build123d, in `enclosure/`): panel size,
  bezel, the Pi's holes, the ribbon's slot, vents, the power socket. The
  maker's drawings to start; measured numbers once the parts arrive. The
  machined version can come from the same model.
- **Wall:** two keyholes at the same height, as far apart as the case
  allows, so that it hangs level and the cord can't twist it. Recessed, for
  #6 or #8 wall screws (a hole of about 9 mm for the head, a slot of 4.5 mm).
  A longer slot does nothing for level, as the weight pulls each screw to the
  slot's end; a printed paper template with the two holes and a level line
  does. If it must be adjustable after drilling, a printed rail (a French
  cleat) screws to the wall through vertical slots, is levelled, and the
  clock hooks onto it, and can slide along it.
- **Desk:** a printed foot or stand that clips or screws on, and comes off
  for the wall.
- **VESA:** not on the bar, which at about 55 mm tall is too short for the
  smallest pattern (75x75 mm). On the portrait case, four M4 heat-set
  inserts at 75x75 cost little and allow an arm.
- **Hanging:** the real countdown clocks hang from the ceiling; a bracket for
  that would be the most faithful mount for the bar, if there is somewhere
  to hang it.
- **Power:** a panel-mount USB-C socket in the case, rated 3 A or more (5 A
  is better), with a stub of 10–20 cm to the Pi, so any cable and charger
  will do and a tug on the cord pulls on the case, not the Pi's socket. A
  power-only socket is fine. A Pi 4 wants a steady 5.1 V at 3 A, and every
  connector loses a little: use a good 3 A supply (the official one gives
  5.1 V), and check with `vcgencmd get_throttled` while the clock runs. The
  socket usually needs two M3 holes and a rectangular cut-out; measure the
  one bought. The fallback is the cord straight through a slot, with a
  printed clamp inside so a pull can't reach the Pi.
- **The cord leaves at the bottom**, routed inside the case with a short
  right-angle cable, rather than by turning the screen over. Turning it over
  means rotating the picture in the Pi's display settings and the touch to
  match, and the boot messages upside down. The clock has no screen-rotation
  setting of its own (its `rotation` is which trains the last line goes
  through). Turn it over only if the parts leave no cleaner way.
- **Vents** at the top and bottom: a Pi 4 behind a screen gets warm, more so
  flat against a wall.

### The panel's measurements

From Waveshare's drawing of the 8.8" DSI LCD (dated 2024-10-25; the drawing
and the STEP file are in `enclosure/vendor/`, which git ignores, as they are
Waveshare's). In millimetres, the panel lying wide, as the clock shows it,
with the ribbon at the right; check them against the part once it is here:

- **Glass:** 240.50 x 68.00 (±0.1), corners of radius 2. The panel behind
  is a little smaller, so the glass is the lip the front of the case holds.
- **Picture:** 219.88 x 55.72 (±0.2), centred on the glass (STEP): the
  border is 10.31 at each end and 6.14 at the top and bottom.
- **Depth:** 6.45 from the face of the glass to the back of the panel (the
  glass 0.70 of it), and 8.50 to the back of the driver board's PCB (the
  drawing's 8.50 is that, STEP). The board's tallest part on its back
  reaches 10.99. Two flex tails stand 1.3–2.4 proud of the panel's back
  near the ribbon's end (x 88–119 from the middle).
- **Driver board,** on the back: 109.00 x 64.00, its left edge 68.45 from
  the glass's left end. Four M2.5 holes 101.00 x 57.00 apart, 4.00 in from
  its left edge, carry stand-offs 1.5 long (H1.5) that point backwards,
  away from the panel (STEP). Its own USB-C is at its left edge, facing
  left. Three buttons sit on its top edge: the backlight on/off and
  brightness up and down.
- **The Pi** goes on four M2.5 stand-offs 8 mm high (H8) on that board, at
  the Pi's own 58.00 x 49.00, the first column 15.50 from the board's left
  edge. The Pi 4 is 85 x 56, so it lies within the glass's 68 of height:
  its top edge 2 from the glass's. The board's DSI socket is beside the
  left column, so the Pi's DSI end is at the left and its USB and Ethernet
  face right, towards the ribbon (inferred: the STEP file has no Pi and no
  pogo pins). The Pi's USB-C and HDMI then face the top.
- **Ribbon:** the DSI ribbon leaves the board's right end and folds over
  towards the glass's right end; leave room for that fold.

**Holding it.** The panel itself (a HannStar HSD088IPW1-A, by the STEP
file's names) has no holes or ears. The driver board sits on two strips of
EVA foam on the panel's back, and its four corner stand-offs (M2.5 x 1.5)
point backwards, not into the panel: in the STEP file the board is held by
the foam alone. Look at the part to confirm. So the case holds the glass: a front lip
over the border (which is 6–10 mm; the model's lip reaches to just outside
the picture, below), the panel
pressed forward from behind by ribs with a little foam, and the back cover
screwed to stand-offs that take the Pi's and the board's weight. If the
board turns out to be screwed to the panel, the corner holes can carry the
back cover too. A frameless front (the glass's edge showing, held by VHB
tape on the panel's back) is possible but harder to take apart.

**Printing.** John's printer is a Bambu with a 256 x 256 mm bed. The case
is about 240.5 + 2 x 0.3 (clearance) + 2 x 3 (walls) ≈ 247 mm long, so it
fits in one piece, lying face down so the front takes the plate's finish,
with no room for a brim along its length. If that's too tight, the case
fits across the bed's diagonal (362 mm), or it splits in two behind the
panel.

So the case's depth is about 8.5 (panel and board) + 8 + 1.4 (the Pi's
board) + the Pi 4's tallest part, its USB stack (about 16) ≈ 34 mm from
the glass's face before air and the back wall. Too deep to hide the Pi's
USB and Ethernet sockets completely in a slim case, so either the back is
cut away over them or the case is about 40 mm deep. Neither is needed, but
USB is handy for a keyboard while setting it up.

### The model (F5)

`enclosure/` holds the model (build123d, which reads the STEP file and
checks the fit against it), with every dimension in `enclosure/params.py`
and how to build and print it in `enclosure/README.md`. What it settles:

- **Closed back, 40.0 deep; 247.1 x 82.6 in all.** The Pi's USB and
  Ethernet face sideways, towards the ribbon, so cutting the back away
  over them wouldn't let a plug in. The flat back suits the keyholes and
  the foot. For setup, the cover comes off (six screws), or use SSH.
- **Walls:**
  - **ends:** 3 thick, so the case fits the bed with 8.9 to spare;
  - **top and bottom:** 7 thick, to take the cover's M3 screws. Bosses
    inside are impossible: the glass fills the whole inside and goes in
    from the back.

- **The window follows the picture, not the glass.** A lip over only the
  glass's edge would leave a strip of black glass between it and the
  picture: 7.8 wide at the ends but 3.6 at the top and bottom. So the lip
  reaches to 1.29 outside the picture: the margin a pixel's edge needs to
  be seen 45° off-axis through the glass, plus the panel's play in its
  pocket. It is bevelled at 45° through its 1.6 thickness, so it shades
  nothing up to 45° off-axis. The panel is viewable to ~85°, but a bevel
  that steep would be 18 wide, and printed face down its face would sag
  past ~45°. Seen from the front, there is an even plastic face of about
  10.6, then the bevel (1.6), then 1.3 of black glass. The lip holds 9.0
  of the glass at the ends and 4.85 at the top and bottom. `VIEW_ANGLE`
  sets it all.
- **The panel** is pressed against the lip by eight pads on the cover,
  each with ~3 mm of foam, clear of the board, the ribbon and the flex
  tails. Four posts on the cover go under the board's corner stand-offs,
  with a pin into each, so the board's and the Pi's weight doesn't hang
  on the foam tape.
- **Mounting:** two keyholes 184 apart in the cover, for #6 or #8 screws,
  as high as the cover allows: the screws sit 26 above the middle, 15.3
  below the top edge. With the screws high, the clock's weight (about
  20 out from the wall) presses its bottom edge flat against the wall
  instead of tipping it off the heads. A paper template
  (`drilling_template.pdf`) marks the holes and a level line. For the desk, two
  printed brackets hang on the same keyholes with M4 bolts. They lean the
  clock back 12° and lift it 24 so a straight plug fits under it.
- **Power:** the panel-mount USB-C socket is in the bottom wall, between
  the driver board and the left keyhole.
- **Printing:** three parts:
  - **shell:** face down;
  - **cover:** outside down;
  - **foot:** on its side, two of them.

Open, until the parts are here (`enclosure/README.md` lists what to
measure):

- **Power:** the Pi powers the display (John, 2026-12-07), so the stub from
  the bottom socket must power the Pi. The Pi's own USB-C faces the top
  wall, 2 mm from it. Chosen (2026-12-07): **a right-angle plug in the
  Pi's own socket**, keeping the Pi's fuse and protection. The model has a
  pocket for its head inside the top wall (option 2 below), with the top
  vents left out over it. The head may stand at most **6.6 mm** past the
  socket's face, 12.5 wide and 6.5 thick, with the cable turning towards
  the back. So buy a low-profile or flat (FPC) right-angle USB-C
  extension, ideally ending in a panel-mount female for the bottom socket.
  If the plug bought is longer, the pocket would have to go through the
  wall and wear a printed cap. The two ways that were weighed:
  1. **The GPIO pins.** Use a panel-mount USB-C socket with
     wire leads, ending in a 2-pin Dupont housing on pins 4 (5 V) and 6
     (GND).
     - **No change to the case:** the header is on the Pi's bottom edge,
       about 40 mm from the socket.
     - **Fewer joints:** it loses less voltage than a USB-C plug and its
       cable.
     - **The cost:** it skips the fuse and protection behind the Pi's own
       USB-C. That's fine with a good 5.1 V, 3 A supply, and the Pi still
       reports under-voltage.
  2. **A right-angle USB-C plug into the Pi's own socket (chosen).** A
     pocket from inside the 7 mm top wall, leaving a 1.2 mm skin, gives
     the plug 6.6 mm of room. Then a USB-C extension whose male end turns
     towards the back runs round inside to the bottom. This keeps the
     Pi's protection, but the plug must fit in 6.6 mm.
- **The Pi's orientation:** inferred, as above. If it is turned round, its
  ports hit two of the cover's posts.
- **The board:** is it screwed to the panel, or only stuck on with foam?
- **To measure:**
  - where the picture really sits on the glass: the window clears it by
    only 1.29 on each side;
  - the Pi's tallest part;
  - the USB-C socket's cut-out and screw pitch;
  - the foam's thickness;
  - which button is which.

## Sources

- [Raspberry Pi Zero 2 W](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/),
  [Digi-Key SC1176](https://www.digikey.com/en/products/detail/raspberry-pi/SC1176/15298147)
- [Pi Shop US: Pi 3 B+](https://www.pishop.us/product/raspberry-pi-3-model-b-plus/),
  [Pi 4 2GB](https://www.pishop.us/product/raspberry-pi-4-model-b-2gb/)
- [Waveshare 8.8" DSI touch](https://www.waveshare.com/product/raspberry-pi/displays/8.8inch-dsi-lcd.htm),
  [8.8" Side Monitor](https://www.waveshare.com/product/raspberry-pi/displays/8.8inch-side-monitor.htm),
  [7.9" HDMI](https://www.waveshare.com/product/raspberry-pi/displays/7.9inch-hdmi-lcd.htm)
- [Raspberry Pi Touch Display 2](https://raspberrypi.com/products/touch-display-2),
  [its documentation](https://raspberrypi.com/documentation/accessories/touch-display-2.html)
- Mounts for the Touch Display 2:
  [wall-mount case](https://www.printables.com/model/1202915-raspberry-pi-touch-display-2-wall-mount-case),
  [stand](https://www.printables.com/model/1062445-raspberry-pi-touch-display-2-stand),
  [Adafruit's articulated mount](https://learn.adafruit.com/pi-wall-mount/overview),
  [panel-mount enclosure](https://thepihut.com/products/panel-mounting-enclosure-for-raspberry-pi-touch-display-2)
