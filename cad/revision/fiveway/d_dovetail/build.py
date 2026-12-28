"""5-way switch holder "d_dovetail": no clips and no screws. One wedge key locks everything.

Run with FreeCAD's Python (about 20 s):
  "C:/Program Files/FreeCAD 26.3/bin/python.exe" build.py
Writes parts/*.brep (left half, model axes) and stl/*.stl (both halves, in print pose).

Frames
  local   origin at model (67, -11), turned -15.5 deg, x toward the stick. h = height above the plate's top.
  wall    leans back 17.0008 deg: d points out of the wall (along the stick), v runs up it. The switch's
          back is at d 0.053 and its middle at v 7.126.
"""
import sys
sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD as App
import Part
import math
import os
import sys

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
SOURCE = os.path.join(REPO, "cad", "revision", "nipboard_left_pcb_rev5.FCStd")   # the plate, object Body
SOURCE_BEZEL = os.path.join(REPO, "cad", "revision", "nipboard_left_bezel_rev5.FCStd")

ORIGIN, YAW, LEAN = (67, -11), -15.5, 17.0008
PLATE_T = 2.3
C, S = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
SW_D, SW_V, Y0 = 0.053, 7.126, -0.0515      # the switch: its back, and its middle
CONTACT = 0.01                     # faces drawn touching: this far apart in the model

# the owner's switch, measured by the owner on 24 December 2026: about 10 wide, 10.5 high, 2.35 thick, legs 1.5 out
# on each side, a 5.3 round boss in front. Taken as: 10.5 runs up the wall, legs at the sides. Allowed for: 0.1 each way
SWITCH_T = 2.35
OTHER_T = {"2.5mm_switch": 2.5}    # a spare bezel for a thicker body, as in the CAD model
HALF_V = 5.35                      # half height of the pocket: 10.5 / 2 and 0.1
POCKET_Y = 5.12                    # half width; the crush ridges reach in to 5.0
WALL_D = 0.03                      # the wall behind the switch
GUIDE_D = (1.65, 2.50)             # side guides, in front of the pads and wires
PEG_Y, PEG_W, PEG_DEEP, PEG_V = 2.2, 1.3, 0.8, -3.0    # grooves for the pegs, open at the top
WIRE_D, WIRE_Y = (-0.55, 1.65), (4.95, 7.3)            # channels for the pads and wires
# base
TOP_V = 14.5
HALF_W = 8.8                       # half width of the tower
TOWER_D = (-2.4, 4.5)
REAR_Y = 6.3                       # half width of the foot at the back, between the plate's two cheeks
FOOT_BACK = -9.75
FOOT_LAND, FOOT_BEVEL = 0.4, 1.5   # a straight edge, then 45 degrees
TONGUE_X, TONGUE_H = 4.3, 1.2      # the foot runs on under the bezel
# bezel
BEZEL_D = (2.56, 4.50)
BEZEL_Y = (7.0, 6.1)               # half width at the back and at the front, 45 degrees between
BEZEL_LAND = 0.35
GROOVE_GAP, FRONT_GAP = 0.10, 0.20 # beside the bezel, and in front of it, where the ridges fill the gap
HOLE_R = 3.2                       # clear of the switch's round boss, 5.3 across
TOE_Y = 6.05
TOE_C = 6.85                       # the toe's 45 degree face is x + h = TOE_C. The key lies on it
TOE_TIP, TOE_FOOT = 6.15, 0.15     # how far the toe reaches, in front of the tongue and down almost to the plate
TOE_TOP, TOE_BLEND = 2.80, 3.6     # just above the key; from there it slopes up into the bezel's front
TOE_CLEAR = 0.40                   # between the toe and the plate's lug, so that no load goes into the lug
SEAT_C, SEAT_GAP = 4.5, 0.10       # the tongue's front edge is cut back along x + h = SEAT_C, to make the toe thick
# key: 45 degree faces, wide at the plate's edge
KEY_W, KEY_TAPER = 2.28, 0.10      # width along x in the middle, and how much it changes per mm of y
KEY_Y = (-7.2, 6.3)
KEY_H = (0.15, 2.75)
KEY_SPARE = 0.3                    # the thinner and thicker spare keys
# rails on the plate
RAIL_H, RAIL_OUT, RAIL_Y = 2.95, 10.95, (-8.72, 8.4)
RAIL_STEP = 1.1                    # below this the rail's inner face is upright
REAR_RAIL_X, REAR_RAIL_H = -12.2, 2.4
CHEEK_X, CHEEK_H, CHEEK_GAP = -5.1, 2.0, 0.12
SIDE_Y = (-8.72, 8.7)
LUG_X, LUG_Y, LUG_H, LUG_GAP = (2.4, 4.1), 2.3, 1.1, 0.1    # a lug on the plate in a notch in the foot, below the stick
EDGE, CORNER = 0.25, 1.0            # chamfers: where a part stands on the bed, and on the tower's corners
WIRE_HOLE = (-8.89, -3.295, -2.14, 2.04)     # the plate's wire hole as it is: x from, to, y from, to

