"""5-way holder "b_onepiece": one solid block, a top plug and five M2 screws.
Run with FreeCAD's Python:  build.py        writes parts/, hardware/ and stl/ beside this file.

Frames. Local: origin at model (67, -11, 1.9), yaw -15.5 deg, x toward the stick, z up (z 0 = plate
recess floor, plate top 0.4, plate underside -1.9). Wall: d = out of the leaning face (17 deg back),
v = up that face, y = across.

The pocket is made for the owner's measured switch (24 Dec 2026): body 10 wide x 10.5 tall x 2.35
thick, legs 1.5 out each side, a 5.3 boss on the front, 6.38 stalk, each +-0.1. It is NOT made for
the 10 x 10 x 2.5 CAD block. Taken as assumptions: the 10.5 runs up the wall, the legs are at the
sides, and there may be two pegs on the back (grooves kept for them). The stick axis is the CAD's.
"""
import math
import os
import sys

sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD, Part
import math, os, sys  # FreeCAD clears them
import MeshPart

V = FreeCAD.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
C, S = math.cos(math.radians(17.0008)), math.sin(math.radians(17.0008))

# ---- numbers ----
HW = 8.8                                  # half width of the block
DF, DB = 3.95, -2.6                       # front face and back face of the block, in d
VTOP = 16.6                               # top of the block and plug, in v
YC, VC = -0.05, 7.126                     # switch centre line and stick axis
SW_W, SW_H, SW_T = 10.0, 10.5, 2.35        # the measured switch: across, up the wall, thick
BOSS_D = 5.3
RIB_D = 0.15                              # front ribs stand this far off the front wall
PK_Y, PK_D0 = SW_W / 2 + 0.2, 0.02        # pocket: half width, back
PK_D1 = PK_D0 + SW_T + 0.05 + RIB_D       # front wall: rib tips 0.05 off a nominal switch, biting 0.05 at +0.1
PK_V0 = VC - SW_H / 2                     # floor: the stick axis stays where the CAD has it
BITE = 0.0                                # how far the ribs press into a nominal switch; try 0.06 if it rattles
RIB_Y, RIB_D = 0.2 + BITE, RIB_D + BITE    # crush ribs, how far proud (sides, front)
GR_Y, GR_D0, GR_D1 = 7.5, -0.5, 1.6       # terminal and wire grooves in the side walls
SLOT_R = BOSS_D / 2 + 0.55                # window in the front wall: the boss slides down it
PLUG_GAP = 0.1                            # plug to pocket walls, each side
PLUGS = {"plug": PK_V0 + SW_H, "plug_104": PK_V0 + SW_H - 0.1, "plug_106": PK_V0 + SW_H + 0.1}  # bottom in v
SV = 14.9                                 # plug screw height, v
SX, SY, SEAT = -9.7, 6.4, 4.6             # back screws: x, +-y, head seat z (the top of the pad)
FX, FY, FSEAT = 6.0, 6.0, 3.6             # front screws, on two feet
FOOT_X, FOOT_Y = (3.0, 8.4), (3.6, 8.6)
BACK_X = -12.6
HOLE_Z = -1.6                             # plate holes are blind: 0.3 of floor over the board's copper
PILOT, CLEAR, PCLEAR, CBORE, HEAD_D, HEAD_H, CORE = 1.6, 2.3, 2.2, 4.4, 4.0, 1.6, 1.58


def W(d, v, y=0.0):
    return V(d * C - v * S, y, d * S + v * C)


def prism(pts, vec):
    return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(vec)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def wbox(d0, d1, v0, v1, y0, y1):
    return prism([W(d0, v0, y0), W(d1, v0, y0), W(d1, v1, y0), W(d0, v1, y0)], V(0, y1 - y0, 0))


def dcyl(r, d0, d1, v, y):
    """A cylinder square to the leaning face, from d0 to d1."""
    return Part.makeCylinder(r, d1 - d0, W(d0, v, y), W(1, 0))


def dslot(r, d0, d1, v0, v1, y):
    return [dcyl(r, d0, d1, v0, y), dcyl(r, d0, d1, v1, y), wbox(d0, d1, v0, v1, y - r, y + r)]


def one(s, what):
    s = s.removeSplitter()
    if len(s.Solids) != 1 or not s.isValid():
        raise RuntimeError("%s: %d solids, valid %s" % (what, len(s.Solids), s.isValid()))
    return s.Solids[0]


