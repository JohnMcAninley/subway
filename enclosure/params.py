"""Every dimension of the enclosure, in millimetres, in one place.

Correct these once the real panel, Pi and socket are on the bench; nothing
else in the model holds a number of its own.

Coordinates follow Waveshare's STEP file, so the panel model drops in
without moving: the panel lies wide, the origin is the middle of the
glass, x runs along its length (+x is the end the panel's flex ribbons
leave from), y is up, and z points out of the screen at the viewer. z = 0
is the back of the LCD panel.

PANEL_TURNED turns the panel, its board and the Pi over (180 degrees in
the plane of the screen), so that the Pi's USB-C faces the bottom wall.
Everything tied to the panel (the Pi, the pads, the posts, the button
holes, the cord's slot) is given here in the panel's own coordinates and
turned with it; the case's own features (walls, screws, vents, keyholes)
are in the case's.

"STEP" below marks a number read from Waveshare's 3D model
(enclosure/vendor/, 2024-10-25); "drawing" one from its PDF; "Pi" one from
the Raspberry Pi 4's mechanical drawing; "guess" one to measure.
"""

PANEL_TURNED = True       # the picture is turned 270 deg in software, not 90

# --- The panel (STEP and drawing) -------------------------------------------
GLASS_L = 240.50          # cover glass, x
GLASS_H = 68.00           # cover glass, y
GLASS_R = 2.0             # its corner radius
GLASS_FRONT_Z = 6.45      # face of the glass; it is 0.70 thick
GLASS_T = 0.70
VIEW_L = 219.88           # the picture (viewing area), centred on the glass:
VIEW_H = 55.72            #   borders 10.31 at each end, 6.14 top and bottom
LCD_L = 231.30            # the LCD behind the glass, x -113.45 .. 117.85
LCD_H = 64.30
LCD_X0 = -113.45
# Flex tails behind the panel's back, near the +x end (keep ribs off them):
# x 88.35 .. 118.60, y -23.50 .. 16.15, down to z -2.40.
TAIL_KEEPOUT = (86.0, 120.0, -25.0, 18.0)       # x0, x1, y0, y1
# The panel's ribbon to the driver board, folded flat on the back:
# x 54.18 .. 94.25, y -21.15 .. 11.40, z -2.64 .. -1.07.
FPC_KEEPOUT = (52.0, 96.0, -23.0, 13.0)

# --- The driver board on the panel's back (STEP) ----------------------------
BOARD_X0, BOARD_X1 = -51.80, 57.20    # 109.00 long; 68.45 from the glass's -x end
BOARD_Y0, BOARD_Y1 = -32.00, 32.00
BOARD_BACK_Z = -2.05                  # it sits on 0.45 of EVA foam, 1.6 thick
BOARD_PARTS_Z = -4.54                 # its tallest part on the back (D7)
# Its four corner holes carry M2.5 x 1.5 stand-offs that point *backwards*
# (z -2.05 .. -3.55); they don't reach the panel. The board is held to the
# panel by the two foam strips only.
BOARD_CORNER_STANDOFFS = [(-47.80, -28.50), (-47.80, 28.50),
                          (53.20, -28.50), (53.20, 28.50)]
BOARD_CORNER_STANDOFF_Z = -3.55
# Its own USB-C, at the -x edge, opening towards -x, z -5.21 .. -1.15.
BOARD_USBC = (-51.80, -14.5, -3.2)
# Three side buttons on its +y edge, pressed towards -y: the backlight on/off
# and brightness up and down (John; which is which, not yet known).
BOARD_BUTTONS_X = [29.20, 37.20, 45.20]
BOARD_BUTTONS_Z = -2.75

# --- The Pi 4 on the board's 8 mm stand-offs ---------------------------------
# Stand-off centres (STEP): x -36.30 and 21.70 (58 apart), y -20.50 and 28.50
# (49 apart). The board's DSI socket (RPI1) is beside the -x column, so the
# Pi's DSI end is at -x and its USB/Ethernet face +x, like the ribbon.
# The Pi faces the back: its underside (z -10.05) towards the panel.
PI_HOLES = [(-36.30, -20.50), (-36.30, 28.50), (21.70, -20.50), (21.70, 28.50)]
PI_X0 = -39.80            # the PCB, 85 x 56 (Pi); x -39.80 .. 45.20
PI_Y1 = 32.00             #   y -24.00 .. 32.00; its USB-C/HDMI edge is +y
PI_UNDER_Z = -10.05       # underside of the Pi's PCB, on the H8 stand-offs
PI_PCB_T = 1.40
PI_TALLEST = 16.0         # the USB stack above the PCB (Pi); measure
PI_PORT_OVERHANG = 2.2    # USB/Ethernet past the PCB's edge (Pi)

# --- Printing ------------------------------------------------------------------
BED = 256.0               # Bambu, square
FIT = 0.30                # clearance all round the glass

# --- The case ------------------------------------------------------------------
WALL_END = 3.0            # the two ends (sets the length that must fit the bed)
WALL_TB = 7.0             # top and bottom, thick enough for the cover screws;
                          #   with the window, an even frame of ~10.6 round it
