"""Make the 5-way switch mount clip together, with no glue, in a left-half file.

In the FreeCAD GUI:
  import add_fiveway_clips as m; m.add_fiveway_clips(App.getDocument("nipboard_left"))
  m.export_stls(App.getDocument("nipboard_left"), "<folder>")
Then save, and build the right half with make_right_half.py. Run it once per file: it refuses to run twice.

  base to plate   a rigid toe under the base's tail hooks under the plate, then two legs cut from
                  the base's front wall snap through the plate, one each side of the middle
  bezel to base   a post on the bezel's bottom edge goes through a hole in the base's front wall, and
                  its toe hooks behind the wall. Then one wide solid clip on the top edge bends
                  over the top of the wall and snaps behind it. The switch is trapped between the
                  two, and both sides stay open for its pads

Frames. Base frame: the parts' own, origin at FW_X, FW_Y on the recess floor, x toward the stick,
z up. The front wall leans back 17 degrees; on it, v runs up the wall and d points out of it. The
switch and the bezel rest on d = 0.05. The plate's underside is at z = -(Plate_T - FW_RecessDepth).
"""
import math
import os

import FreeCAD as App
import Part

V = App.Vector
NX, NZ = math.cos(math.radians(17.0008)), math.sin(math.radians(17.0008))  # the wall's outward normal
FACE, BACK = 0.0516, -1.64         # the wall, in d

# legs, in y and z
LEG_Y0, LEG_Y1 = 2.5, 3.6          # 1.1 thick
LEG_ROOT = 7.2                     # about 8.8 mm of leg above the hook
LEG_CATCH = 0.45                   # how far each hook reaches under the plate
LEG_IN, LEG_OUT = 0.55, 0.4        # gaps beside the leg: room to bend, and to print apart
HOOK_H, SLACK = 1.0, 0.1
# plate slots, in x and y
SLOT_X = (-2.05, 1.35)
SLOT_Y = (LEG_Y0 - LEG_IN, LEG_Y1 + 0.15)
TOE_SLOT = (-15.0, -10.6, 1.4)     # x from, x to, half width
# toe under the tail
TOE_X0, TOE_X1, TOE_CATCH, TOE_W = -14.85, -13.8, 0.75, 1.2
# bottom post, in v (its toe reaches down to TOE_Z above the recess floor) and y
POST_W, POST_V = 1.2, (1.15, 1.95)
HOLE_W, HOLE_V = 1.3, (1.05, 2.05, 2.95)  # bottom, top at the front, top at the back: room to swing in
PTOE_V, PTOE_D, PTOE_Z = 0.72, 0.65, 0.15
# top clip, in v, d and y
HEAD_V, HEAD_D, HEAD_W = 14.35, -3.0, 4.4  # the wall is cut down to here, with a thicker head to hook on
CLIP_T, CLIP_W, CLIP_CATCH = 1.15, 5.0, 0.35
ROOF_V, GAP_D = 13.0, 2.0              # the bezel's roof over the switch; the clip is free of it up to GAP_D


def _wall(d, v, y):
    """Wall coordinates to the base frame."""
    return V(d * NX - v * NZ, y, d * NZ + v * NX)


def _prism(pts, vec):
    return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(vec)


def _wbox(d0, d1, v0, v1, y0, y1):
    """A box square to the wall."""
    return _prism([_wall(d0, v0, y0), _wall(d1, v0, y0), _wall(d1, v1, y0), _wall(d0, v1, y0)], V(0, y1 - y0, 0))


def _dy(pts, v0, v1):
    """A (d, y) outline, extruded up the wall."""
    return _prism([_wall(d, v0, y) for d, y in pts], _wall(0, v1 - v0, 0))


def _dv(pts, y0, y1):
    """A (d, v) outline, extruded across the wall."""
    return _prism([_wall(d, v, y0) for d, v in pts], V(0, y1 - y0, 0))


def _mirror(s):
    return s.mirror(V(0, 0, 0), V(0, 1, 0))


def _both(s):
    return [s, _mirror(s)]


