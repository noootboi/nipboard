"""Put colours, transparency and visibility back in a model. Run it inside FreeCAD (it needs the GUI).

    exec(open(r"cad/scripts/restore_colours.py").read())
    restore(FreeCAD.getDocument("nipboard_left_rev5"), FreeCAD.getDocument("old_nipboard_left"))

Why: a model saved from FreeCAD's Python in the shell loses all its looks. That happened to cad/*.FCStd on
21 December 2026 (commit 42bcaec), and every copy made since then was grey. The last files with colours are in
commit 737a5fa:  git show 737a5fa:cad/nipboard_left.FCStd > old_nipboard_left.FCStd
Objects are matched by name. No shape changes.
"""
SAME = ("Transparency", "LineColor", "PointColor", "LineWidth", "DisplayMode")
BOARD = {"PCB_Board": (0.05, 0.35, 0.18), "PCB_Copper_Parts": (0.80, 0.60, 0.25), "PCB_Sockets": (0.15, 0.15, 0.16),
         "PCB_PowerSwitch": (0.70, 0.71, 0.73), "PCB_PowerSwitch_Actuator": (0.12, 0.12, 0.13),
         "PCB_ResetButton": (0.70, 0.71, 0.73), "PCB_ResetButton_Actuator": (0.12, 0.12, 0.13)}


def restore(doc, old, hide=("PowerSwitch", "ResetButton", "PowerSwitch_R", "ResetButton_R")):
    pcb = doc.getObject("PCB_Board") is not None
    done, missing = 0, []
    for o in doc.Objects:
        v, p = o.ViewObject, old.getObject(o.Name)
        if v is None:
            continue
        if o.Name in BOARD:
            v.ShapeColor = BOARD[o.Name]
            continue
        if p is None or p.ViewObject is None or p.TypeId != o.TypeId:
            if hasattr(v, "ShapeColor") and hasattr(o, "Shape") and not o.TypeId.startswith("Sketcher"):
                missing.append(o.Name)
            continue
        w = p.ViewObject
        for k in SAME:
            if k in v.PropertiesList and k in w.PropertiesList and getattr(v, k) != getattr(w, k):
                setattr(v, k, getattr(w, k))
        if "ShapeAppearance" in v.PropertiesList and "ShapeAppearance" in w.PropertiesList:
            a = w.ShapeAppearance
            same = len(a) == 1 or len(a) == len(o.Shape.Faces)
            v.ShapeAppearance = a if same else (a[0],)
            done += 1
        if not o.TypeId.startswith(("PartDesign::", "Sketcher::")) or o.TypeId == "PartDesign::Body":
            v.Visibility = w.Visibility
    # inside a body only its last feature shows, in the body's colour
    for b in [o for o in doc.Objects if o.TypeId == "PartDesign::Body" and o.Tip is not None]:
        for f in b.Group:
            if f.ViewObject is not None:
                f.ViewObject.Visibility = f == b.Tip
        if "ShapeColor" in b.Tip.ViewObject.PropertiesList:
            b.Tip.ViewObject.ShapeColor = b.ViewObject.ShapeColor
    if pcb:                                    # replaced by S1 and S2 on the board
        for n in hide:
            if doc.getObject(n):
                doc.getObject(n).Visibility = False
    print("%s: looks of %d objects put back; new ones left as they were: %s" % (doc.Name, done, missing))
