"""Plate revision 7: the compact 5-way holder and two verified fixes of cad/revision/inspection/FINDINGS.md.
Run it inside FreeCAD, so the colours are saved.

    exec(open(r"cad/scripts/revise_plate_rev7.py").read())
    make7()                                   # all six, from the rev 6 files; never overwrites a file

or, on a copy that is already open:  revise7(FreeCAD.getDocument("nipboard_left_pcb_rev7"))

What it changes, in this order:
  plate       TrackPoint hole 4.0 to 4.5 mm (Params.TP_Dia), room for the thicker shaft
              F5  encoder hole 7.0 to 7.4 mm
              the holder of cad/revision/fiveway/f_compact: HolderWall is added, HolderSlot is cut out
  TrackPoint  F6  shaft of the stem extension 2.4 to 3.0 mm, with a 0.6 mm fillet at its root
  5-way       the new cap and the measured switch are added. The old base, bezel and switch stay in the
              file, hidden, in the group OldFiveWay2
The holder's shapes come from fiveway/f_compact/build.py. They follow FW_X, FW_Y, FW_Aim and Plate_T like the
old parts did, but to change the holder itself, edit build.py and make the files again.
Each step's change in volume must match the trial of 25 December 2026, and no other part may change, or the
script stops. The case stays revision 6. Running it twice changes nothing.
"""
import os
import shutil
import sys

import FreeCAD
import Part

V = FreeCAD.Vector
REV = r"C:\nipboard v2\nipboard-pcb\cad\revision"
HOLDER = os.path.join(REV, "fiveway", "f_compact")
KINDS7 = ("", "_pcb", "_bezel")
PLATE = {"": 12539.8, "_pcb": 12539.8, "_bezel": 12437.8}      # rev 6 volumes
ENCODER = {"": (111.885, -5.618), "_pcb": (111.885, -5.618), "_bezel": (113.99, -7.197)}
SHAFT_R, FILLET = 1.5, 0.6
ORANGE, BLACK = (0.95, 0.52, 0.12), (0.08, 0.08, 0.08)


def kind7(name):
    return "_pcb" if "_pcb" in name else "_bezel" if "_bezel" in name else ""