def base_shape(old, under):
    """under: thickness of plate below the base (recess floor to underside)."""
    slab = _wbox(BACK, FACE, -8, 20, -10, 10)
    z_hook = -under - SLACK
    # cut the legs free of the wall and the foot
    cuts = _both(_wbox(BACK - 0.5, FACE + 1, -8, 20, SLOT_Y[0], LEG_Y1 + LEG_OUT).common(
        Part.makeBox(40, 40, LEG_ROOT + 10, V(-20, -20, -10))))
    cuts.append(_wbox(BACK - 2, FACE + 1, HEAD_V, 20, -9, 9))
    # the hole for the post, and room in the foot for its toe
    cuts.append(_dv([(FACE + 1, HOLE_V[0]), (FACE + 1, HOLE_V[1]), (FACE - 0.25, HOLE_V[1]), (BACK - 0.1, HOLE_V[2]),
                     (BACK - 0.1, HOLE_V[0])], -HOLE_W, HOLE_W))
    cuts.append(Part.makeBox(4, 2 * HOLE_W, 3, V(-4, -HOLE_W, -1)).common(_wbox(-9, BACK, -8, 20, -9, 9)))
    body = old.cut(cuts)
    # legs: straight inside, hook outwards under the plate, tapered to find the slot
    tip = z_hook - HOOK_H
    out = LEG_Y1 + 0.15 + LEG_CATCH
    leg = _prism([V(-10, y, z) for y, z in (
        (LEG_Y0, LEG_ROOT + 0.3), (LEG_Y1, LEG_ROOT + 0.3), (LEG_Y1, z_hook), (out, z_hook),
        (out, z_hook - 0.25), (LEG_Y1 - 0.35, tip), (LEG_Y0, tip))], V(20, 0, 0)).common(slab)
    # toe: its front slopes so it prints without support when the base lies on its face
    toe = _prism([V(x, -TOE_W, z) for x, z in (
        (TOE_X0, 0.4), (TOE_X0, z_hook), (TOE_X0 - TOE_CATCH, z_hook), (TOE_X0 - TOE_CATCH, z_hook - 0.5),
        (TOE_X0 - 0.2, tip), (TOE_X1, tip), (TOE_X1 + 2.4, 0), (TOE_X1 + 2.4, 0.4))], V(0, 2 * TOE_W, 0))
    # the head: a ledge behind the top of the wall. It makes the clip longer, so it bends more easily
    head = _dv([(BACK + 0.2, HEAD_V), (HEAD_D + 0.2, HEAD_V), (HEAD_D, HEAD_V - 0.2), (HEAD_D, HEAD_V - 1.5),
                (BACK + 0.2, HEAD_V - 2.2)], -HEAD_W, HEAD_W)
    return _one(body.fuse(_both(leg) + [toe, head]), "base")


def bezel_shape(old):
    # take off the old top, leaving a roof over the switch
    body = old.cut([_wbox(-1, GAP_D, ROOF_V, 20, -9, 9)])
    under, top = HEAD_V + SLACK, HEAD_V + SLACK + CLIP_T
    c = HEAD_D - SLACK
    lip = HEAD_V - CLIP_CATCH
    clip = _dv([(3.3, 13.0), (3.3, 14.4), (1.3, top), (c - 1.5, top), (c - 1.5, under + 0.2), (c - 0.5, lip),
                (c, lip), (c, under), (0.6, under), (GAP_D, ROOF_V + 0.5), (GAP_D, 13.0)], -CLIP_W, CLIP_W)
    b = BACK - SLACK
    low = lambda d: max(PTOE_V, (PTOE_Z - d * NZ) / NX)   # stay off the plate
    post = _dv([(1.2, POST_V[1]), (1.2, POST_V[0]), (b, POST_V[0]), (b, low(b)), (b - PTOE_D, low(b - PTOE_D)),
                (b - PTOE_D, POST_V[1] - 0.45), (-0.5, POST_V[1])], -POST_W, POST_W)
    return _one(body.fuse([clip, post]), "bezel")


def _one(s, what):
    s = s.removeSplitter()
    if len(s.Solids) != 1 or not s.isValid():
        raise RuntimeError("%s: %d solids, valid %s" % (what, len(s.Solids), s.isValid()))
    return s.Solids[0]


