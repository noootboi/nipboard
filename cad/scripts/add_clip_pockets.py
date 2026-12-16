"""Cut switch-clip pockets into the underside of the plate of a left-half file.

In the FreeCAD GUI:
  import add_clip_pockets as m; m.add_clip_pockets(App.getDocument("nipboard_left"))
Then save, and build the right half with make_right_half.py. Running it again replaces the pockets.

Choc V2 clips hook under a plate 1.65 mm below the switch flange (Kailh drawing CPG135301D01).
The plate is thicker than that, so each side of each 14 mm cutout gets a pocket that leaves a
web of Params.Clip_Web for the clip to hook under. The clips are on two opposite sides, 4 mm
wide. All four sides are cut, so a switch latches whichever way round it goes in.
"""
import FreeCAD as App
import Part
import Sketcher

V = App.Vector
CUTOUT = 14.0
WEB = 1.5      # 1.65 in the drawing, less its 0.10 tolerance and 0.05 to spare
WIDTH = 5.0    # clip 4.00
OUT = 1.0      # past the cutout edge: the clip needs about 0.2, the rest is room to push it back
INTO = 0.5     # overlap into the cutout, so no sliver is left
PARAM_NOTE = "Plate left above the switch-clip pockets (mm). Choc V2 clips hook 1.65 below the flange, so keep this at 1.6 or less"


def pocket_rects(doc):
    """Corner points of every pocket, four per switch."""
    out = []
    for o in doc.Objects:
        if o.TypeId != "App::Link" or not o.Name.startswith("SW_") or o.Name.endswith("_R"):
            continue
        p = App.Placement(V(o.Placement.Base.x, o.Placement.Base.y, 0), o.Placement.Rotation)
        y0, y1 = CUTOUT / 2 - INTO, CUTOUT / 2 + OUT
        for k in range(4):
            r = App.Rotation(V(0, 0, 1), 90 * k)
            out.append([p.multVec(r.multVec(V(x, y, 0))) for x, y in
                        ((-WIDTH / 2, y0), (WIDTH / 2, y0), (WIDTH / 2, y1), (-WIDTH / 2, y1))])
    return out


def add_clip_pockets(doc):
    body = doc.Body
    for n in ("ClipPockets", "ClipPocketsSketch"):
        if doc.getObject(n) is not None:
            doc.removeObject(n)
    doc.recompute()

    sheet = doc.Params
    if sheet.getCellFromAlias("Clip_Web") is None:
        r = 1
        while sheet.getContents("A%d" % r):
            r += 1
        sheet.set("A%d" % r, "Clip_Web")
        sheet.set("B%d" % r, str(WEB))
        sheet.setAlias("B%d" % r, "Clip_Web")
        sheet.set("C%d" % r, PARAM_NOTE)
        doc.recompute()

    sk = body.newObject("Sketcher::SketchObject", "ClipPocketsSketch")
    sk.Label = "Switch-clip pockets sketch"
    sk.AttachmentSupport = [(next(f for f in body.Origin.OriginFeatures if f.Role == "XY_Plane"), "")]
    sk.MapMode = "FlatFace"
    for pts in pocket_rects(doc):
        ids = [sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]), False) for i in range(4)]
        sk.addConstraint([Sketcher.Constraint("Coincident", ids[i], 2, ids[(i + 1) % 4], 1) for i in range(4)]
                         + [Sketcher.Constraint("Block", i) for i in ids])
    pk = body.newObject("PartDesign::Pocket", "ClipPockets")
    pk.Label = "Switch-clip pockets"
    pk.Profile = sk
    pk.Reversed = True  # up from the underside
    pk.setExpression("Length", "Params.Plate_T - Params.Clip_Web")
    body.Tip = pk
    doc.recompute()
    if sk.ViewObject is not None:
        sk.Visibility = False
        prev = pk.BaseFeature
        if prev is not None:
            prev.Visibility = False
            for p in ("ShapeColor", "Transparency", "LineColor"):
                setattr(pk.ViewObject, p, getattr(prev.ViewObject, p))
        pk.Visibility = True
    return pk
