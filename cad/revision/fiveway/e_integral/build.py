"""5-way holder "e_integral": the leaning wall is part of the plate, a screwed cap holds the switch.

  "C:/Program Files/FreeCAD 26.3/bin/python.exe" build.py
Reads cad/revision/nipboard_left_pcb_rev5.FCStd (not saved), writes parts/, hardware/, stl/.

Local frame: origin at model (67, -11, 1.9), yaw -15.5 deg. Wall frame: d out of the leaning face,
y across, v up the face (lean 17.0008 deg). Plate top is local z 0.4, underside z -1.9.
"""
import math
import os
import sys

sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD, Part
import math, os, sys  # again: FreeCAD clears them
import MeshPart

V = FreeCAD.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "nipboard_left_pcb_rev5.FCStd"))

NX, NZ = math.cos(math.radians(17.0008)), math.sin(math.radians(17.0008))
TOP, UNDER = 0.4, -1.9                       # plate top and underside, local z
YC, VC = -0.05, 7.126                        # switch centre
SW_HALF, SW_FRONT = 5.0, 2.553

# wall
W_T, W_HALF, W_TOP = 4.0, 8.7, 17.5
GUS_Y0, GUS_X, GUS_V = 7.0, -12.2, 13.0      # gussets: inner face, foot (x), where they meet the wall
ROOT_CH = 2.5                                # 45 degree chamfer behind the root
WIN_Y, WIN_V = (4.4, 7.0), (3.2, 11.2)        # wire windows through the wall
RIDGE_Y, RIDGE_W, RIDGE_H, RIDGE_V = 6.7, 1.6, 1.0, (13.1, 16.5)   # keys that hold the cap sideways
# mortise for the cap's hooked tongue (0.3 spare above the tongue: its printed roof is a bridge and sags)
MORT_Y, MOUTH_V, CHAMB_V, LEDGE_D, MORT_D = 2.6, (0.55, 2.9), 0.05, -1.25, -2.45
TONG_Y, STEM_V, BARB_V, BARB_D = 2.45, (0.65, 1.75), 0.2, (-1.45, -2.3)
# screws: two M2 x 8 countersunk, nuts in the back of the wall
SC_Y, SC_V, SC_HOLE, CSK_D, CSK_H = 4.0, 14.4, 2.2, 4.1, 0.95
WALL_HOLE = 2.4                              # through the wall: it prints nearly flat, so comes out low
NUT_AF, NUT_T, NUT_POCKET_AF, NUT_POCKET = 3.9, 1.6, 3.95, 1.8
SCREW_L = 8.0
# cap
C_HALF, C_V, C_FOOT = 8.4, (0.3, 17.2), 0.55
# The owner's measured switch: 10 x 10.5 x 2.35 (+/-0.1), legs 1.5 out each side, 5.3 boss, 6.38 stalk.
# Which way the 10.5 runs was not stated: taken as up the wall, legs at the sides. The CAD block is
# 10 x 10 x 2.5. The main cap, LIPS["235"], is for the measured switch; "250" is only for the CAD block.
POCKET_Y, POCKET_V = 5.15, 5.40              # half sizes of the cap's pocket
RIB_Y, RIB_V, RIB_W = 0.10, 0.12, 0.45       # crush rib heights and half base
LIPS = {"235": 2.50, "250": SW_FRONT + 0.047}   # underside of the front lips, d
FRONT_T, OPEN_R = 1.2, 5.0                   # lips thickness, opening round the dome and stick
PAD_V = (VC - 4.1, VC + 4.1)                 # cap side openings for the 6 terminals and wires
PEG, PEG_D, PEG_DEEP, PEG_RUN = 2.2, 1.1, 0.7, 0.8   # slots for the back pegs, running up-slope for the slide
NIB, NIB_D, NIB_AT = 0.2, 0.8, 4.3           # crush nibs under the lips (clone cap only)


def wall(d, v, y):
    return V(d * NX - v * NZ, y, d * NZ + v * NX)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def wbox(d0, d1, v0, v1, y0, y1):
    pts = [wall(d0, v0, y0), wall(d1, v0, y0), wall(d1, v1, y0), wall(d0, v1, y0)]
    return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(V(0, y1 - y0, 0))