def _set_shape(obj, shape):
    expr = [e for p, e in obj.ExpressionEngine if p == "Placement"][0]
    obj.setExpression("Placement", None)
    obj.Placement = App.Placement()
    obj.Shape = shape
    obj.setExpression("Placement", expr)


def _local(obj):
    s = obj.Shape.copy()
    s.Placement = App.Placement()
    return s


def _plate_slots(doc):
    import Sketcher
    body, ref = doc.Body, doc.FiveWayWireSketch
    sk = body.newObject("Sketcher::SketchObject", "FiveWayClipSketch")
    sk.Label = "5-way clip slots sketch"
    sk.AttachmentSupport = ref.AttachmentSupport
    sk.MapMode = ref.MapMode
    for p, e in ref.ExpressionEngine:
        sk.setExpression(p, e)
    rects = [(SLOT_X[0], SLOT_X[1], SLOT_Y[0], SLOT_Y[1]), (SLOT_X[0], SLOT_X[1], -SLOT_Y[1], -SLOT_Y[0]),
             (TOE_SLOT[0], TOE_SLOT[1], -TOE_SLOT[2], TOE_SLOT[2])]
    for x0, x1, y0, y1 in rects:
        pts = [V(x0, y0, 0), V(x1, y0, 0), V(x1, y1, 0), V(x0, y1, 0)]
        ids = [sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]), False) for i in range(4)]
        sk.addConstraint([Sketcher.Constraint("Coincident", ids[i], 2, ids[(i + 1) % 4], 1) for i in range(4)]
                         + [Sketcher.Constraint("Block", i) for i in ids])
    prev = body.Tip
    pk = body.newObject("PartDesign::Pocket", "FiveWayClipSlots")
    pk.Label = "5-way clip slots"
    pk.Profile = sk
    pk.Type = "ThroughAll"
    pk.Reversed = doc.FiveWayWireHole.Reversed
    body.Tip = pk
    doc.recompute()
    if pk.ViewObject is not None:
        sk.Visibility = prev.Visibility = False
        for p in ("ShapeColor", "Transparency", "LineColor"):
            setattr(pk.ViewObject, p, getattr(prev.ViewObject, p))
        pk.Visibility = True
    return pk


def add_fiveway_clips(doc):
    if doc.getObject("FiveWayClipSlots") is not None:
        raise RuntimeError("%s already has the 5-way clips" % doc.Name)
    under = float(doc.Params.Plate_T) - float(doc.Params.FW_RecessDepth)
    base, bezel = base_shape(_local(doc.FiveWayBase), under), bezel_shape(_local(doc.FiveWayBezel))
    _set_shape(doc.FiveWayBase, base)
    _set_shape(doc.FiveWayBezel, bezel)
    doc.FiveWayBase.Label = "5-way base, clips into the plate (5-way-bottom_2.stl)"
    doc.FiveWayBezel.Label = "5-way bezel, clips onto the base (5-way_top_2.stl)"
    _plate_slots(doc)
    doc.recompute()


def print_pose(shape):
    """Lay a part on the front face of its sloping wall: that face goes to z = 0, the rest above it."""
    s = shape.copy()
    front = max((f for f in s.Faces if f.normalAt(0, 0).x > 0.9), key=lambda f: f.Area)
    n = front.normalAt(0, 0)
    d = front.Vertexes[0].Point.dot(n)
    s.transformShape(App.Placement(V(0, 0, d), App.Rotation(V(0, 1, 0), 90 + math.degrees(math.atan2(n.z, n.x)))).toMatrix())
    return s


def export_stls(doc, folder):
    import MeshPart
    out = {}
    for name, obj in (("5-way-bottom_2.stl", doc.FiveWayBase), ("5-way_top_2.stl", doc.FiveWayBezel)):
        m = MeshPart.meshFromShape(Shape=print_pose(_local(obj)), LinearDeflection=0.01, AngularDeflection=0.3, Relative=False)
        m.write(os.path.join(folder, name))
        out[name] = (m.BoundBox, m.Volume)
    return out
