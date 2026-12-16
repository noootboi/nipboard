"""Step 1 of the trackpoint keycap cut: tessellate the four caps in FreeCAD.

Run with FreeCAD 26.3 on a COPY of cad/nipboard_left.FCStd:
  freecadcmd.exe export_keycap_meshes.py -- <copy.FCStd> <out_dir>
(freecadcmd may also take the arguments from the environment: KC_SRC, KC_OUT.)

Writes raw_<K>.npz (V, F in the cap's own local frame, the frame of the Src_KLP_* object)
and info.json (placement matrix, stick axis in the local frame, B-rep volume).
"""
import os, json, sys
import FreeCAD, MeshPart
import numpy as np

SRC = os.environ.get("KC_SRC") or [a for a in sys.argv if a.lower().endswith(".fcstd")][-1]
OUT = os.environ["KC_OUT"] if "KC_OUT" in os.environ else os.path.dirname(SRC)
AXIS = (87.481, 12.793)     # trackpoint stick axis, world xy (Params TP_X, TP_Y)
CAPS = [("F", "KC_c4r1"), ("G", "KC_c5r1"), ("V", "KC_c4r0"), ("B", "KC_c5r0")]
LIN, ANG = 0.02, 0.1        # linear deflection (mm), angular deflection (rad)

doc = FreeCAD.openDocument(SRC)
tp = doc.getObject("Params")
try:
    AXIS = (float(tp.get("TP_X")), float(tp.get("TP_Y")))
except Exception:
    pass
info = {"axis_world": AXIS}
for key, name in CAPS:
    o = doc.getObject(name)
    lo = o.LinkedObject
    shp = lo.Shape
    pl = o.Placement
    inv = pl.inverse()
    a = inv.multVec(FreeCAD.Vector(AXIS[0], AXIS[1], 0))
    zl = inv.Rotation.multVec(FreeCAD.Vector(0, 0, 1))
    m = MeshPart.meshFromShape(Shape=shp, LinearDeflection=LIN, AngularDeflection=ANG, Relative=False)
    V = np.array([[p.x, p.y, p.z] for p in m.Points])
    F = np.array([tuple(f.PointIndices) for f in m.Facets])
    np.savez(os.path.join(OUT, "raw_%s.npz" % key), V=V, F=F)
    info[key] = dict(link=name, src=lo.Name, axis=[a.x, a.y], world_z_in_local=[zl.x, zl.y, zl.z],
                     placement=list(pl.Matrix.A), yaw_deg=pl.Rotation.toEuler()[0],
                     brep_volume=shp.Volume, brep_valid=shp.isValid())
    print(key, name, lo.Name, "axis_local", (a.x, a.y), "z_local", (zl.x, zl.y, zl.z), "tris", len(F))
json.dump(info, open(os.path.join(OUT, "info.json"), "w"), indent=1)