def prism(pts, vec):
    return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(vec)


def dvprism(pts, y0, y1):
    return prism([wall(d, v, y0) for d, v in pts], V(0, y1 - y0, 0))


def cyl(d0, d1, v, y, r0, r1=None):
    """Cylinder or cone along d."""
    p, n = wall(d0, v, y), V(NX, 0, NZ)
    if r1 is None or abs(r1 - r0) < 1e-9:
        return Part.makeCylinder(r0, d1 - d0, p, n)
    return Part.makeCone(r0, r1, d1 - d0, p, n)


def hexprism(d0, d1, v, y, af):
    """Hexagon along d, two flats facing up and down the wall."""
    r = af / math.sqrt(3)
    pts = [wall(d0, v + r * math.sin(math.radians(a)), y + r * math.cos(math.radians(a))) for a in range(0, 360, 60)]
    return prism(pts, V(NX, 0, NZ) * (d1 - d0))


def one(s, what):
    s = s.removeSplitter()
    if len(s.Solids) != 1 or not s.isValid():
        raise RuntimeError("%s: %d solids, valid %s" % (what, len(s.Solids), s.isValid()))
    return s.Solids[0]


BIG = 40
hole = box(-8.88, -3.3, -2.13, 2.03, UNDER - 1, TOP)                       # the wire hole, kept


def plate_part(plate):
    # close the recess and the three clip slots
    fills = [box(-15.52, -0.08, -8.12, 8.02, -0.02, TOP).cut(hole), box(-0.2, 0.1, -6.17, 6.17, -0.02, TOP),
             box(-2.05, 1.35, -3.75, -1.95, UNDER, TOP), box(-2.05, 1.35, 1.95, 3.75, UNDER, TOP),
             box(-15.0, -10.6, -1.4, 1.4, UNDER, TOP)]
    # the recess runs out to the plate's edge: do not fill past the outline (the case wall is there)
    rim = max(plate.slice(V(0, 0, 1), -1.5), key=lambda w: w.BoundBox.DiagonalLength)
    outline = Part.Face(rim)
    outline.translate(V(0, 0, -3 - rim.BoundBox.ZMin))
    outline = outline.extrude(V(0, 0, 6))
    fills[:2] = [f.common(outline) for f in fills[:2]]
    above = box(-BIG, BIG, -BIG, BIG, TOP - 0.1, BIG)
    add = [wbox(-W_T, 0, -3, W_TOP, YC - W_HALF, YC + W_HALF).common(above)]
    back = lambda v: -W_T * NX - v * NZ                                     # x of the back face at v
    zb = lambda v: -W_T * NZ + v * NX
    v0 = (TOP + W_T * NZ) / NX
    for s in (1, -1):
        y0, y1 = sorted((YC + s * GUS_Y0, YC + s * W_HALF))
        add.append(prism([V(back(v0) + 0.5, y0, TOP - 0.1), V(GUS_X, y0, TOP - 0.1), V(GUS_X, y0, TOP + 0.6),
                          V(back(GUS_V), y0, zb(GUS_V)), V(back(GUS_V) + 0.5, y0, zb(GUS_V))], V(0, y1 - y0, 0)))
        # chamfer behind the root, clear of the wire hole
        y0, y1 = sorted((YC + s * 2.2, YC + s * (GUS_Y0 + 0.1)))
        x = back(v0)
        add.append(prism([V(x + 0.6, y0, TOP - 0.1), V(x - ROOT_CH, y0, TOP - 0.1), V(x - ROOT_CH, y0, TOP),
                          V(back((TOP + ROOT_CH + W_T * NZ) / NX), y0, TOP + ROOT_CH),
                          V(back((TOP + ROOT_CH + W_T * NZ) / NX) + 0.6, y0, TOP + ROOT_CH)], V(0, y1 - y0, 0)))
        add.append(wbox(-0.2, RIDGE_H, RIDGE_V[0], RIDGE_V[1], YC + s * RIDGE_Y - RIDGE_W / 2, YC + s * RIDGE_Y + RIDGE_W / 2))
    cuts = [dvprism([(1, MOUTH_V[0]), (1, MOUTH_V[1]), (MORT_D, MOUTH_V[1]), (MORT_D, CHAMB_V), (LEDGE_D, CHAMB_V),
                     (LEDGE_D, MOUTH_V[0])], YC - MORT_Y, YC + MORT_Y)]
    for s in (1, -1):
        y0, y1 = sorted((YC + s * WIN_Y[0], YC + s * WIN_Y[1]))
        cuts.append(wbox(-W_T - 1, 1, WIN_V[0], WIN_V[1], y0, y1))
        cuts.append(cyl(-W_T - 2, 2, SC_V, YC + s * SC_Y, WALL_HOLE / 2))
        cuts.append(hexprism(-W_T - 2, -W_T + NUT_POCKET, SC_V, YC + s * SC_Y, NUT_POCKET_AF))
    for sy in (1, -1):
        for sv in (1, -1):                                  # both ways round
            y, v0 = YC + sy * PEG, VC + sv * PEG
            cuts += [cyl(-PEG_DEEP, 0.5, v0, y, PEG_D / 2), cyl(-PEG_DEEP, 0.5, v0 + PEG_RUN, y, PEG_D / 2),
                     wbox(-PEG_DEEP, 0.5, v0, v0 + PEG_RUN, y - PEG_D / 2, y + PEG_D / 2)]
    s = plate.fuse(fills + add).cut(cuts)
    return one(s, "plate")