def block():
    vb = (SEAT - DB * S) / C
    xf = DF * C - (0.4 - DF * S) / C * S            # where the front face meets the plate
    pro = [V(BACK_X, -HW, 0.4), V(xf, -HW, 0.4), W(DF, VTOP, -HW), W(DB, VTOP, -HW), W(DB, vb, -HW),
           V(BACK_X, -HW, SEAT)]
    body = prism(pro, V(0, 2 * HW, 0))
    # flat underside on the plate top: it prints standing, as it sits
    body = body.fuse([box(FOOT_X[0], FOOT_X[1], a, b, 0.4, FSEAT)
                      for a, b in ((FOOT_Y[0], FOOT_Y[1]), (-FOOT_Y[1], -FOOT_Y[0]))])
    for s in (-1, 1):                                   # back corners off, clear of the case rim
        body = body.cut(prism([V(BACK_X - 0.1, s * (HW - 1.1), -0.5), V(BACK_X - 0.1, s * (HW + 0.1), -0.5),
                               V(BACK_X + 1.1, s * (HW + 0.1), -0.5)], V(0, 0, 20)))
    cuts = [wbox(PK_D0, PK_D1, PK_V0, VTOP + 2, YC - PK_Y, YC + PK_Y),
            dcyl(SLOT_R, PK_D1 - 0.05, DF + 1, VC, YC),
            wbox(PK_D1 - 0.05, DF + 1, VC, VTOP + 2, YC - SLOT_R, YC + SLOT_R),
            # wire space over the plate's wire hole (narrower between the screws)
            box(-10.0, -2.0, -4.0, 4.0, -0.5, 2.8), box(-7.3, -2.0, -GR_Y, GR_Y, -0.5, 2.8),
            dcyl(PILOT / 2, DB - 0.5, PK_D0 + 0.1, SV, YC)]
    for s in (-1, 1):
        y0, y1 = sorted((YC + s * (PK_Y - 0.01), YC + s * GR_Y))
        cuts.append(wbox(GR_D0, GR_D1, -3, VTOP + 2, y0, y1))       # groove, open at the top and the bottom
        cuts.append(wbox(-3.6, GR_D1, -3, 4.2, y0, y1))            # and out of the back to the wire space
        cuts.append(Part.makeCylinder(CLEAR / 2, SEAT + 2, V(SX, s * SY, -1)))
        cuts.append(Part.makeCylinder(CLEAR / 2, FSEAT + 2, V(FX, s * FY, -1)))
    for s in (-1, 1):                          # the clone's two back pegs slide down these from the top
        cuts.append(wbox(-0.7, PK_D0 + 0.01, VC - 2.75, VTOP + 2, YC + s * 2.2 - 0.55, YC + s * 2.2 + 0.55))
    body = body.cut(cuts)
    ribs = []
    for s in (-1, 1):                                                # side ribs, lead-in at the top
        yw, yt = YC + s * (PK_Y + 0.05), YC + s * (PK_Y - RIB_Y)
        for d0, d1 in ((1.75, 2.4),):
            pts = [W(d0, PK_V0 - 0.05, yw), W(d0, PK_V0 - 0.05, yt), W(d0, 11.3, yt), W(d0, 11.9, yw)]
            ribs.append(prism(pts, W(d1 - d0, 0)))
        ym = YC + s * 4.55                                           # front ribs
        t, b = PK_D1 - RIB_D, PK_D1 + 0.05
        pts = [W(b, PK_V0 - 0.05, ym - 0.3), W(t, PK_V0 - 0.05, ym - 0.3), W(t, 11.4, ym - 0.3), W(b, 11.9, ym - 0.3)]
        ribs.append(prism(pts, V(0, 0.6, 0)))
    return one(body.fuse(ribs), "block")


