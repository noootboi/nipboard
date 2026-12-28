# Renders the pictures in images/ from meshes made by export_for_render.py.
#
# 1. Export the models (FreeCAD 26.3), once per file:
#    freecadcmd export_for_render.py -- cad/nipboard_left.FCStd       <work>/mesh_left
#    freecadcmd export_for_render.py -- cad/nipboard_left_bezel.FCStd <work>/mesh_bezel
#    freecadcmd export_for_render.py -- cad/nipboard_left_pcb.FCStd   <work>/mesh_pcb
#    (add  --cut-caps <folder>  to use the cut F, G, V, B keycaps world_F.stl ...)
#    (optional right halves: cad/nipboard_right.FCStd -> <work>/mesh_right,
#     cad/nipboard_right_pcb.FCStd -> <work>/mesh_pcb_right)
#    Images named render_pcb_* show the PCB version. The others show the hand-wired
#    version, except render_bezel_version. The plate is the same in both.
# 2. Render (Blender 4.4, EEVEE, headless):
#    blender.exe -b -P render_images.py -- --left <work>/mesh_left --bezel <work>/mesh_bezel \
#        --pcb <work>/mesh_pcb [--right <work>/mesh_right] [--pcb-right <work>/mesh_pcb_right] --out <folder> [--only name1,name2] [--width 1600] [--list]
#
# Blender draws the 3D part. Labels, axes and leader lines are drawn afterwards
# with Pillow, which Blender does not ship, so the script calls FreeCAD's Python
# (--pil-python, default "C:/Program Files/FreeCAD 26.3/bin/python.exe") on its own
# JSON file. Without Pillow the unlabelled render is kept.
import sys, os, json, math, subprocess

try:
    import bpy
    HAVE_BPY = True
except ImportError:
    HAVE_BPY = False

FC_PY = "C:/Program Files/FreeCAD 26.3/bin/python.exe"
HERE = os.path.abspath(__file__)

# ---------------------------------------------------------------- colours
PLATE_C = (0.62, 0.65, 0.70)
CASE_C = (0.30, 0.33, 0.38)
KEYCAP_C = (0.91, 0.90, 0.86)
FIVEWAY_C = (0.95, 0.52, 0.12)
BG = (0.93, 0.94, 0.95)
CUT_C = (0.95, 0.60, 0.15)
SMOOTH_GROUPS = {"keycap", "tp_cap", "knob", "encoder", "tp_extension", "battery", "bezel", "view", "nano", "fiveway_switch", "switch"}
TRANSLUCENT = 0.16
SECTIONED = ("plate", "case", "tp_module", "tp_extension", "tp_cap", "other")

# Back wall of the case (outer face), see the model notes.
WALL_P0 = (77.30, 57.83)
WALL_ANG = math.radians(-13.067)
TP_AXIS = (87.481, 12.793)


PCB_SWITCH = (125.0, -7.3, -3.5)  # power switch on the circuit board, at the inner side wall


def wall_pt(u, v=0.0, z=0.0):
    c, s = math.cos(WALL_ANG), math.sin(WALL_ANG)
    # v outward (normal = (-s, c) rotated: outward is +y side)
    nx, ny = -s, c
    return (WALL_P0[0] + u * c + v * nx, WALL_P0[1] + u * s + v * ny, z)


# ---------------------------------------------------------------- image definitions
# groups: plate case fiveway fiveway_switch switch keycap nano view encoder battery jst
#         tp_module tp_extension tp_cap bezel knob power_switch reset_button other
ALL = {"plate", "case", "fiveway", "fiveway_switch", "switch", "keycap", "nano", "view", "encoder", "battery",
       "jst", "tp_module", "tp_extension", "tp_cap", "bezel", "knob", "power_switch", "reset_button", "other"}
KEYS = {"switch", "keycap"}
TP = {"tp_module", "tp_extension", "tp_cap"}
INSIDE = {"case", "encoder", "battery", "jst", "tp_module", "tp_extension", "power_switch", "reset_button"}

IMAGES = {}


def image(name, **kw):
    IMAGES[name] = kw


# Camera: az 0 = looking from the front (-y) towards +y, 90 = from +x. el in degrees.
# fit: "all" or a set of groups, or ("pt", (x, y, z), radius) to frame a point.
image("layout_top_view.png", src="left", show={"plate", "fiveway"}, size=(1600, 1180),
      cam=dict(kind="ortho", az=0, el=90, fit={"plate"}, pad_px=(95, 30, 70, 85)), ground=-6, ann="layout")
image("render_plate_top.png", src="left", show={"plate"}, size=(1600, 1000),
      cam=dict(kind="ortho", az=0, el=90, fit={"plate"}, margin=0.06), ground=-5)
image("render_assembly_iso.png", src="left", show={"plate", "case", "fiveway", "power_switch", "reset_button"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-28, el=38, lens=90, fit={"case"}, margin=0.06), ground="auto")
image("render_assembly_top.png", src="left", show={"plate", "case", "fiveway", "power_switch", "reset_button"}, size=(1600, 1000),
      cam=dict(kind="ortho", az=0, el=90, fit={"case"}, margin=0.06), ground="auto")
