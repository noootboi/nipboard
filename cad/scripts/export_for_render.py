# Export every wanted object of a nipboard .FCStd as its own world-positioned
# mesh (binary PLY) plus manifest.json, for cad/scripts/render_images.py.
#
# Run with FreeCAD 26.3:
#   "C:/Program Files/FreeCAD 26.3/bin/freecadcmd.exe" export_for_render.py -- <file.FCStd> <out_folder> [--cut-caps <folder>] [--tol 0.05]
# (freecadcmd also accepts the arguments without the "--"; the last arguments are used.)
#
# Colours come from the saved GUI data of the file (ShapeAppearance), per face.
# Faces of one object with different colours become separate meshes, named
# <Name>__<k>.ply. Objects that are not in the wanted list but are visible and
# have solids are exported too, group "other". Superseded and helper objects
# are skipped.
#
# --cut-caps <folder>: replace the F, G, V, B keycaps with <folder>/world_F.stl,
# world_G.stl, world_V.stl, world_B.stl (already in world coordinates) if present.
import os, sys, re, json, zipfile, struct, collections
import FreeCAD, Part

SKIP_NAMES = {"Body002", "Body003", "Body004", "Binder", "Binder001", "Binder002",
              "TrackpointKeepOut", "TrackpointKeepOut_R", "ModuleReliefBox", "DisplayBezel", "KnobReliefCutter", "KnobTabCutter",
              "KnobReliefTool", "KnobRevolve", "KnobBore", "KnobFlute", "KnobFlutes"}
# Left out when the model has the holder of plate revision 7: these are its old parts, hidden
OLD_FIVEWAY = re.compile(r"^FiveWay(Base|Bezel)(Right)?$|^FiveWaySwitch(_R)?$")
SKIP_PREFIX = ("Src_", "Binder", "OldFiveWay", "TPExt_", "Origin", "Sketch")

# name -> group. Right-half names ("...Right") map to the same groups.
GROUPS = [
    (r"^(Body|PlateRight)$", "plate"),
    (r"^(Body001|CaseRight|CaseRightRelieved)$", "case"),
    (r"^FiveWay(Base|Bezel|Cap)(Right)?$", "fiveway"),
    (r"^FiveWaySwitch", "fiveway_switch"),
    (r"^SW_", "switch"),
    (r"^KC_", "keycap"),
    (r"^(NiceNano|NanoSocket|NanoSpacer|NanoPins)", "nano"),
    (r"^(NiceView|ViewSocket|ViewHeader|ViewPins)", "view"),
    (r"^EC11", "encoder"),
    (r"^Battery(_R)?$", "battery"),
    (r"^JST", "jst"),
    (r"^TrackpointModule", "tp_module"),
    (r"^TrackpointExtension", "tp_extension"),
    (r"^TrackpointCap", "tp_cap"),
    (r"^DisplayBezel(Relieved)?(Right)?$", "bezel"),
    (r"^EncoderKnob", "knob"),
    (r"^PowerSwitch", "power_switch"),
    (r"^ResetButton", "reset_button"),
]
DEFAULT_COLOR = {  # used when the file has no colour for a face
    "plate": (0.66, 0.68, 0.71), "case": (0.30, 0.32, 0.35), "fiveway": (0.85, 0.50, 0.15),
    "keycap": (0.88, 0.87, 0.82), "tp_cap": (0.80, 0.06, 0.06), "nano": (0.1, 0.35, 0.2),
}
KEYCAP_LETTER = {"c4r1": "F", "c5r1": "G", "c4r0": "V", "c5r0": "B"}


def group_of(name):
    for rx, g in GROUPS:
        if re.search(rx, name):
            return g
    return None


def read_appearance(z, fname):
    """ShapeAppearance file -> list of (r, g, b, a) diffuse colours, one per face."""
    b = z.read(fname)
    n = struct.unpack("<I", b[:4])[0]
    cols = []
    for i in range(n):
        r = b[4 + i * 24: 4 + i * 24 + 24]
        if len(r) < 24:
            break
        # colours are stored as bytes A, B, G, R (checked against the red trackpoint cap)
        cols.append((r[7] / 255.0, r[6] / 255.0, r[5] / 255.0, r[4] / 255.0))
    return cols


