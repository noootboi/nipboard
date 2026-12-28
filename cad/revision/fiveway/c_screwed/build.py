"""5-way holder, design c_screwed: M2 screws. FreeCAD's Python:  build.py   (writes beside itself).

Local frame as in cad/scripts/add_fiveway_clips.py: origin model (67, -11, 1.9), yaw -15.5 deg, x toward
the stick, z up. On the 17 degree wall, v runs up it and d points out of it. The switch is not moved.
Plate underside z = -1.9, plate top z = 0.4.
"""
import os, sys, math
sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD, Part
import os, sys, math   # FreeCAD clears earlier imports
import MeshPart
V = FreeCAD.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
PLATE_SRC = os.path.join(HERE, "..", "..", "nipboard_left_pcb_rev5.FCStd")   # object Body, only read

# ---- numbers
NX, NZ = math.cos(math.radians(17.0008)), math.sin(math.radians(17.0008))
TOP, UNDER = 0.4, -1.9                  # plate top and underside
W = 8.8                                 # half width; the case wall is at y = -9.2
FACE, WALL_BACK = 0.05, -2.35           # base wall, in d; the switch back rests on FACE
WALL_HW, WALL_TOP = 5.0, 16.9           # half width above the lower bosses, top of the wall in v
BOSS_D = -4.6                           # back of the bosses for the bezel screws
SW_D1 = 2.558                           # front face of the reference block (2.5); the pocket floor sits just above it
# the owner's switch (measured 24 December): body 10 across x 10.5 up the wall x 2.35, legs 1.5 out each side,
# boss 5.3, stalk 6.38. Which way the 10.5 runs is assumed. Centred on the stick (y 0, v STICK_V).
POCKET_HW, POCKET_HL = 5.12, 5.35       # half width, half length: 10.24 x 10.70
STICK_V, STICK_HOLE = 7.13, 3.9       # the common clone's front dome is up to 7.5 across
# also left room for the common SMD clone (as reported by the switch specialist)
PEG, PEG_D, PEG_DEEP = 2.2, 1.1, 0.7  # two back pegs, either way round: four holes at +-PEG
TERM_V0, TERM_V1, TERM_Y, TERM_D = 3.35, 10.95, 7.5, 1.65   # terminals and wires, both sides
NOTCH_V0, NOTCH_D = 3.65, -1.2        # (leaves 0.4 above the low pilots)
# notch in the base face behind the lowest terminals
B_REAR, B_FRONT = 0.40, 3.8             # bezel: rear stops 0.35 short of the wall (screws clamp the switch)
LOW_V, LOW_Y, HIGH_V = 2.4, 6.8, 14.8   # bezel screws: two low (y = +-LOW_Y), one above
PILOT, CLEAR = 1.7, 2.2                 # M2 self-tapping
HEAD_D, HEAD_H, SHANK = 3.8, 1.5, 1.68  # pan head
BEZEL_L, BASE_L = 6.0, 6.0               # all six screws M2x6: longer ones hit the plate or go into the board
BEZEL_PILOT_D = -3.0                     # blind, so it stays inside the base above the plate
# base to plate
SCREWS = [(-8.5, 5.4), (-8.5, -5.4), (-13.2, 0.0)]
SEAT = 4.4                              # z under the base screw heads: tip at SEAT - 6 = -1.6
BOSS_OD, BORE, BOSS_TOP = 4.4, 4.6, 3.0
PAD_R = 3.5
CHAMFER = 0.4                            # front bottom edge of the base: room for first-layer spread
FOOT_TOP = 2.4
WEB_HW = 1.6
# old openings in the plate that are now filled (add_fiveway_clips.py)
OLD_SLOTS = [(-2.05, 1.35, 1.95, 3.75), (-2.05, 1.35, -3.75, -1.95), (-15.0, -10.6, -1.4, 1.4)]

PL = FreeCAD.Placement(V(67, -11, 1.9), FreeCAD.Rotation(V(0, 0, 1), -15.5))


def moved(s, pl):
    s = s.copy(); s.transformShape(pl.toMatrix(), True); return s


def wall(d, v, y):
    return V(d * NX - v * NZ, y, d * NZ + v * NX)


def prism(pts, vec):
    return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(vec)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def wbox(d0, d1, v0, v1, y0, y1):
    return prism([wall(d0, v0, y0), wall(d1, v0, y0), wall(d1, v1, y0), wall(d0, v1, y0)], V(0, y1 - y0, 0))