image("render_components_iso.png", src="left", show=ALL - {"bezel", "knob"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-28, el=40, lens=90, fit={"case"}, margin=0.06), ground="auto")
image("render_components_top.png", src="left", show=ALL - {"bezel", "knob"}, size=(1600, 1000),
      cam=dict(kind="ortho", az=0, el=90, fit={"case"}, margin=0.06), ground="auto")
image("render_components_inside.png", src="left", show=INSIDE, size=(1600, 1100),
      cam=dict(kind="persp", az=-22, el=48, lens=90, fit={"case"}, margin=0.05), ground="auto")
image("render_5way_closeup.png", src="left", show=ALL - {"bezel", "knob"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-25, el=58, lens=85, fit=("pt", (67, -9, 6), 17), margin=0.0), ground="auto")
image("render_5way_closeup_side.png", src="left", show={"plate", "case", "fiveway", "fiveway_switch", "switch", "keycap"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-75, el=38, lens=85, fit=("pt", (67, -10, 8), 15), margin=0.0), ground="auto")
image("render_5way_recess_closeup.png", src="left", show={"plate"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-22, el=52, lens=85, fit=("pt", (64, -11, 1), 15), margin=0.0), ground=-4, ann="recess")
image("render_case_front_ledge.png", src="left", show={"case"}, size=(1600, 1100),
      cam=dict(kind="persp", az=165, el=46, lens=85, fit=("pt", (43, -6, 3), 11), margin=0.0), ground="auto", light=(0.35, 1.05))
image("render_controller_closeup.png", src="left", show=ALL - {"bezel", "knob"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-50, el=34, lens=85, fit=("pt", (116, 20, -2), 27), margin=0.0), ground="auto")
image("render_trackpoint_closeup.png", src="left", show=ALL - {"bezel", "knob", "case"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-18, el=38, lens=95, fit=("pt", (87.5, 12.8, 8), 16), margin=0.0), ground="auto",
      translucent={"plate"})
image("render_trackpoint_keycaps.png", src="left", show=ALL - {"bezel", "knob", "case", "plate", "fiveway", "battery", "jst", "nano", "view", "encoder"},
      size=(1600, 1100), cam=dict(kind="persp", az=-25, el=50, lens=110, fit=("pt", (87.5, 12.8, 8), 14), margin=0.0), ground="auto", ann="tpcaps")
image("render_trackpoint_counterbores_underside.png", src="left", show={"case"}, size=(1600, 1100),
      cam=dict(kind="ortho", az=0, el=-90, fit=("pt", (87.5, 12.8, -12), 20), margin=0.0), ground=None, ann="counterbores")
image("render_trackpoint_posts.png", src="left", show={"case", "tp_module", "tp_extension", "jst", "encoder"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-30, el=52, lens=95, fit=("pt", (90, 10, -4), 27), margin=0.0), ground="auto")
image("render_trackpoint_section.png", src="left", show={"plate", "case", "tp_module", "tp_extension", "tp_cap"}, size=(1600, 1100),
      section=dict(through=TP_AXIS, angle=90.0), cam=dict(kind="persp", az="section", el=22, lens=100, fit=("pt", (87.5, 12.8, 0), 19), margin=0.0),
      ground=None, ann="section")
image("render_trackpoint_stem_through_plate.png", src="left", show={"plate", "case", "tp_module", "tp_extension", "tp_cap"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-30, el=48, lens=100, fit=("pt", (87.5, 12.8, 3), 17), margin=0.0), ground="auto", translucent={"plate"})
image("render_bezel_version.png", src="bezel", show=ALL, size=(1600, 1100),
      cam=dict(kind="persp", az=-42, el=42, lens=85, fit=("pt", (106, 16, 6), 46), margin=0.0), ground="auto")
image("render_back_edge.png", src="left", show={"plate", "case", "nano", "view", "power_switch", "reset_button", "keycap", "switch"}, size=(1600, 900),
      cam=dict(kind="persp", az="wall", el=12, lens=70, fit=("pt", wall_pt(30, 0, -1), 24), margin=0.0), ground=None, ann="back_edge")
image("render_both_halves.png", src="left", show=ALL - {"bezel", "knob"}, size=(1600, 780), halves=True,
      cam=dict(kind="persp", az=0, el=52, lens=120, fit={"case"}, margin=0.04), ground="auto")

# The switch-clip pockets are cut into the plate's underside, so they only show from below.
image("render_plate_underside.png", src="left", show={"plate"}, size=(1600, 1000),
      cam=dict(kind="ortho", az=0, el=-90, fit={"plate"}, margin=0.06), ground=None, ann="underside",
      light=(0.45, 1.5), light_below=38)
image("render_clip_pockets_closeup.png", src="left", show={"plate"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-25, el=-50, lens=95, fit=("pt", (41, 24, 0), 16), margin=0.0), ground=None, ann="pockets",
      light=(0.45, 1.5), light_below=38)

# The PCB version: only the views where it differs from the hand-wired one.
# Its circuit board, sockets, power switch and reset button are in the group "other".
PCB_ALL = ALL - {"bezel", "knob", "power_switch", "reset_button"}
image("render_pcb_both_halves.png", src="pcb", show=PCB_ALL, size=(1600, 780), halves=True,
      cam=dict(kind="persp", az=0, el=52, lens=120, fit={"case"}, margin=0.04), ground="auto")
