"""Build the enclosure: check the fit, export the parts, render, and draw the
drilling template. Run from the repo root:

    venv\\Scripts\\python enclosure\\build.py            everything
    venv\\Scripts\\python enclosure\\build.py --no-step   skip Waveshare's panel

Writes to enclosure/build/ (ignored by git). The fit check and the renders
use Waveshare's STEP file from enclosure/vendor/ if it is there.
"""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from build123d import Mesher, Unit, export_stl, import_step  # noqa: E402

import model as M  # noqa: E402
import params as P  # noqa: E402

OUT = HERE / "build"
STEP = HERE / "vendor" / "8_8inch-dsi-lcd_20241025.stp"


# --- Checks ------------------------------------------------------------------------
def check_bed(parts):
    print("Bed check (%.0f x %.0f):" % (P.BED, P.BED))
    ok = True
    for name, part in parts.items():
        bb = part.bounding_box()
        a, b = sorted((bb.size.X, bb.size.Y))[::-1]
        fits = a <= P.BED and b <= P.BED
        ok &= fits
        print(f"  {name:12s} {bb.size.X:6.1f} x {bb.size.Y:5.1f} x {bb.size.Z:5.1f}  "
              f"{'fits, %.1f to spare along its length' % (P.BED - a) if fits else 'DOES NOT FIT'}")
    return ok


def check_fit(case_parts, panel):
    """Report anything of ours that overlaps the panel, the board or the Pi."""
    print("Fit check against the panel, the driver board and the Pi (overlaps in mm^3):")
    clash = False
    for cname, cpart in case_parts.items():
        for pname, ppart in panel.items():
            try:
                v = (cpart & ppart).volume
            except Exception as e:  # noqa: BLE001
                print(f"  {cname} x {pname}: could not intersect ({e})")
                continue
            if v > 0.01:
                print(f"  {cname:6s} x {pname:32s} {v:8.2f}")
                clash = True
    if not clash:
        print("  nothing touches")
    return not clash


def check_desk(shell, cover):
    """The clock on the desk: its back edge and both feet on the desk, and
    its weight between them."""
    feet = M.on_desk(M.feet(deployed=True))
    case_low = min(M.on_desk(shell).bounding_box().min.Y, M.on_desk(cover).bounding_box().min.Y)
    feet_low = feet.bounding_box().min.Y
    # Where the case meets the desk, front to back (desk frame z: + is forward).
    back_z = M.on_desk(cover).bounding_box().min.Z
    front_z = feet.bounding_box().max.Z
    print(f"On the desk: case's back edge {case_low:+.2f}, feet's tips {feet_low:+.2f} above the desk; "
          f"they stand {front_z - back_z:.1f} apart, front to back")
    return abs(case_low) < 0.2 and abs(feet_low) < 0.2


# --- Exports --------------------------------------------------------------------------
def export(parts):
    OUT.mkdir(exist_ok=True)
    for name, part in parts.items():
        export_stl(part, str(OUT / f"{name}.stl"))
        mesher = Mesher(unit=Unit.MM)
        mesher.add_shape(part)
        mesher.write(str(OUT / f"{name}.3mf"))
    print("Wrote", ", ".join(f"{n}.stl/.3mf" for n in parts), "to", OUT)


def print_poses():
    """Each part as it lies on the bed: the shell face down, the cover
    outside down, a foot on its outside face."""
    from build123d import Pos, Rot
    shell = Rot(180, 0, 0) * M.shell()           # face on the plate
    shell = Pos(0, 0, -shell.bounding_box().min.Z) * shell
    cover = Pos(0, 0, -M.Z_COVER) * M.cover()     # outside on the plate
    return {"shell": shell, "cover": cover, "foot": M.foot_for_print()}