def cap_part(lip, nibs=False):
    C_D = lip + FRONT_T
    body = wbox(0, C_D, C_V[0], C_V[1], YC - C_HALF, YC + C_HALF).common(box(-BIG, BIG, -BIG, BIG, C_FOOT, BIG))
    h, hv = POCKET_Y, POCKET_V
    cuts = [wbox(-1, lip, VC - hv, VC + hv, YC - h, YC + h),
            cyl(-1, C_D + 1, VC, YC, OPEN_R)]
    for s in (1, -1):
        y0, y1 = sorted((YC + s * 4.9, YC + s * (C_HALF + 1)))
        cuts.append(wbox(-1, lip, PAD_V[0], PAD_V[1], y0, y1))    # the front stays: it joins top and bottom
        y = YC + s * RIDGE_Y
        cuts.append(wbox(-1, RIDGE_H + 0.15, RIDGE_V[0] - 0.7, C_V[1] + 1, y - RIDGE_W / 2 - 0.1, y + RIDGE_W / 2 + 0.1))
        y = YC + s * SC_Y
        cuts.append(cyl(-1, C_D + 1, SC_V, y, SC_HOLE / 2))
        cuts.append(cyl(C_D - CSK_H, C_D, SC_V, y, SC_HOLE / 2, CSK_D / 2))
    body = body.cut(cuts)
    add = []
    w = RIB_W

    def rib(tri):     # triangle of (y, v), run along d
        return prism([wall(0.3, v, y) for y, v in tri], V(NX, 0, NZ) * (lip - 0.2))

    for s in (1, -1):
        for v in (VC - 4.7, VC + 4.7):                        # side walls, clear of the terminals
            y = YC + s * h
            add.append(rib([(y + s * 0.1, v - w), (y - s * RIB_Y, v), (y + s * 0.1, v + w)]))
        for y in (YC - 3.0, YC + 3.0):                         # top and bottom walls
            v = VC + s * hv
            add.append(rib([(y - w * 1.6, v + s * 0.1), (y, v - s * RIB_V), (y + w * 1.6, v + s * 0.1)]))
    add.append(dvprism([(0.6, STEM_V[0]), (0.6, STEM_V[1]), (BARB_D[1], STEM_V[1]), (BARB_D[1], BARB_V + 0.2),
                        (BARB_D[1] + 0.2, BARB_V), (BARB_D[0], BARB_V), (BARB_D[0], STEM_V[0])],
                       YC - TONG_Y, YC + TONG_Y))
    if nibs:
        for sy in (1, -1):
            for sv in (1, -1):
                add.append(cyl(lip - NIB, lip + 0.05, VC + sv * NIB_AT, YC + sy * NIB_AT, NIB_D / 2))
    return one(body.fuse(add), "cap")