image("render_pcb_assembly_iso.png", src="pcb", show={"plate", "case", "fiveway", "other"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-28, el=38, lens=90, fit={"case"}, margin=0.06), ground="auto")
image("render_pcb_board_in_case.png", src="pcb", show={"case", "encoder", "other"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-22, el=48, lens=90, fit={"case"}, margin=0.05), ground="auto")
image("render_pcb_components_inside.png", src="pcb", show={"case", "encoder", "battery", "jst", "tp_module", "tp_extension"}, size=(1600, 1100),
      cam=dict(kind="persp", az=-22, el=48, lens=90, fit={"case"}, margin=0.05), ground="auto")
image("render_pcb_back_edge.png", src="pcb", show={"plate", "case", "nano", "view", "keycap", "switch", "other"}, size=(1600, 900),
      cam=dict(kind="persp", az="wall", el=12, lens=70, fit=("pt", wall_pt(30, 0, -1), 24), margin=0.0), ground=None, ann="pcb_back_edge")
image("render_pcb_power_switch.png", src="pcb", show={"plate", "case", "nano", "view", "keycap", "switch", "encoder", "other"}, size=(1600, 900),
      cam=dict(kind="persp", az=77, el=12, lens=85, fit=("pt", PCB_SWITCH, 16), margin=0.0), ground=None, ann="pcb_switch")
image("render_pcb_trackpoint_section.png", src="pcb", show={"plate", "case", "tp_module", "tp_extension", "tp_cap", "other"}, size=(1600, 1100),
      section=dict(through=TP_AXIS, angle=90.0), cam=dict(kind="persp", az="section", el=22, lens=100, fit=("pt", (87.5, 12.8, 0), 19), margin=0.0),
      ground=None, ann="section",
      hide={"PCB_Copper_Parts"}, board_drop=0.03)  # copper and touching faces would show through the cut as streaks
image("render_pcb_trackpoint_counterbores_underside.png", src="pcb", show={"case"}, size=(1600, 1100),
      cam=dict(kind="ortho", az=0, el=-90, fit=("pt", (87.5, 12.8, -12), 20), margin=0.0), ground=None, ann="counterbores")


# ---------------------------------------------------------------- annotation helpers (3D side)
def ann_layout(ctx):
    items = []
    P = ctx.px
    # grid, axes
    for x in range(-20, 141, 20):
        a, b = P((x, -40, 0)), P((x, 70, 0))
        items.append(dict(t="line", pts=[a, b], color="#d4d7dc", width=1.5))
        items.append(dict(t="text", pos=(a[0], ctx.H - 52), text=str(x), size=24, color="#222", anchor="mm"))
    for y in range(-40, 61, 20):
        a, b = P((-20, y, 0)), P((140, y, 0))
        items.append(dict(t="line", pts=[a, b], color="#d4d7dc", width=1.5))
        items.append(dict(t="text", pos=(62, a[1]), text=str(y).replace("-", "\u2212"), size=24, color="#222", anchor="mm"))
    # key footprints 18 x 18
    for o in ctx.meta("switch"):
        pl = o.get("placement")
        if not pl:
            continue
        cx, cy = pl["base"][0], pl["base"][1]
        th = math.radians(pl["yaw_deg"])
        pts = []
        for sx, sy in ((-9, -9), (9, -9), (9, 9), (-9, 9), (-9, -9)):
            pts.append(P((cx + sx * math.cos(th) - sy * math.sin(th), cy + sx * math.sin(th) + sy * math.cos(th), 2.3)))
        items.append(dict(t="line", pts=pts, color="#4a86c8", width=2.2, dash=[3, 5]))
    # callouts
    items.append(dict(t="circle", center=P((TP_AXIS[0], TP_AXIS[1], 2.3)), r=ctx.mm(2.25) + 6, color="#7b2d8e", width=4))
    items.append(dict(t="label", text="Trackpoint hole \u00d84.5\nX 87.481  Y 12.793", anchor=P((TP_AXIS[0], TP_AXIS[1] + 2.25, 2.3)),
                      pos=P((90, 63.5, 0)), color="#7b2d8e", size=25))
    items.append(dict(t="label", text="5-way (FW_X 67.0, FW_Y \u221211.0)\nstick aims \u221215.5\u00b0 at the main thumb key\nits leaning wall is part of the plate,\nand one cap clips onto it",
                      anchor=P((64, -13, 2.5)), pos=P((38, -29, 0)), color="#a05a10", size=25, align="center"))
    items.append(dict(t="label", text="nice!nano socket slots", anchors=[P((127.3, 22, 2.3)), P((113, 28, 2.3))], pos=P((127, 56, 0)), color="#333", size=24))
    items.append(dict(t="label", text="nice!view socket slot", anchor=P((114, 7.9, 2.3)), pos=P((131, -30.5, 0)), color="#333", size=24))
    items.append(dict(t="label", text="EC11 hole", anchor=P((111.9, -5.5, 2.3)), pos=P((131, -11, 0)), color="#333", size=24))
    items.append(dict(t="title", text="Left half, top plate (top view, mm). Dotted squares = 18 \u00d7 18 keycap footprints used for clearance checks",
                      pos=(ctx.W / 2, 28), size=27))
    return items


