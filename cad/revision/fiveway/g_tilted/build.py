"""5-way holder "g_tilted": f_compact moved back, leaned further, with a stronger hook and stronger clips.
No screws. The cap hooks in at the bottom and snaps over the top of the wall, as before.

  <FreeCAD's python> build.py        writes parts/ and stl/ from ../../nipboard_left_rev7.FCStd (not saved)

cad/scripts/revise_rev8.py puts it in the models. Local frame: origin at model (67, -11, 1.9), yaw -15.5 deg,
the same as f_compact's, so the plate's wire hole and the board's J5 pads keep their place.
Wall frame: d out of the leaning face, y across, v up the face. Plate top is local z 0.4, underside z -1.9.
"""
import sys
sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD, Part
import math, os, sys  # again: FreeCAD clears them
import MeshPart

V = FreeCAD.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "nipboard_left_rev7.FCStd"))
LEAN, BACK, UP = 27.0, 2.0, 1.4              # f_compact: 17, 0, 0. BACK is away from the thumb keys. UP makes room for the deeper slot
NX, NZ = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
TOP, UNDER = 0.4, -1.9                       # plate top and underside, local z
YC, VC = -0.05, 7.126                        # switch centre
BIG = 40

HALF = 6.4                                   # half width of wall and cap: the switch's legs reach 6.5
W_T, W_TOP = 4.4, 13.6                       # wall thickness and height
BAND, NECK = (3.0, 11.3), 5.2                # beside the legs the wall is only this half width: room for the wires
GUS_X = -11.6                                # gussets, under the wall's own overhang; the wires pass over them
GUSSETS = [(4.7, HALF, 3.0), (3.7, NECK, 7.3)]   # from y, to y, height on the wall
KEY_Y, KEY_TOP = 1.5, 14.5                   # rib on top of the wall, between the two clips: holds the cap sideways
KEY_D, KEY_V, KEY_GAP = 1.9, (12.6, 13.9), 0.10   # it reaches forward into the cap's stiff roof; sloped below, so it prints without support
TOE_Y, TOE = 3.7, 1.0                        # sloped foot in front of the wall, beside the slot; the cap's bottom is cut back for it
TOE_GAP = 0.25
# slot through the wall for the cap's hook: low at the front, higher at the back, so the hook can swing in
SLOT_Y, LEDGE_D = 3.55, -1.5
SLOT_TOP, CORNER = 2.55, 0.6                 # top of the slot at the front; its upper corners are cut off, so the wall is less likely to crack there
SLOT = [(1, -0.75), (1, SLOT_TOP), (-0.3, SLOT_TOP), (-W_T - 1, SLOT_TOP + (W_T + 0.7) / 3), (-W_T - 1, 1.0), (-3.2, -0.7), (LEDGE_D, -0.7),
        (LEDGE_D, 0.0), (LEDGE_D + 0.15, 0.15), (-0.5, 0.15), (0.1, -0.75)]     # the ledge's front edge slopes away, so the hook can tip in
HOOK_Y = 3.4
# the toe reaches 0.65 below the ledge (f_compact: 0.3), and the hook's root is the cap's whole thick bottom
HOOK = [(0.6, -0.1), (0.6, 1.7), (0.0, 1.7), (-0.05, 2.35), (-0.6, 2.35), (-1.6, 1.65), (-2.65, 1.1), (-2.8, 0.95), (-2.8, -0.3), (-2.6, -0.5),
        (-1.75, -0.5), (-1.62, -0.25), (-1.62, 0.05), (-1.42, 0.25), (0.0, 0.25), (0.25, -0.1)]
