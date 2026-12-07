"""The enclosure's parts, built from params.py with build123d.

Parts:
    shell()   the front: the lip over the glass, the walls, vents, the
              cord's slot, the desk feet's pockets; printed face down
    cover()   the back: keyholes, the pads that press the panel forward,
              posts under the driver board; printed outside down
    foot()    one desk foot (print two), folded or flipped down; feet() both
    foot_for_print()   one, on the bed
    pi4()     a stand-in for the Raspberry Pi 4, to check room and to render
    plug()    a stand-in for the cord's USB-C plug in the Pi
    turned()  a shape in the panel's coordinates, moved to the case's
"""

from math import asin, cos, radians, sin, tan

from build123d import (Box, Compound, Cylinder, Plane, Polygon, Pos, RectangleRounded,
                       Rot, SlotOverall, extrude)

import params as P

# --- Derived sizes --------------------------------------------------------------
IX = P.GLASS_L / 2 + P.FIT            # inside, half-length
IY = P.GLASS_H / 2 + P.FIT            # inside, half-height
OX = IX + P.WALL_END                  # outside, half-length
OY = IY + P.WALL_TB                   # outside, half-height
Z_FRONT = P.GLASS_FRONT_Z + P.LIP_T   # the case's face
Z_BACK = P.PI_UNDER_Z - P.PI_PCB_T - P.PI_TALLEST - P.BACK_GAP   # shell's back = cover's inside
Z_COVER = Z_BACK - P.COVER_T          # the cover's outside
LENGTH, HEIGHT, DEPTH = 2 * OX, 2 * OY, Z_FRONT - Z_COVER

# How far the window's back edge stands outside the picture: a ray from the
# edge pixel at VIEW_ANGLE, bent by the glass, reaches the glass's face this
# far out; plus the panel's play in its pocket.
_inside = asin(sin(radians(P.VIEW_ANGLE)) / P.GLASS_N)
WINDOW_MARGIN = P.PIXEL_DEPTH * tan(_inside) + P.WINDOW_PLAY
WINDOW_BEVEL = P.LIP_T * tan(radians(P.VIEW_ANGLE))   # its widening to the face


def turned(shape):
    """A shape given in the panel's coordinates, in the case's: turned over
    with the panel if PANEL_TURNED."""
    return Rot(0, 0, 180) * shape if P.PANEL_TURNED else shape


def pp(x, y):
    """A point in the panel's coordinates, in the case's."""
    return (-x, -y) if P.PANEL_TURNED else (x, y)


def _slab(w, h, r, z0, z1):
    """A rounded rectangle, centred on x and y, filling z0..z1."""
    return Pos(0, 0, z0) * extrude(RectangleRounded(w, h, r), z1 - z0)


