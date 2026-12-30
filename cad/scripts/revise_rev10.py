"""Revision 10: the owner's fixes of 29 and 30 December 2026. Makes six new models from the main ones in cad/ (revision 8), never overwrites one.

    <FreeCAD's python> cad/scripts/revise_rev10.py [left right_pcb ...]
    (it needs no window. FreeCAD drops the colours then, so they are copied from the main file)

  case   TrackPoint screw holes 2.2 to 2.0 mm (Params.TPM_HoleDia)
         border above the plate 25 % lower: 5.7 to 4.275 mm, so its top goes from z 8 to 6.575.
         Under the display bezel the wall stays at z 8, because the bezel stands on it
         bezel version: no ledge for the plate under the thumb keys, so that a small board fits there
  plate  both thumb keys 0.2 mm up (+y, away from the front wall)
         5-way holder of cad/revision/fiveway/g_tilted: leans 27 instead of 17 degrees, 2 mm further back
  parts  new 5-way cap, and the knob of cad/revision/fiveway/knob on the 5-way switch
The encoder knob doesn't change. Other parts must not change, or the script stops.
"""
import FreeCAD
import Part

import importlib.util
import os
import shutil
import sys                 # FreeCAD clears what was imported before it
import zipfile

V = FreeCAD.Vector
REV = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "revision"))
UP, RIM, PLATE_T = 0.2, 0.75, 2.3
TOP = PLATE_T + RIM * (8 - PLATE_T)
CUT_END = 115.0        # x on the slanted front wall where the plate's ledge starts again


def load(which):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(which, os.path.join(REV, "fiveway", which, "build.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Recorder:
    """Stands in for the plate, and notes what build.py adds to it and cuts from it."""
    def __init__(self, plate): self.plate = plate
    def slice(self, *a): return self.plate.slice(*a)
    def fuse(self, add): self.add = add; self.fused = self.plate.fuse(add); return self
    def cut(self, cuts): self.cuts = cuts; return self.fused.cut(cuts)


def frame(b):
    o = b.wall(0, 0, 0)
    return FreeCAD.Placement(o, FreeCAD.Rotation(b.wall(1, 0, 0) - o, V(0, 1, 0), b.wall(0, 1, 0) - o, "XYZ"))


def volumes(doc, skip):
    out = {}
    for o in doc.Objects:
        if o.Name in skip or o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body" or o.isDerivedFrom("App::DocumentObjectGroup"):
            continue
        s = Part.getShape(o)
        if not s.isNull() and s.Solids:
            out[o.Name] = (s.Volume, s.CenterOfGravity)
    return out


def ok(o):
    s = o.Shape
    if not s.isValid() or len(s.Solids) != 1:
        raise RuntimeError("%s: valid %s, %d solids" % (o.Name, s.isValid(), len(s.Solids)))
    return s


def param(doc, cell, value, *users):
    """Outside FreeCAD's window a new value doesn't reach the sketches by itself, so touch them."""
    doc.Params.set(cell, str(value))
    doc.recompute([doc.Params])
    for n in users:
        doc.getObject(n).touch()


def screw_holes(s):
    return sorted(round(2 * f.Surface.Radius, 3) for f in s.Faces if isinstance(f.Surface, Part.Cylinder)
                  and f.BoundBox.ZMax < -6.4 and f.Surface.Radius < 1.2 and abs(f.BoundBox.Center.y - 12.793) < 0.01)


def clear_thumb_ledge(doc):
    """Takes the plate's ledge away under the thumb keys. It stays along the right side. The wall behind it isn't touched."""
    import Sketcher
    sk = doc.PlateLedgeSketch
    if len(sk.Geometry) != 16:
        raise RuntimeError("this isn't the ledge from revision 8")
    s = sk.Shape
    n = V(13.16, 12.39, 0).normalize()          # along the slanted wall
    t = V(-n.y, n.x, 0)
    p = V(CUT_END, -33.25 + (CUT_END - 106.22) * 12.39 / 13.16, s.BoundBox.ZMin)
    half = Part.Face(Part.makePolygon([p + t * 90, p - t * 90, p - t * 90 - n * 120, p + t * 90 - n * 120, p + t * 90]))
    left = Part.Face(s.Wires).cut(half).Faces
    if len(left) != 1:
        raise RuntimeError("%d pieces of ledge left" % len(left))
    pts = [v.Point for v in left[0].OuterWire.OrderedVertexes]
    for i, q in enumerate(pts):                 # the wall's corner is round: reach 0.4 mm into it, so that no gap is left behind the ledge
        w = pts[(i + 1) % len(pts)]
        if min(q.x, w.x) > 120.1 and q.distanceToPoint(w) < 1.5 and max(q.y, w.y) < 0:
            pts.insert(i + 1, (q + w) * 0.5 + V(0.866, -0.5, 0) * 0.4)
            break
    else:
        raise RuntimeError("corner not found")
    inv = sk.Placement.inverse()
    pts = [inv.multVec(q) for q in pts]
    before = doc.Body001.Shape.Volume
    sk.deleteAllGeometry()
    for i, a in enumerate(pts):
        sk.addGeometry(Part.LineSegment(a, pts[(i + 1) % len(pts)]), False)
    for i in range(len(pts)):
        sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % len(pts), 1))
        sk.addConstraint(Sketcher.Constraint("Block", i))
    doc.PlateLedge.Label = "Plate support ledge (right side only: open under the thumb keys)"
    doc.recompute()
    if abs(ok(doc.Body001).Volume - before + 542) > 0.5:
        raise RuntimeError("ledge: %.1f mm3 instead of -542" % (doc.Body001.Shape.Volume - before))