def load_gui_colors(path):
    """name -> list of diffuse colours (from GuiDocument.xml + ShapeAppearance files)."""
    out = {}
    try:
        z = zipfile.ZipFile(path)
        g = z.read("GuiDocument.xml").decode("utf8", "ignore")
    except Exception:
        return out
    for m in re.finditer(r'<ViewProvider name="([^"]+)"', g):
        j = g.find("</ViewProvider>", m.end())
        blk = g[m.end():j]
        k = re.search(r'name="ShapeAppearance"[^>]*>\s*<MaterialList file="([^"]+)"', blk)
        if k:
            try:
                out[m.group(1)] = read_appearance(z, k.group(1))
            except Exception:
                pass
    return out


def face_colors(obj, shape, gui):
    """One RGB per face of `shape`."""
    src = obj
    while src.TypeId == "App::Link" and getattr(src, "LinkedObject", None) is not None:
        src = src.LinkedObject  # right-half links point at left-half links
    cols = gui.get(src.Name) or gui.get(obj.Name)
    nf = len(shape.Faces)
    if not cols:
        return None
    if len(cols) == nf:
        return [c[:3] for c in cols]
    return [cols[0][:3]] * nf


def tessellate(shape, colors, tol):
    """-> {color: (verts list, tris list)} with merged vertices per colour group."""
    groups = collections.OrderedDict()
    for fi, f in enumerate(shape.Faces):
        col = tuple(round(c, 3) for c in colors[fi]) if colors else None
        v, t = f.tessellate(tol)
        if not t:
            continue
        gv = groups.setdefault(col, ({}, [], []))
        vmap, verts, tris = gv
        idx = []
        for p in v:
            key = (round(p.x, 4), round(p.y, 4), round(p.z, 4))
            i = vmap.get(key)
            if i is None:
                i = len(verts)
                vmap[key] = i
                verts.append(key)
            idx.append(i)
        for a, b, c in t:
            if len({idx[a], idx[b], idx[c]}) == 3:
                tris.append((idx[a], idx[b], idx[c]))
    return {k: (v[1], v[2]) for k, v in groups.items()}


def write_ply(path, verts, tris):
    with open(path, "wb") as fh:
        fh.write(("ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\n"
                  "element face %d\nproperty list uchar int vertex_indices\nend_header\n" % (len(verts), len(tris))).encode())
        fh.write(b"".join(struct.pack("<fff", *v) for v in verts))
        fh.write(b"".join(struct.pack("<Biii", 3, *t) for t in tris))


def read_stl_mesh(path):
    import Mesh
    m = Mesh.Mesh(path)
    pts, facets = m.Topology
    return [(p.x, p.y, p.z) for p in pts], [tuple(f) for f in facets]


def placement_of(o):
    """Link placement (switch and keycap centre, yaw about z) or None."""
    if o.TypeId != "App::Link":
        return None
    p = o.Placement
    return {"base": [round(v, 3) for v in (p.Base.x, p.Base.y, p.Base.z)],
            "yaw_deg": round(p.Rotation.toEuler()[0], 3)}


