"""Add nominal power-switch and reset-button reference models to a nipboard left-half file.

Run headless:
  set NIP_IN=in.FCStd  NIP_OUT=out.FCStd
  freecadcmd.exe add_switches.py
Optional env vars:
  NIP_ALLOW_OVERWRITE=1   allow NIP_OUT to be the same file as NIP_IN
  NIP_CHECK=0             skip the interference / distance report
  NIP_KEEP_GUI=0          do not copy GuiDocument.xml and view data back into the saved file
In the FreeCAD GUI (python console):
  exec(open(".../add_switches.py").read()); add_switches(App.ActiveDocument); report(App.ActiveDocument)

The case and plate are not touched. Both parts are nominal, not measured: check against yours.
Idempotent: PowerSwitchGroup / ResetButtonGroup are replaced if they already exist.

Local frame of each part: x = u (along the back wall), y = v (out of the case, v=0 outer
wall face), z = world z. Origin = centre of the body front face (the face against the
inside of the 1 mm wall). The Placement maps that frame onto the wall frame:
  wall start p0 = (77.30, 57.83), direction angle -13.067 deg.
"""
import math
import os
import shutil
import zipfile

import FreeCAD as App
import Part

V = App.Vector

# ---- wall frame (measured, from the brief) ----
P0 = (77.30, 57.83)
P1 = (134.43, 44.57)
ANG = math.degrees(math.atan2(P1[1] - P0[1], P1[0] - P0[0]))  # -13.067


def wall_placement(u, v, z):
    """Placement of a local frame at wall coords (u, v, z)."""
    a = math.radians(ANG)
    d = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    x = P0[0] + u * d[0] + v * n[0]
    y = P0[1] + u * d[1] + v * n[1]
    return App.Placement(V(x, y, z), App.Rotation(V(0, 0, 1), ANG))


def box(u0, u1, y0, y1, z0, z1):
    return Part.makeBox(u1 - u0, y1 - y0, z1 - z0, V(u0, y0, z0))


# ---- power switch: SS12D00 G3 (3 mm handle), nominal ----
SW = dict(
    u_c=(21.43 + 30.14) / 2,  # pocket centre = 25.785
    z_c=-7.75,                # body z -9.50..-6.00, sits on the floor
    v_front=-1.10,            # wall inner face measured v -1.07..-1.10 here; seat on the deepest point
    L=8.6, D=3.6, H=3.5,      # body: along u, depth (y), height (z)
    slider_w=1.5, slider_h=2.0, handle=3.0, travel=2.0,
    pin_pitch=2.5, pin_w=0.5, pin_t=0.3, pin_len=3.0,
    slider_end=+1.0,          # slider centre offset in u (end position, +/- travel/2)
    win_u=(23.44, 28.14), win_z=(-9.50, -5.80),
)

# ---- reset button: 6x6 tactile, 5.0 mm overall height, nominal ----
RB = dict(
    u_c=(7.15 + 13.65) / 2,   # 10.40
    z_c=(-9.40 - 2.90) / 2,   # -6.15
    v_front=-1.04,            # wall inner face measured v -1.01..-1.03 here
    W=6.0, H=6.0, D=3.5,      # body: u, z, depth (y)
    total=5.0,                # overall height from the back face of the body
    plunger_d=3.5,
    leg_u=2.25, leg_z=2.5, leg_w=0.6, leg_t=0.3, leg_len=3.0,
    win_u=(8.05, 12.76), win_z=(-8.50, -3.80),
)


def build_switch(slider_end=None):
    p = SW
    se = p["slider_end"] if slider_end is None else slider_end
    parts = [box(-p["L"] / 2, p["L"] / 2, -p["D"], 0, -p["H"] / 2, p["H"] / 2)]
    parts.append(box(se - p["slider_w"] / 2, se + p["slider_w"] / 2, 0, p["handle"],
                     -p["slider_h"] / 2, p["slider_h"] / 2))
    for i in (-1, 0, 1):
        c = i * p["pin_pitch"]
        parts.append(box(c - p["pin_w"] / 2, c + p["pin_w"] / 2, -p["D"] - p["pin_len"], -p["D"],
                         -p["pin_t"] / 2, p["pin_t"] / 2))
    return fuse_all(parts)


