"""Build the right half of nipboard from a left-half file.

The right half is the mirror of the left across the world plane x = 0.

* Printed parts (plate, case, display bezel, encoder knob, 5-way base and bezel) are
  visible Part::Mirroring objects. The left bodies and the Params sheet stay in the file,
  hidden, as live masters: change Params and the right half follows.
* Real parts (switches, keycaps, nice!nano, nice!view, EC11, battery, JST, trackpoint,
  power switch, reset button ...) cannot be mirrored. Each one gets an App::Link, with a
  proper rotation + shift that equals "mirror in x" for a part with a symmetry plane:
  R = M o Q, where Q reflects the part in its own vertical symmetry plane and M is x -> -x.
  The plane is found numerically; the leftover mismatch is written to the report.
* The T460s trackpoint module is not symmetric. It is placed on the mirrored posts,
  either way round (Params.TPM_FlipR = 0 or 180).

Run (from Bash):
  NIP_RIGHT=1 NIP_SRC_DIR=<folder with nipboard_left*.FCStd> "C:/Program Files/FreeCAD 26.3/bin/freecadcmd.exe" make_right_half.py
Environment:
  NIP_SRC_DIR    folder holding nipboard_left.FCStd and nipboard_left_bezel.FCStd (default: ../ of this script)
  NIP_OUT_DIR    folder for nipboard_right*.FCStd (default: the same folder as the left files' repo, cad/)
  NIP_STL_DIR    folder for the STLs (default: repo stl/); NIP_STL=0 skips STL export
  NIP_TPM_ANGLE  value of Params.TPM_Angle written into the right files (default 104.5, see below)
  NIP_TPM_FLIP   Params.TPM_FlipR, 0 or 180 (default 0)
  NIP_FIT_CACHE  optional json file to cache the symmetry fits between runs
In the FreeCAD GUI, to rebuild a right file yourself:
  import make_right_half as m; doc = App.openDocument("<left file>"); m.make_right_half(doc); m.set_right_view(doc)

About TPM_Angle. The module's two posts lie on a line through the stick axis. In the left
master the line has angle Params.TPM_Angle. The mirrored line has angle 180 - TPM_Angle,
which is the same line as -TPM_Angle. The real module on the right sits at yaw
-(TPM_Angle + 90) (+ TPM_FlipR). The default angle is the one found by the search in
the report; the left file keeps its own angle.
"""
import json
import math
import sys
sys.dont_write_bytecode = True
import os
import shutil
import sys
import zipfile

import numpy as np
import FreeCAD as App
import Part

try:
    from scipy.optimize import minimize
    from scipy.spatial import cKDTree
except Exception:  # scipy missing: the symmetry fit cannot run
    minimize = cKDTree = None

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "C:/nipboard v2/nipboard/cad/scripts"
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

# ----------------------------------------------------------------- symmetry fit
FIT_CACHE = {}


def _tri_mesh(shape, tol=0.05):
    v, f = shape.tessellate(tol)
    return np.array([[p.x, p.y, p.z] for p in v]), np.array(f, dtype=int)


def _sample_surface(shape, n, seed, tol=0.05):
    P, F = _tri_mesh(shape, tol)
    A, B, C = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(B - A, C - A), axis=1)
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(F), size=n, p=area / area.sum())
    r1 = np.sqrt(rng.random(n))
    r2 = rng.random(n)
    pts = (1 - r1)[:, None] * A[idx] + (r1 * (1 - r2))[:, None] * B[idx] + (r1 * r2)[:, None] * C[idx]
    return np.vstack([pts, P])


def _reflect(P, a_deg, d):
    a = math.radians(a_deg)
    n = np.array([math.cos(a), math.sin(a), 0.0])
    return P - 2.0 * ((P @ n) - d)[:, None] * n[None, :]