def ann_recess(ctx):
    P = ctx.px
    return [dict(t="label", text="Leaning wall of the 5-way holder, part of the plate", anchor=P((64.6, -12.6, 9.0)), pos=(1050, 960), color="#333", size=30),
            dict(t="label", text="5.6 \u00d7 4.2 hole for the wires", anchor=P((59.0, -8.8, 2.3)), pos=(330, 250), color="#333", size=30)]


def ann_tpcaps(ctx):
    P = ctx.px
    return [dict(t="label", text="Trackpoint cap, 4 cut keycaps", anchor=P((87.5, 12.8, 12.0)), pos=(420, 1040), color="#333", size=30)]


def ann_counterbores(ctx):
    P = ctx.px
    return [dict(t="label", text="Screw holes with 4.2 mm counterbores,\n19 mm apart (trackpoint posts)",
                 anchors=[P((96.98, 12.79, -12.5)), P((77.98, 12.79, -12.5))], pos=(800, 160), color="#111", size=30)]


def ann_section(ctx):
    P = ctx.px
    d = (1.0, 0.0)

    def at(t, z):
        return P((TP_AXIS[0] + t * d[0], TP_AXIS[1] + t * d[1], z))
    return [dict(t="label", text="Trackpoint cap", anchor=P((TP_AXIS[0], TP_AXIS[1], 10.0)), pos=(1230, 130), color="#333", size=30),
            dict(t="label", text="Stem extension\n(sleeve, shaft, pin)", anchor=P((TP_AXIS[0], TP_AXIS[1], 3.0)), pos=(1230, 330), color="#333", size=30),
            dict(t="label", text="Plate, 2.3 mm", anchor=(140, 520), pos=(230, 400), color="#333", size=30),
            dict(t="label", text="Trackpoint module", anchor=at(-5.0, -5.2), pos=(1270, 560), color="#333", size=30),
            dict(t="label", text="Post and counterbored screw hole", anchor=(474, 775), pos=(430, 960), color="#333", size=30)]


def ann_back_edge(ctx):
    P = ctx.px
    z0 = -6.0
    return [
        dict(t="label", text="Reset button", anchor=P(wall_pt(10.4, 0.2, -6.0)), pos=P(wall_pt(3, 12, 16)), color="#333", size=32),
        dict(t="label", text="Power switch", anchor=P(wall_pt(26.8, 0.2, -7.6)), pos=(860, 770), color="#333", size=32),
        dict(t="label", text="USB-C notch", anchor=P(wall_pt(48.1, 0.2, 3.4)), pos=P(wall_pt(54, 12, 18)), color="#333", size=32),
    ]


def pocket_pts(ctx, name):
    """Middle of the four clip pockets of one switch, on the plate's underside."""
    pl = next(o for o in ctx.meta("switch") if o["object"] == name)["placement"]
    th = math.radians(pl["yaw_deg"])
    return [ctx.px((pl["base"][0] + 7.5 * math.cos(th + k * math.pi / 2), pl["base"][1] + 7.5 * math.sin(th + k * math.pi / 2), 0.4)) for k in range(4)]


def ann_underside(ctx):
    a = pocket_pts(ctx, "SW_c0r1")
    return [dict(t="label", text="Switch-clip pockets, four around every key", anchors=a, pos=(ctx.W * 0.7, ctx.H * 0.92), color="#333", size=30)]


def ann_pockets(ctx):
    return [dict(t="label", text="Clip pockets, 5 mm wide. They leave 1.5 mm\nof plate for the switch clips to hook under", anchors=pocket_pts(ctx, "SW_c2r1"),
                 pos=(ctx.W * 0.5, ctx.H * 0.9), color="#333", size=30)]


def ann_pcb_back_edge(ctx):
    P = ctx.px
    return [dict(t="label", text="Reset button, through a 1.6 mm hole", anchor=P((96.7, 53.3, -1.9)), pos=(ctx.W * 0.3, ctx.H * 0.86), color="#333", size=32),
            dict(t="label", text="USB-C notch", anchor=P(wall_pt(48.1, 0.2, 3.4)), pos=P(wall_pt(54, 12, 18)), color="#333", size=32)]


def ann_pcb_switch(ctx):
    return [dict(t="label", text="Power switch on the circuit board,\nthrough a slot in the inner side wall", anchor=ctx.px((124.5, -7.3, -1.9)),
                 pos=(ctx.W * 0.5, ctx.H * 0.86), color="#333", size=32)]


ANN = {"layout": ann_layout, "recess": ann_recess, "tpcaps": ann_tpcaps, "counterbores": ann_counterbores,
       "section": ann_section, "back_edge": ann_back_edge,
       "underside": ann_underside, "pockets": ann_pockets, "pcb_back_edge": ann_pcb_back_edge, "pcb_switch": ann_pcb_switch}


