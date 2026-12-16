"""Fit a Lenovo T430 trackpoint module to a left-half file that was made for the T460s.

Run (from Bash):
  NIP_T430=1 NIP_SRC_DIR=<folder with nipboard_left*.FCStd> NIP_OUT_DIR=<another folder> \
    "C:/Program Files/FreeCAD 26.3/bin/freecadcmd.exe" set_trackpoint_t430.py
It never writes over its input. Build the right half afterwards with make_right_half.py.

Module frame: x along the two mounting holes, y away from the controller board, z = 0 at the
bracket's underside, stick axis at the origin. Where the numbers come from:
  MEASURED   hole spacing 19 (hbar, deskthority.net t=11353), and 5.0 underside to stem top, 2.5 of
             it bracket and platform, 2.2 square stem, cap size (infused-kim, kb_trackpoint_extension)
  FROM PHOTO bracket and board outlines, scaled from the 19 mm hole spacing. Two photos agree to
             about 0.4 mm (the T430 pinout photo on the deskthority wiki, and hbar's photo)
  ASSUMED    thickness of the bracket, of the board, and the height of the chips
Measure your own module before you print a case.
"""
import os
import shutil
import struct
import sys
import zipfile

import FreeCAD as App
import Part

V = App.Vector
SPACING, ANGLE, POST_H = 19.0, 0.0, 3.0
PLATFORM, STEM_TOP, STEM_W = 2.5, 5.0, 2.2       # measured
CAP_H, CAP_HOLE = 6.2, 5.3                       # measured
BRACKET_T, BOARD_T, CHIP_H = 0.6, 1.0, 1.2       # assumed
STEEL, GREEN, BLACK, WHITE, TIN = (190, 192, 196), (28, 120, 62), (28, 28, 30), (238, 238, 232), (205, 205, 208)


def _prism(pts, z0, h):
    pts = [V(x, y, z0) for x, y in pts]
    return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(V(0, 0, h))


def _box(x0, x1, y0, y1, z0, h):
    return Part.makeBox(x1 - x0, y1 - y0, h, V(x0, y0, z0))


def module_parts():
    """[(solid, colour)] of the T430 module."""
    br = _prism([(-12.75, 2.2), (-12.75, -11.65), (-7.75, -11.65), (-7.75, -8.0), (8.25, -8.0), (8.25, -11.65),
                 (12.75, -11.65), (12.75, 2.2), (7.4, 7.4), (-7.4, 7.4)], 0, BRACKET_T)
    br = br.cut(Part.makeCylinder(5.7, 2, V(0, 0, -0.5)))
    for x, y in ((-SPACING / 2, 0), (SPACING / 2, 0), (-10.45, -3.8), (10.45, -3.8)):
        br = br.cut(Part.makeCylinder(0.9, 2, V(x, y, -0.5)))
    out = [(br, STEEL),
           (Part.makeCylinder(5.6, PLATFORM), BLACK),
           (_box(-STEM_W / 2, STEM_W / 2, -STEM_W / 2, STEM_W / 2, PLATFORM, STEM_TOP - PLATFORM), WHITE),
           (_box(-15.8, 13.2, -23.9, -8.2, -BOARD_T, BOARD_T), GREEN),
           (_box(2.05, 13.0, -19.3, -13.3, 0, CHIP_H), BLACK),
           (_box(-13.7, -8.7, -18.9, -14.4, 0, CHIP_H), BLACK)]
    for i in range(8):  # GND, DATA, CLK, RESET, VCC and three more, from the left
        x = -7.5 + 1.8 * i
        out.append((_box(x - 0.5, x + 0.5, -23.2, -21.6, 0, 0.3), TIN))
    return out


def envelope(tol=0.5):
    """The module grown by tol sideways, for fit checks."""
    return [_prism([(-12.75 - tol, 2.2 + tol), (-12.75 - tol, -11.65 - tol), (12.75 + tol, -11.65 - tol),
                    (12.75 + tol, 2.2 + tol), (7.4 + tol, 7.4 + tol), (-7.4 - tol, 7.4 + tol)], 0, BRACKET_T),
            Part.makeCylinder(5.6, PLATFORM),
            _box(-15.8 - tol, 13.2 + tol, -23.9 - tol, -8.2 + tol, -BOARD_T, BOARD_T + CHIP_H)]


def set_param(P, alias, value, note):
    c = P.getCellFromAlias(alias)
    if value is not None:
        P.set(c, str(value))
    P.set("C" + c[1:], "'" + note)


