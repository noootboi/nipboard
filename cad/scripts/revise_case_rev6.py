"""Case revision 6: the verified case fixes of cad/revision/inspection/FINDINGS.md. Run it inside FreeCAD.

    exec(open(r"cad/scripts/revise_case_rev6.py").read())
    make6()                                   # all six, from the rev 5 files; never overwrites a file

or, on a copy that is already open:  revise6(FreeCAD.getDocument("nipboard_left_pcb_rev6"))

What it adds to Body001, in this order (the ids are those of FINDINGS.md):
  F1  two boxes that fill the recesses under the case, which have no purpose. No supports needed any more.
      WRONG: they are for the tenting legs. restore_leg_cutouts.py opens them again: run it afterwards
  F4  hand-wired cases only: a post under the inner thumb key
  F3  a channel in the battery pocket's end rib for the battery's leads
  F2  two push holes through the floor, to get the plate out. After F1, or F1 would close one again
The right halves' printed cases are live mirrors of Body001 in their own files, so the numbers are the same.
Each step's change in volume must match the one that the inspection measured, or the script stops.
Plate, board and all other parts stay as they were. Running it twice changes nothing.
"""
import os
import shutil

import FreeCAD
import Part

V = FreeCAD.Vector
HERE = r"C:\nipboard v2\nipboard-pcb\cad\revision"
KINDS = ("", "_pcb", "_bezel")
VOLUME = {"": (47110.7, 49375.3), "_pcb": (47341.1, 49456.4), "_bezel": (48336.3, 50451.7)}    # before, after
STL = {"": "case", "_pcb": "case_for_pcb", "_bezel": "case_for_bezel"}
POST = [(110, -32.02), (107.43, -34.44), (107.06, -34.73), (106.76, -34.88), (106.31, -35), (105.71, -35),
        (105.45, -34.95), (105.02, -34.76), (102, -33.01), (102, -31), (103.86, -31), (104.16, -31.46),
        (104.6, -31.84), (105.09, -32.06), (105.67, -32.15), (106.25, -32.06), (106.74, -31.84),
        (107.18, -31.46), (107.48, -31), (110, -31)]


def kind_of(name):
    return "_pcb" if "_pcb" in name else "_bezel" if "_bezel" in name else ""


def box(body, name, label, add, size, corner, yaw):
    f = body.newObject("PartDesign::AdditiveBox" if add else "PartDesign::SubtractiveBox", name)
    f.Label = label
    f.Length, f.Width, f.Height = size
    f.Placement = FreeCAD.Placement(V(*corner), FreeCAD.Rotation(yaw, 0, 0))      # turned about its corner
    f.Refine = False


def hole(body, name, label, x, y, d):
    f = body.newObject("PartDesign::SubtractiveCylinder", name)
    f.Label = label
    f.Radius, f.Height = d / 2, 4.5
    f.Placement = FreeCAD.Placement(V(x, y, -13.5), FreeCAD.Rotation())
    f.Refine = False


def post(body):
    s = body.newObject("Sketcher::SketchObject", "ThumbPostSketch")
    s.Label = "Outline of the post under the inner thumb key"
    s.Placement = FreeCAD.Placement(V(0, 0, -9.6), FreeCAD.Rotation())
    for a, b in zip(POST, POST[1:] + POST[:1]):
        s.addGeometry(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)), False)
    f = body.newObject("PartDesign::Pad", "ThumbPost")
    f.Label = "Post under the inner thumb key, one layer below the plate"
    f.Profile = s
    f.Length = 9.4
    f.Refine = False
    if s.ViewObject is not None:
        s.ViewObject.Visibility = False