# ================================================================ Blender side
if HAVE_BPY:
    import numpy as np
    import bmesh
    from mathutils import Vector, Matrix
    from bpy_extras.object_utils import world_to_camera_view

    _PLY_CACHE = {}
    _MANIFESTS = {}

    def load_manifest(d):
        if d not in _MANIFESTS:
            _MANIFESTS[d] = json.load(open(os.path.join(d, "manifest.json")))
        return _MANIFESTS[d]

    def read_ply(path):
        if path in _PLY_CACHE:
            return _PLY_CACHE[path]
        raw = open(path, "rb").read()
        hend = raw.index(b"end_header\n") + len(b"end_header\n")
        head = raw[:hend].decode().split("\n")
        nv = int([l for l in head if l.startswith("element vertex")][0].split()[2])
        nf = int([l for l in head if l.startswith("element face")][0].split()[2])
        v = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=hend).reshape(nv, 3).astype(np.float64)
        fdt = np.dtype([("n", "u1"), ("i", "<i4", (3,))])
        f = np.frombuffer(raw, dtype=fdt, count=nf, offset=hend + nv * 12)["i"].astype(np.int64)
        _PLY_CACHE[path] = (v, f)
        return v, f

    def make_mesh(name, v, f):
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        me.loops.add(len(f) * 3)
        me.polygons.add(len(f))
        me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
        me.polygons.foreach_set("loop_start", np.arange(len(f), dtype=np.int32) * 3)
        me.update(calc_edges=True)
        me.validate()
        return me

    # ---------------- materials
    def new_mat(name, color, rough=0.5, metal=0.0, alpha=1.0, spec=0.5, cut=None, emission=None):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        for k in ("Specular IOR Level", "Specular"):
            if k in bsdf.inputs:
                bsdf.inputs[k].default_value = spec
                break
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
            try:
                mat.surface_render_method = "DITHERED"
            except Exception:
                pass
            mat.use_backface_culling = False
            try:
                mat.show_transparent_back = False
            except Exception:
                pass
            try:
                mat.use_transparent_shadow = True
            except Exception:
                pass
        if cut is not None:
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (*cut, 1)
            em.inputs["Strength"].default_value = 1.0
            mix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
            nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
            nt.links.new(em.outputs["Emission"], mix.inputs[2])
            nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        else:
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat

    def material_for(meta, translucent, cut):
        g = meta["group"]
        c = tuple(meta["color"])
        rough, metal, spec = 0.5, 0.0, 0.5
        if g == "plate":
            c = PLATE_C
        elif g == "case":
            c, rough = CASE_C, 0.55
        elif g == "keycap":
            c, rough, spec = KEYCAP_C, 0.4, 0.5
        elif g == "fiveway":
            c, rough = FIVEWAY_C, 0.5
        elif g == "switch":
            rough = 0.45
        else:
            lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
            sat = max(c) - min(c)
            if sat > 0.3 and c[0] > 0.7 and c[1] > 0.55 and c[2] < 0.4:  # gold pins and pads
                metal, rough = 0.85, 0.3
            elif lum > 0.55 and sat < 0.1:                                 # steel and silver
                metal, rough = 0.7, 0.32
        alpha = TRANSLUCENT if g in translucent else 1.0
        key = (g, tuple(round(x, 3) for x in c), alpha, cut is not None)
        if key in material_for.cache:
            return material_for.cache[key]
        m = new_mat("m_%s_%d" % (g, len(material_for.cache)), c, rough, metal, alpha, spec, cut=CUT_C if cut else None)
        material_for.cache[key] = m
        return m
    material_for.cache = {}

    # ---------------- scene
    def reset_scene():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        material_for.cache.clear()
        for me in list(bpy.data.meshes):
            bpy.data.meshes.remove(me)

    def smooth_object(ob, angle=35):
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        try:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
        except Exception:
            bpy.ops.object.shade_smooth()
        ob.select_set(False)
        if angle < 35:  # flat-sided parts: area-weighted normals stop long thin triangles smudging flat faces
            mod = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
            mod.mode = "FACE_AREA"
            mod.weight = 100
            mod.keep_sharp = True

    def bisect_mesh(ob, pt, nrm, keep_sign):
        me = ob.data
        bm = bmesh.new()
        bm.from_mesh(me)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=pt, plane_no=nrm)
        kill = [v for v in bm.verts if (v.co - Vector(pt)).dot(Vector(nrm)) * keep_sign < -1e-5]
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        bm.to_mesh(me)
        bm.free()
        me.update()

    class Ctx:
        pass

    def import_set(srcdir, show, tag="", mirror_x=None, shift=(0, 0, 0)):
        """Import meshes of the groups in `show`. Returns list of records."""
        man = load_manifest(srcdir)
        recs = []
        for m in man["objects"]:
            g = m["group"]
            if g not in show:
                continue
            if g == "other" and not m["visible"]:
                continue
            v, f = read_ply(os.path.join(srcdir, m["file"]))
            v = v.copy()
            if mirror_x is not None:
                v[:, 0] = 2 * mirror_x - v[:, 0]
                f = f[:, ::-1]
            v = v + np.array(shift)
            me = make_mesh(tag + m["name"], v, f)
            ob = bpy.data.objects.new(tag + m["name"], me)
            bpy.context.scene.collection.objects.link(ob)
            recs.append(dict(ob=ob, meta=m, v=v))
        return recs

    def pts_of(recs, groups):
        a = [r["v"] for r in recs if r["meta"]["group"] in groups]
        return np.concatenate(a) if a else np.zeros((1, 3))

    def cam_frame(az, el, roll=0.0):
        a, e = math.radians(az), math.radians(el)
        d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])  # target -> camera
        f = -d
        up = np.array([0, 0, 1.0]) if abs(f[2]) < 0.999 else np.array([0, 1.0, 0])
        r = np.cross(f, up); r /= np.linalg.norm(r)
        u = np.cross(r, f)
        return d, f, r, u

    def render_one(name, spec, args, dirs):
        W = args.width
        H = int(round(W * spec["size"][1] / spec["size"][0]))
        reset_scene()
        sc = bpy.context.scene
        sc.render.engine = "BLENDER_EEVEE_NEXT"
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.resolution_percentage = 100
        sc.render.image_settings.file_format = "PNG"
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        ee = sc.eevee
        ee.taa_render_samples = max(args.samples, 192) if spec.get("translucent") else args.samples
        ee.use_shadows = True
        try:
            ee.use_raytracing = True
            ee.ray_tracing_options.resolution_scale = "1"
        except Exception:
            pass
        try:
            ee.shadow_ray_count = 3
            ee.shadow_step_count = 8
        except Exception:
            pass
        try:
            sc.eevee.fast_gi_method = "GLOBAL_ILLUMINATION"
        except Exception:
            pass

        # ---- geometry
        recs = import_set(dirs[spec["src"]], spec["show"])
        for r in [r for r in recs if r["meta"]["object"] in spec.get("hide", ())]:
            bpy.data.objects.remove(r["ob"])
            recs.remove(r)
        if spec.get("board_drop"):
            for r in recs:
                if r["meta"]["object"].startswith("PCB_"):
                    r["ob"].data.transform(Matrix.Translation((0, 0, -spec["board_drop"])))
        halves_x = None
        if spec.get("halves"):
            xs = pts_of(recs, {"case"})[:, 0]
            gap = 25.0
            mx = xs.max() + gap / 2
            rkey = "pcb_right" if spec["src"] == "pcb" else "right"
            if dirs.get(rkey):
                rrecs = import_set(dirs[rkey], spec["show"], tag="R_")
                # move the right model so its inner edge (smallest x if it is a mirror about x=0) faces the left half
                rx = pts_of(rrecs, {"case"})[:, 0]
                dx = xs.max() + gap - rx.min()
                for r in rrecs:
                    r["v"] = r["v"] + np.array([dx, 0, 0])
                    r["ob"].location = (dx, 0, 0)
            else:
                rrecs = import_set(dirs[spec["src"]], spec["show"], tag="R_", mirror_x=mx)
            recs += rrecs
        for r in recs:
            m = r["meta"]
            cut = None
            ob = r["ob"]
            r["_mats"] = None
        # ---- section
        sec = spec.get("section")
        cut_normal = None
        if sec:
            th = math.radians(sec["angle"])
            nrm = (math.cos(th), math.sin(th), 0.0)  # plane normal
            pt = (sec["through"][0], sec["through"][1], 0.0)
            keep = -1.0  # keep the side opposite the camera
            cut_normal = np.array(nrm)
            for r in recs:
                if r["meta"]["group"] in SECTIONED:
                    bisect_mesh(r["ob"], pt, nrm, keep)
                    r["v"] = np.array([list(v.co) for v in r["ob"].data.vertices]) if len(r["ob"].data.vertices) else r["v"]
        translucent = spec.get("translucent", set())
        for r in recs:
            m = r["meta"]
            ob = r["ob"]
            cutflag = bool(sec) and m["group"] in SECTIONED
            ob.data.materials.append(material_for(m, translucent, cutflag))
            if m["group"] in SMOOTH_GROUPS:
                smooth_object(ob, 30 if m["group"] != "keycap" else 40)
            else:  # the PLY importer can leave faces smooth, which smudges flat walls
                ob.data.shade_flat()
            if m["group"] in translucent:
                ob.visible_shadow = True

        # ---- camera
        cd = spec["cam"]
        az = cd["az"]
        if az == "section":
            nrm = cut_normal
            az = math.degrees(math.atan2(nrm[0], -nrm[1]))  # camera on the +normal side
            # cut away the +normal half, so the camera sits on the +normal side looking at the kept half
        elif az == "wall":
            c, s = math.cos(WALL_ANG), math.sin(WALL_ANG)
            n = (-s, c)  # outward
            az = math.degrees(math.atan2(n[0], -n[1]))
        d, f, rr, uu = cam_frame(az, cd["el"])
        fit = cd["fit"]
        if isinstance(fit, tuple):
            ctr = np.array(fit[1], dtype=float)
            pts = np.array([ctr + sgn * fit[2] * a for a in (rr, uu, np.array([0, 0, 1.0])) for sgn in (-1, 1)]
                           + [ctr + fit[2] * (rr * i + uu * j) for i in (-1, 1) for j in (-1, 1)])
            # make the frame 3:2 friendly: widen horizontally by the aspect ratio
            asp = W / H
            pts = np.array([ctr + rr * fit[2] * asp * i + uu * fit[2] * j for i in (-1, 1) for j in (-1, 1)])
        else:
            pts = pts_of([r for r in recs if not r["meta"]["name"].startswith("R_")] if False else recs, fit)
        cam_data = bpy.data.cameras.new("cam")
        cam = bpy.data.objects.new("cam", cam_data)
        sc.collection.objects.link(cam)
        sc.camera = cam
        cam_data.sensor_fit = "HORIZONTAL"
        cam_data.sensor_width = 36
        cam_data.clip_start, cam_data.clip_end = 1, 5000
        marg = cd.get("margin", 0.05)
        pad = cd.get("pad_px", (0, 0, 0, 0))
        asp = W / H
        xr, yr = pts @ rr, pts @ uu
        if cd["kind"] == "ortho":
            cam_data.type = "ORTHO"
            wmm = xr.max() - xr.min()
            hmm = yr.max() - yr.min()
            l, t, r_, b = pad
            scale = max(wmm * (1 + 2 * marg) / (W - l - r_), hmm * (1 + 2 * marg) / (H - t - b))  # mm per px
            cam_data.ortho_scale = scale * W
            cx = (xr.max() + xr.min()) / 2 - (l - r_) / 2 * scale
            cy = (yr.max() + yr.min()) / 2 + (t - b) / 2 * scale
            ctr3 = rr * cx + uu * cy + f * float(np.mean(pts @ f))
            cam.location = Vector(tuple(ctr3 + d * 1500))
        else:
            cam_data.type = "PERSP"
            cam_data.lens = cd["lens"]
            k = 2 * cd["lens"] / 36.0
            c3 = pts.mean(axis=0)

            def extents(dist):
                cp = c3 + d * dist
                rel = pts - cp
                zv = rel @ f
                u_ = (rel @ rr) / zv * k
                v_ = (rel @ uu) / zv * k
                return u_.min(), u_.max(), v_.min(), v_.max()

            lo, hi = 20.0, 6000.0
            for _ in range(60):
                mid = (lo + hi) / 2
                u0, u1, v0, v1 = extents(mid)
                if (u1 - u0) <= 2 * (1 - marg) and (v1 - v0) <= 2 / asp * (1 - marg):
                    hi = mid
                else:
                    lo = mid
            dist = hi
            u0, u1, v0, v1 = extents(dist)
            cam.location = Vector(tuple(c3 + d * dist))
            cam_data.shift_x = (u0 + u1) / 2 / 2
            cam_data.shift_y = (v0 + v1) / 2 / 2
        M = np.array([rr, uu, -f]).T
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = Matrix(M.tolist()).to_quaternion()

        # ---- ground, world, lights
        zmin = min(r["v"][:, 2].min() for r in recs)
        gz = spec.get("ground")
        if gz == "auto":
            gz = zmin - 0.02
        if gz is not None:
            if gz > zmin - 0.001 and spec.get("ground") != "auto":
                gz = gz
            bpy.ops.mesh.primitive_plane_add(size=6000, location=(60, 15, gz))
            gp = bpy.context.active_object
            gp.data.materials.append(new_mat("ground", BG, rough=1.0, spec=0.0))
        world = bpy.data.worlds.new("w")
        sc.world = world
        world.use_nodes = True
        bgn = world.node_tree.nodes["Background"]
        bgn.inputs["Color"].default_value = (*BG, 1)
        lw, ls_ = spec.get("light", (0.68, 0.70))
        bgn.inputs["Strength"].default_value = lw
        if spec.get("light_below"):  # keep the backdrop as light as in the other pictures, so the plate stands out
            nt = world.node_tree
            seen = nt.nodes.new("ShaderNodeBackground")
            seen.inputs["Color"].default_value = (*BG, 1)
            mix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(nt.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"], mix.inputs[0])
            nt.links.new(bgn.outputs[0], mix.inputs[1])
            nt.links.new(seen.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs["Surface"])
        # sun from the upper left of the camera view
        la = math.radians(az if isinstance(az, (int, float)) else 0) + math.radians(-45)
        le = math.radians(72 if cd["el"] in (90, -90) else 55)
        ldir = Vector((math.sin(la) * math.cos(le), -math.cos(la) * math.cos(le), math.sin(le)))
        if spec.get("light_below"):  # light the underside, this many degrees below the horizon
            le = math.radians(spec["light_below"])
            ldir = Vector((math.sin(la) * math.cos(le), -math.cos(la) * math.cos(le), -math.sin(le)))
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sc.collection.objects.link(sun)
        sun.data.energy = ls_
        sun.data.angle = math.radians(6)
        sun.rotation_euler = (-ldir).to_track_quat("-Z", "Y").to_euler()
        fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
        sc.collection.objects.link(fill)
        fill.data.energy = 0.0
        fill.data.angle = math.radians(25)
        fill.data.use_shadow = False
        fl = Vector((-ldir.x, -ldir.y, 0.6)).normalized()
        fill.rotation_euler = (-fl).to_track_quat("-Z", "Y").to_euler()

        # ---- render
        out_dir = args.out
        os.makedirs(out_dir, exist_ok=True)
        raw = os.path.join(out_dir, "_raw_" + name)
        sc.render.filepath = raw
        bpy.ops.render.render(write_still=True)

        # ---- annotations (pixel positions need the camera)
        class C:
            pass
        c_ = C()
        c_.W, c_.H = W, H
        bpy.context.view_layer.update()

        def px(p):
            co = world_to_camera_view(sc, cam, Vector(p))
            return [co.x * W, (1 - co.y) * H]
        c_.px = px
        c_.mm = lambda mmv: abs(px((mmv, 0, 0))[0] - px((0, 0, 0))[0]) if cd["kind"] == "ortho" else 10
        c_.meta = lambda grp: [m for m in load_manifest(dirs[spec["src"]])["objects"] if m["group"] == grp]
        items = []
        an = spec.get("ann")
        if an:
            items = ANN[an](c_)
        final = os.path.join(out_dir, name)
        jf = os.path.join(out_dir, "_ann_" + name + ".json")
        json.dump(dict(raw=raw, out=final, items=items, W=W, H=H), open(jf, "w"))
        return jf


def main_blender():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--left", required=True)
    ap.add_argument("--bezel")
    ap.add_argument("--right")
    ap.add_argument("--pcb")
    ap.add_argument("--pcb-right")
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--pil-python", default=FC_PY)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    if a.list:
        print("\n".join(IMAGES))
        return
    dirs = {"left": a.left, "bezel": a.bezel or a.left, "right": a.right, "pcb": a.pcb, "pcb_right": a.pcb_right}
    only = [s if s.endswith(".png") else s + ".png" for s in a.only.split(",") if s]
    jobs = []
    for name, spec in IMAGES.items():
        if only and name not in only:
            continue
        if not dirs[spec["src"]]:
            print("SKIP", name, "(no --%s folder)" % spec["src"])
            continue
        print("RENDER", name, flush=True)
        jobs.append(render_one(name, spec, a, dirs))
    for jf in jobs:
        r = subprocess.run([a.pil_python, "-I", HERE, "--annotate", jf], capture_output=True, text=True)
        print("ANNOTATE", os.path.basename(jf), r.returncode, r.stdout.strip(), r.stderr.strip()[-300:])
        if r.returncode != 0:
            d = json.load(open(jf))
            import shutil
            shutil.copyfile(d["raw"], d["out"])
        os.remove(jf)


# ================================================================ Pillow side (plain Python)
def annotate(jf):
    from PIL import Image, ImageDraw, ImageFont
    d = json.load(open(jf))
    img = Image.open(d["raw"]).convert("RGB")
    W, H = img.size
    S = 2
    ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    def font(sz, bold=False):
        for p in (("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"), "C:/Windows/Fonts/arial.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
            try:
                return ImageFont.truetype(p, int(sz * S))
            except Exception:
                pass
        return ImageFont.load_default()

    def sc(p):
        return (p[0] * S, p[1] * S)

    def dashed(a, b, color, width, dash):
        import math as m
        ax, ay = a; bx, by = b
        L = m.hypot(bx - ax, by - ay)
        if L == 0:
            return
        ux, uy = (bx - ax) / L, (by - ay) / L
        on, off = dash[0] * S, dash[1] * S
        pos = 0
        while pos < L:
            e = min(pos + on, L)
            dr.line([(ax + ux * pos, ay + uy * pos), (ax + ux * e, ay + uy * e)], fill=color, width=int(width * S))
            pos += on + off

    for it in d["items"]:
        t = it["t"]
        if t == "line":
            pts = [sc(p) for p in it["pts"]]
            if it.get("dash"):
                for a, b in zip(pts[:-1], pts[1:]):
                    dashed(a, b, it["color"], it["width"], it["dash"])
            else:
                dr.line(pts, fill=it["color"], width=int(it["width"] * S))
        elif t == "circle":
            cx, cy = sc(it["center"]); r = it["r"] * S
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=it["color"], width=int(it["width"] * S))
        elif t in ("text", "title"):
            f = font(it["size"], bold=False)
            dr.text(sc(it["pos"]), it["text"], font=f, fill=it.get("color", "#222"), anchor="mm")
        elif t == "label":
            f = font(it["size"])
            txt = it["text"]
            bb = dr.multiline_textbbox((0, 0), txt, font=f, spacing=int(4 * S), align=it.get("align", "left"))
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            pad = 10 * S
            cx, cy = sc(it["pos"])
            x0, y0, x1, y1 = cx - tw / 2 - pad, cy - th / 2 - pad, cx + tw / 2 + pad, cy + th / 2 + pad
            for anc in it.get("anchors") or [it["anchor"]]:
                ax, ay = sc(anc)
                # leader from the box point nearest the anchor
                px_, py_ = min(max(ax, x0), x1), min(max(ay, y0), y1)
                dr.line([(px_, py_), (ax, ay)], fill=it["color"], width=int(2.2 * S))
                r = 5 * S
                dr.ellipse([ax - r, ay - r, ax + r, ay + r], fill=it["color"])
            dr.rounded_rectangle([x0, y0, x1, y1], radius=6 * S, fill=it.get("fill", (255, 255, 255, 235)), outline=it["color"], width=int(2 * S))
            dr.multiline_text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), txt, font=f, fill=it.get("tcolor", it["color"]), spacing=int(4 * S), align=it.get("align", "left"))
    ov = ov.resize((W, H), Image.LANCZOS)
    base = img.convert("RGBA")
    base.alpha_composite(ov)
    base.convert("RGB").save(d["out"])
    os.remove(d["raw"])
    print("ok", d["out"])


if __name__ == "__main__":
    if "--annotate" in sys.argv:
        annotate(sys.argv[sys.argv.index("--annotate") + 1])
    elif HAVE_BPY:
        main_blender()
    else:
        print(__doc__)
