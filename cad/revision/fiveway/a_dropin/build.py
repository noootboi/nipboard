"""a_dropin: 5-way holder for the present plate and board. Run with FreeCAD's Python: python build.py

Local frame: origin at model (67, -11, 1.9), yaw -15.5 deg; x toward the stick, z up, z 0 = recess floor.
Wall frame: d out of the wall (leaning back 17.0008 deg), v up the wall. Switch back rests on d = 0.05.
"""
import os
import sys
sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD as App
import Part
import MeshPart
import math, os, sys  # again: FreeCAD clears them

HERE = os.path.dirname(os.path.abspath(__file__))
V = App.Vector
TH = math.radians(17.0008)
NX, NZ = math.cos(TH), math.sin(TH)

# ---- numbers
UNDER, SLACK = 1.9, 0.1            # plate under the recess floor; gap above a hook
FACE, BACK = 0.05, -1.64           # wall faces, d
YC = -0.0515                       # middle of the switch and of the recess
SW_V0, SW_V1, SW_HALF, SW_FRONT = 2.126, 12.126, 5.0005, 2.558
WALL_TOP, HEAD_V = 14.5, 13.25   # above HEAD_V the wall is a wide head: the stop for the bezel
# rail: wall is WF half wide at the front, WB at the back, 45 deg between; the bezel wraps behind
WF, WB, CH0, RAIL_GAP = 6.3, 5.5, -0.25, 0.10
# bezel
B_HALF, B_BACK, B_FRONT, B_TOP, B_ZMIN = 7.6, -2.2, 3.8, 13.9, 0.5
POCKET = 5.2                       # pocket half width, 0.2 per side; ribs take it up
RIB_GAP = 0.02                     # side rib tip to the nominal switch
END_HALF = 5.22                    # end rib tips from the switch's middle; the measured switch is 10.5 (+/-0.1) that way
FRONT_TIP = 2.36                   # tips of four crush pads behind the front plate; the measured switch is 2.35 thick
TERM_Y, TERM_V = 6.7, 4.1          # slots in the rail lips, so the terminals can pass going in
WIN_R = 4.0                        # round front window: the real switch has a dome up to 7.5 across
FRONT_IN = 2.57                    # inner face of the front plate
V_CLEAR = 0.35                     # pocket wall above and below, from the 10.0 CAD block: 10.7 in all
PEG, PEG_W, PEG_DEPTH = 2.2, 1.05, 0.7  # grooves for the two pegs on the switch's back, either way up
SIDE_V, SIDE_D = (3.2, 11.1), 1.7  # side windows for the terminals and wires
SIDE_RIB_V = (2.5, 11.7)
# legs
LEG_Y0, LEG_Y1, LEG_ROOT, HOOK_OUT, HOOK_H = 2.55, 3.65, 7.2, 4.15, 1.0
LEG_HELD = 3.2
SLIT = (1.95, 4.05)
# toe (toe slot x -15..-10.6, half width 1.4)
TOE_X0, TOE_X1, TOE_CATCH, TOE_W, TOE_T = -14.85, -13.8, 0.75, 1.25, 1.1
# floor and gussets
FLOOR_T, FLOOR_X0, FLOOR_HALF, RECESS_GAP = 1.2, -15.4, 5.45, 0.1
GUS_Y, GUS_TOP_V, GUS_TAIL_X = (4.15, 5.45), 11.0, -14.5
TAIL_T = 2.2                       # floor thickness at the back, ramping down to FLOOR_T
OPEN_HALF, OPEN_X = 2.75, -9.2    # floor opening for wires and the key
BED_CHAMFER, FOOT_CHAMFER = 0.35, 0.15
# foot: where it bears on the recess's front edge (x 0.08, 0.4 deep) its face is upright, so it lands flat, not on a line
FOOT_X, FOOT_SLIT, FOOT_HALF = 0.02, 3.75, 5.85
# key
KEY_Y = (2.0, 2.5)
KEY_BUMP_V = 2.4


def w(d, v, y):
    return V(d * NX - v * NZ, y, d * NZ + v * NX)


def prism(pts, vec):
    return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(vec)


def wbox(d0, d1, v0, v1, y0, y1):
    return prism([w(d0, v0, y0), w(d1, v0, y0), w(d1, v1, y0), w(d0, v1, y0)], V(0, y1 - y0, 0))