def hardware():
    C_D = LIPS["235"] + FRONT_T
    out = {}
    for name, s in (("left", -1), ("right", 1)):
        y = YC + s * SC_Y
        head = cyl(C_D - CSK_H, C_D - 0.05, SC_V, y, 1.0, 1.9 + 0.0)
        shank = cyl(C_D - SCREW_L, C_D - CSK_H, SC_V, y, 1.0)
        out["screw_" + name] = head.fuse(shank).removeSplitter()
        d0 = -W_T + NUT_POCKET - NUT_T
        out["nut_" + name] = hexprism(d0, d0 + NUT_T, SC_V, y, NUT_AF).cut(cyl(d0 - 1, d0 + 3, SC_V, y, 1.0))
    return out


def print_stl(shape, name, pose, defl):
    for side in ("left", "right"):
        s = shape.copy()
        if side == "right":
            s = s.mirror(V(0, 0, 0), V(1, 0, 0))
        if pose == "face_down":             # the cap's front face on the bed
            n = FRAME.Rotation.multVec(V(NX, 0, NZ))
            if side == "right":
                n.x = -n.x
            s.transformShape(FreeCAD.Placement(V(), FreeCAD.Rotation(n, V(0, 0, -1))).toMatrix(), True)
        b = s.BoundBox
        s.translate(V(-b.Center.x, -b.Center.y, -b.ZMin))
        m = MeshPart.meshFromShape(Shape=s, LinearDeflection=defl, AngularDeflection=0.3, Relative=False)
        m.translate(0, 0, -m.BoundBox.ZMin)
        m.write(os.path.join(HERE, "stl", "%s_%s.stl" % (side, name)))


for f in ("parts", "hardware", "stl"):
    os.makedirs(os.path.join(HERE, f), exist_ok=True)
FRAME = FreeCAD.Placement(V(67, -11, 1.9), FreeCAD.Rotation(V(0, 0, 1), -15.5))
doc = FreeCAD.openDocument(SRC)
old = doc.Body.Shape.copy()
FreeCAD.closeDocument(doc.Name)
old.transformShape(FRAME.inverse().toMatrix(), True)


def to_model(s):
    s = s.copy()
    s.transformShape(FRAME.toMatrix(), True)
    return s


plate = to_model(plate_part(old.Solids[0]))
caps = {k: to_model(cap_part(v, k == "235")) for k, v in LIPS.items()}
cap = caps["235"]          # the main cap: the measured switch
plate.exportBrep(os.path.join(HERE, "parts", "plate.brep"))
cap.exportBrep(os.path.join(HERE, "parts", "cap.brep"))
for k, s in hardware().items():
    to_model(s).exportBrep(os.path.join(HERE, "hardware", k + ".brep"))
# the plate must not cut into the case (zero gap there is on purpose, shared volume is not)
doc = FreeCAD.openDocument(SRC)
case = doc.Body001.Shape.copy()
FreeCAD.closeDocument(doc.Name)
window = to_model(box(-22, 14, -15, 15, -3, 27))
shared = plate.common(window).common(case.common(window)).Volume
if shared > 1e-3:
    raise RuntimeError("plate and case share %.3f mm3" % shared)
print_stl(plate, "plate", "flat", 0.02)
# a small cut of the plate round the holder, to try nuts, hook, slide and wires before the full plate
piece = plate.common(to_model(box(-17, 6, -9, 11, -3, 30)))
print_stl(max(piece.Solids, key=lambda q: q.Volume), "test_piece", "flat", 0.02)
print("test piece: %d solid(s), %.1f mm3" % (len(piece.Solids), piece.Volume))
for k, s in caps.items():
    print_stl(s, "cap_" + k, "face_down", 0.01)
print("plate %.1f mm3, cap %.1f mm3" % (plate.Volume, cap.Volume))