def fit_plane(shape, hint=0.0, half=45.0, nT=40000, nP=2000):
    """Vertical mirror plane n.p = d, n = (cos a, sin a, 0), a within +-half of hint (degrees).
    Minimises the rms distance from the reflected surface sample to the surface sample.
    Returns a, d, rms, max (all mm; max is the largest single-sample distance, sample noise ~0.1)."""
    T = _sample_surface(shape, nT, 1)
    P = _sample_surface(shape, nP, 2)
    tree = cKDTree(T)

    def cost(x):
        dd, _ = tree.query(_reflect(P, x[0], x[1]))
        return float(np.sqrt(np.mean(dd ** 2)))

    if half <= 0:  # angle fixed, plane through the middle of the part along its normal
        n = np.array([math.cos(math.radians(hint)), math.sin(math.radians(hint)), 0.0])
        pr = T @ n
        d0 = 0.5 * (pr.min() + pr.max())
        dd, _ = tree.query(_reflect(P, hint, d0))
        return hint, float(d0), float(np.sqrt(np.mean(dd ** 2))), float(dd.max())
    coarse = []
    for a in np.arange(hint - half, hint + half + 0.01, 1.0):
        n = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0])
        pr = T @ n
        d0 = 0.5 * (pr.min() + pr.max())
        coarse.append((cost([a, d0]), a, d0))
    coarse.sort()
    res = []
    for c, a, d0 in coarse[:4]:
        r = minimize(cost, [a, d0], method="Nelder-Mead",
                     options={"xatol": 1e-4, "fatol": 1e-6, "initial_simplex": [[a, d0], [a + 0.5, d0], [a, d0 + 0.3]]})
        res.append((r.fun, float(r.x[0]), float(r.x[1])))
    res.sort()
    c, a, d = res[0]
    dd, _ = tree.query(_reflect(P, a, d))
    return a, d, float(np.sqrt(np.mean(dd ** 2))), float(dd.max())


def rigid_from_plane(a_deg, d):
    """R = M o Q as an App.Placement. M: x -> -x. Q: reflection in the plane n.p = d."""
    a = math.radians(a_deg)
    n = np.array([math.cos(a), math.sin(a), 0.0])
    Ql = np.eye(3) - 2 * np.outer(n, n)
    Qt = 2 * d * n
    Ml = np.diag([-1.0, 1.0, 1.0])
    L = Ml @ Ql
    t = Ml @ Qt
    assert abs(np.linalg.det(L) - 1) < 1e-9, "not a proper rotation"
    m = App.Matrix(L[0, 0], L[0, 1], L[0, 2], t[0], L[1, 0], L[1, 1], L[1, 2], t[1],
                   L[2, 0], L[2, 1], L[2, 2], t[2], 0, 0, 0, 1)
    return App.Placement(m)


def _cached(key, fn):
    if key in FIT_CACHE:
        return tuple(FIT_CACHE[key])
    r = fn()
    FIT_CACHE[key] = list(r)
    return r


def _norm_deg(a):  # to (-90, 90]
    a = (a + 90.0) % 180.0 - 90.0
    return 90.0 if a == -90.0 else a


# Parts whose symmetry plane is known exactly: the plane through the part's own origin (plus an offset
# along its local x), square to its local x axis. Calculated, not fitted, so they sit exactly where the mirror puts them.
EXACT = {"NiceNano": 0.0, "NiceView": 7.0, "EC11": 0.0, "PowerSwitch": 0.0, "ResetButton": 0.0}


def exact_plane(obj):
    x = obj.Placement.Rotation.multVec(V(1, 0, 0))
    assert abs(x.z) < 1e-6, "%s: local x axis is not horizontal" % obj.Name
    a = math.degrees(math.atan2(x.y, x.x))
    return a, obj.Placement.Base.dot(x) + EXACT[obj.Name]


def world_plane_for(obj, hint=0.0, half=45.0):
    """Symmetry plane of obj in world coordinates: (a, d, rms, max)."""
    if obj.Name in EXACT:
        a, d = exact_plane(obj)
        shp = Part.getShape(obj)
        T = _sample_surface(shp, 40000, 1)
        dd, _ = cKDTree(T).query(_reflect(_sample_surface(shp, 2000, 2), a, d))
        return a, d, float(np.sqrt(np.mean(dd ** 2))), float(dd.max())
    src = obj.LinkedObject if obj.TypeId == "App::Link" and obj.LinkedObject is not None else None
    if src is not None and src.TypeId != "App::Link":
        # fit once in the source's own frame (hint = its local x axis = the lateral direction)
        shp = Part.getShape(src)
        key = "link:%s" % src.Name
        a_l, d_l, rms, mx = _cached(key, lambda: fit_plane(shp, 0.0, 45.0))
        pl = obj.Placement
        ang = pl.Rotation.Angle if abs(pl.Rotation.Axis.z) > 0.999 else (0.0 if pl.Rotation.Angle < 1e-9 else None)
        assert ang is not None, "link %s is tilted" % obj.Name
        yaw = math.degrees(ang) * (1 if pl.Rotation.Axis.z >= 0 or ang == 0 else -1)
        a_w = a_l + yaw
        n = np.array([math.cos(math.radians(a_w)), math.sin(math.radians(a_w)), 0.0])
        d_w = d_l + float(n @ np.array([pl.Base.x, pl.Base.y, 0.0]))
        return a_w, d_w, rms, mx
    shp = Part.getShape(obj)
    return _cached("obj:%s:%s:%.2f:%.1f" % (obj.Document.Name, obj.Name, hint, half), lambda: fit_plane(shp, hint, half))