def revise6(doc):
    if "rev6" not in doc.Name:
        raise RuntimeError("this is not a revision 6 copy: " + doc.Name)
    body, kind = doc.getObject("Body001"), kind_of(doc.Name)
    if doc.getObject("PushHoleC"):
        print(doc.Name, "is revision 6 already")
        return
    if not body.Placement.isIdentity():
        raise RuntimeError("Body001 has been moved")
    before, after = VOLUME[kind]
    outside = body.Shape.optimalBoundingBox(False, False)      # the quick BoundBox of a mirrored shape is a bit off
    steps = [("start", None, None),
             ("F1", 2604.1, lambda: (
                 box(body, "RecessFill1", "Fills the recess under the case (1 of 2)", True,
                     (68.21, 21.20, 1.10), (54.913, -17.252, -12.5), 5),
                 box(body, "RecessFill2", "Fills the recess under the case (2 of 2)", True,
                     (68.21, 21.20, 1.10), (51.711, 19.351, -12.5), 5)))]
    if not kind:
        steps.append(("F4", 149.2, lambda: post(body)))
    steps += [("F3", -345.0, lambda: box(body, "BatteryLeadChannel", "Channel for the battery's leads", False,
                                         (2.708, 38.5, 5.0), (54.551, 7.297, -8.5), 5.5359)),
              ("F2, hole B", -58.9, lambda: hole(body, "PushHoleB", "Push hole for the plate, 5 mm", 70, 16.5, 5)),
              ("F2, hole C", -84.8, lambda: hole(body, "PushHoleC", "Push hole for the plate, 6 mm", 91.5, 30.5, 6))]
    old, volume = body.Tip, body.Shape.Volume
    if abs(volume - before) > 0.5:
        raise RuntimeError("%s starts at %.1f mm3, not %.1f" % (doc.Name, volume, before))
    for name, change, do in steps[1:]:
        do()
        doc.recompute()
        now = body.Shape.Volume
        print("  %-10s %+9.1f mm3 (inspection: %+.1f)" % (name, now - volume, change))
        if abs(now - volume - change) > 0.5:
            raise RuntimeError("%s: wrong change in volume" % name)
        volume = now
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    if bad:
        raise RuntimeError("errors: %s" % bad)
    for o in (body, doc.getObject("CaseRight")):
        if o is None:
            continue
        s, b = o.Shape, o.Shape.optimalBoundingBox(False, False)
        same = max(abs(b.XLength - outside.XLength), abs(b.YLength - outside.YLength), abs(b.ZMin - outside.ZMin),
                   abs(b.ZMax - outside.ZMax)) < 0.001
        print("  %-10s volume %.1f, valid %s, solids %d, same size outside %s"
              % (o.Name, s.Volume, s.isValid(), len(s.Solids), same))
        if not s.isValid() or len(s.Solids) != 1 or not same or abs(s.Volume - after) > 0.5:
            raise RuntimeError("bad case shape")
    if body.Tip.ViewObject is not None:                        # inside a body only the last feature shows
        for f in body.Group:
            if f.ViewObject is not None:
                f.ViewObject.Visibility = f == body.Tip
        body.Tip.ViewObject.ShapeColor = old.ViewObject.ShapeColor


def make6(kinds=KINDS, sides=("left", "right")):
    import MeshPart
    for kind in kinds:
        for side in sides:
            name = "nipboard_%s%s_rev6" % (side, kind)
            path = os.path.join(HERE, name + ".FCStd")
            stl = os.path.join(HERE, "stl", "nipboard_%s_%s_rev6.stl" % (side, STL[kind]))
            if os.path.exists(path) or os.path.exists(stl):
                print(name, "exists already: left alone")
                continue
            shutil.copyfile(os.path.join(HERE, name.replace("rev6", "rev5") + ".FCStd"), path)
            print(name)
            doc = FreeCAD.openDocument(path)
            try:
                revise6(doc)
            except Exception:                  # don't leave a revision 5 case behind under this name
                FreeCAD.closeDocument(doc.Name)
                os.remove(path)
                raise
            doc.save()
            case = doc.getObject("CaseRight") if side == "right" else doc.getObject("Body001")
            MeshPart.meshFromShape(Shape=case.Shape, LinearDeflection=0.02, AngularDeflection=0.3,
                                   Relative=False).write(stl)
            print("  saved with its STL")