def build_reset():
    p = RB
    parts = [box(-p["W"] / 2, p["W"] / 2, -p["D"], 0, -p["H"] / 2, p["H"] / 2)]
    cyl = Part.makeCylinder(p["plunger_d"] / 2, p["total"] - p["D"], V(0, 0, 0), V(0, 1, 0))
    parts.append(cyl)
    for su in (-1, 1):
        for sz in (-1, 1):
            cu, cz = su * p["leg_u"], sz * p["leg_z"]
            parts.append(box(cu - p["leg_w"] / 2, cu + p["leg_w"] / 2, -p["D"] - p["leg_len"], -p["D"],
                             cz - p["leg_t"] / 2, cz + p["leg_t"] / 2))
    return fuse_all(parts)


def fuse_all(parts):
    s = parts[0]
    s = s.fuse(parts[1:])
    s = s.removeSplitter()
    if len(s.Solids) != 1:
        raise RuntimeError("part did not fuse into one solid: %d solids" % len(s.Solids))
    return s.Solids[0]


def _remove(doc, name):
    o = doc.getObject(name)
    if o is not None:
        doc.removeObject(name)


def add_switches(doc):
    """Add / replace PowerSwitchGroup + ResetButtonGroup inside Components. Returns the two objects."""
    comp = doc.getObject("Components")
    if comp is None:
        raise RuntimeError("no Components group in the document")
    for n in ("PowerSwitch", "ResetButton", "PowerSwitchGroup", "ResetButtonGroup"):
        _remove(doc, n)

    made = {}
    specs = (
        ("PowerSwitchGroup",
         "Power switch: SS12D00G3 slide switch, 3 mm handle (nominal, check against yours)",
         "PowerSwitch",
         "SS12D00G3 slide switch 8.6 x 3.6 x 3.5, handle 1.5 wide, 2 mm travel (nominal, check against yours)",
         build_switch(), SW),
        ("ResetButtonGroup",
         "Reset button: 6 x 6 mm tactile switch, 5.0 mm overall height (nominal, check against yours)",
         "ResetButton",
         "Tactile switch 6 x 6 x 3.5 body, 3.5 mm plunger, 4 legs, 5.0 mm overall (nominal, check against yours)",
         build_reset(), RB),
    )
    for gname, glabel, oname, olabel, shape, p in specs:
        g = doc.addObject("App::DocumentObjectGroup", gname)
        g.Label = glabel
        o = doc.addObject("Part::Feature", oname)
        o.Label = olabel
        o.Shape = shape
        o.Placement = wall_placement(p["u_c"], p["v_front"], p["z_c"])
        g.addObject(o)
        comp.addObject(g)
        made[oname] = o
    doc.recompute()
    return made


# ---------------- checks ----------------
CHECK_NAMES = ["Body", "Body001", "NiceNano", "NanoSocketL", "NanoSocketR", "NanoPins",
               "TrackpointModule", "JST_PH", "EC11", "DisplayBezelRelieved"]


def _shape(doc, name):
    o = doc.getObject(name)
    if o is None:
        return None
    try:
        s = Part.getShape(o)
    except Exception:
        s = o.Shape
    if s.isNull():
        return None
    return s


def _bbox_gap(a, b):
    ba, bb = a.BoundBox, b.BoundBox
    dx = max(ba.XMin - bb.XMax, bb.XMin - ba.XMax, 0)
    dy = max(ba.YMin - bb.YMax, bb.YMin - ba.YMax, 0)
    dz = max(ba.ZMin - bb.ZMax, bb.ZMin - ba.ZMax, 0)
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def usb_zone_shape():
    """USB-C plug zone: u 41.12..55.12 along the wall, from 20 mm outside to 10 mm inside,
    z from the case floor top (-9.5) to 8 (outer case top). Plug itself is 9 x 3.3 mm; this is generous."""
    s = box(41.12, 55.12, -10.0, 20.0, -9.5, 8.0)
    s.Placement = wall_placement(0, 0, 0)
    return s