# plate below: the wire hole, moved back with the wall, and two grooves from it to the board's front J5 pads
HOLE_X, HOLE_Y = (-10.4, -5.9), (-2.13, 2.03)
GROOVES, GROOVE_X, GROOVE_W, GROOVE_H = (-1.27, 1.27), (-6.0, -2.7), 1.5, 0.8
# cap
LIP, FRONT_T, OPEN_R = 2.50, 1.2, 4.0        # underside of the front, its thickness, opening round boss and stick
C_BOTTOM, ROOF = -0.3, 13.3
POCKET_Y, POCKET_V = 5.15, 5.40              # half sizes of the pocket: switch 10 x 10.5 x 2.35
RIB_Y, RIB_V, RIB_W = 0.10, 0.12, 0.45       # crush ribs
NIB, NIB_D, NIB_AT = 0.2, 0.8, 4.3
CLIP_V, CATCH = (13.7, 14.8), 0.5            # the two clips on top: 1.1 thick at the front, free from there back
CLIP_TIP, HEAD = 14.35, 1.0                  # they thin out to 0.65 at the wall's back, which spreads the bend; length of the head
PEG, PEG_D, PEG_DEEP, PEG_RUN = 2.2, 1.3, 0.7, 0.5   # dimples, in case the switch has pegs on its back