def dy(pts, v0, v1):
    return prism([w(d, v0, y) for d, y in pts], w(0, v1 - v0, 0))


def dv(pts, y0, y1):
    return prism([w(d, v, y0) for d, v in pts], V(0, y1 - y0, 0))


def xz(pts, y0, y1):
    return prism([V(x, y0, z) for x, z in pts], V(0, y1 - y0, 0))


def xy(pts, z0, z1):
    return prism([V(x, y, z0) for x, y in pts], V(0, 0, z1 - z0))


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def both(s):
    return [s, s.mirror(V(0, 0, 0), V(0, 1, 0))]


def one(s, what):
    s = s.removeSplitter()
    if len(s.Solids) != 1 or not s.isValid():
        raise RuntimeError("%s: %d solids, valid %s, %s" % (what, len(s.Solids), s.isValid(), [x.Volume for x in s.Solids]))
    return s.Solids[0]


def xback(z, d=BACK):
    return (d - z * NZ) / NX


def wall_section(gap):
    """(d, y) outline of the wall with its two rails, grown sideways by gap."""
    half = [(FACE, WF + gap), (CH0 + 0.0, WF + gap), (CH0 - (WF - WB), WB + gap)]
    return half


def base():
    # wall with rails
    h = wall_section(0)
    pts = [(d, YC + y) for d, y in h] + [(BACK, YC + WB), (BACK, YC - WB)] + [(d, YC - y) for d, y in h[::-1]]
    head = wbox(BACK, FACE, HEAD_V, WALL_TOP, YC - B_HALF, YC + B_HALF)
    wall = dy(pts, -3, WALL_TOP).fuse(head).cut(box(-30, 20, -12, 12, -10, 0))
    wall = wall.cut(both(box(-20, 20, SLIT[0], SLIT[1], 0.6, LEG_ROOT)))
    wall = wall.cut(both(box(-20, 20, SLIT[0], FOOT_SLIT, -5, 0.6)))
    wall = wall.cut(both(box(-0.6, 5, FOOT_HALF, 12, -1, 0.5)))
    wall = wall.cut(both(box(FOOT_X, 5, FOOT_SLIT - 0.01, 12, -1, 0.6)))     # the upright face
    # floor: below z 0.5 it fills the tapered recess, above it is a flat deck for the gussets
    half = lambda x: 1.67 + 0.414 * (x + 15.5) - RECESS_GAP
    low = xy([(FLOOR_X0, YC - half(FLOOR_X0)), (-0.2, YC - half(-0.2)), (-0.2, YC - 6.05), (1.0, YC - 6.05),
              (1.0, YC + 6.05), (-0.2, YC + 6.05), (-0.2, YC + half(-0.2)), (FLOOR_X0, YC + half(FLOOR_X0))], 0, 0.5)
    plan = [(FLOOR_X0, YC - 4.2), (-14.5, YC - FLOOR_HALF), (1.0, YC - FLOOR_HALF), (1.0, YC + FLOOR_HALF),
            (-14.5, YC + FLOOR_HALF), (FLOOR_X0, YC + 4.2)]
    tail = xz([(-20, 0.5), (-8.2, 0.5), (-8.2, FLOOR_T), (-11.2, TAIL_T), (-20, TAIL_T)], -12, 12)
    deck = xy(plan, 0.5, FLOOR_T).fuse(xy(plan, 0.5, TAIL_T).common(tail))
    front = xz([(-20, -1), (xback(0, BACK + 0.2), -1), (xback(0, BACK + 0.2), 0),
                (xback(TAIL_T, BACK + 0.2), TAIL_T), (-20, TAIL_T)], -12, 12)
    low = low.common(box(-20, 5, YC - FLOOR_HALF, YC + FLOOR_HALF, -1, 1))   # the bezel's lips slide past outside
    floor = low.fuse(deck).common(front)
    floor = floor.cut([xy([(5, -OPEN_HALF), (-5.0, -OPEN_HALF), (-5.0, -2.2), (OPEN_X, -2.2), (OPEN_X, 2.2),
                           (-5.0, 2.2), (-5.0, OPEN_HALF), (5, OPEN_HALF)], -1, 5)])
    # legs stay free; the underside of this notch is 45 deg so it prints without a flat ledge
    d0, y1 = BACK - 0.45, SLIT[1] + 0.1
    notch = dy([(3, SLIT[0]), (3, y1), (d0, y1), (d0 - (y1 - SLIT[0]), SLIT[0])], -5, 12)
    floor = floor.cut(both(notch))
    # gussets behind the wall, each with a hole for three wires
    gus = []
    for y0, y1 in ((YC + GUS_Y[0], YC + GUS_Y[1]), (YC - GUS_Y[1], YC - GUS_Y[0])):
        top = w(BACK, GUS_TOP_V, 0)
        g = xz([(xback(0.5, BACK + 0.2), 0.5), (top.x + 0.2 * NX, top.z + 0.2 * NZ), (top.x - 0.9, top.z),
                (GUS_TAIL_X, TAIL_T), (GUS_TAIL_X, 0.5)], y0, y1)
        hole = dv([(-2.6, 4.2), (-2.6, 7.4), (-3.6, 7.4), (-5.2, 5.8), (-5.2, 4.2)], y0 - 1, y1 + 1)
        gus.append(g.cut(hole))
        inner, out = (y0, -1) if y0 > YC else (y1, 1)     # 1 mm chamfer in the corner between gusset and floor
        fil = prism([V(-20, inner - out * 0.05, TAIL_T - 0.05), V(-20, inner + out * 1.0, TAIL_T - 0.05),
                     V(-20, inner + out * 1.0, TAIL_T), V(-20, inner, TAIL_T + 1.0), V(-20, inner - out * 0.05, TAIL_T + 1.0)],
                    V(8.8, 0, 0))
        side = xz([(GUS_TAIL_X, 0.5), (-11.2, 0.5), (-11.2, TAIL_T + 1.0), (GUS_TAIL_X, TAIL_T + 1.0)], -12, 12)
        gus.append(fil.common(side))
    # legs
    z_hook = -UNDER - SLACK
    tip = z_hook - HOOK_H
    wall = wall.fuse(both(wbox(BACK, FACE, 0, 20, LEG_Y1 - 0.05, SLIT[1] + 0.05).common(box(-20, 20, 0, 12, LEG_HELD, LEG_ROOT + 0.3))))   # legs held on their outer side from LEG_HELD up: shorter, stiffer
    slab = wbox(BACK, FACE, -8, 20, -9, 9)
    leg = prism([V(-10, y, z) for y, z in (
        (LEG_Y0, LEG_ROOT + 0.3), (LEG_Y1, LEG_ROOT + 0.3), (LEG_Y1, -UNDER + 0.04), (HOOK_OUT, -UNDER - 0.16),
        (HOOK_OUT, z_hook - 0.25), (LEG_Y1 - 0.35, tip), (LEG_Y0, tip))], V(20, 0, 0)).common(slab)
    # toe under the tail, and a block that stops the holder creeping forward
    ztip = z_hook - TOE_T
    toe = xz([(TOE_X0, 0.4), (TOE_X0, z_hook), (TOE_X0 - TOE_CATCH, z_hook), (TOE_X0 - TOE_CATCH, z_hook - 0.6),
              (TOE_X0 - 0.2, ztip), (TOE_X1, ztip), (TOE_X1 + (-ztip) * 0.8, 0), (TOE_X1 + (-ztip) * 0.8, 0.4)],
             -TOE_W, TOE_W)
    # grooves for the two pegs on the switch's back: open at the bottom, so the switch can slide up with the bezel
    top = (SW_V0 + SW_V1) / 2 + PEG + PEG_W / 2
    grooves = [wbox(FACE - PEG_DEPTH, FACE + 0.2, -4, top, *sorted((YC + s * (PEG - PEG_W / 2), YC + s * (PEG + PEG_W / 2))))
               for s in (1, -1)]
    for s in (1, -1):                               # dimples the key's bumps click into
        v, a, b = KEY_BUMP_V, s * (SLIT[0] + 0.02), s * (SLIT[0] - 0.15)
        grooves.append(prism([w(-1.45, v - 0.75, a), w(-1.45, v + 0.75, a), w(-1.45, v + 0.35, b), w(-1.45, v - 0.35, b)],
                             w(0.85, 0, 0)))
    return chamfer_bed(one(wall.fuse([floor, toe] + gus + both(leg)).cut(grooves), "base"))