def convert(doc, cap_step=None):
    P = doc.Params
    set_param(P, "TPM_Spacing", SPACING, "Trackpoint module: distance between its two mounting holes (mm). 19 = Lenovo T430 module (the model under Components)")
    set_param(P, "TPM_Angle", ANGLE, "Trackpoint module: angle of the line through the two holes (deg). 0 = square to the case, board toward the thumb keys (T430)")
    set_param(P, "TPM_PostH", POST_H, "Post height above the case floor (mm): the module bracket sits here. 3 leaves 2 mm under the T430 board and 0.6 mm between the extension sleeve and the plate")
    set_param(P, "TPM_NotchR", None, "Trackpoint keep-out radius (mm): cut the corners of the four surrounding keycaps back to this. T430 cap radius 4 + 0.75")
    for n in ("BoardReliefBack", "BoardReliefRight"):  # only the T460s board needed these
        o = doc.getObject(n)
        if o is not None:
            o.Suppressed = True

    parts = module_parts()
    m = doc.TrackpointModule
    m.setExpression("Placement", None)
    m.Shape = Part.makeCompound([s for s, _ in parts])
    m.setExpression("Placement", "placement(vector(Params.TP_X; Params.TP_Y; Params.TPM_PostH - 9.5); rotation(vector(0; 0; 1); Params.TPM_Angle))")
    m.Label = "Trackpoint module (T430): bracket on the case posts, board fixed to it"

    # extension: 0.3 above the platform, 2.2 mm of stem in a 2.4 mm deep bore, pin for the taller T430 cap
    doc.TPExt_Sleeve.Height = 3.1
    doc.TPExt_Sleeve.setExpression("Placement", "placement(vector(Params.TP_X; Params.TP_Y; Params.TPM_PostH - 6.7); rotation(vector(0; 0; 1); 0))")
    doc.TPExt_Shaft.setExpression("Placement", "placement(vector(Params.TP_X; Params.TP_Y; Params.TPM_PostH - 4.1); rotation(vector(0; 0; 1); 0))")
    doc.TPExt_Shaft.setExpression("Height", "Params.TPM_CapTop - %g - Params.TPM_PostH + 4.1" % CAP_H)
    for o, shape, expr in (
            (doc.TPExt_Bore, _box(-1.15, 1.15, -1.15, 1.15, 0, 2.4), "Params.TPM_PostH - 6.7"),
            (doc.TPExt_CapPin, _box(-1.1, 1.1, -1.1, 1.1, 0, CAP_HOLE - 0.1), "Params.TPM_CapTop - %g" % CAP_H)):
        o.setExpression("Placement", None)
        o.Shape = shape
        o.setExpression("Placement", "placement(vector(Params.TP_X; Params.TP_Y; %s); rotation(vector(0; 0; 1); Params.TPM_Angle))" % expr)

    if cap_step:
        c = Part.Shape()
        c.read(cap_step)  # top at z = 0, like the T460s cap it replaces
        cap = doc.TrackpointCap
        cap.setExpression("Placement", None)
        cap.Shape = c
        cap.setExpression("Placement", "placement(vector(Params.TP_X; Params.TP_Y; Params.TPM_CapTop); rotation(vector(0; 0; 1); Params.TPM_Angle))")
        cap.Label = "Trackpoint cap (T430)"
    doc.TrackpointGroup.Label = "Trackpoint: Lenovo T430 module (nipboard model, outline from photos), stem extension, cap (cap model: infused-kim kb_ergogen_fp, CC BY-NC-SA 4.0)"
    doc.recompute()
    return parts


def _patch_gui(src, dst, colours):
    """Put the view data that a headless save drops back, with per-face colours for the new module."""
    import re
    with zipfile.ZipFile(src) as zs, zipfile.ZipFile(dst) as zd, zipfile.ZipFile(dst + ".tmp", "w", zipfile.ZIP_DEFLATED) as zt:
        have = set(zd.namelist())
        for n in zd.namelist():
            zt.writestr(n, zd.read(n))
        gui = zs.read("GuiDocument.xml").decode("utf8")
        i = gui.find('<ViewProvider name="TrackpointModule"')
        f = re.search(r'name="ShapeAppearance"[^>]*>\s*<MaterialList file="([^"]+)"', gui[i:gui.find("</ViewProvider>", i)])
        f = f.group(1) if f else None
        for n in zs.namelist():
            if n in have or n.startswith("thumbnails/"):
                continue
            b = zs.read(n)
            if n == f:
                k = struct.unpack("<I", b[:4])[0]
                tail = b[4 + 24 * k:]
                rec, per = b[4:28], len(tail) // k
                b = struct.pack("<I", len(colours)) + b"".join(
                    rec[:4] + bytes((rec[4], c[2], c[1], c[0])) + rec[8:] for c in colours) + tail[:per] * len(colours)
            zt.writestr(n, b)
    shutil.move(dst + ".tmp", dst)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.environ.get("NIP_SRC_DIR", os.path.join(here, ".."))
    out = os.environ["NIP_OUT_DIR"]
    if os.path.abspath(src).lower() == os.path.abspath(out).lower():
        raise SystemExit("refusing to overwrite the input files: set NIP_OUT_DIR to another folder")
    for n in ("nipboard_left", "nipboard_left_bezel"):
        a, b = os.path.join(src, n + ".FCStd"), os.path.join(out, n + ".FCStd")
        doc = App.openDocument(a)
        convert(doc, os.environ.get("NIP_CAP_STEP"))
        cols = [c for s, c in module_parts() for _ in s.Faces]
        assert len(cols) == len(doc.TrackpointModule.Shape.Faces)
        bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
        print(n, "invalid:", bad, "case valid:", doc.Body001.Shape.isValid(), "extension valid:", doc.TrackpointExtension.Shape.isValid())
        doc.saveAs(b)
        App.closeDocument(doc.Name)
        with zipfile.ZipFile(b) as z:
            missing = "GuiDocument.xml" not in z.namelist()
        if missing:
            _patch_gui(a, b, cols)


if os.environ.get("NIP_T430") == "1":
    main()