def horizontal_flip(obj):
    """For a part that is symmetric about a horizontal mid-plane z = zc (the battery): M o Q_z is
    a rotation of 180 deg about a line along y, and equals the mirror exactly. Returns (Placement, rms, max)."""
    shp = Part.getShape(obj)
    zc = shp.BoundBox.Center.z
    T = _sample_surface(shp, 40000, 1)
    P = _sample_surface(shp, 2000, 2)
    dd, _ = cKDTree(T).query(np.c_[P[:, 0], P[:, 1], 2 * zc - P[:, 2]])
    m = App.Matrix(-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, 2 * zc, 0, 0, 0, 1)
    return App.Placement(m), float(np.sqrt(np.mean(dd ** 2))), float(dd.max())


# ----------------------------------------------------------------- build
SKIP_TYPES = ("App::Origin", "App::Line", "App::Plane")

# printed parts: (new name, label, source object name)
MIRRORS = [
    ("PlateRight", "top plate (right)", "Body"),
    ("CaseRight", "case (right)", "Body001"),
    ("FiveWayBaseRight", "5-way base (right, mirrored print)", "FiveWayBase"),
    ("FiveWayBezelRight", "5-way bezel (right, mirrored print)", "FiveWayBezel"),
    ("DisplayBezelRight", "display bezel with knob relief (right, print)", "DisplayBezelRelieved"),
]

# real parts: placed with R = M o Q. hint = direction (deg) of the plane normal; the plane contains
# the part's "functional" direction (stick, long side ...) so it keeps pointing the right way.
PARTS = ["NiceNano", "NanoSocketL", "NanoSocketR", "NanoPins", "NiceView", "ViewSocket", "ViewHeader",
         "ViewPins", "EC11", "Battery", "JST_PH", "FiveWaySwitch", "PowerSwitch", "ResetButton"]


# parts symmetric about a horizontal mid-plane: turned over (180 deg about y) instead of fitted
HORIZONTAL = ("Battery",)
# parts that lie along a wall: the plane normal is the part's own x axis (angle fixed, plane through the middle of the part)
TIGHT = {"PowerSwitch": 0.0}


def _hint(doc, name):
    if name == "FiveWaySwitch":
        try:
            return float(doc.Params.get(doc.Params.getCellFromAlias("FW_Aim"))) + 90.0  # plane contains the stick direction
        except Exception:
            return 74.5
    return 0.0


def _label_right(label):
    return label + " [right]"


KEY_MIRROR = {  # left key letter -> right key letter
    "T": "Y", "R": "U", "E": "I", "W": "O", "Q": "P",
    "G": "H", "F": "J", "D": "K", "S": "L", "A": ";",
    "B": "N", "V": "M", "C": ",", "X": ".", "Z": "/",
}


def _right_key_label(label):
    """'Keycap col 4 home row (F) - Saddle Homing' -> '... (J) ...'"""
    for k, v in KEY_MIRROR.items():
        if "(%s)" % k in label:
            return label.replace("(%s)" % k, "(%s)" % v)
    return label


def _set_expr(obj, prop, expr):
    obj.setExpression(prop, expr)


