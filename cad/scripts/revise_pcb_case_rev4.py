"""Revision 4 of the PCB version's case. Run it inside FreeCAD, on a COPY of a revision 3 PCB model.

    exec(open(r"cad/scripts/revise_pcb_case_rev4.py").read())
    revise4(FreeCAD.getDocument("nipboard_left_pcb_rev4"))

The same call works on the left and the right model: the right half's printed parts are
live mirrors of the left bodies inside that file. A step that is already there is skipped,
so running it twice changes nothing.

Why: the case's three small ledges on the left held the plate up exactly where the outer
column's sockets need board, so the board had to have teeth there. Now those ledges end
under the board instead. The board rests on them, and it backs the plate. The other ledges
(back, front and USB, about 440 mm2) still hold the plate itself.

The board is 1.2 mm thick, but may be 1.32 (the maker allows 10 percent), so everything
under it ends at z = -1.4. The plate's opening is NOT changed: it stays a friction fit.

Steps:
  ledges    the three left ledges end under the board, along one straight wall
  strip     the back ledge 0.4 mm narrower beside the reset button, at the board's height
  supports  the power switch's two posts and the reset button's block end lower, and the block is 0.1 mm
            thinner on the button's side
"""
import math

import FreeCAD

V = FreeCAD.Vector
UNDER_BOARD = -1.4                   # top of everything the board can rest on
OVER = 0.5                           # the cuts go this far above z = 0, where there is only air
# how far the cut for the left ledges reaches in from the wall the plate slides in
LEDGE_REACH = 4.6
LEDGE_FROM = -3.0                    # start of the cut, in y: below the lowest of the three ledges
# the back ledge's inner edge, from the step at the ring finger's column to the gap beside the USB ledge
STRIP_TRIM = 0.4                     # takes in the 0.38 mm notch that is already there behind the reset button
# the reset button's block, 0.1 mm thinner, so that it stays 0.5 mm away from the button
BLOCK_WIDTH = 2.55


def flat_edges(shape, z=0.0):
    """Straight edges of the ledge tops at height z: [(point, point)]."""
    out = []
    for f in shape.Faces:
        b = f.BoundBox
        if b.ZLength < 1e-4 and abs(b.ZMin - z) < 1e-3 and f.Surface.TypeId == "Part::GeomPlane":
            for e in f.Edges:
                if e.Curve.TypeId == "Part::GeomLine":
                    out.append((e.Vertexes[0].Point, e.Vertexes[-1].Point))
    return out


def along_line(p, q):
    """Length direction (unit) and yaw in degrees of the line p to q."""
    d = V(q.x - p.x, q.y - p.y, 0)
    d.normalize()
    return d, math.degrees(math.atan2(d.y, d.x))


def cut_box(doc, name, label, base, yaw, size):
    f = doc.getObject("Body001").newObject("PartDesign::SubtractiveBox", name)
    f.Label = label
    f.Length, f.Width, f.Height = size
    f.Placement = FreeCAD.Placement(base, FreeCAD.Rotation(yaw, 0, 0))
    f.Refine = False
    return f


def ledges(doc):
    if doc.getObject("BoardLedges"):
        return
    edges = flat_edges(doc.getObject("Body001").Shape)
    # the wall: the longest ledge edge with both ends furthest left, on the line the plate slides in
    wall = [(a, b) for a, b in edges if max(a.x, b.x) < -9.8 and abs(a.y - b.y) > 5 and max(a.y, b.y) < 30
            and abs((a.x - b.x) / (a.y - b.y) + 0.0875) < 0.001]
    if len(wall) != 2:
        raise SystemExit("expected the two left ledges' wall edges, found %d" % len(wall))
    pts = sorted((p for e in wall for p in e), key=lambda p: p.y)
    p, q = pts[0], pts[-1]
    d, yaw = along_line(p, q)                      # towards the back
    off = max(abs((r - p).cross(d).z) for r in pts)
    if off > 1e-4:
        raise SystemExit("the left ledges' wall edges are not on one line (%.5f mm)" % off)
    # the end: where the back ledge's inner edge, running right from about (-10.6, 44.5), starts
    back = [(a, b) for a, b in edges if min(a.x, b.x) < -10 and max(a.x, b.x) > 25]
    if len(back) != 2:
        raise SystemExit("expected the back ledge's inner and outer edge, found %d" % len(back))
    inner = min(back, key=lambda e: max(e[0].y, e[1].y))
    end = min(inner, key=lambda r: r.x)
    start = p + d * ((LEDGE_FROM - p.y) / d.y)
    length = (end - start).dot(d)
    # the box's length runs along the wall and its width to the left of that, so it starts LEDGE_REACH inside
    inside = V(d.y, -d.x, 0)
    base = start + inside * LEDGE_REACH
    cut_box(doc, "BoardLedges", "The three left ledges end under the board, which then backs the plate",
            V(base.x, base.y, UNDER_BOARD), yaw, (length, LEDGE_REACH, OVER - UNDER_BOARD))


def strip(doc):
    if doc.getObject("BackStripTrim"):
        return
    edges = [(a, b) for a, b in flat_edges(doc.getObject("Body001").Shape)
             if min(a.x, b.x) > 72 and max(a.x, b.x) < 119.6 and min(a.y, b.y) > 43 and max(a.y, b.y) < 55
             and abs((a.y - b.y) / (a.x - b.x or 1e-9) + 0.2363) < 0.001]
    pts = sorted((p for e in edges for p in e), key=lambda p: p.x)
    p, q = pts[0], pts[-1]
    d, yaw = along_line(p, q)
    off = max(abs((r - p).cross(d).z) for r in pts)
    if off > 1e-3 or (q - p).Length < 40:
        raise SystemExit("the back ledge's inner edge isn't where it was (%.4f mm, %.1f long)" % (off, (q - p).Length))
    base = p - d * 1.0 - V(-d.y, d.x, 0) * 0.5      # starts in the air, 1 mm before the step and 0.5 mm inside
    cut_box(doc, "BackStripTrim", "Back ledge 0.4 mm narrower at the board's height, for the board beside the reset button",
            V(base.x, base.y, UNDER_BOARD), yaw, ((q - p).Length + 1.6, 0.5 + STRIP_TRIM, OVER - UNDER_BOARD))


def supports(doc):
    for n in ("PowerSwitchSupport", "PowerSwitchSupport2", "ResetButtonSupport"):
        o = doc.getObject(n)
        o.Height = UNDER_BOARD - o.Placement.Base.z
    block = doc.getObject("ResetButtonSupport")
    if block.Width.Value > BLOCK_WIDTH + 1e-6:      # its back face is the one behind the button
        front = block.Placement.Rotation.multVec(V(0, 1, 0))
        block.Placement.Base += front * (block.Width.Value - BLOCK_WIDTH)
        block.Width = BLOCK_WIDTH


def revise4(doc, steps=("ledges", "strip", "supports")):
    if "rev4" not in doc.Name:
        raise SystemExit("this is not a revision 4 copy: " + doc.Name)
    body = doc.getObject("Body001")
    before = body.Shape.Volume
    for s in steps:
        globals()[s](doc)
        doc.recompute()
        bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
        shape = body.Shape
        print("%-8s volume %.1f, valid %s, solids %d%s" % (
            s, shape.Volume, shape.isValid(), len(shape.Solids), ", ERRORS " + str(bad) if bad else ""))
        if bad or not shape.isValid() or len(shape.Solids) != 1:
            raise SystemExit("stopped after " + s)
    print("case volume %.1f -> %.1f mm3" % (before, body.Shape.Volume))
