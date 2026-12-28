"""Put a 5-way holder design into a FreeCAD file you can look at, both halves side by side.

Run inside the open FreeCAD (saving from the shell would lose the colours), with
cad/revision/nipboard_left_pcb_rev5.FCStd and nipboard_right_pcb_rev5.FCStd open:

    exec(open(r".../cad/scripts/make_holder_models.py").read()); make("b_onepiece")

It reads the parts that <design>/build.py wrote, and saves <design>/<design>.FCStd. The parts are plain
shapes: to change a design, edit its build.py, run it, then run this again. The case, board and keycaps
are copies, for reference only. The right half is the mirror image, moved 40 mm away from the left.
"""
import glob, os
import FreeCAD, Part
V = FreeCAD.Vector
ROOT = r"C:\nipboard v2\nipboard-pcb\cad\revision\fiveway"
COLOURS = {"plate": (0.80, 0.82, 0.85), "holder": [(0.95, 0.55, 0.15), (0.20, 0.55, 0.85), (0.90, 0.80, 0.20)],
           "hardware": (0.55, 0.55, 0.58), "switch": (0.15, 0.15, 0.17), "case": (0.35, 0.38, 0.42),
           "board": (0.10, 0.45, 0.25), "cap": (0.92, 0.92, 0.90)}
REFS = [("Body001", "CaseRight", "Case", "case", 75), ("PCB_Board", "PCB_Board", "Board", "board", 0),
        ("KC_c4r0", "KC_c4r0_R", "Keycap_col4", "cap", 40), ("KC_thumb1", "KC_thumb1_R", "Keycap_thumb1", "cap", 40)]

def read(path):
    s = Part.Shape(); s.importBrep(path); return s

def make(name, save=True):
    d = os.path.join(ROOT, name); out = os.path.join(d, name + ".FCStd")
    for k in list(FreeCAD.listDocuments().values()):
        if k.FileName and os.path.normcase(os.path.normpath(k.FileName)) == os.path.normcase(out): FreeCAD.closeDocument(k.Name)
    docs = {os.path.basename(k.FileName): k for k in FreeCAD.listDocuments().values() if k.FileName and "revision" in k.FileName}
    refs = {"Left": docs["nipboard_left_pcb_rev5.FCStd"], "Right": docs["nipboard_right_pcb_rev5.FCStd"]}
    parts = [(os.path.basename(p)[:-5], read(p)) for p in sorted(glob.glob(d + r"\parts\*.brep"))]
    if "plate" not in [n for n, _ in parts]: parts.append(("plate", Part.getShape(refs["Left"].getObject("Body")).copy()))
    parts.sort(key=lambda q: (q[0] != "plate", q[0]))
    hard = [(os.path.basename(p)[:-5], read(p)) for p in sorted(glob.glob(d + r"\hardware\*.brep"))]
    sw = read(os.path.join(ROOT, "switch_measured.brep"))
    doc = FreeCAD.newDocument(name); rep = []
    for side in ("Left", "Right"):
        grp = doc.addObject("App::Part", side + "Half")
        def add(label, shape, colour, tr=0, mirror=True):
            if side == "Right" and mirror: shape = shape.mirror(V(0, 0, 0), V(1, 0, 0))
            o = doc.addObject("Part::Feature", "%s_%s" % (side, label)); o.Shape = shape; grp.addObject(o)
            o.ViewObject.ShapeColor = colour; o.ViewObject.Transparency = tr
            return o
        k = 0
        for n, s in parts:
            if n == "plate": add("Plate", s, COLOURS["plate"])
            else: add("Holder_" + n, s, COLOURS["holder"][k % 3]); k += 1
        for n, s in hard: add("Hardware_" + n, s, COLOURS["hardware"])
        add("Switch_measured", sw, COLOURS["switch"])
        for a, b, label, c, tr in REFS:
            o = refs[side].getObject(a if side == "Left" else b)
            add("Ref_" + label, Part.getShape(o).copy(), COLOURS[c], tr, mirror=False)
        if side == "Right": grp.Placement.Base = V(-40, 0, 0)
    doc.recompute()
    for o in doc.Objects:
        if hasattr(o, "Shape") and o.isDerivedFrom("Part::Feature"):
            s = o.Shape; bb = s.BoundBox
            rep.append("%-28s valid %s solids %d vol %9.1f x %7.1f..%7.1f z %6.2f..%6.2f" % (o.Name, s.isValid(), len(s.Solids), s.Volume, bb.XMin, bb.XMax, bb.ZMin, bb.ZMax))
    if save: doc.saveAs(out)
    return "\n".join(rep)

def pictures(name):
    """front.png and back.png of the left half, for fiveway/README.md. The model must be open."""
    import FreeCADGui
    from pivy import coin
    try: from PySide import QtGui
    except ImportError: from PySide6 import QtGui
    gd = FreeCADGui.getDocument(name); FreeCADGui.ActiveDocument = gd; FreeCAD.setActiveDocument(name)
    doc = FreeCAD.getDocument(name); view = gd.mdiViewsOfType("Gui::View3DInventor")[0]; was = {}
    for o in doc.Objects:
        if o.isDerivedFrom("Part::Feature"):
            was[o] = o.ViewObject.Visibility
            o.ViewObject.Visibility = o.Name.startswith("Left") and "Ref_Keycap" not in o.Name and "Ref_Case" not in o.Name
    view.setCameraType("Orthographic"); cam = view.getCameraNode(); at = (64, -11, 9)
    FreeCADGui.Selection.clearSelection(); FreeCADGui.Selection.clearPreselection()     # or a face comes out blue
    for tag, eye in (("front", (0.80, -0.60, 0.45)), ("back", (-0.75, 0.45, 0.55))):
        cam.position.setValue(coin.SbVec3f(*[a + 200 * b for a, b in zip(at, eye)]))
        cam.pointAt(coin.SbVec3f(*at), coin.SbVec3f(0, 0, 1))
        cam.focalDistance.setValue(200); cam.nearDistance.setValue(1); cam.farDistance.setValue(500); cam.height.setValue(28)
        p = os.path.join(ROOT, name, tag + ".png"); view.saveImage(p, 1100, 700, "White")
        QtGui.QImage(p).copy(170, 0, 760, 700).save(p)      # leaves out FreeCAD's view cube
    for o, v in was.items(): o.ViewObject.Visibility = v