def make_right_half(doc, tpm_angle=None, flip=None, verbose=True):
    """Add the right half to doc (a left-half file). Returns a report dict.
    Left objects are kept, hidden. tpm_angle is written to Params.TPM_Angle (left-master value),
    flip to Params.TPM_FlipR (0 or 180)."""
    rep = {"fits": {}, "missing": []}
    if cKDTree is None:
        raise RuntimeError("scipy is needed for the symmetry fit (FreeCAD's python has it)")
    P = doc.Params
    # ---- params: the right file's own post angle and the module flip cell
    ca = P.getCellFromAlias("TPM_Angle")  # e.g. "B11"
    if tpm_angle is not None:
        P.set(ca, str(tpm_angle))
    cell = P.getCellFromAlias("TPM_FlipR")
    if cell is None:  # first free row, so cells added by other scripts (knob ...) are not overwritten
        r = 1
        while (P.getContents("A%d" % r) or "") != "":
            r += 1
        P.set("A%d" % r, "TPM_FlipR")
        P.set("B%d" % r, str(0 if flip is None else flip))
        P.setAlias("B%d" % r, "TPM_FlipR")
        P.set("C%d" % r, "Right half only: extra turn of the real trackpoint module on the mirrored posts (deg): 0 or 180. The module is not symmetric, so it fits the two posts two ways")
    elif flip is not None:
        P.set(cell, str(flip))
    for n in ("BoardReliefBack", "BoardReliefRight"):  # made for the left post angle, not needed here
        o = doc.getObject(n)
        if o is not None:
            o.Suppressed = True
    P.set("C" + ca[1:], "Trackpoint post line angle in the LEFT master (deg). The right half is its mirror (line angle 180 - this); the real module on the right is at yaw -(this + 90) + TPM_FlipR")
    doc.recompute()

    before = [o for o in doc.Objects]
    names_before = set(o.Name for o in before)

    def getobj(n):
        return doc.getObject(n)

    # ---- fits (before anything is hidden or added)
    plans = {}
    flips = {}
    for n in PARTS:
        o = getobj(n)
        if o is None:
            rep["missing"].append(n)
            continue
        if n in HORIZONTAL:
            R, rms, mx = horizontal_flip(o)
            flips[n] = R
            rep["fits"][n] = {"a": float("nan"), "d": float("nan"), "rms": rms, "max": mx}
            continue
        if n in TIGHT:  # plane normal along the part's own x axis (it sits along a wall)
            hint = _norm_deg(o.Placement.Rotation.getYawPitchRoll()[0])
            a, d, rms, mx = world_plane_for(o, hint, TIGHT[n])
        else:
            a, d, rms, mx = world_plane_for(o, _hint(doc, n))
        plans[n] = (a, d)
        rep["fits"][n] = {"a": a, "d": d, "rms": rms, "max": mx}
    link_plans = {}
    for o in before:
        if o.TypeId == "App::Link" and (o.Name.startswith("SW_") or o.Name.startswith("KC_")):
            a, d, rms, mx = world_plane_for(o)
            link_plans[o.Name] = (a, d)
            rep["fits"][o.Name] = {"a": a, "d": d, "rms": rms, "max": mx}

    # ---- hide the left half
    for o in before:
        if hasattr(o, "Visibility"):
            o.Visibility = False

    # ---- groups
    gP = doc.addObject("App::DocumentObjectGroup", "RightPrinted")
    gP.Label = "Right half: printed parts (mirrors of the left masters)"
    gC = doc.addObject("App::DocumentObjectGroup", "RightComponents")
    gC.Label = "Right half: components (placed copies, not mirrored)"

    # ---- printed parts
    for name, label, srcname in MIRRORS:
        s = getobj(srcname)
        if s is None:
            rep["missing"].append(srcname)
            continue
        m = doc.addObject("Part::Mirroring", name)
        m.Source = s
        m.Base = V(0, 0, 0)
        m.Normal = V(1, 0, 0)
        m.Label = label
        gP.addObject(m)
        m.Visibility = True

    def link_to(src, name, label, place=None, transform=True, expr=None):
        L = doc.addObject("App::Link", name)
        L.setLink(src)
        L.LinkTransform = transform
        if place is not None:
            L.Placement = place
        if expr:
            for k, v in expr.items():
                L.setExpression(k, v)
        L.Label = label
        gC.addObject(L)
        L.Visibility = True
        return L

    # ---- keys and switches
    for nm, (a, d) in link_plans.items():
        o = getobj(nm)
        R = rigid_from_plane(a, d)
        L = link_to(o, nm + "_R", _right_key_label(o.Label) + " [right]", R)

    # ---- other real parts
    for nm, (a, d) in plans.items():
        o = getobj(nm)
        link_to(o, nm + "_R", _label_right(o.Label), rigid_from_plane(a, d))
    for nm, R in flips.items():
        o = getobj(nm)
        link_to(o, nm + "_R", _label_right(o.Label), R)

    # ---- encoder knob: the left knob itself, placed like the encoder so its D-bore matches the shaft
    kn = getobj("EncoderKnob")
    if kn is not None and "EC11" in plans:
        L = link_to(kn, "EncoderKnobRight", "encoder knob (right, same print as the left)", rigid_from_plane(*plans["EC11"]))
        gC.removeObject(L)
        gP.addObject(L)

    # ---- trackpoint: parametric
    tm = getobj("TrackpointModule")
    if tm is not None:
        link_to(tm, "TrackpointModule_R", _label_right(tm.Label), App.Placement(), False, {
            "Placement": "placement(vector(-Params.TP_X; Params.TP_Y; Params.TPM_PostH - 9.5 + 4.2); "
                         "rotation(vector(0; 0; 1); -(Params.TPM_Angle + 90) + Params.TPM_FlipR))"})
    tc = getobj("TrackpointCap")
    if tc is not None:
        link_to(tc, "TrackpointCap_R", _label_right(tc.Label), App.Placement(), False, {
            "Placement": "placement(vector(-Params.TP_X; Params.TP_Y; Params.TPM_CapTop); "
                         "rotation(vector(0; 0; 1); -Params.TPM_Angle))"})
    for nm in ("TrackpointExtension", "TrackpointKeepOut"):
        o = getobj(nm)
        if o is not None:  # turned about the stick axis so its square hole and pin match the mirrored ones
            link_to(o, nm + "_R", _label_right(o.Label), App.Placement(), True,
                    {"Placement": "placement(vector("
                                  "-Params.TP_X - Params.TP_X * cos(2 * Params.TPM_Angle * 1 deg) - Params.TP_Y * sin(2 * Params.TPM_Angle * 1 deg); "
                                  "Params.TP_Y + Params.TP_X * sin(2 * Params.TPM_Angle * 1 deg) - Params.TP_Y * cos(2 * Params.TPM_Angle * 1 deg); 0); "
                                  "rotation(vector(0; 0; 1); -2 * Params.TPM_Angle))"})
    doc.recompute()
    rep["relief"] = _relief_if_needed(doc, gP)
    rep["new"] = [o.Name for o in doc.Objects if o.Name not in names_before]
    return rep