def bed_chamfer_at(m):
    """Size of the cut for a bed edge with middle m."""
    y = abs(m.y)
    if 0.1 < m.z < 0.65 and y > FOOT_SLIT - 0.05:    # the top of the upright face: already clear of the plate
        return 0
    if m.z < LEG_ROOT and 2.5 < y < 4.2 and not abs(y - SLIT[1]) < 0.01:   # on a leg
        return FOOT_CHAMFER if y > 3.6 else 0
    if abs(m.z) < 0.01:                              # the foot stands on this edge
        return FOOT_CHAMFER
    return BED_CHAMFER


def chamfer_bed(s):
    """45 deg round the outline of the face that lies on the bed, so a spread first layer does not bind."""
    n = V(NX, 0, NZ)
    faces = [f for f in s.Faces if f.Surface.TypeId == "Part::GeomPlane" and f.normalAt(0, 0).dot(n) > 0.999
             and abs(f.Vertexes[0].Point.dot(n) - FACE) < 1e-4]
    # one triangular cut along every straight edge of that face (OpenCascade's own chamfer fails on it)
    wedges = []
    for f in faces:
        for e in [e for wire in f.Wires for e in wire.Edges]:
            p, q = e.Vertexes[0].Point, e.Vertexes[-1].Point
            inward = n.cross(q - p)
            inward.normalize()
            if not f.isInside((p + q) * 0.5 + inward * 0.01, 1e-6, True):
                inward = -inward
            c = bed_chamfer_at((p + q) * 0.5)
            if not c:
                continue
            tri = [p + inward * (c + 0.1) + n * 0.1, p - n * (c + 0.1) - inward * 0.1, p - inward * 0.1 + n * 0.1]
            wedges.append(prism(tri, q - p))
    return one(s.cut(wedges), "base chamfer")


