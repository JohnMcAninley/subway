"""The enclosure's parts, built from params.py with build123d.

Parts:
    shell()   the front: the lip over the glass, the walls, vents, the
              socket's cut-out; printed face down
    cover()   the back: keyholes, the pads that press the panel forward,
              posts under the driver board; printed outside down
    foot()    one desk bracket (print two), in place on the case
    foot_for_print()   the same, lying on its side for the bed
    pi4()     a stand-in for the Raspberry Pi 4, to check room and to render
"""

from math import asin, cos, radians, sin, tan

from build123d import (Box, Circle, Compound, Cylinder, Polygon, Pos, Rectangle,
                       RectangleRounded, Rot, extrude)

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

    # Vents through the top and bottom walls; none in the top over the plug's pocket.
    px0, px1 = plug_pocket()[:2]
    for x0, x1 in P.VENT_GROUPS:
        n = int((x1 - x0 - P.VENT_W) // P.VENT_PITCH) + 1
        start = (x0 + x1) / 2 - (n - 1) * P.VENT_PITCH / 2
        for i in range(n):
            x = start + i * P.VENT_PITCH
            for sign in (1, -1):
                if sign == 1 and px0 - 1.5 < x + P.VENT_W / 2 and x - P.VENT_W / 2 < px1 + 1.5:
                    continue
                body -= _box(x - P.VENT_W / 2, x + P.VENT_W / 2,
                             sign * (IY - 1), sign * (OY + 1), *P.VENT_Z)

    # The pocket for the right-angle plug in the Pi's USB-C, open to the back.
    x0, x1, y1, z0, z1 = plug_pocket()
    body -= _box(x0, x1, IY - 1, y1, Z_BACK - 1, z1)

    # Pin holes over the driver board's three buttons.
    if P.BUTTON_HOLES:
        for x in P.BOARD_BUTTONS_X:
            body -= _cyl_y(x, P.BOARD_BUTTONS_Z, P.BUTTON_HOLE_D, IY - 1, OY + 1)

    # The USB-C socket in the bottom wall: a pocket inside thins the wall,
    # then the cut-out and its two screw holes go through.
    px, pz = P.SOCKET_POCKET
    # (open to the back, so printing face down needs no bridge over it)
    body -= _box(P.SOCKET_X - px / 2, P.SOCKET_X + px / 2,
                 -OY + P.SOCKET_PANEL_T, -IY + 1, Z_BACK - 1, P.SOCKET_Z + pz / 2)
    sw, sh = P.SOCKET_CUT
    body -= _box(P.SOCKET_X - (sw - sh) / 2, P.SOCKET_X + (sw - sh) / 2,
                 -OY - 1, -IY + 1, P.SOCKET_Z - sh / 2, P.SOCKET_Z + sh / 2)
    for dx in (-(sw - sh) / 2, (sw - sh) / 2):
        body -= _cyl_y(P.SOCKET_X + dx, P.SOCKET_Z, sh, -OY - 1, -IY + 1)
    for dx in (-P.SOCKET_HOLE_PITCH / 2, P.SOCKET_HOLE_PITCH / 2):
        body -= _cyl_y(P.SOCKET_X + dx, P.SOCKET_Z, P.SOCKET_HOLE_D, -OY - 1, -IY + 1)
    return body


def usbc_face_y():
    return P.PI_Y1 + P.PI_USBC_FACE


def plug_pocket():
    """The pocket's x0, x1, its depth into the top wall (y1), and its z
    extent (it runs open from z1 to the back)."""
    c = P.PLUG_CLEAR
    x0, x1 = P.PI_USBC_X - P.PLUG_W / 2 - c, P.PI_USBC_X + P.PLUG_W / 2 + c
    y1 = usbc_face_y() + P.PLUG_HEAD + c
    z1 = P.PI_USBC_Z + P.PLUG_T / 2 + c
    return x0, x1, y1, Z_BACK, z1


def plug_head_max():
    """The longest plug head the top wall can take, from the socket's face."""
    return OY - P.TOP_SKIN_MIN - P.PLUG_CLEAR - usbc_face_y()


def plug():
    """A stand-in for the right-angle plug's head, and its cable leaving
    towards the back, to check the fit and to render."""
    y0, y1 = usbc_face_y(), usbc_face_y() + P.PLUG_HEAD
    head = _box(P.PI_USBC_X - P.PLUG_W / 2, P.PI_USBC_X + P.PLUG_W / 2, y0, y1,
                P.PI_USBC_Z - P.PLUG_T / 2, P.PI_USBC_Z + P.PLUG_T / 2)
    yc = (y0 + y1) / 2
    cable = _cyl_z(P.PI_USBC_X, yc, 3.8, Z_BACK + 0.6, P.PI_USBC_Z - P.PLUG_T / 2)
    return head + cable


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
    for x, y in P.PADS:
        plate += _box(x - s, x + s, y - s, y + s, Z_BACK - 0.5, pad_top)

    # Posts under the driver board's corner stand-offs, each with a pin.
    if P.BOARD_POSTS:
        top = P.BOARD_CORNER_STANDOFF_Z - P.BOARD_POST_GAP
        for x, y in P.BOARD_CORNER_STANDOFFS:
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


# --- The desk foot ----------------------------------------------------------------
def _foot_profile():
    """The bracket's side profile as (u, v): u backwards from the case's
    bottom-back edge, v up from the desk. Also returns the screw's line."""
    t = radians(P.FOOT_TILT)
    up = (sin(t), cos(t))          # along the case's back, upwards
    back = (cos(t), -sin(t))       # out of the case's back
    s_screw = keyhole_screw_y() + OY - 1.0   # a little below the slot's end,
    #                                          so the ledge takes the weight
    s_top = s_screw + 10.0
    ledge = 16.0

    def at(n, s):
        return (n * back[0] + s * up[0], P.FOOT_LIFT + n * back[1] + s * up[1])

    a = at(-ledge, 0)
    b = at(0, 0)
    c = at(0, s_top)
    d = at(P.FOOT_T, s_top)
    g = at(P.FOOT_T, s_screw - 8.0)
    f = (min(a[0], at(-ledge, -P.FOOT_T)[0]) - 4.0, 0.0)
    e = (f[0] + P.FOOT_BASE, 0.0)
    return [f, a, b, c, d, g, e], at, s_screw


def foot_for_print():
    pts, at, s_screw = _foot_profile()
    part = extrude(Polygon(*pts, align=None), P.FOOT_W)
    part = Pos(0, 0, -part.bounding_box().min.Z) * part   # z 0..FOOT_W whatever the winding
    # The screw hole, across the upright (lies flat on the bed: horizontal).
    p0, p1 = at(-2, s_screw), at(P.FOOT_T + 2, s_screw)
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    angle = -P.FOOT_TILT
    hole = Pos(mid[0], mid[1], P.FOOT_W / 2) * Rot(0, 0, angle) * Rot(0, 90, 0) * \
        Cylinder(P.FOOT_SCREW_D / 2, P.FOOT_T + 4)
    return part - hole


def on_desk(shape):
    """Move a part of the case (in case coordinates) to where it stands on
    the feet: the desk is y = 0, the case leans back by FOOT_TILT."""
    return Pos(0, P.FOOT_LIFT, 0) * Rot(-P.FOOT_TILT, 0, 0) * Pos(0, OY, -Z_COVER) * shape


def foot(x):
    """A bracket in the same desk frame as on_desk(), centred on x. Its
    profile's u (backwards) becomes -z, v stays up, its width runs along x."""
    return Pos(x - P.FOOT_W / 2, 0, 0) * Rot(0, 90, 0) * foot_for_print()


# --- A stand-in for the Pi 4 -------------------------------------------------------
def pi4():
    """The Pi 4's board and its biggest parts, placed as on the panel.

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
    return Compound(children=parts)
