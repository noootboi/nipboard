"""Take the five screw holes out of the plate and move the middle-pad slot under the pads.

WRONG about the slot: the owner wants it where it was. restore_middle_pin_slot.py put it back in the
original and bezel versions on 28 December 2026. Don't run this again.

    freecadcmd.exe -c "import sys; sys.argv=['', r'PATH.FCStd']; exec(open(r'cad/scripts/fix_plate_holes.py').read())"

Works on any of the six models (plain, _bezel and _pcb, left and right): they share
the plate body. The right plate is a mirror of it, so the new slot runs from the
left half's pad 101 to the mirror image of the right half's pad 101. Pad 107 is at
the same place on both, so one slot serves both halves. Saves the file in place
and writes what it did to PATH.fix.txt beside it. Run it once per file: a second
run finds nothing to remove and stops.

Screw holes: Pocket002/Pocket003 (three holes and their counterbores) and
Pocket013/Pocket014 (two). Nothing under the plate ever took the screws.
"""
import math
import sys

import FreeCAD as App
import Part

V = App.Vector
SCREW_POCKETS = ["Pocket003", "Pocket002", "Pocket014", "Pocket013"]
SCREWS = [(121.41, -0.14), (105.78, 3.51), (117.31, -17.67), (49.26, -4.99), (53.45, 54.87)]
# Middle pads in the model's axes, from pcb/positions_*.json (nice!nano pins of
# each half, not mirrored). The right half's are mirrored into the plate's axes.
PADS_LEFT = [(112.204, 18.041), (114.677, 17.462), (117.15, 16.884)]
PADS_RIGHT = [(-122.097, 15.727), (-119.624, 16.305), (-117.15, 16.884)]
OLD_SLOT_BOX = (110.4, 12.5, 117.2, 15.9)  # the old slot's wire lies inside this
MIN_WEB = 0.8  # least plate left between the slot and any other hole


def log(msg):
    OUT.write(msg + "\n")


def lines_inside(sk, box):
    x0, y0, x1, y1 = box
    ins = lambda p: x0 <= p.x <= x1 and y0 <= p.y <= y1
    return [i for i, g in enumerate(sk.Geometry)
            if g.TypeId == "Part::GeomLineSegment" and ins(g.StartPoint) and ins(g.EndPoint)]


def rectangle(sk, a, b, half_width, margin):
    """A closed rectangle round the segment a-b, made longer by margin at each end."""
    u = (b - a).normalize()
    n = V(-u.y, u.x, 0)
    a, b = a - u * margin, b + u * margin
    c = [a + n * half_width, b + n * half_width, b - n * half_width, a - n * half_width]
    first = sk.GeometryCount
    for i in range(4):
        sk.addGeometry(Part.LineSegment(c[i], c[(i + 1) % 4]), False)
    import Sketcher
    for i in range(4):
        sk.addConstraint(Sketcher.Constraint("Coincident", first + i, 2, first + (i + 1) % 4, 1))
    return c


def open_at(shape, x, y, z0=-0.5, z1=3.0):
    """True if a vertical line at (x, y) passes through the plate without touching it."""
    line = Part.LineSegment(V(x, y, z0), V(x, y, z1)).toShape()
    return shape.common(line).Length < 1e-6


def main(path):
    doc = App.openDocument(path)
    body = doc.getObject("Body")
    if body is None or body.Label != "top plate":
        raise SystemExit("no plate body in " + path)
    if not all(doc.getObject(n) for n in SCREW_POCKETS):
        raise SystemExit("screw-hole pockets already gone in " + path)
    vol0 = body.Shape.Volume

    # 1. Screw holes: drop the pockets and their sketches. Check nothing else uses them.
    going = {n for n in SCREW_POCKETS} | {doc.getObject(n).Profile[0].Name for n in SCREW_POCKETS}
    for n in SCREW_POCKETS:
        f = doc.getObject(n)
        sk = f.Profile[0]
        users = [o.Name for o in f.InList if o is not body and o.Name not in going
                 and not o.TypeId.startswith("PartDesign::")]
        users += [o.Name for o in sk.InList if o is not body and o.Name not in going]
        if users:
            raise SystemExit("%s or its sketch is used by %s" % (n, users))
    sketches = {n: doc.getObject(n).Profile[0].Name for n in SCREW_POCKETS}
    for n in SCREW_POCKETS:
        body.removeObject(doc.getObject(n))
        doc.removeObject(n)
    for n, s in sketches.items():
        if doc.getObject(s) is not None:
            doc.removeObject(s)
        log("removed %s and %s" % (n, s))

    # 2. Middle-pad slot: replace the old rectangle in Sketch002.
    sk = doc.getObject("Sketch002")
    old = lines_inside(sk, OLD_SLOT_BOX)
    if len(old) != 4:
        raise SystemExit("expected the old slot's 4 lines in Sketch002, found %d" % len(old))
    pts = [sk.Geometry[i].StartPoint for i in old]
    sides = sorted(sk.Geometry[i].length() for i in old)
    width, length = sides[0], sides[-1]
    margin = (length - 2 * 2.54) / 2  # the old slot spanned three pads, 2.54 mm apart
    log("old slot %.2f x %.2f mm, centre (%.2f, %.2f)" % (length, width,
        sum(p.x for p in pts) / 4, sum(p.y for p in pts) / 4))
    sk.delGeometries(old)
    a = V(*PADS_LEFT[0], 0)
    b = V(-PADS_RIGHT[0][0], PADS_RIGHT[0][1], 0)
    c = rectangle(sk, a, b, width / 2, margin)
    new = Part.makePolygon(c + [c[0]])
    log("new slot %.2f x %.2f mm, from (%.2f, %.2f) to (%.2f, %.2f)" % (
        (b - a).Length + 2 * margin, width, a.x, a.y, b.x, b.y))

    # The other holes in this sketch must keep a web of plate round the slot.
    doc.recompute()
    others = [w for w in sk.Shape.Wires if w.BoundBox.Center.distanceToPoint(new.BoundBox.Center) > 1e-3]
    web = min(new.distToShape(w)[0] for w in others)
    log("least plate between the slot and another hole in Sketch002: %.2f mm" % web)
    if web < MIN_WEB:
        raise SystemExit("slot too close to another hole (%.2f mm)" % web)

    doc.recompute()
    shape = body.Shape
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    if bad or not shape.isValid():
        raise SystemExit("recompute failed: %s" % bad)
    log("plate valid, volume %.1f -> %.1f mm3" % (vol0, shape.Volume))

    for x, y in SCREWS:
        if open_at(shape, x, y):
            raise SystemExit("screw hole still open at (%.2f, %.2f)" % (x, y))
    for x, y in PADS_LEFT:
        if not open_at(shape, x, y):
            raise SystemExit("left pad (%.2f, %.2f) not over the slot" % (x, y))
    right = doc.getObject("PlateRight")
    if right is not None:
        for x, y in PADS_RIGHT:
            if not open_at(right.Shape, x, y):
                raise SystemExit("right pad (%.2f, %.2f) not over the slot" % (x, y))
    log("screw holes closed; slot open under the left pads%s" % (" and the right pads" if right else ""))
    doc.save()
    log("saved " + path)


path = sys.argv[1]
OUT = open(path + ".fix.txt", "w")
try:
    main(path)
except SystemExit as e:
    log("STOPPED: %s" % e)
except Exception as e:
    import traceback
    log("ERROR: %s\n%s" % (e, traceback.format_exc()))
finally:
    OUT.close()