PLACE = App.Placement(V(ORIGIN[0], ORIGIN[1], PLATE_T), App.Rotation(V(0, 0, 1), YAW))   # local (x, y, h) to model
H0 = 0.4                           # the wall frame starts 0.4 below the plate's top, on the old recess floor
FLOOR_V, ROOF_V = SW_V - HALF_V, SW_V + HALF_V


def wall(d, v, y=0):
    return V(d * C - v * S, y, d * S + v * C - H0)


def ext(pts, vec):
    return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(vec)


def xh(pts, y0, y1):
    """An outline in x and h, along y."""
    return ext([V(x, y0, h) for x, h in pts], V(0, y1 - y0, 0))


def xy(pts, h0, h1):
    return ext([V(x, y, h0) for x, y in pts], V(0, 0, h1 - h0))


def dy(pts, v0, v1):
    return ext([wall(d, v0, y) for d, y in pts], wall(0, v1) - wall(0, v0))


def dbox(d, v, y):
    p = [(d[0], v[0]), (d[1], v[0]), (d[1], v[1]), (d[0], v[1])]
    return ext([wall(a, b, y[0]) for a, b in p], V(0, y[1] - y[0], 0))


def taper(at, y0, y1):
    """A solid between the outlines at(y0) and at(y1), whose corners move only along x."""
    a, b = [V(x, y0, h) for x, h in at(y0)], [V(x, y1, h) for x, h in at(y1)]
    n = len(a)
    faces = [Part.Face(Part.makePolygon(p + p[:1])) for p in
             [a, b] + [[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for i in range(n)]]
    s = Part.Solid(Part.Shell(faces))
    if s.Volume < 0:
        s.reverse()
    return s


def mir(s, y=0):
    return s.mirror(V(0, y, 0), V(0, 1, 0))


def both(s, y=0):
    return [s, mir(s, y)]


def one(s, what):
    s = s.removeSplitter()
    if len(s.Solids) != 1 or not s.isValid():
        raise RuntimeError("%s: %d solids, valid %s" % (what, len(s.Solids), s.isValid()))
    return s.Solids[0]


def _front_x(d, h):
    v = (h + H0 - d * S) / C
    return d * C - v * S


ABOVE_TONGUE = Part.makeBox(60, 60, 40, V(-30, -30, TONGUE_H))


def key_w(y):
    return KEY_W - KEY_TAPER * y


def base_shape():
    big = 30
    tower = dbox(TOWER_D, (-4, TOP_V), (-HALF_W, HALF_W))
    b0, b1 = FOOT_BACK, FOOT_BACK + FOOT_BEVEL
    top, front = wall(TOWER_D[0], TOP_V), wall(0, TOP_V)
    rear = xh([(b0 + EDGE, 0), (b0, EDGE), (b0, FOOT_LAND), (b1, FOOT_LAND + FOOT_BEVEL), (b1, 3.5), (top.x, top.z), (front.x, front.z), (0, 0)], -REAR_Y, REAR_Y)
    tongue = xh([(-3, 0), (TONGUE_X, 0), (TONGUE_X, TONGUE_H), (-3, TONGUE_H)], -HALF_W, HALF_W)
    s = tower.fuse([rear, tongue]).common(Part.makeBox(60, 60, 40, V(-30, -30, 0)))
    g = GROOVE_GAP
    a, b = BEZEL_Y[0] + g, BEZEL_Y[1] + g
    land = BEZEL_D[0] + BEZEL_LAND + FRONT_GAP
    k = KEY_H[1] + 0.1
    cuts = [
        dbox((WALL_D, 5), (FLOOR_V, big), (Y0 - POCKET_Y, Y0 + POCKET_Y)),
        # the dovetail groove for the bezel, down to the tongue
        dy([(GUIDE_D[1], -a), (land, -a), (land + a - b, -b), (9, -b), (9, b), (land + a - b, b), (land, a), (GUIDE_D[1], a)], -6, big).common(ABOVE_TONGUE),
        dbox((2.32, 5), (-6, big), (Y0 - POCKET_Y, Y0 + POCKET_Y)).common(ABOVE_TONGUE),
        # the key's way past the tower's two front corners
        xh([(TOE_C - 0.1 - k, k), (TOE_C - 0.1 + 1, -1), (12, -1), (12, k)], -20, 20),
        # room for the bezel's toe in front of the tongue
        xh([(SEAT_C - 1.3, 1.3), (SEAT_C - EDGE, EDGE), (SEAT_C - EDGE, -1), (12, -1), (12, 1.3)], -BEZEL_Y[1] - g, BEZEL_Y[1] + g),
        # the notch for the plate's lug
        Part.makeBox(9, 2 * (LUG_Y + LUG_GAP), TONGUE_H + 1.05, V(LUG_X[0] - 0.35, -LUG_Y - LUG_GAP, -1)),
        # room for the wires under the foot, over the plate's wire hole. 1.25 of wall stays behind it
        Part.makeBox(4.4, 5.0, 2.2, V(-7.8, -2.5, -1)),
        Part.makeBox(3.6, 5.0, 4.5, V(-7.0, -2.5, -1)),
    ]
    y0, y1 = WIRE_Y
    cuts += both(dbox(WIRE_D, (FLOOR_V - 1.0, big), WIRE_Y))
    cuts += both(xy([(1.1, y0), (1.1, y1), (-1.6, y1), (-3.0, 5.6), (-7.0, 2.4), (-3.5, 2.4), (-1.9, y0)], -1, 1.35))
    cuts += both(xy([(-0.9, y0), (-0.9, y1), (-1.6, y1), (-3.0, 5.6), (-7.0, 2.4), (-3.5, 2.4), (-1.9, y0)], -1, 2.3))
    cuts += [dbox((WALL_D - PEG_DEEP, 1), (SW_V + PEG_V, big), (Y0 + q - PEG_W / 2, Y0 + q + PEG_W / 2)) for q in (PEG_Y, -PEG_Y)]
    # corners
    w, c = HALF_W, CORNER
    f = TOWER_D[1]
    cuts += both(dy([(f - c, w), (f + 1, w - c - 1), (f + 1, w)], -9, big))
    cuts += both(ext([wall(-9, TOP_V - c, w), wall(-9, TOP_V + 1, w - c - 1), wall(-9, TOP_V + 1, w)], wall(20, 0) - wall(0, 0)))
    cuts += both(ext([V(-12, REAR_Y - EDGE, 0), V(-12, REAR_Y, EDGE), V(-12, REAR_Y, -1), V(-12, REAR_Y - EDGE, -1)], V(12 + wall(TOWER_D[0], 0.8).x - 0.3, 0, 0)))
    q = LUG_Y + LUG_GAP
    cuts += both(ext([V(1, q - 0.1, -0.1), V(1, q - 0.1, EDGE), V(1, q, EDGE), V(1, q + EDGE, 0), V(1, q + EDGE, -0.1)], V(5, 0, 0)).common(
        Part.makeBox(9, 20, 5, V(LUG_X[0] - 0.35, -10, -1))))
    s = s.cut(cuts)
    # crush ridges: they take up a switch, or a print, that is a little small
    tip, m = Y0 + 5.0 + CONTACT, sum(GUIDE_D) / 2
    w = Y0 + POCKET_Y
    add = both(dy([(m - 0.25, w + 0.1), (m - 0.25, w), (m, tip), (m + 0.25, w), (m + 0.25, w + 0.1)], 3.2, 11.2), Y0)
    e = CONTACT / 2
    md, my = BEZEL_D[0] + BEZEL_LAND + 0.45, BEZEL_Y[0] - 0.45      # middle of the bezel's 45 degree edge
    gd, w = (g + FRONT_GAP) / 2, 0.2                                # the ridge: 0.2 to each side of its tip, along the edge
    ridge = [(md + e, my + e), (md + gd + w, my + gd - w), (md + gd + w + 0.15, my + gd - w + 0.15), (md + gd - w + 0.15, my + gd + w + 0.15), (md + gd - w, my + gd + w)]
    for v0 in (3.2, 10.0):
        add += both(dy(ridge, v0, v0 + 3))
    x, q = sum(LUG_X) / 2, LUG_Y + LUG_GAP
    add += both(xy([(x - 0.25, q + 0.1), (x - 0.25, q), (x, LUG_Y + CONTACT), (x + 0.25, q), (x + 0.25, q + 0.1)], 0.3, TONGUE_H))
    r = REAR_Y
    for x in (-7.3, -5.6):
        add += both(xy([(x - 0.25, r - 0.1), (x - 0.25, r), (x, r + CHEEK_GAP - CONTACT), (x + 0.25, r), (x + 0.25, r - 0.1)], 0.3, 1.8))
    return one(s.fuse(add), "base")


def bezel_shape(thick=SWITCH_T):
    d0, d1 = BEZEL_D
    a, b = BEZEL_Y
    back = SW_D + thick + CONTACT / 2                  # what holds the switch
    land = d0 + BEZEL_LAND
    plate = dy([(d0, -a), (land, -a), (land + a - b, -b), (d1, -b), (d1, b), (land + a - b, b), (land, a), (d0, a)], -4, TOP_V)
    if back < d0:
        plate = plate.fuse(dbox((back, d0 + 0.5), (-4, TOP_V), (Y0 - 5.0, Y0 + 5.0)))
    c = SEAT_C + SEAT_GAP * math.sqrt(2)
    toe = xh([(2.9, TONGUE_H), (c - TONGUE_H, TONGUE_H), (c - TOE_FOOT, TOE_FOOT), (TOE_TIP, TOE_FOOT), (TOE_TIP, TOE_C - TOE_TIP),
              (TOE_C - TOE_TOP, TOE_TOP), (_front_x(d1, TOE_BLEND), TOE_BLEND), (2.9, TOE_BLEND)], -TOE_Y, TOE_Y)
    x = LUG_X[1] + TOE_CLEAR                           # clear of the plate's lug, also while the bezel slides down
    toe = toe.cut(xh([(2, -1), (x + 0.7, -1), (x, LUG_H + 0.05), (x, TONGUE_H), (2, TONGUE_H)], -LUG_Y - TOE_CLEAR, LUG_Y + TOE_CLEAR))
    toe = toe.common(dbox((d0, 9), (-9, 9), (-9, 9)))
    roof = dbox((WALL_D + 0.1, d0 + 0.2), (ROOF_V, TOP_V), (Y0 - 5.0, Y0 + 5.0))
    lids = both(dbox((WIRE_D[0] + 0.2, WIRE_D[1] - 0.15), (ROOF_V, TOP_V), (4.6, WIRE_Y[1] - 0.2)))
    lids = [q.cut(dbox((-5, WALL_D + 0.1), (0, 20), (-WIRE_Y[0] - 0.15, WIRE_Y[0] + 0.15))) for q in lids]
    s = plate.common(ABOVE_TONGUE).fuse([toe, roof] + lids)
    ax = wall(1, 0) - wall(0, 0)
    mid = wall(0, SW_V, Y0)
    cuts = [Part.makeCylinder(HOLE_R, 20, mid, ax), Part.makeCone(HOLE_R, HOLE_R + 0.4, 0.4, mid + ax * (d1 - 0.4), ax)]
    if back > d0:
        cuts.append(dbox((0, back), (FLOOR_V - 0.05, ROOF_V), (Y0 - POCKET_Y, Y0 + POCKET_Y)))
    s = one(s.cut(cuts), "bezel")
    # it is printed standing on its top: a small chamfer keeps the first layers from spreading into the groove
    up = wall(0, 1) - wall(0, 0)
    rim = [f for f in s.Faces if (f.CenterOfMass - wall(0, TOP_V)).dot(up) > -1e-6 and f.normalAt(0, 0).dot(up) > 0.99]
    trim = []
    for f in rim:
        for e in f.Edges:
            p, q = e.Vertexes[0].Point, e.Vertexes[1].Point
            m = (q - p).cross(up).normalize()
            if f.isInside((p + q) * 0.5 + m * 0.02, 1e-4, True):
                m = m * -1
            trim.append(ext([p - m * EDGE + up * 0.01, p - m * EDGE, p - up * EDGE, p + m * 0.01 - up * EDGE, p + m * 0.01 + up * 0.01], q - p))
    return one(s.cut(trim), "bezel")


def key_shape(extra=0.0):
    e = CONTACT / 2 * math.sqrt(2)
    h0, h1 = KEY_H
    left = TOE_TIP + 0.15

    def at(y):
        w = TOE_C + key_w(y) + extra
        x = w - RAIL_STEP - 0.3
        return [(left + 0.1, h0), (x - 0.25, h0), (x, h0 + 0.25), (x, w - e - x), (w - e - h1, h1), (TOE_C + e - h1, h1),
                (left, TOE_C + e - left), (left, h0 + 0.1)]
    x0, x1 = TOE_C - h1 + 0.5, 6.13
    lug = xh([(x0, h1 - 0.3), (x1, h1 - 0.3), (x1, h1 + 1.2), (x0, h1 + 1.2)], KEY_Y[0], KEY_Y[0] + 2.4)
    return one(taper(at, *KEY_Y).fuse(lug), "key")


def plate_shape(body):
    """body: the present plate, in model axes."""
    def rail(y):
        w = TOE_C + key_w(y)
        x, r = w - RAIL_STEP, 0.7                      # the inner corner is rounded in three flats, radius about 0.7
        t = r * math.tan(math.radians(22.5))
        turn = [(x - r * (1 - math.cos(math.radians(q))), RAIL_STEP - t + r * math.sin(math.radians(q))) for q in (0, 15, 30, 45)]
        return [(x, -0.5)] + turn + [(w - RAIL_H, RAIL_H), (RAIL_OUT - 0.6, RAIL_H), (RAIL_OUT, RAIL_H - 0.6), (RAIL_OUT, -0.5)]
    front = taper(rail, *RAIL_Y)
    b = FOOT_BACK - CONTACT * math.sqrt(2)            # the 45 degree face passes (b, FOOT_LAND)
    x_in = FOOT_BACK - 0.12
    lip = FOOT_LAND + FOOT_BEVEL - 0.15
    back = xh([(x_in, -0.5), (x_in, FOOT_LAND + x_in - b), (b + lip - FOOT_LAND, lip), (b + lip - FOOT_LAND, REAR_RAIL_H), (REAR_RAIL_X + 0.5, REAR_RAIL_H),
               (REAR_RAIL_X, REAR_RAIL_H - 0.5), (REAR_RAIL_X, -0.5)], *SIDE_Y)
    y1 = REAR_Y + CHEEK_GAP
    cheeks = [Part.makeBox(CHEEK_X - REAR_RAIL_X, SIDE_Y[1] - y1, CHEEK_H + 0.5, V(REAR_RAIL_X, y1, -0.5)),
              Part.makeBox(CHEEK_X - REAR_RAIL_X, -y1 - SIDE_Y[0], CHEEK_H + 0.5, V(REAR_RAIL_X, SIDE_Y[0], -0.5))]
    # close the old recess and the three clip slots, but not the wire hole
    fill = xy([(-15.9, 1.9), (0.3, 8.3), (1.6, 8.3), (1.6, -8.3), (0.3, -8.3), (-15.9, -1.9)], -PLATE_T, 0)
    hole = Part.makeBox(WIRE_HOLE[1] - WIRE_HOLE[0], WIRE_HOLE[3] - WIRE_HOLE[2], 5, V(WIRE_HOLE[0], WIRE_HOLE[2], -5))
    y, h = LUG_Y, LUG_H
    lug = ext([V(LUG_X[0], a, b) for a, b in ((-y, -0.5), (-y, h - 0.3), (-y + 0.3, h), (y - 0.3, h), (y, h - 0.3), (y, -0.5))], V(LUG_X[1] - LUG_X[0], 0, 0))
    add = [front, back, lug] + cheeks + [fill]
    for q in add + [hole]:
        q.transformShape(PLACE.toMatrix())
    return one(body.fuse(add).cut(hole), "plate")


def stl(shape, path, turn, defl):
    import MeshPart
    s = shape.copy()
    s.transformShape(turn.toMatrix())
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=defl, AngularDeflection=0.3, Relative=False)
    m.translate(0, 0, -min(p.z for p in m.Points))
    m.write(path)