def bezel():
    outer = wbox(B_BACK, B_FRONT, -3, B_TOP, YC - B_HALF, YC + B_HALF)
    # 1 mm chamfer on the top front edge
    outer = outer.cut(dv([(B_FRONT - 1.0, B_TOP + 0.01), (B_FRONT + 0.01, B_TOP - 1.0), (B_FRONT + 1, B_TOP + 1)], -9, 9))
    outer = outer.cut(box(-30, 20, -12, 12, -20, B_ZMIN))
    g = RAIL_GAP
    h = wall_section(g)
    # everything behind the wall face: the wall, its rails and the open middle behind it
    pts = [(FACE, YC + WF + g), (CH0, YC + WF + g), (CH0 - (WF - WB), YC + WB + g), (B_BACK - 1, YC + WB + g),
           (B_BACK - 1, YC - WB - g), (CH0 - (WF - WB), YC - WB - g), (CH0, YC - WF - g), (FACE, YC - WF - g)]
    cuts = [dy(pts, -5, WALL_TOP + 0.05)]
    cuts.append(wbox(FACE - 0.01, FRONT_IN, SW_V0 - V_CLEAR, SW_V1 + V_CLEAR, YC - POCKET, YC + POCKET))
    cuts.append(Part.makeCylinder(WIN_R, B_FRONT + 1 - FRONT_IN + 0.1, w(FRONT_IN - 0.1, (SW_V0 + SW_V1) / 2, YC), w(1, 0, 0)))
    for s in (1, -1):
        cuts.append(wbox(FACE, SIDE_D, SIDE_V[0], SIDE_V[1], *sorted((YC + s * (POCKET - 0.1), YC + s * 9))))
    cuts.append(wbox(B_BACK - 1, FACE, HEAD_V - 0.05, 20, -9, 9))   # the bezel stops under the wall's head
    vc = (SW_V0 + SW_V1) / 2
    for s in (1, -1):
        cuts.append(wbox(B_BACK - 1, FACE + 0.02, vc - TERM_V, vc + TERM_V, *sorted((YC + s * 5.0, YC + s * TERM_Y))))
    body = outer.cut(cuts)
    ribs = []
    tri = 0.3
    for s in (1, -1):                               # sides of the switch
        for v in SIDE_RIB_V:
            ribs.append(dy_tri([(v - tri, s * (POCKET + 0.05)), (v + tri, s * (POCKET + 0.05)),
                                (v + 0.08, s * (SW_HALF + RIB_GAP)), (v - 0.08, s * (SW_HALF + RIB_GAP))]))
    for y in (-3.6, 3.6):                           # under the switch
        for edge, tipv in ((SW_V0 - V_CLEAR - 0.05, (SW_V0 + SW_V1) / 2 - END_HALF),):   # below only: above is a bridge
            ribs.append(prism([w(FACE, edge, YC + y - tri), w(FACE, edge, YC + y + tri),
                               w(FACE, tipv, YC + y + 0.08), w(FACE, tipv, YC + y - 0.08)],
                              w(FRONT_IN - FACE, 0, 0)))
    # snug ribs on the rail, so the bezel does not rattle on the wall
    for s in (1, -1):
        e = WB + g
        for v in (1.9, 12.15):
            a, b = YC + s * (e + 0.05), YC + s * (WB + 0.02)
            ribs.append(prism([w(B_BACK, v - 0.6, a), w(B_BACK, v + 0.6, a), w(B_BACK, v + 0.3, b), w(B_BACK, v - 0.3, b)],
                              w(BACK - B_BACK + 0.3, 0, 0)))
    for y in (-3.4, 3.4):                           # pads that press the switch back against the wall
        for v in (vc - 4.2, vc + 4.2):
            a, b = YC + y - 0.8, YC + y + 0.8
            ribs.append(prism([w(FRONT_IN + 0.05, v - 0.4, a), w(FRONT_IN + 0.05, v + 0.4, a),
                               w(FRONT_TIP, v + 0.1, a), w(FRONT_TIP, v - 0.1, a)], V(0, b - a, 0)))
    return one(body.fuse(ribs), "bezel")