def plug(v0=PLUGS["plug"]):
    hy = PK_Y - PLUG_GAP
    tongue = max(11.4, v0 - 0.75)
    back = PK_D1 - PLUG_GAP
    body = wbox(0.05, back, v0, VTOP, YC - hy, YC + hy).fuse(
        [wbox(back - 0.1, DF, v0, VTOP, YC - SLOT_R + PLUG_GAP, YC + SLOT_R - PLUG_GAP),
         wbox(PK_D1 + 0.01, DF, tongue, v0 + 0.1, YC - SLOT_R + PLUG_GAP, YC + SLOT_R - PLUG_GAP)])
    # a round screw hole: the screw itself stops the plug, and so the switch, from moving up
    cuts = [dcyl(PCLEAR / 2, -1, DF + 1, SV, YC)]
    cuts += dslot(CBORE / 2, DF - 1.2, DF + 1, SV, VTOP + 3, YC)
    return one(body.cut(cuts), "plug")


def screws():
    out = {}
    for n, x, y, z, L in (("screw_back_a", SX, SY, SEAT, 6), ("screw_back_b", SX, -SY, SEAT, 6),
                          ("screw_front_a", FX, FY, FSEAT, 5), ("screw_front_b", FX, -FY, FSEAT, 5)):
        p = V(x, y, z)                                  # M2 pan heads; threads shown at core size
        out[n] = Part.makeCylinder(HEAD_D / 2, HEAD_H, p).fuse(Part.makeCylinder(CORE / 2, L, p, V(0, 0, -1)))
    seat = DF - 1.2                                                  # M2 x 5
    out["screw_plug"] = dcyl(HEAD_D / 2, seat, seat + HEAD_H, SV, YC).fuse(dcyl(CORE / 2, seat - 5, seat, SV, YC))
    return out


PLACE = FreeCAD.Placement(V(67, -11, 1.9), FreeCAD.Rotation(V(0, 0, 1), -15.5))


def to_model(s):
    t = s.copy()
    t.transformShape(PLACE.toMatrix())
    return t


def plate_of(doc, name):
    """The present plate, read (not changed) from a model file."""
    d = FreeCAD.openDocument(os.path.join(REPO, "cad", "revision", doc), hidden=True)
    s = Part.getShape(d.getObject(name)).copy()
    FreeCAD.closeDocument(d.Name)
    return s


def plate_holes(mirror=False):
    hs = []
    for x, y in ((SX, SY), (SX, -SY), (FX, FY), (FX, -FY)):
        h = to_model(Part.makeCylinder(PILOT / 2, 5, V(x, y, HOLE_Z)))
        hs.append(h.mirror(V(0, 0, 0), V(1, 0, 0)) if mirror else h)
    return hs


def lowest_to_zero(s):
    t = s.copy()
    t.translate(V(0, 0, -t.BoundBox.ZMin))
    return t


def stl(shape, name, defl=0.01):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=defl, AngularDeflection=0.3, Relative=False)
    m.write(os.path.join(HERE, "stl", name + ".stl"))


def main():
    for d in ("parts", "hardware", "stl"):
        os.makedirs(os.path.join(HERE, d), exist_ok=True)
    blk = block()
    plugs = {n: plug(v0) for n, v0 in PLUGS.items()}
    plg = plugs["plug"]
    to_model(blk).exportBrep(os.path.join(HERE, "parts", "block.brep"))
    to_model(plg).exportBrep(os.path.join(HERE, "parts", "plug.brep"))
    for n, s in screws().items():
        to_model(s.removeSplitter()).exportBrep(os.path.join(HERE, "hardware", n + ".brep"))
    pl = one(plate_of("nipboard_left_pcb_rev5.FCStd", "Body").cut(plate_holes()), "plate")
    pr = one(plate_of("nipboard_right_pcb_rev5.FCStd", "PlateRight").cut(plate_holes(True)), "right plate")
    pl.exportBrep(os.path.join(HERE, "parts", "plate.brep"))
    # print poses. block: standing, as it sits. plugs: standing on their top face.
    posed = [("block", blk, 0.01), ("plate", pl, 0.02)]
    for n, q in plugs.items():
        p = q.copy()
        p.rotate(V(0, 0, 0), V(0, 1, 0), 17.0008)       # v now straight up
        p.rotate(V(0, 0, 0), V(1, 0, 0), 180)           # top face down
        posed.append((n, p, 0.01))
    for name, shape, d in posed:
        left = lowest_to_zero(shape)
        right = lowest_to_zero(pr) if name == "plate" else left.mirror(V(0, 0, 0), V(1, 0, 0))
        stl(left, "left_" + name, d)
        stl(right, "right_" + name, d)
    print("built: block %.0f mm3, plug %.0f mm3" % (blk.Volume, plg.Volume))


main()