def load_body(path):
    d = App.openDocument(path)
    s = Part.getShape(d.getObject("Body")).copy()
    App.closeDocument(d.Name)
    return s


def main():
    for f in ("parts", "stl"):
        os.makedirs(os.path.join(HERE, f), exist_ok=True)
    local = {"base": base_shape(), "bezel": bezel_shape(), "key": key_shape()}
    more = {"key_thin": key_shape(-KEY_SPARE), "key_thick": key_shape(KEY_SPARE)}
    more.update({"bezel_for_" + n: bezel_shape(t) for n, t in OTHER_T.items()})
    flat = App.Placement()
    head_down = App.Placement(V(), App.Rotation(V(0, 1, 0), 180 + LEAN))      # the bezel stands on its top edge
    for n, s in local.items():
        q = s.copy()
        q.transformShape(PLACE.toMatrix())
        q.exportBrep(os.path.join(HERE, "parts", n + ".brep"))
        print(n, round(q.Volume, 1), "mm3")
    for n, s in list(local.items()) + list(more.items()):
        t = head_down if n.startswith("bezel") else flat
        stl(s, os.path.join(HERE, "stl", "left_%s.stl" % n), t, 0.01)
        stl(mir(s), os.path.join(HERE, "stl", "right_%s.stl" % n), t, 0.01)
    if "noplate" in sys.argv:
        return
    for src, n in ((SOURCE, "plate"), (SOURCE_BEZEL, "plate_for_bezel")):
        p = plate_shape(load_body(src))
        if n == "plate":
            p.exportBrep(os.path.join(HERE, "parts", "plate.brep"))
        print(n, round(p.Volume, 1), "mm3")
        stl(p, os.path.join(HERE, "stl", "left_%s.stl" % n), flat, 0.02)
        stl(p.mirror(V(), V(1, 0, 0)), os.path.join(HERE, "stl", "right_%s.stl" % n), flat, 0.02)


if __name__ == "__main__":
    main()