def cyl_z(x, y, r, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def cyl_d(v, y, r, d0, d1):
    return Part.makeCylinder(r, d1 - d0, wall(d0, v, y), V(NX, 0, NZ))


def one(s, what):
    s = s.removeSplitter()
    if len(s.Solids) != 1 or not s.isValid():
        raise RuntimeError("%s: %d solids, valid %s" % (what, len(s.Solids), s.isValid()))
    return s.Solids[0]


BEZEL_SCREWS = [(LOW_V, LOW_Y), (LOW_V, -LOW_Y), (HIGH_V, 0.0)]


def base():
    bits = [wbox(WALL_BACK, FACE, 0.0, 4.8, -W, W), wbox(WALL_BACK, FACE, 0.0, WALL_TOP, -WALL_HW, WALL_HW)]
    for s in (1, -1):
        bits.append(wbox(BOSS_D, FACE, 0.0, 4.8, *sorted((s * 4.6, s * W))))
    bits.append(wbox(BOSS_D, FACE, 12.4, WALL_TOP, -2.2, 2.2))
    # foot: a slab on the plate, wide at the front, narrowing to the rear screw
    plan = [(1.0, W), (-10.5, W), (-13.2, PAD_R), (-13.2 - PAD_R, PAD_R)]
    plan += [(x, -y) for x, y in reversed(plan)]
    foot = prism([V(x, y, TOP) for x, y in plan], V(0, 0, SEAT - TOP))
    bits.append(foot.common(box(-30, 5, -W, W, TOP, FOOT_TOP)))
    bits += [cyl_z(x, y, PAD_R, TOP, SEAT).common(foot) for x, y in SCREWS]
    # central web bracing the wall, with an arch for the wires
    web = prism([V(p.x, -WEB_HW, p.z) for p in (wall(-1, 15.0, 0), V(-11.0, 0, FOOT_TOP), V(-11.0, 0, TOP),
                                                wall(-1, 0.4, 0))], V(0, 2 * WEB_HW, 0))
    bits.append(web.cut(box(-8.6, -2.9, -3, 3, 0, 4.4)))
    # front collars run straight on to the wall, so none of them starts in the air when printed
    bits += [box(x, 1.0, *sorted((s * 4.6, s * W)), TOP, SEAT) for x, y in SCREWS[:2] for s in [1 if y > 0 else -1]]
    b = bits[0].fuse(bits[1:])
    # nothing in front of the switch face, below the plate top or over the wire hole
    b = b.common(wbox(-25, FACE, -10, 30, -W, W)).common(box(-30, 10, -W, W, TOP, 30))
    cuts = [box(-9.0, -3.0, -2.1, 2.1, 0, FOOT_TOP + 0.3)]
    for x, y in SCREWS:
        cuts += [cyl_z(x, y, BORE / 2, 0, BOSS_TOP + 0.1), cyl_z(x, y, CLEAR / 2, 0, SEAT + 0.1),
                 cyl_z(x, y, HEAD_D / 2 + 0.2, SEAT, 25)]
    cuts += [cyl_d(v, y, PILOT / 2, BEZEL_PILOT_D, FACE + 1) for v, y in BEZEL_SCREWS]
    cuts += [cyl_d(STICK_V + i * PEG, k * PEG, PEG_D / 2, FACE - PEG_DEEP, FACE + 1) for i in (1, -1) for k in (1, -1)]
    cuts += [wbox(NOTCH_D, FACE + 1, NOTCH_V0, 4.9, *sorted((s * WALL_HW, s * TERM_Y))) for s in (1, -1)]
    c = V((FACE - TOP * NZ) / NX, 0, TOP)           # front face meets the underside here
    up, back = V(-NZ, 0, NX), V(-1, 0, 0)
    out = c - (up + back) * 0.3
    cuts.append(prism([V(p.x, -W - 1, p.z) for p in (c + up * CHAMFER, out + up * CHAMFER, out,
                                                     out + back * CHAMFER, c + back * CHAMFER)], V(0, 2 * W + 2, 0)))
    return one(b.cut(cuts), "base")


def bezel():
    half = [(W, 0.6), (W, 5.0), (6.6, 5.6), (6.6, 12.6), (4.0, 13.6), (4.0, WALL_TOP + 0.2)]
    pts = half + [(-y, v) for y, v in reversed(half)]
    b = prism([wall(B_REAR, v, y) for y, v in pts], wall(B_FRONT - B_REAR, 0, 0))
    b = b.common(box(-30, 10, -20, 20, TOP + 0.2, 30))
    y0, y1 = -POCKET_HW, POCKET_HW
    inner = SW_D1 + 0.007
    cuts = [wbox(0, inner, STICK_V - POCKET_HL, STICK_V + POCKET_HL, y0, y1),
            # open sides behind the front face, for the pads and wires
            wbox(0, inner, 4.3, TERM_V1, y1 - 0.1, 12), wbox(0, inner, 4.3, TERM_V1, -12, y0 + 0.1),
            wbox(0, TERM_D, TERM_V0, TERM_V1, y1 - 0.1, TERM_Y), wbox(0, TERM_D, TERM_V0, TERM_V1, -TERM_Y, y0 + 0.1),
            cyl_d(STICK_V, 0, STICK_HOLE, 0, B_FRONT + 1)]
    cuts += [cyl_d(v, y, CLEAR / 2, 0, B_FRONT + 1) for v, y in BEZEL_SCREWS]
    return one(b.cut(cuts), "bezel")


def plate():
    doc = FreeCAD.openDocument(os.path.abspath(PLATE_SRC), True)
    p = doc.Body.Shape.copy()
    FreeCAD.closeDocument(doc.Name)
    loc = moved(p, PL.inverse())
    near = loc.common(box(-22, 8, -12, 12, -3, 1))
    # the recess floor's outline and the wire hole, from sections of the old plate
    def inside(z, pred):
        for w in near.slice(V(0, 0, 1), z):
            if pred(w.BoundBox):
                return Part.Face(w)
        raise RuntimeError("plate outline not found at z %g" % z)
    rec = inside(0.2, lambda r: r.XMin < -15 and r.XMin > -17 and r.YLength > 12)
    hole = inside(-1.0, lambda r: -9.5 < r.XMin < -8 and r.XLength < 7)
    rec.translate(V(0, 0, -0.2))
    hole.translate(V(0, 0, 1.0))
    hole_prism = hole.extrude(V(0, 0, 4)); hole_prism.translate(V(0, 0, -2.5))
    fills = [rec.extrude(V(0, 0, TOP)).cut(hole_prism)]
    fills += [box(x0, x1, y0, y1, UNDER, TOP) for x0, x1, y0, y1 in OLD_SLOTS]
    fills += [cyl_z(x, y, BOSS_OD / 2, TOP, BOSS_TOP) for x, y in SCREWS]
    p = p.fuse([moved(f, PL) for f in fills]).removeSplitter()
    p = p.cut([moved(cyl_z(x, y, PILOT / 2, UNDER - 0.5, BOSS_TOP + 0.5), PL) for x, y in SCREWS])
    return one(p, "plate")


def screws():
    out = {}
    for i, (x, y) in enumerate(SCREWS):
        out["screw_base%d_M2x6" % (i + 1)] = cyl_z(x, y, SHANK / 2, SEAT - BASE_L, SEAT).fuse(
            cyl_z(x, y, HEAD_D / 2, SEAT, SEAT + HEAD_H)).removeSplitter()
    for i, (v, y) in enumerate(BEZEL_SCREWS):
        out["screw_bezel%d_M2x6" % (i + 1)] = cyl_d(v, y, SHANK / 2, B_FRONT - BEZEL_L, B_FRONT).fuse(
            cyl_d(v, y, HEAD_D / 2, B_FRONT, B_FRONT + HEAD_H)).removeSplitter()
    return out


def print_pose(shape):
    """Front face of the sloping wall to z = 0."""
    s = shape.copy()
    front = max((f for f in s.Faces if f.normalAt(0, 0).x > 0.9), key=lambda f: f.Area)
    n = front.normalAt(0, 0)
    d = front.Vertexes[0].Point.dot(n)
    s.transformShape(FreeCAD.Placement(V(0, 0, d), FreeCAD.Rotation(V(0, 1, 0), 90 + math.degrees(
        math.atan2(n.z, n.x)))).toMatrix())
    return s


def stl(name, shape, tol):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=tol, AngularDeflection=0.3, Relative=False)
    m.translate(0, 0, -m.BoundBox.ZMin)
    m.write(os.path.join(HERE, "stl", "left_%s.stl" % name))
    r = m.copy()
    mat = FreeCAD.Matrix(); mat.A11 = -1
    r.transform(mat)
    r.flipNormals()
    r.write(os.path.join(HERE, "stl", "right_%s.stl" % name))


for f in ("parts", "hardware", "stl"):
    os.makedirs(os.path.join(HERE, f), exist_ok=True)
loc = {"base": base(), "bezel": bezel()}
for k, s in loc.items():
    moved(s, PL).exportBrep(os.path.join(HERE, "parts", k + ".brep"))
    stl(k, print_pose(s), 0.01)
    print(k, round(s.Volume, 1), s.BoundBox)
p = plate()
p.exportBrep(os.path.join(HERE, "parts", "plate.brep"))
stl("plate", p, 0.02)
for k, s in screws().items():
    moved(s, PL).exportBrep(os.path.join(HERE, "hardware", k + ".brep"))
print("plate", round(p.Volume, 1))