def report(doc, thorough_names=CHECK_NAMES):
    out = []
    targets = [(n, _shape(doc, n)) for n in thorough_names]
    targets.append(("USB-C plug zone", usb_zone_shape()))
    for oname in ("PowerSwitch", "ResetButton"):
        s = Part.getShape(doc.getObject(oname))
        out.append("%s: valid=%s solids=%d vol=%.3f bbox=%s" % (oname, s.isValid(), len(s.Solids), s.Volume, s.BoundBox))
        for tn, t in targets:
            if t is None:
                out.append("  %-22s (missing / empty)" % tn)
                continue
            gap = _bbox_gap(s, t)
            if gap > 10.0:
                out.append("  %-22s bbox gap %.2f (> 10: common = 0, distance >= gap)" % (tn, gap))
                continue
            com = 0.0
            if gap <= 0.5:
                try:
                    com = s.common(t).Volume
                except Exception as e:
                    com = float("nan")
                    out.append("  common failed on %s: %s" % (tn, e))
            try:
                d = s.distToShape(t)[0]
            except Exception as e:
                d = float("nan")
            out.append("  %-22s common=%.4f mm3  mindist=%.3f" % (tn, com, d))
    # window clearance
    out.append("--- window clearance ---")
    p = SW
    for end in (-p["travel"] / 2, p["travel"] / 2):
        lo = p["u_c"] - 0.0 + end - p["slider_w"] / 2
        hi = p["u_c"] + end + p["slider_w"] / 2
        out.append("slider end %+.1f: u %.3f..%.3f, window u %.2f..%.2f -> margins %.3f / %.3f; z %.2f..%.2f in window z %.2f..%.2f"
                   % (end, lo, hi, p["win_u"][0], p["win_u"][1], lo - p["win_u"][0], p["win_u"][1] - hi,
                      p["z_c"] - p["slider_h"] / 2, p["z_c"] + p["slider_h"] / 2, p["win_z"][0], p["win_z"][1]))
    out.append("slider protrudes %.2f beyond the body face = %.2f proud of the outer wall face"
               % (p["handle"], p["handle"] + p["v_front"]))
    r = RB
    out.append("plunger r=%.2f, window u half %.3f / z half %.3f -> radial clearance u %.3f, z %.3f; plunger end v=%.2f (outer face v=0)"
               % (r["plunger_d"] / 2, (r["win_u"][1] - r["win_u"][0]) / 2, (r["win_z"][1] - r["win_z"][0]) / 2,
                  (r["win_u"][1] - r["win_u"][0]) / 2 - r["plunger_d"] / 2,
                  (r["win_z"][1] - r["win_z"][0]) / 2 - r["plunger_d"] / 2,
                  r["v_front"] + r["total"] - r["D"]))
    out.append("window centres: reset window u %.3f z %.3f vs button u %.3f z %.3f"
               % ((r["win_u"][0] + r["win_u"][1]) / 2, (r["win_z"][0] + r["win_z"][1]) / 2, r["u_c"], r["z_c"]))
    out.append("inward protrusion beyond pocket: switch body %.2f (pocket depth 3.03), reset body %.2f (pocket 3.01); pins/legs go further"
               % (p["D"] - 3.03, r["D"] - 3.01))
    # slider in the other end position, to prove both positions clear
    for end in (-1.0, 1.0):
        s = build_switch(slider_end=end)
        s.Placement = doc.getObject("PowerSwitch").Placement
        com = s.common(_shape(doc, "Body001")).Volume
        out.append("slider end %+.1f vs Body001 common = %.5f" % (end, com))
    txt = "\n".join(out)
    print(txt)
    return txt


# ---------------- saving ----------------
def _copy_gui_data(orig, new):
    """The headless save drops GuiDocument.xml and view data. Copy them from the original so
    colours / visibility survive. New objects get default view properties."""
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


def main():
    src = os.environ["NIP_IN"]
    dst = os.environ["NIP_OUT"]
    same = os.path.abspath(src).lower() == os.path.abspath(dst).lower()
    if same and os.environ.get("NIP_ALLOW_OVERWRITE") != "1":
        raise SystemExit("refusing to overwrite the input file; set NIP_ALLOW_OVERWRITE=1 to allow")
    doc = App.openDocument(src)
    add_switches(doc)
    if os.environ.get("NIP_CHECK", "1") != "0":
        report(doc)
    doc.saveAs(dst)
    App.closeDocument(doc.Name)
    with zipfile.ZipFile(dst) as z:
        names = z.namelist()
    print("GuiDocument.xml in headless save:", "GuiDocument.xml" in names)
    if "GuiDocument.xml" not in names and os.environ.get("NIP_KEEP_GUI", "1") != "0" and not same:
        added = _copy_gui_data(src, dst)
        print("copied %d view entries from the original (GuiDocument.xml etc.)" % len(added))
    print("saved", dst)


if os.environ.get("NIP_IN") and os.environ.get("NIP_OUT"):
    main()