# --- Renders ----------------------------------------------------------------------------
def render(scenes):
    import vtk

    import tempfile

    tmp = Path(tempfile.mkdtemp())

    def poly(shape):
        # Through an STL: build123d's STL tessellation is the robust one.
        path = tmp / "part.stl"
        export_stl(shape, str(path), tolerance=0.05, angular_tolerance=0.3)
        reader = vtk.vtkSTLReader()
        reader.SetFileName(str(path))
        normals = vtk.vtkPolyDataNormals()
        normals.SetInputConnection(reader.GetOutputPort())
        normals.SetFeatureAngle(35)
        normals.ConsistencyOn()
        normals.Update()
        out = vtk.vtkPolyData()
        out.DeepCopy(normals.GetOutput())
        return out

    for fname, (items, cam) in scenes.items():
        ren = vtk.vtkRenderer()
        ren.SetBackground(0.94, 0.94, 0.92)
        for shape, rgb, opacity in items:
            mapper = vtk.vtkPolyDataMapper()
            mapper.SetInputData(poly(shape))
            actor = vtk.vtkActor()
            actor.SetMapper(mapper)
            prop = actor.GetProperty()
            prop.SetColor(*rgb)
            prop.SetOpacity(opacity)
            prop.SetSpecular(0.15)
            ren.AddActor(actor)
        win = vtk.vtkRenderWindow()
        win.SetOffScreenRendering(1)
        win.SetSize(1600, 900)
        win.AddRenderer(ren)
        camera = ren.GetActiveCamera()
        camera.SetPosition(*cam[0])
        camera.SetFocalPoint(*cam[1])
        camera.SetViewUp(0, 1, 0)
        if len(cam) > 3:          # a close-up: keep the camera where it is put
            camera.SetViewAngle(cam[3])
            ren.ResetCameraClippingRange()
        else:
            ren.ResetCamera()
            camera.Zoom(cam[2])
        win.Render()
        grab = vtk.vtkWindowToImageFilter()
        grab.SetInput(win)
        grab.Update()
        writer = vtk.vtkPNGWriter()
        writer.SetFileName(str(OUT / fname))
        writer.SetInputConnection(grab.GetOutputPort())
        writer.Write()
        print("Rendered", fname)


def scenes(shell, cover, pi, panel, plug):
    from build123d import Pos
    dark, grey, glass, green, red, gold = ((0.16, 0.16, 0.17), (0.55, 0.56, 0.58),
                                           (0.05, 0.07, 0.10), (0.15, 0.45, 0.22),
                                           (0.75, 0.2, 0.15), (0.8, 0.6, 0.2))
    panel_items = []
    for name, part in panel.items():
        rgb = glass if "TP" in name else (green if "PCBA" in name else
                                          (gold if "FPC" in name else grey))
        panel_items.append((part, rgb, 1.0))
    pi_item = (pi, red, 1.0)
    plug_item = (plug, (0.85, 0.85, 0.80), 1.0)
    if panel:   # where the picture is, lit faintly so the renders show it
        from build123d import Box
        picture = Pos(0, 0, P.GLASS_FRONT_Z + 0.02) * Box(P.VIEW_L, P.VIEW_H, 0.02)
        panel_items.append((picture, (0.20, 0.22, 0.27), 1.0))
    front = ((-260, 120, 520), (0, 0, 0), 1.25)
    back = ((260, 140, -480), (0, 0, -10), 1.25)
    out = {
        "case_front.png": ([(shell, dark, 1.0)] + panel_items + [pi_item, (cover, dark, 1.0)], front),
        "case_back.png": ([(shell, dark, 1.0), (cover, dark, 1.0)] + panel_items + [pi_item], back),
        "inside_cover_off.png": ([(shell, dark, 1.0)] + panel_items + [pi_item, plug_item], back),
        "cord_slot.png": ([(shell, dark, 1.0), (cover, dark, 1.0)] + panel_items + [pi_item, plug_item],
                          ((95, -120, 70), (28.6, -40, -13), 1.0, 26)),
        "exploded.png": ([(Pos(0, 0, 60) * shell, dark, 1.0)]
                         + [(p, c, o) for p, c, o in panel_items] + [pi_item] + [plug_item]
                         + [(Pos(0, 0, -70) * cover, grey, 1.0)],
                         ((330, 220, -420), (0, 0, -10), 1.1)),
        "window_corner.png": ([(shell, dark, 1.0)] + panel_items,
                              ((-150, 70, 60), (-112, 27, 7), 1.0, 30)),
        "cover_inside.png": ([(cover, grey, 1.0)], ((330, 300, 260), (0, 0, -25), 1.3)),
    }
    desk = [(M.on_desk(shell), dark, 1.0), (M.on_desk(cover), dark, 1.0)]
    desk += [(M.on_desk(p), c, o) for p, c, o in panel_items]
    desk += [(M.on_desk(pi), red, 1.0), (M.on_desk(plug), plug_item[1], 1.0)]
    desk += [(M.on_desk(M.feet(deployed=True)), grey, 1.0)]
    out["on_desk.png"] = (desk, ((-300, 160, 420), (0, 40, 0), 1.2))
    out["on_desk_back.png"] = (desk, ((300, 160, -420), (0, 40, 0), 1.2))
    out["on_desk_side.png"] = (desk, ((-600, 45, 15), (0, 45, 15), 1.3))
    x = M.FEET_X[0]
    out["foot_out.png"] = (desk, ((-(x) - 60, -25, 90), (-x, 3, 30), 1.0, 32))
    return out