def _box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def _cyl_z(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def _cyl_y(x, z, d, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def shell():
    fc = P.FRONT_CHAMFER
    body = _slab(LENGTH, HEIGHT, P.CORNER_R, Z_BACK, Z_FRONT - fc)
    body += Pos(0, 0, Z_FRONT - fc) * extrude(RectangleRounded(LENGTH, HEIGHT, P.CORNER_R), fc, taper=45)

    # The pocket the panel drops into from the back, up to the glass's face.
    body -= _slab(2 * IX, 2 * IY, P.GLASS_R + P.FIT, Z_BACK - 1, P.GLASS_FRONT_Z)

    # The window: at the glass, the picture plus WINDOW_MARGIN; from there
    # bevelled outwards at VIEW_ANGLE to the case's face.
    wl, wh = P.VIEW_L + 2 * WINDOW_MARGIN, P.VIEW_H + 2 * WINDOW_MARGIN
    body -= _slab(wl, wh, 0.5, P.GLASS_FRONT_Z - 1, P.GLASS_FRONT_Z + 0.01)
    body -= Pos(0, 0, P.GLASS_FRONT_Z) * extrude(RectangleRounded(wl, wh, 0.5), P.LIP_T + 0.01,
                                                 taper=-P.VIEW_ANGLE)

    # Pilot holes for the cover's screws, in the top and bottom walls.
    wy = IY + P.WALL_TB / 2
    for x in P.COVER_SCREWS_X:
        for y in (wy, -wy):
            body -= _cyl_z(x, y, P.COVER_SCREW_PILOT_D, Z_BACK - 1, Z_BACK + P.COVER_SCREW_DEPTH)

    # Vents through the top and bottom walls; none beside the cord's slot.
    sx, sy = pp(P.PI_USBC_X, 1.0)
    px0, px1 = sx - P.CORD_SLOT[0] / 2, sx + P.CORD_SLOT[0] / 2
    for x0, x1 in P.VENT_GROUPS:
        n = int((x1 - x0 - P.VENT_W) // P.VENT_PITCH) + 1
        start = (x0 + x1) / 2 - (n - 1) * P.VENT_PITCH / 2
        for i in range(n):
            x = start + i * P.VENT_PITCH
            for sign in (1, -1):
                if sign == sy and px0 - 1.5 < x + P.VENT_W / 2 and x - P.VENT_W / 2 < px1 + 1.5:
                    continue
                body -= _box(x - P.VENT_W / 2, x + P.VENT_W / 2,
                             sign * (IY - 1), sign * (OY + 1), *P.VENT_Z)

    # What goes through the wall by the panel's top edge (the bottom, the
    # panel being turned): the cord's slot to the Pi's USB-C, and pin holes
    # over the board's buttons.
    body -= _foot_pockets()
    cut = _cord_slot()
    if P.BUTTON_HOLES:
        for x in P.BOARD_BUTTONS_X:
            cut += _cyl_y(x, P.BOARD_BUTTONS_Z, P.BUTTON_HOLE_D, IY - 1, OY + 1)
    body -= turned(cut)
    return body


def usbc_face_y():
    return P.PI_Y1 + P.PI_USBC_FACE


def _cord_slot():
    """The slot for the cord's plug, in the panel's coordinates: through
    the wall over the Pi's USB-C, round-ended, chamfered outside."""
    w, h = P.CORD_SLOT
    c = P.CORD_SLOT_CHAMFER
    outside = Plane(origin=(P.PI_USBC_X, OY + 0.01, P.PI_USBC_Z), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    slot = extrude(outside * SlotOverall(w, h), OY - IY + 1.02)
    slot += extrude(outside * SlotOverall(w + 2 * c, h + 2 * c), c + 0.01, taper=45)
    return slot


def plug():
    """A stand-in for the moulding of the cord's plug, from the Pi's socket
    out through the slot, in the case's coordinates."""
    w, t, length = P.PLUG_MOULD
    face = Plane(origin=(P.PI_USBC_X, usbc_face_y(), P.PI_USBC_Z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return turned(extrude(face * RectangleRounded(w, t, t / 2 - 0.5), length))


def keyhole_screw_y():
    """Where the wall screw sits once the case hangs: the slot's top end."""
    return P.KEYHOLE_Y + P.KEYHOLE_SLOT_L


def cover():
    fc = P.FRONT_CHAMFER
    plate = Pos(0, 0, Z_COVER) * extrude(RectangleRounded(LENGTH - 2 * fc, HEIGHT - 2 * fc, P.CORNER_R - fc),
                                         fc, taper=-45)
    plate += _slab(LENGTH, HEIGHT, P.CORNER_R, Z_COVER + fc, Z_BACK)

    # Screw holes, counterbored from outside.
    wy = IY + P.WALL_TB / 2
    for x in P.COVER_SCREWS_X:
        for y in (wy, -wy):
            plate -= _cyl_z(x, y, P.COVER_SCREW_CLEAR_D, Z_COVER - 1, Z_BACK + 1)
            plate -= _cyl_z(x, y, P.COVER_SCREW_HEAD_D, Z_COVER - 1, Z_COVER + P.COVER_SCREW_HEAD_DEPTH)

    # Pads, standing in towards the panel; foam goes on their tips.
    pad_top = -(P.FOAM_T - P.FOAM_SQUEEZE)
    s = P.PAD_SIZE / 2
    for x, y in (pp(*xy) for xy in P.PADS):
        plate += _box(x - s, x + s, y - s, y + s, Z_BACK - 0.5, pad_top)

    # Posts under the driver board's corner stand-offs, each with a pin.
    if P.BOARD_POSTS:
        top = P.BOARD_CORNER_STANDOFF_Z - P.BOARD_POST_GAP
        for x, y in (pp(*xy) for xy in P.BOARD_CORNER_STANDOFFS):
            plate += _cyl_z(x, y, P.BOARD_POST_D, Z_BACK - 0.5, top)
            plate += _cyl_z(x, y, P.BOARD_PIN_D, top - 0.1, top + P.BOARD_PIN_L)

    # Keyholes: a head hole with a slot running up from it, and behind the
    # cover a closed box with room for the screw's head to slide up.
    hd, sw, sl = P.KEYHOLE_HEAD_D, P.KEYHOLE_SLOT_W, P.KEYHOLE_SLOT_L
    room, w = P.KEYHOLE_HEAD_ROOM, P.KEYHOLE_WALL
    for x in P.KEYHOLES_X:
        y = P.KEYHOLE_Y
        cy0, cy1 = y - hd / 2 - 0.5, y + sl + hd / 2 + 0.5
        cx = hd / 2 + 0.5
        plate += _box(x - cx - w, x + cx + w, cy0 - w, cy1 + w, Z_BACK - 0.5, Z_BACK + room + w)
        plate -= _box(x - cx, x + cx, cy0, cy1, Z_BACK, Z_BACK + room)
        plate -= _cyl_z(x, y, hd, Z_COVER - 1, Z_BACK + 0.01)
        plate -= _cyl_z(x, y + sl, sw, Z_COVER - 1, Z_BACK + 0.01)
        plate -= _box(x - sw / 2, x + sw / 2, y, y + sl, Z_COVER - 1, Z_BACK + 0.01)
    return plate


# --- The desk feet -----------------------------------------------------------------
# Each foot is a flap in a pocket in the wall at y = +OY (under the clock on
# the desk, which stands upside down). It turns on a pin along x near the
# pocket's front end; folded, its tip points back. It flips down past square
# to the wall by FEET_TILT, so it stands upright when the clock leans back,
# and stops there against the pocket's front edge, which the clock's weight
# pushes it into.
FEET_X = [-(OX - P.FEET_FROM_END), OX - P.FEET_FROM_END]
FOOT_OPEN = 90.0 + P.FEET_TILT                       # degrees from folded
_r = P.FEET_T / 2
FOOT_STOP = _r * tan(radians(FOOT_OPEN / 2))         # pin to the pocket's front end
FOOT_PIN_Y = OY - _r
FOOT_PIN_Z = Z_FRONT - P.FEET_FRONT_SKIN - FOOT_STOP
# Its length from the pin to its tip, so that the tip meets the desk where the
# case's back edge (the cover's chamfer) does.
_t = radians(P.FEET_TILT)
FOOT_LEN = (_r * cos(_t) + (FOOT_PIN_Z - Z_COVER) * sin(_t)) - P.FRONT_CHAMFER * sin(_t)


def _foot_pockets():
    cut = None
    w = P.FEET_W / 2 + P.FEET_CLEAR
    z0 = FOOT_PIN_Z - FOOT_LEN - P.FEET_CLEAR
    for x in FEET_X:
        c = _box(x - w, x + w, OY - P.FEET_T - P.FEET_CLEAR, OY + 1, z0, FOOT_PIN_Z + FOOT_STOP)
        # a notch at the tip, for a fingernail
        c += _box(x - 4, x + 4, OY - P.FEET_T - P.FEET_CLEAR - 1.5, OY + 1, z0, z0 + 3)
        # the pin's hole, from the case's end through the pocket and 3 past it
        sx = 1 if x > 0 else -1
        x_out, x_in = sx * (OX + 1), x - sx * (w + 3)
        c += Pos((x_out + x_in) / 2, FOOT_PIN_Y, FOOT_PIN_Z) * Rot(0, 90, 0) * \
            Cylinder(P.FEET_PIN_HOLE / 2, abs(x_out - x_in))
        cut = c if cut is None else cut + c
    return cut


def foot(x, deployed=False):
    """One foot in the case's coordinates, folded or flipped down."""
    w = P.FEET_W / 2
    body = _box(x - w, x + w, OY - P.FEET_T, OY, FOOT_PIN_Z - FOOT_LEN, FOOT_PIN_Z)
    body += Pos(x, FOOT_PIN_Y, FOOT_PIN_Z) * Rot(0, 90, 0) * Cylinder(_r, P.FEET_W)
    body -= Pos(x, FOOT_PIN_Y, FOOT_PIN_Z) * Rot(0, 90, 0) * Cylinder(P.FEET_PIN_FREE / 2, P.FEET_W + 2)
    if deployed:
        body = Pos(0, FOOT_PIN_Y, FOOT_PIN_Z) * Rot(FOOT_OPEN, 0, 0) * Pos(0, -FOOT_PIN_Y, -FOOT_PIN_Z) * body
    return body


def feet(deployed=False):
    return Compound(children=[foot(x, deployed) for x in FEET_X])


def foot_for_print():
    """A foot lying on its outside face."""
    f = Rot(-90, 0, 0) * foot(0.0)
    bb = f.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * f


def on_desk(shape):
    """Move a part of the case (in case coordinates) to where it stands on
    the desk: upside down, so the cord leaves from the top, on its back edge
    and the feet, leaning back by FEET_TILT. The desk is y = 0."""
    lean = Rot(-P.FEET_TILT, 0, 0) * Pos(0, OY, -Z_COVER) * Rot(0, 0, 180)
    return Pos(0, -P.FRONT_CHAMFER * sin(_t), 0) * lean * shape


# --- A stand-in for the Pi 4 -------------------------------------------------------
def pi4():
    """The Pi 4's board and its biggest parts, placed as on the panel (and
    turned with it).

    The Pi's own drawing is used with x along its 85 and y along its 56,
    the GPIO along the far edge; here its local (lx, ly) maps to
    (PI_X0 + lx, PI_Y1 - ly), with its parts facing -z (away from the panel)."""
    z0 = P.PI_UNDER_Z
    z1 = z0 - P.PI_PCB_T

    def blk(lx0, lx1, ly0, ly1, h):
        return _box(P.PI_X0 + lx0, P.PI_X0 + lx1, P.PI_Y1 - ly1, P.PI_Y1 - ly0, z1 - h, z1)

    parts = [_box(P.PI_X0, P.PI_X0 + 85, P.PI_Y1 - 56, P.PI_Y1, z1, z0)]
    o = 85 + P.PI_PORT_OVERHANG
    parts += [blk(o - 17.5, o, 9 - 6.6, 9 + 6.6, 16.0),           # USB 2
              blk(o - 17.5, o, 27 - 6.6, 27 + 6.6, 16.0),         # USB 3
              blk(o - 21.0, o, 45.75 - 8, 45.75 + 8, 13.5),       # Ethernet
              blk(11.2 - 4.5, 11.2 + 4.5, -1.0, 6.5, 3.3),        # USB-C
              blk(26 - 3.6, 26 + 3.6, -1.0, 6.5, 3.0),            # micro HDMI 0
              blk(39.5 - 3.6, 39.5 + 3.6, -1.0, 6.5, 3.0),        # micro HDMI 1
              blk(53.5 - 3.5, 53.5 + 3.5, -1.0, 12.0, 6.0),       # audio
              blk(7.1, 57.9, 49.7, 54.8, 8.5),                    # GPIO header
              blk(22.0, 37.0, 22.0, 37.0, 2.4)]                   # SoC
    return turned(Compound(children=parts))
