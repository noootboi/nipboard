"""Case revision 5: wells in the floor for the encoder's legs. Run it inside FreeCAD, on a COPY of a model.

    exec(open(r"cad/scripts/revise_encoder_wells.py").read())
    revise5(FreeCAD.getDocument("nipboard_left_pcb_rev5"))

The same call works on every version, left and right: the right half's printed parts are live
mirrors of the left bodies inside that file. Running it twice changes nothing.

Why: the encoder's legs and pins reach z -10.2, but the case floor there is at -9.5 (finding A4-3 in
REVISION.md). The floor is 2 mm thick under them, or 3 mm outside the underside recess, so a well
1 mm deep leaves at least 1 mm, as much as there is under the trackpoint. The plate, the board and
every other part of the case stay as they were.

The wells are placed from the encoder model's own legs. In the bezel version they follow Enc_X and Enc_Y.
"""
import math

import FreeCAD
import Part

V = FreeCAD.Vector
WELL = 1.0                          # depth; the legs go 0.7 mm below the floor
SIDE = 0.5                          # room beside a leg
JOIN = 1.0                          # wells closer together than this become one


def leg_boxes(doc, floor):
    """Yaw of the encoder, and [u0, v0, u1, v1] of every leg below the floor in axes turned by it."""
    enc = doc.getObject("EC11").Shape
    b = enc.BoundBox
    low = enc.common(Part.makeBox(b.XLength + 2, b.YLength + 2, 10, V(b.XMin - 1, b.YMin - 1, floor - 10)))
    legs = [s for s in low.Solids if s.Volume > 0.01]
    edges = [e for s in legs for e in s.Edges if e.Curve.TypeId == "Part::GeomLine"
             and abs(e.tangentAt(e.FirstParameter).z) < 1e-6]
    t = max(edges, key=lambda e: e.Length).tangentAt(0)
    yaw = (math.degrees(math.atan2(t.y, t.x)) + 45) % 90 - 45
    back = FreeCAD.Rotation(-yaw, 0, 0)
    out = []
    for s in legs:
        p = [back.multVec(v.Point) for v in s.Vertexes]
        out.append([min(q.x for q in p) - SIDE, min(q.y for q in p) - SIDE,
                    max(q.x for q in p) + SIDE, max(q.y for q in p) + SIDE])
    merged = True
    while merged:
        merged = False
        for i in range(len(out)):
            for j in range(i + 1, len(out)):
                a, c = out[i], out[j]
                if max(a[0], c[0]) - min(a[2], c[2]) < JOIN and max(a[1], c[1]) - min(a[3], c[3]) < 0:
                    out[i] = [min(a[0], c[0]), min(a[1], c[1]), max(a[2], c[2]), max(a[3], c[3])]
                    del out[j]
                    merged = True
                    break
            if merged:
                break
    return yaw, out


def wells(doc, floor=-9.5):
    if doc.getObject("EncoderWell1"):
        return
    yaw, boxes = leg_boxes(doc, floor)
    turn = FreeCAD.Rotation(yaw, 0, 0)
    cells = doc.getObject("Params")
    moves = cells is not None and cells.getCellFromAlias("Enc_X")
    for i, (u0, v0, u1, v1) in enumerate(boxes, 1):
        f = doc.getObject("Body001").newObject("PartDesign::SubtractiveBox", "EncoderWell%d" % i)
        f.Label = "Well in the floor for the encoder's legs (%d of %d)" % (i, len(boxes))
        f.Length, f.Width, f.Height = u1 - u0, v1 - v0, WELL + 0.1    # starts 0.1 mm above the floor
        at = turn.multVec(V(u0, v0, 0))
        f.Placement = FreeCAD.Placement(V(at.x, at.y, floor - WELL), turn)
        f.Refine = False
        if moves:
            f.setExpression(".Placement.Base.x", "Params.Enc_X + (%.4f)" % (at.x - float(cells.Enc_X)))
            f.setExpression(".Placement.Base.y", "Params.Enc_Y + (%.4f)" % (at.y - float(cells.Enc_Y)))
        print("  well %d: %.2f x %.2f mm at yaw %.2f" % (i, u1 - u0, v1 - v0, yaw))


def revise5(doc):
    if "rev5" not in doc.Name:
        raise SystemExit("this is not a revision 5 copy: " + doc.Name)
    body = doc.getObject("Body001")
    before = body.Shape.Volume
    wells(doc)
    doc.recompute()
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    for o in (body, doc.getObject("CaseRight")):
        if o is not None:
            s = o.Shape
            print("%s: volume %.1f, valid %s, solids %d" % (o.Name, s.Volume, s.isValid(), len(s.Solids)))
            if not s.isValid() or len(s.Solids) != 1:
                raise SystemExit("bad case shape")
    if bad:
        raise SystemExit("errors: %s" % bad)
    print("case volume %.1f -> %.1f mm3" % (before, body.Shape.Volume))