def main():
    args = [a for a in sys.argv[1:] if a != "--"]
    # freecadcmd puts the script name first on some builds
    args = [a for a in args if not a.lower().endswith("export_for_render.py")]
    cut_dir, tol = None, 0.05
    pos = []
    i = 0
    while i < len(args):
        if args[i] == "--cut-caps":
            cut_dir = args[i + 1]; i += 2
        elif args[i] == "--tol":
            tol = float(args[i + 1]); i += 2
        else:
            pos.append(args[i]); i += 1
    fc, out = pos[-2], pos[-1]
    os.makedirs(out, exist_ok=True)
    doc = FreeCAD.openDocument(fc)
    gui = load_gui_colors(fc)
    names = {o.Name for o in doc.Objects}
    half = "right" if ("PlateRight" in names or "CaseRight" in names) else "left"
    relieved = "CaseRightRelieved" in names
    items = []
    for o in doc.Objects:
        n = o.Name
        if n in SKIP_NAMES or n.startswith(SKIP_PREFIX):
            continue
        if "FiveWayCap" in names and OLD_FIVEWAY.match(n):
            continue
        if half == "right" and not (n.endswith("_R") or "Right" in n or n.startswith("PCB_")):
            continue  # hidden left masters
        if n == "CaseRight" and relieved:
            continue
        if o.TypeId in ("App::DocumentObjectGroup", "App::DocumentObjectGroupPython", "App::Origin", "App::FeaturePython"):
            continue
        if not (hasattr(o, "Shape") or o.TypeId == "App::Link"):
            continue
        if o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body":
            continue
        try:
            if o.getParentGeoFeatureGroup() is not None:
                continue
        except Exception:
            pass
        g = group_of(n)
        vis = bool(getattr(o, "Visibility", True))
        if g is None:
            if not vis:
                continue
            g = "other"
        try:
            sh = Part.getShape(o)
        except Exception:
            continue
        if sh is None or sh.isNull() or not sh.Solids or sh.BoundBox.DiagonalLength > 1e5:
            continue
        items.append((o, g, vis, sh))

    manifest = {"source": os.path.abspath(fc), "half": half, "objects": []}
    cut_done = []
    for o, g, vis, sh in items:
        t = 0.02 if g == "keycap" else tol
        mesh_override = None
        if g == "keycap" and cut_dir:
            mm = re.search(r"(c\d+r\d+)(_R)?$", o.Name)
            letter = KEYCAP_LETTER.get(mm.group(1)) if mm else None
            if letter is None:
                mm = re.search(r"\((\w)\)", o.Label)
                letter = mm.group(1).upper() if mm and mm.group(1).upper() in "FGVB" else None
            if letter:
                p = os.path.join(cut_dir, "world_%s.stl" % letter)
                if os.path.exists(p):
                    mesh_override = read_stl_mesh(p)
                    if half == "right":  # the right cuts are the mirror of the left ones (x -> -x)
                        vv, ff = mesh_override
                        mesh_override = [(-x, y, z) for x, y, z in vv], [(a, c, b) for a, b, c in ff]
                    cut_done.append(letter)
        cols = face_colors(o, sh, gui)
        if mesh_override:
            c0 = (cols[0] if cols else DEFAULT_COLOR["keycap"])
            parts = {tuple(c0): mesh_override}
        else:
            parts = tessellate(sh, cols, t)
        k = 0
        for col, (verts, tris) in parts.items():
            if not tris:
                continue
            col = col or DEFAULT_COLOR.get(g, (0.6, 0.6, 0.6))
            fn = "%s.ply" % o.Name if len(parts) == 1 else "%s__%d.ply" % (o.Name, k)
            write_ply(os.path.join(out, fn), verts, tris)
            manifest["objects"].append({"name": o.Name if len(parts) == 1 else "%s__%d" % (o.Name, k),
                                        "object": o.Name, "label": o.Label, "group": g,
                                        "color": [round(c, 3) for c in col[:3]], "file": fn,
                                        "visible": vis, "cut_mesh": bool(mesh_override),
                                        "bbox": [round(v, 3) for v in (sh.BoundBox.XMin, sh.BoundBox.YMin, sh.BoundBox.ZMin,
                                                                       sh.BoundBox.XMax, sh.BoundBox.YMax, sh.BoundBox.ZMax)],
                                        "placement": placement_of(o)})
            k += 1
    manifest["cut_caps"] = cut_done
    with open(os.path.join(out, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1)
    print("EXPORT_OK %s: %d meshes, half=%s, cut caps=%s" % (fc, len(manifest["objects"]), half, cut_done))


main()