def revise10(doc):
    kind = "_pcb" if "_pcb" in doc.Name else "_bezel" if "_bezel" in doc.Name else ""
    body, case = doc.Body, doc.Body001
    if doc.Params.TPM_HoleDia != 2.2 or doc.Params.TP_Dia != 6:
        raise RuntimeError("this doesn't start as revision 8")
    changing = {"Body", "Body001", "PlateRight", "CaseRight", "Binder", "Binder002", "FiveWayCap", "FiveWayCapRight", "FiveWaySwitchMeasured",
                "FiveWaySwitchMeasuredRight", "HolderWallShape", "HolderSlotShape", "HolderWallBody", "HolderSlotBody"} | {p + t + r for p in ("SW_", "KC_") for t in ("thumb1", "thumb2") for r in ("", "_R")}
    before = volumes(doc, changing)

    # case
    if kind == "_bezel":
        clear_thumb_ledge(doc)
    old_case = case.Shape.copy()
    param(doc, "TPM_HoleDia", 2, "TrackpointHoleSketch")
    doc.Pad001.Length2 = TOP
    notch = doc.Sketch040                      # beside the USB notch. Measured down from the border, so its floor would go down too
    if abs(notch.Constraints[9].Value - 5.6) > 1e-6:
        raise RuntimeError("Sketch040 has changed")
    notch.setDatum(9, FreeCAD.Units.Quantity("%s mm" % (TOP - 2.4)))
    if kind == "_pcb":                         # the square rim beside the power switch's groove goes down with the border
        p = doc.GrooveRim.Placement
        doc.GrooveRim.Placement = FreeCAD.Placement(p.Base - V(0, 0, 8 - TOP), p.Rotation)
    doc.recompute()
    if screw_holes(ok(case)) != [2, 2] or kind != "_bezel" and abs(case.Shape.BoundBox.ZMax - TOP) > 1e-3:
        raise RuntimeError("screw holes %s, top %.3f" % (screw_holes(case.Shape), case.Shape.BoundBox.ZMax))
    low = Part.makeBox(300, 200, 17.8, V(-150, -60, -12.5))     # below the border only the screw holes may change
    was, now = old_case.common(low), case.Shape.common(low)
    lost, more = was.cut(now).Volume, now.cut(was).Volume
    if lost > 0.01 or abs(more - 5.278) > 0.01:
        raise RuntimeError("the case changed below its border: -%.2f, +%.2f" % (lost, more))
    if kind == "_bezel":                       # the wall under the bezel, as it was
        seats = [f.extrude(V(0, 0, -3)) for f in doc.DisplayBezel.Shape.Faces if f.BoundBox.ZLength < 1e-4 and abs(f.BoundBox.ZMin - 8) < 1e-3]
        keep = old_case.common(seats[0].fuse(seats[1:]) if len(seats) > 1 else seats[0]).removeSplitter()
        doc.BezelSeat.Length = 0.05            # its strips are part of the new shape
        for i, solid in enumerate(s for s in keep.Solids if s.Volume > 0.5):
            t = doc.addObject("Part::Feature", "BezelWallShape%d" % i)
            t.Label, t.Shape = "Case wall under the bezel, kept at z 8 (shape)", solid
            tb = doc.addObject("PartDesign::Body", "BezelWallBody%d" % i)
            tb.BaseFeature = t
            doc.recompute()
            op = case.newObject("PartDesign::Boolean", "BezelWallKept%d" % i)
            op.Label = "Case wall under the bezel, kept at z 8"
            op.Type = "Fuse"
            op.setObjects([tb])
            case.Tip = op
            for x in (t, tb):
                if x.ViewObject is not None:
                    x.ViewObject.Visibility = False
        doc.recompute()
        ok(case)

    # plate: thumb keys
    move = V(0, UP, 0)
    for name, lines in (("Sketch", list(range(99, 103)) + list(range(104, 108))), ("ClipPocketsSketch", list(range(288, 320)))):
        s = doc.getObject(name)
        s.moveGeometries([(g, 0) for g in lines], move, True)
    for n in ("thumb1", "thumb2"):
        for p in ("SW_", "KC_"):
            for r in ("", "_R"):
                o = doc.getObject(p + n + r)
                if o:
                    o.Placement = FreeCAD.Placement(o.Placement.Base + move, o.Placement.Rotation)
    doc.recompute()
    ok(body)

    # plate: 5-way holder
    b, b7 = load("g_tilted"), load("f_compact")
    local = doc.EncoderHoleWider.Shape.copy()
    local.transformShape(b.FRAME.inverse().toMatrix(), True)
    r = Recorder(local.Solids[0])
    whole = b.plate_part(r)
    near = r.plate.common(b.box(-25, 14, -15, 15, -3, 1))
    if any(c.common(near).Volume > 1e-6 for c in r.cuts[1:]):
        raise RuntimeError("only the slot and the wire hole should reach into the plate")
    doc.HolderWallShape.Shape = b.one(r.add[0].fuse(r.add[1:]).cut(r.cuts), "holder wall")
    doc.HolderSlotShape.Shape = b.one(r.cuts[0], "slot")
    doc.HolderSlotCut.Label = "Slot for the hook of the 5-way cap, wire hole and wire grooves"
    doc.FiveWayCap.Shape = b.cap_part()
    s = doc.FiveWaySwitchMeasured.Shape.copy()
    s.Placement = FreeCAD.Placement()
    s.transformShape((frame(b) * frame(b7).inverse()).toMatrix(), True)
    keep = doc.FiveWaySwitchMeasured.Placement
    doc.FiveWaySwitchMeasured.Shape = s
    doc.FiveWaySwitchMeasured.Placement = keep
    doc.recompute()
    ok(body)
    if abs(ok(doc.HolderSlotCut).Volume - whole.Volume) > 0.05:      # later features cut the encoder's thread and the bezel's slots
        raise RuntimeError("the plate is not the one that build.py makes: %.2f, %.2f" % (doc.HolderSlotCut.Shape.Volume, whole.Volume))

    knob = load("knob").on_switch(b)
    for n in ("FiveWayKnob",) + (("FiveWayKnobRight",) if doc.getObject("FiveWayCapRight") else ()):
        o = doc.addObject("Part::Feature", n)
        o.Label = "5-way knob, on the switch's stick (print)"
        o.Shape = knob.mirror(V(), V(1, 0, 0)) if n.endswith("Right") else knob
        for g in doc.getObject(n.replace("Knob", "Cap")).InList:
            if g.isDerivedFrom("App::DocumentObjectGroup"):
                g.addObject(o)
    doc.recompute()

    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    if bad:
        raise RuntimeError("errors: %s" % bad)
    now = volumes(doc, changing)
    moved = [n for n, (v, c) in before.items() if n not in now or abs(now[n][0] - v) > 1e-3 or now[n][1].distanceToPoint(c) > 1e-4]
    if moved:
        raise RuntimeError("other parts changed: %s" % moved)
    for n in ("Body", "Body001", "PlateRight", "CaseRight", "FiveWayCap", "FiveWayKnob"):
        o = doc.getObject(n)
        if o:
            x = ok(o).optimalBoundingBox(False, False)
            print("  %-10s %9.1f mm3, z %.3f to %.3f" % (n, o.Shape.Volume, x.ZMin, x.ZMax), flush=True)
    print("  %d other parts unchanged" % len(before), flush=True)
    for bd in (body, case):
        if bd.Tip.ViewObject is not None:      # inside a body only the last feature shows
            for g in bd.Group:
                g.ViewObject.Visibility = g == bd.Tip