# --- Drilling template -----------------------------------------------------------------
def template():
    """A paper template at full size: the case's outline, seen from the
    front, the two screw marks and a level line through them."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    pw, ph = P.TEMPLATE_PAGE
    fig = plt.figure(figsize=(pw / 25.4, ph / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-pw / 2, pw / 2)
    ax.set_ylim(-ph / 2, ph / 2)
    ax.set_aspect("equal")
    ax.axis("off")

    cy = 10.0     # the case's centre on the page
    ax.add_patch(FancyBboxPatch((-M.OX + P.CORNER_R, cy - M.OY + P.CORNER_R),
                                M.LENGTH - 2 * P.CORNER_R, M.HEIGHT - 2 * P.CORNER_R,
                                boxstyle=f"round,pad={P.CORNER_R}", fill=False,
                                lw=0.8, ls=(0, (4, 2))))
    sy = cy + M.keyhole_screw_y()
    ax.plot([-pw / 2 + 6, pw / 2 - 6], [sy, sy], lw=0.5, color="0.3")
    for x in P.KEYHOLES_X:
        ax.plot([x - 6, x + 6], [sy, sy], lw=1.0, color="k")
        ax.plot([x, x], [sy - 6, sy + 6], lw=1.0, color="k")
        ax.add_patch(plt.Circle((x, sy), 2.0, fill=False, lw=0.8))
    gap = P.KEYHOLES_X[1] - P.KEYHOLES_X[0]
    ax.annotate("", xy=(P.KEYHOLES_X[0], sy + 9), xytext=(P.KEYHOLES_X[1], sy + 9),
                arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(0, sy + 11, f"{gap:.0f} mm between the screws", ha="center", fontsize=8)
    ax.text(0, sy - 6, "LEVEL LINE: put a spirit level on it", ha="center", fontsize=8)
    ax.text(0, cy + M.OY + 3, "top of the clock", ha="center", fontsize=7, color="0.3")
    ax.text(0, cy - M.OY - 6, "bottom of the clock (the cord comes out here)",
            ha="center", fontsize=7, color="0.3")
    ax.text(0, -ph / 2 + 30,
            "Drill at the two crosses for #6 or #8 screws with wall plugs. Leave a gap of "
            f"about {P.COVER_T + 0.5:.0f} mm under each head; heads no taller than "
            f"{P.KEYHOLE_HEAD_ROOM - 0.5:.0f} mm.",
            ha="center", fontsize=8)
    # Scale bar: check it before drilling.
    bx, by = -50, -ph / 2 + 16
    ax.plot([bx, bx + 100], [by, by], lw=1.2, color="k")
    for x in (bx, bx + 100):
        ax.plot([x, x], [by - 2, by + 2], lw=1.2, color="k")
    ax.text(bx + 50, by - 6, "Print at 100% (\"actual size\"). This bar must measure 100 mm.",
            ha="center", fontsize=8)
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "drilling_template.pdf")
    fig.savefig(OUT / "drilling_template.png", dpi=110)
    plt.close(fig)
    print("Wrote drilling_template.pdf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-step", action="store_true", help="don't load Waveshare's panel")
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args()

    print(f"Case: {M.LENGTH:.1f} x {M.HEIGHT:.1f} x {M.DEPTH:.1f} mm "
          f"(front z {M.Z_FRONT:.2f}, back z {M.Z_COVER:.2f})")
    shell, cover, pi = M.shell(), M.cover(), M.pi4()
    plug = M.plug()
    print("Panel " + ("turned over: the Pi's USB-C faces the bottom wall" if P.PANEL_TURNED
                      else "as Waveshare draws it: the Pi's USB-C faces the top wall"))
    poses = print_poses()
    ok = check_bed(poses)
    export(poses)
    template()

    panel = {}
    if not args.no_step and STEP.exists():
        asm = import_step(str(STEP))
        panel = {ch.label: M.turned(ch) for ch in asm.children}
        panel["Pi 4 (stand-in)"] = pi
        panel["cord's plug (stand-in)"] = plug
        ok &= check_fit({"shell": shell, "cover": cover}, panel)
        del panel["Pi 4 (stand-in)"], panel["cord's plug (stand-in)"]
    elif not args.no_step:
        print("No STEP file in enclosure/vendor/: skipped the fit check")
    else:
        ok &= check_fit({"shell": shell, "cover": cover},
                        {"Pi 4 (stand-in)": pi, "cord's plug (stand-in)": plug})

    ok &= check_fit({"feet folded": M.feet(), "feet flipped down": M.feet(deployed=True)},
                    {"shell": shell, "cover": cover})
    ok &= check_desk(shell, cover)

    if not args.no_render:
        render(scenes(shell, cover, pi, panel, plug))
    print("OK" if ok else "PROBLEMS: see above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