def wall(d, v, y): return V(-BACK + d * NX - v * NZ, y, UP + d * NZ + v * NX)
def front(z): return -BACK - (z - UP) * NZ / NX      # x of the wall's front face at height z
def box(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def prism(pts, vec): return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(vec)
def dvprism(pts, y0, y1): return prism([wall(d, v, y0) for d, v in pts], V(0, y1 - y0, 0))
def wbox(d0, d1, v0, v1, y0, y1): return dvprism([(d0, v0), (d1, v0), (d1, v1), (d0, v1)], y0, y1)
def cyl(d0, d1, v, y, r): return Part.makeCylinder(r, d1 - d0, wall(d0, v, y), V(NX, 0, NZ))
def side(s, a, b): return sorted((YC + s * a, YC + s * b))


def one(s, what):
    s = s.removeSplitter()
    if len(s.Solids) != 1 or not s.isValid():
        raise RuntimeError("%s: %d solids, valid %s" % (what, len(s.Solids), s.isValid()))
    return s.Solids[0]


def corners(half, top):
    # the material above both upper corners of the slot or the hook
    return [prism([wall(-BIG, v, YC + s * y) for y, v in ((half - CORNER, top), (half, top - CORNER), (half + 3, top - CORNER), (half + 3, top + 9), (half - CORNER, top + 9))],
                  V(NX, 0, NZ) * 2 * BIG) for s in (1, -1)]


def toe(gap):
    # the slope in front of the wall; for the cap's cut it is moved out by gap
    x, k = front(TOP), gap * 1.5
    return prism([V(x - 2, -BIG, TOP - 0.5), V(x + TOE + k + 0.5, -BIG, TOP - 0.5), V(x - 1.8 + k, -BIG, TOP + TOE + 0.9), V(x - 2, -BIG, TOP + TOE + 0.9)]
                 if gap else [V(x - 1.5, -BIG, TOP - 0.1), V(x + TOE, -BIG, TOP - 0.1), V(x + TOE, -BIG, TOP), V(front(TOP + TOE), -BIG, TOP + TOE), V(x - 1.5, -BIG, TOP + TOE)],
                 V(0, 2 * BIG, 0))


def plate_part(plate):
    hole = box(*HOLE_X, *HOLE_Y, UNDER - 1, TOP)
    # close the recess and the three clip slots of the first holder, not past the plate's edge
    fills = [box(-15.52, -0.08, -8.12, 8.02, -0.02, TOP).cut(hole), box(-0.2, 0.1, -6.17, 6.17, -0.02, TOP),
             box(-2.05, 1.35, -3.75, -1.95, UNDER, TOP), box(-2.05, 1.35, 1.95, 3.75, UNDER, TOP),
             box(-15.0, -10.6, -1.4, 1.4, UNDER, TOP),
             box(HOLE_X[1], -3.2, HOLE_Y[0] - 0.1, HOLE_Y[1] + 0.1, UNDER, TOP)]        # front of the old wire hole
    rim = max(plate.slice(V(0, 0, 1), -1.5), key=lambda w: w.BoundBox.DiagonalLength)
    outline = Part.Face(rim)
    outline.translate(V(0, 0, -3 - rim.BoundBox.ZMin))
    outline = outline.extrude(V(0, 0, 6))
    fills[:2] = [f.common(outline) for f in fills[:2]]
    add = [dvprism([(-W_T, -3), (0, -3), (0, W_TOP - 0.3), (-0.3, W_TOP), (-W_T, W_TOP)], YC - HALF, YC + HALF)
           .common(box(-BIG, BIG, -BIG, BIG, TOP - 0.1, BIG)),
           dvprism([(-W_T, W_TOP - 0.5), (-0.3, KEY_V[0]), (0, KEY_V[0]), (KEY_D, KEY_V[1]), (KEY_D, KEY_TOP), (-W_T, KEY_TOP)], YC - KEY_Y, YC + KEY_Y)]
    r = wall(-W_T + 0.5, (TOP - UP + W_T * NZ) / NX, 0)
    cuts = [dvprism(SLOT, YC - SLOT_Y, YC + SLOT_Y).cut(corners(SLOT_Y, SLOT_TOP))
            .fuse([hole] + [box(*GROOVE_X, y - GROOVE_W / 2, y + GROOVE_W / 2, UNDER - 1, UNDER + GROOVE_H) for y in GROOVES])]
    for s in (1, -1):
        y0, y1 = side(s, TOE_Y, HALF)
        add.append(toe(0).common(box(-BIG, BIG, y0, y1, TOP - 0.1, BIG)))
        for a, b, v in GUSSETS:
          y0, y1 = side(s, a, b); g = wall(-W_T, v, 0)
          add.append(prism([V(r.x, y0, TOP - 0.1), V(GUS_X, y0, TOP - 0.1), V(GUS_X, y0, TOP + 0.5), V(g.x, y0, g.z),
                          V(g.x + 0.5, y0, g.z)], V(0, y1 - y0, 0)))
        # beside the legs, sloped at both ends so that the wall above prints without support
        cuts.append(prism([wall(-W_T - 1, v, YC + s * y) for y, v in ((NECK, BAND[0] + 1.2), (HALF, BAND[0]), (HALF + 1, BAND[0]), (HALF + 1, BAND[1] + 1.0), (NECK, BAND[1] - 1.2))],
                          V(NX, 0, NZ) * (W_T + 2)))
        for t in (1, -1):
            y, v = YC + s * PEG, VC + t * PEG
            cuts += [cyl(-PEG_DEEP, 0.5, v, y, PEG_D / 2), cyl(-PEG_DEEP, 0.5, v + PEG_RUN, y, PEG_D / 2),
                     wbox(-PEG_DEEP, 0.5, v, v + PEG_RUN, y - PEG_D / 2, y + PEG_D / 2)]
    return one(plate.fuse(fills + add).cut(cuts), "plate")


def cap_part():
    D = LIP + FRONT_T
    c = 0.8                                                                 # chamfer on the top front edge
    body = dvprism([(0, 0.3), (0.25, C_BOTTOM), (D - 0.6, C_BOTTOM), (D, C_BOTTOM + 0.6), (D, CLIP_V[1] - c), (D - c, CLIP_V[1]), (LIP - 0.3, CLIP_V[1]), (LIP - 0.3, ROOF), (0, ROOF)],
                   YC - HALF, YC + HALF)
    cuts = [wbox(-1, LIP, VC - POCKET_V, VC + POCKET_V, YC - POCKET_Y, YC + POCKET_Y), cyl(-1, D + 1, VC, YC, OPEN_R),
            # frees the clips from the roof; round at the front, where they bend
            wbox(-1, LIP - 0.2, ROOF, CLIP_V[0], YC - HALF - 1, YC + HALF + 1),
            Part.makeCylinder(0.2, 2 * HALF + 2, wall(LIP - 0.2, (ROOF + CLIP_V[0]) / 2, YC - HALF - 1), V(0, 1, 0))]
    hook = dvprism(HOOK, YC - HOOK_Y, YC + HOOK_Y)
    behind = dvprism([(-9, -3), (0.05, -3), (0.05, 9), (-9, 9)], -9, 9)
    add = [hook.cut([c.common(behind) for c in corners(HOOK_Y, SLOT_TOP - 0.1)])]
    back = -W_T - 0.1
    cuts.append(wbox(-1, KEY_D + 0.15, VC + POCKET_V - 0.1, CLIP_V[1] + 1, YC - KEY_Y - KEY_GAP, YC + KEY_Y + KEY_GAP))   # room for the key
    for s in (1, -1):
        cuts.append(toe(TOE_GAP).common(box(-BIG, BIG, *side(s, TOE_Y - 0.15, HALF + 1), -5, 5)))
    for s in (1, -1):
        cuts.append(wbox(-1, LIP, VC - 4.1, VC + 4.1, *side(s, 4.9, HALF + 1)))     # open sides for the legs
        add.append(dvprism([(LIP, CLIP_V[0]), (LIP, CLIP_V[1]), (LIP - 0.3, CLIP_V[1]), (back, CLIP_TIP), (back - HEAD, CLIP_TIP), (back - HEAD, W_TOP + 0.1),
                            (back - 0.4, W_TOP - CATCH), (back, W_TOP - CATCH), (back, CLIP_V[0])], *side(s, KEY_Y + KEY_GAP, HALF)))
    body = body.cut(cuts)
    rib = lambda tri: prism([wall(0.3, v, y) for y, v in tri], V(NX, 0, NZ) * (LIP - 0.2))
    w = RIB_W
    for s in (1, -1):
        for v in (VC - 4.7, VC + 4.7):
            y = YC + s * POCKET_Y
            add.append(rib([(y + s * 0.1, v - w), (y - s * RIB_Y, v), (y + s * 0.1, v + w)]))
        for y in (YC - 3.0, YC + 3.0):
            v = VC + s * POCKET_V
            add.append(rib([(y - w * 1.6, v + s * 0.1), (y, v - s * RIB_V), (y + w * 1.6, v + s * 0.1)]))
        for t in (1, -1):
            add.append(cyl(LIP - NIB, LIP + 0.05, VC + s * NIB_AT, YC + t * NIB_AT, NIB_D / 2))
    return one(body.fuse(add), "cap")


FRAME = FreeCAD.Placement(V(67, -11, 1.9), FreeCAD.Rotation(V(0, 0, 1), -15.5))
def to_model(s):
    s = s.copy()
    s.transformShape(FRAME.toMatrix(), True)
    return s


def print_stl(shape, name, face_down, defl):
    for sd in ("left", "right"):
        s = shape.copy()
        n = FRAME.Rotation.multVec(V(NX, 0, NZ))
        if sd == "right":
            s = s.mirror(V(0, 0, 0), V(1, 0, 0)); n.x = -n.x
        if face_down:
            s.transformShape(FreeCAD.Placement(V(), FreeCAD.Rotation(n, V(0, 0, -1))).toMatrix(), True)
        b = s.BoundBox
        s.translate(V(-b.Center.x, -b.Center.y, -b.ZMin))
        m = MeshPart.meshFromShape(Shape=s, LinearDeflection=defl, AngularDeflection=0.3, Relative=False)
        m.translate(0, 0, -m.BoundBox.ZMin)
        m.write(os.path.join(HERE, "stl", "%s_%s.stl" % (sd, name)))


def main():
    for f in ("parts", "stl"):
        os.makedirs(os.path.join(HERE, f), exist_ok=True)
    doc = FreeCAD.openDocument(SRC)
    old, case = doc.EncoderHoleWider.Shape.copy(), doc.Body001.Shape.copy()
    FreeCAD.closeDocument(doc.Name)
    old.transformShape(FRAME.inverse().toMatrix(), True)
    plate, cap = to_model(plate_part(old.Solids[0])), to_model(cap_part())
    window = to_model(box(-24, 14, -15, 15, -3, 27))
    shared = plate.common(window).common(case.common(window)).Volume
    if shared > 1e-3:
        raise RuntimeError("plate and case share %.3f mm3" % shared)
    piece = max(plate.common(to_model(box(-16, 5, -9, 9, -3, 30))).Solids, key=lambda q: q.Volume)   # a small cut of the plate, to try it first
    plate.exportBrep(os.path.join(HERE, "parts", "plate.brep"))
    cap.exportBrep(os.path.join(HERE, "parts", "cap.brep"))
    print_stl(piece, "test_piece", False, 0.02)
    print_stl(cap, "cap", True, 0.01)
    print("plate %.1f mm3, cap %.1f mm3, test piece %.1f mm3" % (plate.Volume, cap.Volume, piece.Volume))


if __name__ == "__main__":
    main()