LIP_T = 1.6               # the front lip's thickness, in front of the glass
# The window follows the picture, not the glass: the lip hides the glass's
# black border, and its edge is bevelled at VIEW_ANGLE through its whole
# thickness, so it shades no pixel seen up to that angle off-axis. The
# panel (IPS) is viewable to ~85 deg, but the shell prints face down, where
# the bevel's face looks at the bed and turns rough past ~45 deg from
# vertical; 85 deg would also make it 18 wide.
VIEW_ANGLE = 45.0         # degrees off-axis
PIXEL_DEPTH = 1.85        # pixels behind the glass's face (STEP: the LCD's
                          #   face at z 4.80; guess ~0.2 under it)
GLASS_N = 1.5             # refractive index of the glass stack (guess)
WINDOW_PLAY = FIT         # the panel can shift this far in its pocket
CORNER_R = 4.0            # outside corners, seen from the front
FRONT_CHAMFER = 0.6       # outside front edge (also stops elephant's foot)
BACK_GAP = 2.0            # air between the Pi's tallest part and the cover
COVER_T = 2.5

# Cover screws: into the top and bottom walls, from the back.
COVER_SCREWS_X = [-112.0, 0.0, 112.0]
COVER_SCREW_CLEAR_D = 3.4         # M3 through the cover
COVER_SCREW_HEAD_D = 6.2          # counterbore for the head
COVER_SCREW_HEAD_DEPTH = 1.2
COVER_SCREW_PILOT_D = 2.6         # M3 self-tapping into the wall
#   (4.0 for an M3 heat-set insert 4.0 x 5.7, if you prefer inserts)
COVER_SCREW_DEPTH = 10.0

# Pads on the cover press the panel forward through foam. They stand clear
# of the driver board, the Pi, the ribbon and the flex tails.
PADS = [(-110.0, 25.0), (-110.0, -26.0), (-78.0, 25.0), (-90.0, -26.0),
        (72.0, 26.0), (72.0, -28.0), (110.0, 26.0), (110.0, -28.0)]
PAD_SIZE = 8.0
FOAM_T = 3.0              # foam on each pad, uncompressed (guess)
FOAM_SQUEEZE = 1.0        # how much the cover squeezes it

# Posts on the cover under the board's corner stand-offs, with a pin into
# each, to carry the board's and the Pi's weight off the foam tape.
BOARD_POSTS = True
BOARD_POST_D = 6.0
BOARD_POST_GAP = 0.2
BOARD_PIN_D = 2.0         # into the stand-off's M2.5 thread
BOARD_PIN_L = 1.5

# Vents: slots through the top and bottom walls, over the Pi.
VENT_GROUPS = [(-45.0, -8.0), (8.0, 45.0)]   # x ranges, clear of the screws
VENT_W = 2.0
VENT_PITCH = 5.0
VENT_Z = (-26.0, -8.0)

# Pin holes through the wall over the board's three buttons (in the bottom
# wall, the panel being turned over).
BUTTON_HOLES = True
BUTTON_HOLE_D = 2.2

# Power: the Pi powers the display, so the Pi is fed through its own USB-C.
# With the panel turned over, that socket faces the bottom wall, and the
# cord's plug goes straight in through a slot in it. The numbers below are
# in the panel's coordinates, like the Pi's.
PI_USBC_X = -28.6         # the Pi's USB-C, 11.2 from its DSI end (Pi)
PI_USBC_Z = -13.1         # its middle: 1.65 above the Pi's board
PI_USBC_FACE = 1.0        # how far its face stands past the Pi's edge (measure)
CORD_SLOT = (14.0, 8.5)   # x, z: passes most USB-C plugs' mouldings (measure
                          #   the cable's); round-ended
CORD_SLOT_CHAMFER = 0.8   # on its outside edge
PLUG_MOULD = (12.0, 6.5, 22.0)   # a typical plug's moulding, x, z, length,
                                 #   for the fit check and renders

# Keyholes in the cover, for #6 or #8 wall screws.
KEYHOLES_X = [-92.0, 92.0]
KEYHOLE_Y = 16.0          # centre of the head hole; the slot runs up from it.
                          #   As high as the box behind it allows (its top ~1
                          #   under the top wall): the screws, 26 above the
                          #   middle, hold the top against the wall
                          #   and the clock hangs flat.
KEYHOLE_HEAD_D = 9.5
KEYHOLE_SLOT_W = 4.6
KEYHOLE_SLOT_L = 10.0     # head hole centre to slot end centre
KEYHOLE_HEAD_ROOM = 3.5   # depth behind the cover for the screw head
KEYHOLE_WALL = 2.0

# Desk feet: two flaps that fold flush into pockets in the wall under the
# clock on the desk, near its front edge, and flip down to lean it back.
# The clock stands upside down on the desk, so the cord leaves from the top
# and nothing is under it (the picture and touch turn 90 deg, not 270); the
# feet are in the wall that is the top one on the wall. Each turns on a pin
# pushed in from the case's end: a 2 mm steel pin, or 1.75 mm filament.
FEET_TILT = 12.0          # degrees the clock leans back on them
FEET_FROM_END = 18.0      # each foot's middle, in from the case's end
FEET_W = 14.0             # across the case
FEET_T = 4.0              # thickness; the pocket is this plus FEET_CLEAR deep
FEET_CLEAR = 0.3
FEET_FRONT_SKIN = 3.0     # wall left between the pocket and the case's face
FEET_PIN_HOLE = 2.0       # the pin's hole in the wall (a snug fit)
FEET_PIN_FREE = 2.3       # its hole in the foot, which turns on it

# Paper drilling template.
TEMPLATE_PAGE = (279.4, 215.9)    # US Letter, landscape