def write_stl(shape, name):
    import MeshPart
    path = os.path.join(REV, "stl", name + "_rev10.stl")
    if not os.path.exists(path):
        MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.3, Relative=False).write(path)


def colours(old, new):
    """Copies the view settings (GuiDocument.xml and the files it names) of one model to another."""
    with zipfile.ZipFile(old) as a, zipfile.ZipFile(new) as b:
        inside = set(b.namelist())
        view = [n for n in a.namelist() if n not in inside and not n.lower().endswith((".brp", ".bin", ".map.txt", ".table.txt"))]
        view += [n for n in ("GuiDocument.xml",) if n in a.namelist() and n not in view]
        with zipfile.ZipFile(new + ".tmp", "w", zipfile.ZIP_DEFLATED) as c:
            for n in b.namelist():
                if n not in view:
                    c.writestr(n, b.read(n))
            for n in view:
                c.writestr(n, a.read(n))
    os.replace(new + ".tmp", new)


def main():
    todo = sys.argv[1:] or "left right left_pcb right_pcb left_bezel right_bezel".split()
    for what in todo:
        side, _, kind = what.partition("_")
        kind = kind and "_" + kind
        path = os.path.join(REV, "nipboard_%s_rev10.FCStd" % what)
        if os.path.exists(path):
            print(path, "exists already: left alone")
            continue
        source = os.path.join(REV, "..", "nipboard_%s.FCStd" % what)
        shutil.copyfile(source, path)
        print(what, flush=True)
        try:
            doc = FreeCAD.openDocument(path)
            revise10(doc)
        except Exception:
            os.remove(path)
            raise
        doc.save()
        colours(source, path)
        right = side == "right"
        name = "nipboard_%s_" % side
        write_stl(doc.getObject("CaseRight" if right else "Body001").Shape, name + "case" + ("_for" + kind if kind else ""))
        write_stl(doc.getObject("PlateRight" if right else "Body").Shape, name + "plate" + ("_for" + kind if kind else ""))
        if not kind:
            cap = os.path.join(REV, "stl", name + "5way_cap_rev10.stl")
            if not os.path.exists(cap):
                shutil.copyfile(os.path.join(REV, "fiveway", "g_tilted", "stl", side + "_cap.stl"), cap)
        FreeCAD.closeDocument(doc.Name)
        print("  saved", flush=True)


if __name__ == "__main__":
    main()