def _relief_if_needed(doc, group, want_gap=0.3, clearances=(0.5, 0.7, 1.0, 1.5)):
    """If the real trackpoint module cuts into the right case, add a small box-shaped relief:
    ModuleReliefBox (a Part::Box around the overlap, editable) and CaseRightRelieved = CaseRight - box.
    Only the right file gets it; the left masters are not changed."""
    tm = doc.getObject("TrackpointModule_R")
    cr = doc.getObject("CaseRight")
    if tm is None or cr is None:
        return None
    shp = Part.getShape(tm)
    com = shp.common(cr.Shape)
    if com.Volume < 1e-4:
        return {"overlap_mm3": 0.0}
    bb = com.BoundBox
    P = doc.Params
    tpx = P.get(P.getCellFromAlias("TP_X"))
    tpy = P.get(P.getCellFromAlias("TP_Y"))
    spacing = P.get(P.getCellFromAlias("TPM_Spacing"))
    w = 180.0 - float(P.get(P.getCellFromAlias("TPM_Angle")))  # mirrored post line

    def no_posts(shape):  # the module rests on the posts, so measure the gap to the rest of the case
        for sg in (1, -1):
            c = Part.makeCylinder(2.75, 14, V(-tpx + sg * spacing / 2 * math.cos(math.radians(w)),
                                              tpy + sg * spacing / 2 * math.sin(math.radians(w)), -13), V(0, 0, 1))
            shape = shape.cut(c)
        return shape

    info = {"overlap_mm3": com.Volume,
            "overlap_bbox": [bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax]}
    for c in clearances:
        box = doc.addObject("Part::Box", "ModuleReliefBox")
        box.Label = "Relief for the trackpoint board in the right case (%.1f mm around the overlap)" % c
        box.Length = bb.XLength + 2 * c
        box.Width = bb.YLength + 2 * c
        box.Height = bb.ZLength + 2 * c
        box.Placement = App.Placement(V(bb.XMin - c, bb.YMin - c, bb.ZMin - c), App.Rotation())
        cut = doc.addObject("Part::Cut", "CaseRightRelieved")
        cut.Base = cr
        cut.Tool = box
        cut.Label = "case (right), with relief for the trackpoint board"
        doc.recompute()
        gap = shp.distToShape(no_posts(cut.Shape))[0]
        if gap >= want_gap:
            cr.Visibility = False
            box.Visibility = False
            cut.Visibility = True
            group.addObject(cut)
            info.update({"clearance": c, "gap_after": gap, "removed_mm3": cr.Shape.Volume - cut.Shape.Volume})
            return info
        doc.removeObject(cut.Name)
        doc.removeObject(box.Name)
    info["failed"] = "no clearance in %s gives a gap of %.1f mm" % (clearances, want_gap)
    return info


