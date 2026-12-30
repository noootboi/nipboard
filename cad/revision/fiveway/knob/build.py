"""Knob for the 5-way switch's stick. One part for both halves.

  <FreeCAD's python> build.py        writes knob.stl and knob.step here

The shape is the head of the joystick in the Fulcrum keyboard (github.com/dschil138/Fulcrum, GPL-3.0), redrawn and
made smaller. The first one was the head at full size: 13.6 mm across, 8 mm tall, with a hole 4.3 mm deep.
"""
import sys
sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD, Part
import os, sys  # again: FreeCAD clears them

V = FreeCAD.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 0.75                    # of Fulcrum's head: 10.2 mm across, 6 mm tall
HOLE, DEPTH = 2.5, 3.0         # square hole for the stick
LEAD = 0.2                     # wider start of the hole, per side
STICK_TIP = 8.78               # the stick's end, in the holder's wall frame


def knob():
    k = SIZE
    dome = [V(r * k, 0, z * k) for r, z in ((6.88, 3.5), (6.53, 4.5), (6.40, 5), (5.97, 6), (5.41, 7), (4.6, 8))]
    top = Part.BSplineCurve()
    top.interpolate(dome)
    pts = [V(0, 0, 8 * k), V(), V(3.404 * k, 0, 0), V(6.82 * k, 0, 3.345 * k), dome[0]]
    wire = Part.Wire([Part.makeLine(a, b) for a, b in zip(pts, pts[1:])] + [top.toShape(), Part.makeLine(dome[-1], pts[0])])
    body = Part.Face(wire).revolve(V(), V(0, 0, 1), 360)
    if body.Volume < 0:
        body.reverse()
    sq = lambda h, z: Part.makePolygon([V(x * h, y * h, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
    crown = Part.makeLoft([sq(9.73 * k, -k), sq(2.98 * k, 9 * k)], True)       # four flat sides
    h = HOLE / 2
    hole = Part.makeBox(HOLE, HOLE, DEPTH + 1, V(-h, -h, -1)).fuse(Part.makeLoft([sq(h + 2 * LEAD, -LEAD), sq(h, LEAD)], True))
    s = body.common(crown).cut(hole).removeSplitter()
    if len(s.Solids) != 1 or not s.isValid():
        raise RuntimeError("bad knob")
    return s.Solids[0]


def on_switch(holder, tilt=None):
    """The knob pushed fully onto the stick, in the model. holder is a holder's build.py; tilt moves it with the stick."""
    o = holder.wall(STICK_TIP - DEPTH, holder.VC, holder.YC)
    d = holder.wall(1, 0, 0) - holder.wall(0, 0, 0)
    up = holder.wall(0, 1, 0) - holder.wall(0, 0, 0)
    p = FreeCAD.Placement(o, FreeCAD.Rotation(up, V(), d, "ZXY"))
    s = knob()
    s.transformShape((holder.FRAME * (tilt * p if tilt else p)).toMatrix(), True)
    return s


if __name__ == "__main__":
    import MeshPart
    s = knob()
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.01, AngularDeflection=0.2, Relative=False).write(os.path.join(HERE, "knob.stl"))
    s.exportStep(os.path.join(HERE, "knob.step"))
    b = s.optimalBoundingBox(False, False)
    print("knob %.2f x %.2f x %.2f mm, %.0f mm3" % (b.XLength, b.YLength, b.ZLength, s.Volume))
