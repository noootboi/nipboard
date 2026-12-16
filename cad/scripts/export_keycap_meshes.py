"""Step 1 of the trackpoint keycap cut: tessellate the four caps in FreeCAD.

Run with FreeCAD 26.3 on a COPY of cad/nipboard_left.FCStd:
  freecadcmd.exe export_keycap_meshes.py --pass <copy.FCStd> [<out_dir>]
<out_dir> is created if needed; without it, the files go next to the copy.
The environment variables KC_SRC and KC_OUT, if set, are used instead of the arguments.
("--" works in place of "--pass", but FreeCAD then also tries to open <out_dir> as a file
and prints a harmless "File format not supported".)

Writes raw_<K>.npz (V, F in the cap's own local frame, the frame of the Src_KLP_* object)
and info.json (placement matrix, stick axis in the local frame, B-rep volume).
"""
import os, json, sys
import FreeCAD, MeshPart
import numpy as np

SRC = os.environ.get("KC_SRC") or [a for a in sys.argv if a.lower().endswith(".fcstd")][-1]
# our own arguments are the ones after "--pass" or "--"; the one that isn't the model is <out_dir>
_sep = [i for i, a in enumerate(sys.argv) if a in ("--pass", "--")]
_dirs = [a for a in sys.argv[_sep[0] + 1:] if not a.lower().endswith(".fcstd")] if _sep else []
OUT = os.environ.get("KC_OUT") or (_dirs[0] if _dirs else os.path.dirname(SRC)) or "."
os.makedirs(OUT, exist_ok=True)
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