def set_right_view(doc):
    """GUI only: copy colours / transparency from the left masters to the right objects."""
    import FreeCADGui  # noqa: F401
    pairs = [(n, s) for n, _l, s in MIRRORS]
    for n, s in pairs:
        a, b = doc.getObject(n), doc.getObject(s)
        if a is None or b is None or a.ViewObject is None or b.ViewObject is None:
            continue
        for p in ("ShapeColor", "Transparency", "DisplayMode", "LineColor"):
            try:
                setattr(a.ViewObject, p, getattr(b.ViewObject, p))
            except Exception:
                pass
    for o in doc.Objects:
        if o.Name.endswith("_R") and o.TypeId == "App::Link":
            src = o.LinkedObject
            if o.ViewObject is not None and src is not None and src.ViewObject is not None:
                for p in ("ShapeColor", "Transparency"):
                    try:
                        setattr(o.ViewObject, p, getattr(src.ViewObject, p))
                    except Exception:
                        pass
    for o in doc.Objects:
        if o.ViewObject is not None and hasattr(o, "Visibility"):
            if o.Name in ("TrackpointKeepOut_R", "ModuleReliefBox") or (o.Name == "CaseRight" and doc.getObject("CaseRightRelieved")):
                o.Visibility = False
            elif o.Name in ("RightPrinted", "RightComponents", "CaseRightRelieved") or o.Name.endswith(("Right", "_R")):
                o.Visibility = True
            elif o.Name not in ("Params",):
                o.Visibility = False


# ----------------------------------------------------------------- save
def _copy_gui_data(orig, new):
    """The headless save drops GuiDocument.xml and view data. Copy them from the left file so
    colours / visibility of the shared objects survive. New objects get default view data."""
    with zipfile.ZipFile(orig) as zo, zipfile.ZipFile(new) as zn:
        have = set(zn.namelist())
        want = [n for n in zo.namelist() if n not in have and
                (n == "GuiDocument.xml" or n.startswith(("ShapeAppearance", "LineColorArray", "PointColorArray",
                                                         "DiffuseColor", "thumbnails/")) or "Gui" in n)]
    if not want:
        return []
    tmp = new + ".tmp"
    with zipfile.ZipFile(orig) as zo, zipfile.ZipFile(new) as zn, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zt:
        for n in zn.namelist():
            zt.writestr(n, zn.read(n))
        for n in want:
            zt.writestr(n, zo.read(n))
    shutil.move(tmp, new)
    return want


def build_file(src, dst, tpm_angle, flip, stl_dir=None):
    if os.path.abspath(src).lower() == os.path.abspath(dst).lower():
        raise SystemExit("refusing to overwrite the input file")
    doc = App.openDocument(src)
    if doc.getObject("PowerSwitch") is None or doc.getObject("ResetButton") is None:
        sys.path.insert(0, HERE)
        from add_switches import add_switches  # the left file has no switch models yet: add them to this copy
        add_switches(doc)
    rep = make_right_half(doc, tpm_angle, flip)
    doc.Label = os.path.splitext(os.path.basename(dst))[0]
    doc.saveAs(dst)
    if stl_dir:
        rep["stl"] = export_stls(doc, stl_dir, "bezel" in os.path.basename(dst))
    App.closeDocument(doc.Name)
    with zipfile.ZipFile(dst) as z:
        names = z.namelist()
    print("GuiDocument.xml in headless save:", "GuiDocument.xml" in names)
    if "GuiDocument.xml" not in names:
        added = _copy_gui_data(src, dst)
        print("copied %d view entries (GuiDocument.xml etc.) from the left file" % len(added))
    return rep