def holder_build():
    """fiveway/f_compact/build.py as a module."""
    sys.dont_write_bytecode = True
    import importlib.util
    spec = importlib.util.spec_from_file_location("f_compact_build", os.path.join(HOLDER, "build.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Recorder:
    """Stands in for the plate, and notes what build.py adds to it and cuts from it."""
    def __init__(self, plate): self.plate = plate
    def slice(self, *a): return self.plate.slice(*a)
    def fuse(self, add): self.add = add; self.fused = self.plate.fuse(add); return self
    def cut(self, cuts): self.cuts = cuts; return self.fused.cut(cuts)


def holder_tools(b, plate):
    """Both tools in the holder's own frame, and the plate that build.py itself would make."""
    local = plate.copy()
    local.transformShape(b.FRAME.inverse().toMatrix(), True)
    r = Recorder(local.Solids[0])
    whole = b.plate_part(r)
    slot = r.cuts[0].Solids[0]
    for c in r.cuts[1:]:
        if c.common(r.plate).Volume > 1e-6:
            raise RuntimeError("only the hook's slot should reach into the plate")
    wall = b.one(r.add[0].fuse(r.add[1:]).cut(r.cuts), "holder wall")
    return wall, slot, whole


def feature(doc, kind, name, label, shape=None, colour=None):
    o = doc.addObject(kind, name)
    o.Label = label
    if shape is not None:
        o.Shape = shape
    if colour and o.ViewObject is not None:
        o.ViewObject.ShapeColor = colour
    return o


def show(o, yes):
    if o is not None and o.ViewObject is not None:
        o.ViewObject.Visibility = yes


def solids(doc, skip):
    """Volume and place of every part, to see that nothing else changes."""
    out = {}
    for o in doc.Objects:
        if o.Name in skip or not hasattr(o, "Shape") or o.isDerivedFrom("Sketcher::SketchObject") or o.isDerivedFrom("App::DocumentObjectGroup"):
            continue
        s = o.Shape
        if not s.isNull() and s.Solids:
            out[o.Name] = (s.Volume, s.CenterOfGravity)
    return out


def step(doc, body, what, want, before, only=None, tol=0.1):
    doc.recompute(only) if only else doc.recompute()
    s = body.Shape
    print("  %-16s %+8.2f mm3 (expected %+.2f)" % (what, s.Volume - before, want))
    if abs(s.Volume - before - want) > tol or not s.isValid() or len(s.Solids) != 1:
        raise RuntimeError("%s: wrong plate" % what)
    return s.Volume


def revise7(doc):
    if "rev7" not in doc.Name:
        raise RuntimeError("this is not a revision 7 copy: " + doc.Name)
    body, kind = doc.Body, kind7(doc.Name)
    if doc.getObject("HolderSlotCut"):
        print(doc.Name, "is revision 7 already")
        return
    volume, box = body.Shape.Volume, body.Shape.optimalBoundingBox(False, False)
    start = volume
    if abs(volume - PLATE[kind]) > 0.1 or not body.Placement.isIdentity() or doc.Params.TP_Dia != 4:
        raise RuntimeError("%s doesn't start as revision 6" % doc.Name)
    b, old_tip, plate = holder_build(), body.Tip, body.Shape.copy()
    # Binder002 of the bezel version is a hidden copy of the plate that the case is cut with; the case itself is checked
    changing = {f.Name for f in body.Group} | {"Body", "PlateRight", "Binder002", "TPExt_Shaft", "TPExt_Fuse", "TrackpointExtension",
                                              "TrackpointExtension_R"}
    others = solids(doc, changing)

    # plate: the two holes first, the holder last
    doc.Params.set("TP_Dia", "4.5")
    f = body.newObject("PartDesign::SubtractiveCylinder", "EncoderHoleWider")
    f.Label = "Encoder hole, 7.4 mm"
    f.Radius, f.Height = 3.7, 4
    f.Placement = FreeCAD.Placement(V(*ENCODER[kind], -1), FreeCAD.Rotation())
    if kind == "_bezel":                       # there the encoder can be moved
        f.setExpression("Placement", "placement(vector(Params.Enc_X; Params.Enc_Y; -1); rotation(vector(0; 0; 1); 0))")
    volume = step(doc, body, "both holes", -7.68 - 10.40, volume)
    wall, slot, _ = holder_tools(b, plate)
    place = [e for p, e in doc.FiveWayBase.ExpressionEngine if p == "Placement"][0]
    group = doc.addObject("App::DocumentObjectGroup", "HolderTools")
    group.Label = "Shapes that put the 5-way holder on the plate (from fiveway/f_compact/build.py)"
    for name, label, shape, how, want in (
            ("HolderWall", "Leaning wall of the 5-way holder, and filling of the old recess and clip slots", wall, "Fuse", 628.24),
            ("HolderSlot", "Slot for the hook of the 5-way cap", slot, "Cut", -14.28)):
        t = feature(doc, "Part::Feature", name + "Shape", label + " (shape)", shape)
        tb = doc.addObject("PartDesign::Body", name + "Body")
        tb.Label = label + " (body)"
        tb.BaseFeature = t
        tb.setExpression("Placement", place)   # on the body: it doesn't take over a placement of the shape
        group.addObject(t)
        doc.recompute([t, tb])
        op = body.newObject("PartDesign::Boolean", name + ("Added" if how == "Fuse" else "Cut"))
        op.Label = label
        op.Type = how
        op.setObjects([tb])
        body.Tip = op
        show(t, False)
        show(tb, False)
        volume = step(doc, body, name, want, volume, [op, body])

    # TrackPoint stem extension: thicker shaft, and a fillet where it meets the sleeve (z -0.6)
    doc.TPExt_Shaft.Radius = SHAFT_R
    root = "placement(vector(Params.TP_X; Params.TP_Y; Params.TPM_PostH - %s); rotation(vector(0; 0; 1); 0))"
    disc = feature(doc, "Part::Cylinder", "TPExt_RootDisc", "TPExt_RootDisc")
    disc.Radius, disc.Height = SHAFT_R + FILLET, FILLET + 0.1
    disc.setExpression("Placement", root % "3.7")
    ring = feature(doc, "Part::Torus", "TPExt_RootRing", "TPExt_RootRing")
    ring.Radius1, ring.Radius2 = SHAFT_R + FILLET, FILLET
    ring.setExpression("Placement", root % "3")
    foot = feature(doc, "Part::Cut", "TPExt_RootFillet", "TPExt_RootFillet")
    foot.Base, foot.Tool = disc, ring
    doc.TPExt_Fuse.Shapes = doc.TPExt_Fuse.Shapes + [foot]
    for o in (disc, ring, foot):
        show(o, False)
    for n in ("TrackpointExtension", "TrackpointExtension_R"):
        o = doc.getObject(n)
        if o:
            o.Label = o.Label.replace("2.4 mm shaft", "3.0 mm shaft")

    # the holder's cap and the owner's switch; the old parts are hidden, not deleted
    right = doc.getObject("PlateRight") is not None
    old = doc.addObject("App::DocumentObjectGroup", "OldFiveWay2")
    old.Label = "Old 5-way parts (v2, they only fit the plates before revision 7)"
    for n in ("FiveWayBase", "FiveWayBezel", "FiveWaySwitch", "FiveWayBaseRight", "FiveWayBezelRight", "FiveWaySwitch_R"):
        o = doc.getObject(n)
        if o:
            for g in o.InList:
                if g.TypeId == "App::DocumentObjectGroup":
                    g.removeObject(o)
            old.addObject(o)
            show(o, False)
    doc.FiveWayRef.Label = "5-way switch and its holder"
    switch = Part.Shape()
    switch.importBrep(os.path.join(REV, "fiveway", "switch_measured.brep"))
    switch.transformShape(b.FRAME.inverse().toMatrix(), True)
    for name, label, shape, colour, home in (
            ("FiveWayCap", "5-way cap, clips onto the plate's leaning wall", b.cap_part(), ORANGE, "RightPrinted"),
            ("FiveWaySwitchMeasured", "5-way switch as measured: 10 x 10.5 x 2.35 body, 6.4 mm stick", switch, BLACK, "RightComponents")):
        o = feature(doc, "Part::Feature", name, label, shape, colour)
        o.setExpression("Placement", place)
        doc.FiveWayRef.addObject(o)
        show(o, not right)
        if right:
            m = feature(doc, "Part::Mirroring", name + "Right", label + " (right)")
            m.Source, m.Normal = o, V(1, 0, 0)
            if m.ViewObject is not None:
                m.ViewObject.ShapeColor = colour
            doc.getObject(home).addObject(m)
    doc.recompute()

    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    if bad:
        raise RuntimeError("errors: %s" % bad)
    step(doc, body, "in all", 595.88, start)
    now = solids(doc, changing)
    moved = [n for n, (v, c) in others.items() if n not in now or abs(now[n][0] - v) > 1e-3 or now[n][1].distanceToPoint(c) > 1e-4]
    if moved:
        raise RuntimeError("other parts changed: %s" % moved)
    for n in ("Body", "PlateRight"):
        o = doc.getObject(n)
        if o:
            e = o.Shape.optimalBoundingBox(False, False)
            same = max(abs(e.XLength - box.XLength), abs(e.YLength - box.YLength), abs(e.ZMin - box.ZMin)) < 1e-4
            print("  %-10s volume %.1f, valid %s, solids %d, same outline %s, top %.2f" % (n, o.Shape.Volume, o.Shape.isValid(), len(o.Shape.Solids), same, e.ZMax))
            if not same or not o.Shape.isValid() or len(o.Shape.Solids) != 1:
                raise RuntimeError("bad plate")
    e = doc.TrackpointExtension.Shape
    print("  extension  volume %.2f, valid %s, solids %d; %d other parts unchanged" % (e.Volume, e.isValid(), len(e.Solids), len(others)))
    if not e.isValid() or len(e.Solids) != 1:
        raise RuntimeError("bad extension")
    if body.Tip.ViewObject is not None:        # inside a body only the last feature shows
        for g in body.Group:
            show(g, g == body.Tip)
        body.Tip.ViewObject.ShapeColor = old_tip.ViewObject.ShapeColor
        body.Tip.ViewObject.Transparency = old_tip.ViewObject.Transparency


def write_stl(shape, path, on_bed=False):
    import MeshPart
    if os.path.exists(path):
        print("  %s exists already: left alone" % os.path.basename(path))
        return
    if on_bed:
        shape = shape.copy()
        c = shape.BoundBox
        shape.translate(V(-c.Center.x, -c.Center.y, -c.ZMin))
    MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.3, Relative=False).write(path)


def make7(kinds=KINDS7, sides=("left", "right")):
    for kind in kinds:
        for side in sides:
            name = "nipboard_%s%s_rev7" % (side, kind)
            path = os.path.join(REV, name + ".FCStd")
            if os.path.exists(path):
                print(name, "exists already: left alone")
                continue
            shutil.copyfile(os.path.join(REV, name.replace("rev7", "rev6") + ".FCStd"), path)
            print(name)
            doc = FreeCAD.openDocument(path)
            try:
                revise7(doc)
            except Exception:                  # don't leave a half-made plate behind under this name
                FreeCAD.closeDocument(doc.Name)
                os.remove(path)
                raise
            doc.save()
            stl = lambda what: os.path.join(REV, "stl", "nipboard_%s_%s_rev7.stl" % (side, what))
            if kind != "_pcb":                 # the original and the PCB version share one plate
                write_stl(doc.getObject("PlateRight" if side == "right" else "Body").Shape, stl("plate" + ("_for_bezel" if kind else "")))
            if not kind:
                if not os.path.exists(stl("5way_cap")):
                    shutil.copyfile(os.path.join(HOLDER, "stl", side + "_cap.stl"), stl("5way_cap"))
                if side == "left":             # the same part for both halves
                    write_stl(doc.TrackpointExtension.Shape, stl("trackpoint_extension"), on_bed=True)
            print("  saved")