def dy_tri(pts):
    """(v, y offset) outline, run from the wall face to the front of the pocket."""
    return prism([w(FACE, v, YC + y) for v, y in pts], w(FRONT_IN - FACE, 0, 0))


def key():
    k0, k1 = KEY_Y
    # blades: in the slits beside the legs, down through the plate; sloped so they miss the plate behind the wall
    prof = [(-2.8, 4.2), (-0.5, 4.2), (-0.5, -1.5), (-0.8, -1.8), (-1.3, -1.8), (-1.6, -1.5),
            (-1.6, 0.2), (-2.8, 1.4)]
    blades = []
    for s in (1, -1):
        blades.append(dv(prof, *sorted((s * k0, s * k1))))
        v = KEY_BUMP_V                              # click bump: 0.1 into the middle of the wall on the way in
        a, b = s * (k0 + 0.05), s * (SLIT[0] - 0.10)
        blades.append(prism([w(-1.4, v - 0.7, a), w(-1.4, v + 0.7, a), w(-1.4, v + 0.3, b), w(-1.4, v - 0.3, b)],
                            w(0.7, 0, 0)))
    bridge = wbox(-2.8, BACK - 0.05, 1.4, 4.2, -k0 - 0.1, k0 + 0.1)
    return one(bridge.fuse(blades), "key")


def to_model(s):
    s = s.copy()
    s.transformShape(App.Placement(V(67, -11, 1.9), App.Rotation(V(0, 0, 1), -15.5)).toMatrix(), True)
    return s


def pose(s, down):
    """down: local direction that goes to the bed."""
    s = s.copy()
    s.transformShape(App.Placement(V(), App.Rotation(down, V(0, 0, -1))).toMatrix(), True)
    b = s.optimalBoundingBox()
    s.translate(V(-b.Center.x, -b.Center.y, -b.ZMin))
    return s


def main():
    for sub in ("parts", "stl"):
        os.makedirs(os.path.join(HERE, sub), exist_ok=True)
    n = V(NX, 0, NZ)
    made = {"base": (base(), n),
            "bezel": (bezel(), V(0, 0, -1)),   # standing as in use, so the rail lips are not pulled off their layers
            "key": (key(), n)}                 # flat on the blades
    for name, (s, down) in made.items():
        to_model(s).exportBrep(os.path.join(HERE, "parts", name + ".brep"))
        p = pose(s, down)
        for side, q in (("left", p), ("right", p.mirror(V(), V(1, 0, 0)))):
            m = MeshPart.meshFromShape(Shape=q, LinearDeflection=0.01, AngularDeflection=0.3, Relative=False)
            b = m.BoundBox
            m.translate(0, 0, -b.ZMin)
            m.write(os.path.join(HERE, "stl", "%s_%s.stl" % (side, name)))
        print(name, "volume %.1f" % s.Volume, "print size %.1f x %.1f x %.1f" % (b.XLength, b.YLength, b.ZLength))


if __name__ == "__main__":
    main()
