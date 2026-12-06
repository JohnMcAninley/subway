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

- **A parametric model in the repo** (OpenSCAD or CadQuery): panel size,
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