# ----------------------------------------------------------------- STL export
STL_NAMES = {
    # right-file object -> (stl name, which file)
    "PlateRight": ("nipboard_right_plate", "orig"),
    "CaseRight": ("nipboard_right_case", "orig"),
}
LIN_DEFLECTION = 0.01  # same as the left STLs (checked by facet count, see report)
ANG_DEFLECTION = 0.3


def _mesh_of(shape):
    import MeshPart
    return MeshPart.meshFromShape(Shape=shape, LinearDeflection=LIN_DEFLECTION,
                                  AngularDeflection=ANG_DEFLECTION, Relative=False)


def _mirror_mesh_file(src_stl, dst_stl):
    """x -> -x on a mesh and swap two vertices of each facet so normals stay outward."""
    import Mesh
    m = Mesh.Mesh(src_stl)
    pts = [(-p.x, p.y, p.z) for p in m.Points]
    facets = [(f.PointIndices[0], f.PointIndices[2], f.PointIndices[1]) for f in m.Facets]
    out = Mesh.Mesh([[pts[a], pts[b], pts[c]] for (a, b, c) in facets])
    out.removeDuplicatedPoints()
    out.write(dst_stl)
    return out


def export_stls(doc, stl_dir, bezel):
    """doc = a right file (open, recomputed). Plate and case come from the mirrored CAD (the
    relieved case if there is one). The display bezel and the 5-way parts are mirrored from the
    left print-pose STLs (same pose as the left twin, x -> -x). Returns {file: (facets, volume)}."""
    import Mesh
    sfx = "_for_bezel" if bezel else ""
    out = {}
    case = doc.getObject("CaseRightRelieved") or doc.getObject("CaseRight")
    for o, base in ((doc.getObject("PlateRight"), "nipboard_right_plate"), (case, "nipboard_right_case")):
        mesh = _mesh_of(o.Shape)
        p = os.path.join(stl_dir, base + sfx + ".stl")
        mesh.write(p)
        out[os.path.basename(p)] = (mesh.CountFacets, mesh.Volume)
    jobs = [("5-way-bottom_2.stl", "nipboard_right_5way_base.stl"), ("5-way_top_2.stl", "nipboard_right_5way_bezel.stl")]
    if bezel:
        jobs.append(("nipboard_left_display_bezel.stl", "nipboard_right_display_bezel.stl"))
    for a, b in jobs:
        m = _mirror_mesh_file(os.path.join(stl_dir, a), os.path.join(stl_dir, b))
        out[b] = (m.CountFacets, m.Volume)
    return out


def main():
    src_dir = os.environ.get("NIP_SRC_DIR", os.path.join(REPO, "cad"))
    out_dir = os.environ.get("NIP_OUT_DIR", os.path.join(REPO, "cad"))
    stl_dir = os.environ.get("NIP_STL_DIR", os.path.join(REPO, "stl"))
    ang = float(os.environ.get("NIP_TPM_ANGLE", "104.5"))
    flip = float(os.environ.get("NIP_TPM_FLIP", "0"))
    cache = os.environ.get("NIP_FIT_CACHE")
    if cache and os.path.exists(cache):
        FIT_CACHE.update(json.load(open(cache)))
    reports = {}
    for left, right in (("nipboard_left", "nipboard_right"), ("nipboard_left_bezel", "nipboard_right_bezel")):
        rep = build_file(os.path.join(src_dir, left + ".FCStd"), os.path.join(out_dir, right + ".FCStd"), ang, flip,
                         stl_dir if os.environ.get("NIP_STL", "1") != "0" else None)
        reports[right] = rep
        print("== %s: missing %s" % (right, rep["missing"]))
        print("  relief:", rep.get("relief"))
        for k, v in rep.get("stl", {}).items():
            print("  stl %-40s facets=%d volume=%.1f" % (k, v[0], v[1]))
        for k, v in rep["fits"].items():
            print("  %-22s a=%8.3f d=%9.4f rms=%.3f max=%.3f" % (k, v["a"], v["d"], v["rms"], v["max"]))
        if cache:
            json.dump(FIT_CACHE, open(cache, "w"))
    return reports


if os.environ.get("NIP_RIGHT") == "1":
    main()
