"""Put the slot for the microcontroller's middle pins back where the owner had it. DON'T MOVE IT AGAIN.

fix_plate_holes.py moved it by about 4 mm and made it 11.3 mm long on 21 December 2026, which was wrong.
These are its corners in the owner's prototype (cad/prototype/top_plate.FCStd, Sketch002).

Run in FreeCAD's window on a copy of a hand-wired or bezel model:   restore_slot(FreeCAD.ActiveDocument)
Not for the PCB version: the holes of the circuit board (J1) are under the moved slot. It doesn't save.
"""
import FreeCAD
import Part
import Sketcher

V = FreeCAD.Vector
SLOT = [(110.5681, 14.1002), (116.6537, 12.6762), (117.0410, 14.3314), (110.9555, 15.7555)]
MOVED = [(111.8280, 19.0019), (122.8602, 16.4214), (122.4730, 14.7661), (111.4408, 17.3466)]


def restore_slot(doc):
    if "_pcb" in doc.Name:
        raise RuntimeError("the PCB version's slot has to stay over the board's holes")
    sk, body = doc.Sketch002, doc.Body
    near = lambda p: any(abs(p.x - x) + abs(p.y - y) < 0.01 for x, y in MOVED)
    old = [i for i, g in enumerate(sk.Geometry) if g.TypeId == "Part::GeomLineSegment" and near(g.StartPoint) and near(g.EndPoint)]
    if len(old) != 4:
        raise RuntimeError("the moved slot isn't in this model")
    before = body.Shape.Volume
    sk.delGeometries(old)
    n = sk.GeometryCount
    for i in range(4):
        sk.addGeometry(Part.LineSegment(V(*SLOT[i], 0), V(*SLOT[(i + 1) % 4], 0)), False)
    for i in range(4):
        sk.addConstraint(Sketcher.Constraint("Coincident", n + i, 2, n + (i + 1) % 4, 1))
    for i in range(4):
        sk.addConstraint(Sketcher.Constraint("Block", n + i))
    doc.recompute()
    s = body.Shape
    if not s.isValid() or len(s.Solids) != 1 or [o.Name for o in doc.Objects if "Invalid" in o.State]:
        raise RuntimeError("bad plate")
    return s.Volume - before
