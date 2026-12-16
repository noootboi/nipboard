"""Step 2: cut the trackpoint corner out of the four keycaps, by mesh boolean, and check it.

Run with Blender 4.4:
  blender -b -P cut_trackpoint_keycaps.py -- <mesh_dir> <stl_out_dir> <world_out_dir>
<mesh_dir> holds raw_<K>.npz and info.json from export_keycap_meshes.py (FreeCAD, run first).

Why a mesh boolean: the source STEP caps have self-intersecting surfaces, so B-rep booleans give
wrong volumes.  Blender's exact solver cuts the tessellated caps with a vertical cylinder of
radius 4.75 on the stick axis.  The cylinder is a 256-gon whose flats (inradius) are at 4.75.

Outputs
  <stl_out_dir>/nipboard_{F,G,V,B}.stl  left cuts, print orientation
  <stl_out_dir>/nipboard_{J,H,M,N}.stl  mirrors (right hand): J=F, H=G, M=V, N=B
  <world_out_dir>/world_{F,G,V,B}.stl   left cuts at their model position (world frame)
  <mesh_dir>/report.json                numbers for every check
Print orientation: rotate 180 deg about local x (stem up, top face down), then shift z so the
lowest point is z=0.  Local origin = key centre (x,y); z=0 at the highest point of the cap top.
"""
import sys, os, json, math
import numpy as np
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
MESH, STL, WORLD = argv[:3]
os.makedirs(STL, exist_ok=True); os.makedirs(WORLD, exist_ok=True)
R_CUT, NSEG = 4.75, 256
R_POLY = R_CUT / math.cos(math.pi / NSEG)     # circumradius so the flats sit at 4.75
info = json.load(open(os.path.join(MESH, "info.json")))
KEYS = "FGVB"
MIRROR = {"F": "J", "G": "H", "V": "M", "B": "N"}


# ---------- mesh helpers ----------
def weld(V, F, tol=1e-6):
    k = np.round(V / tol).astype(np.int64)
    _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    F = inv.ravel()[F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    used = np.unique(F)
    remap = -np.ones(len(idx), dtype=np.int64); remap[used] = np.arange(len(used))
    return V[idx][used], remap[F]

def drop_membranes(V, F):
    """Remove zero-volume membranes: pairs of coincident triangles with opposite orientation.
    The exact solver leaves them where the source surface folds back on itself (at the rim, z=1.3)."""
    key = np.sort(F, axis=1)
    _, inv, c = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel(); dup = c[inv] > 1
    return V, F[~dup]

def volume(V, F):
    t = V[F]
    return float(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6)

def topo(V, F):
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    _, c = np.unique(np.sort(e, axis=1), axis=0, return_counts=True)
    d = e[:, 0].astype(np.int64) * len(V) + e[:, 1]
    _, cd = np.unique(d, return_counts=True)
    p = list(range(len(V)))
    def f(x):
        while p[x] != x:
            p[x] = p[p[x]]; x = p[x]
        return x
    for a, b, cc in F:
        for u, v in ((a, b), (b, cc)):
            ru, rv = f(u), f(v)
            if ru != rv: p[ru] = rv
    comps = len({f(i) for i in np.unique(F).tolist()})
    return dict(tris=len(F), open_edges=int((c == 1).sum()), nonmanifold_edges=int((c > 2).sum()),
                dup_directed_edges=int((cd > 1).sum()), components=comps, volume=volume(V, F))

def bvh(V, F):
    return BVHTree.FromPolygons([Vector(p) for p in V.tolist()], [tuple(f) for f in F.tolist()], epsilon=0.0)

def self_hits(V, F):
    t = bvh(V, F); n = 0; zs = []
    for a, b in t.overlap(t):
        if a < b and not (set(F[a].tolist()) & set(F[b].tolist())):
            n += 1; zs.append(V[F[a]].mean(0))
    return n, (np.array(zs) if zs else np.zeros((0, 3)))

def to_bpy(V, F, name):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F.tolist()); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    return ob

def from_bpy(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    V = np.array([v.co[:] for v in me.vertices], dtype=float)
    me.calc_loop_triangles()
    F = np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.int64)
    ob.evaluated_get(dg).to_mesh_clear()
    V, F = weld(V, F)
    return drop_membranes(V, F)

def boolean(V, F, cutter, use_self, op='DIFFERENCE'):
    a = to_bpy(V, F, "A")
    m = a.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.solver = 'EXACT'
    m.object = cutter; m.use_self = use_self
    m.use_hole_tolerant = False
    bpy.context.view_layer.update()
    out = from_bpy(a)
    bpy.data.objects.remove(a)
    return out

def make_cutter(ax, z0, z1):
    me = bpy.data.meshes.new("cyl")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=NSEG, radius1=R_POLY, radius2=R_POLY, depth=z1 - z0)
    for v in bm.verts:
        v.co.x += ax[0]; v.co.y += ax[1]; v.co.z += (z0 + z1) / 2
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("cyl", me); bpy.context.collection.objects.link(ob)
    return ob

def far_cutter(c):      # tiny cube far from the part: forces a clean re-solve (repair pass)
    me = bpy.data.meshes.new("far"); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.1)
    for v in bm.verts: v.co += Vector(c)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("far", me); bpy.context.collection.objects.link(ob)
    return ob

def zhits(t, x, y, z0, z1):
    hs = []; o = Vector((x, y, z0)); d = Vector((0, 0, 1))
    while True:
        loc, n, i, dist = t.ray_cast(o, d, z1 - o.z + 1e-6)
        if loc is None: break
        if not hs or loc.z - hs[-1] > 1e-7: hs.append(loc.z)
        o = Vector((x, y, loc.z + 1e-6))
    return hs

def solid_len(hs):
    return sum(hs[i + 1] - hs[i] for i in range(0, len(hs) - 1, 2))

def overlap_volume(t, ax, z0, z1, h=0.03, r=R_CUT, cap=9.05):
    """Independent: integral of the solid length along z over the cylinder footprint (ray casting)."""
    tot = 0.0; nbad = 0
    xs = np.arange(ax[0] - r, ax[0] + r, h) + h / 2
    ys = np.arange(ax[1] - r, ax[1] + r, h) + h / 2
    for x in xs:
        for y in ys:
            if (x - ax[0]) ** 2 + (y - ax[1]) ** 2 > r * r or abs(x) > cap or abs(y) > cap: continue
            hs = zhits(t, x, y, z0, z1)
            if len(hs) % 2: nbad += 1; hs = hs[:-1]
            tot += solid_len(hs) * h * h
    return tot, nbad

def seg_min_dist(V, F, ax):
    """min xy distance from the axis to every edge segment (point to segment)."""
    e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1), axis=0)
    a = V[e[:, 0], :2] - ax; b = V[e[:, 1], :2] - ax
    d = b - a; L = (d * d).sum(1)
    tt = np.where(L > 0, np.clip(-(a * d).sum(1) / np.where(L > 0, L, 1), 0, 1), 0)
    p = a + d * tt[:, None]
    return float(np.hypot(p[:, 0], p[:, 1]).min())

def write_stl(path, V, F):
    t = V[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(n, axis=1); n = n / np.where(ln > 0, ln, 1)[:, None]
    dt = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    arr = np.zeros(len(F), dtype=dt); arr['n'] = n; arr['v'] = t
    with open(path, 'wb') as f:
        f.write(b'nipboard keycap, modified KLP Lame (CC BY-SA 4.0)'.ljust(80, b' '))
        f.write(np.uint32(len(F)).tobytes()); f.write(arr.tobytes())

def deviation(V1, F1, V2, F2, nsample=6000, seed=0):
    """vertex-to-surface distances both ways (mm): mean, p99, max"""
    out = {}
    rng = np.random.default_rng(seed)
    for nm, (Va, Vb, Fb) in {"a_to_b": (V1, V2, F2), "b_to_a": (V2, V1, F1)}.items():
        t = bvh(Vb, Fb)
        idx = rng.choice(len(Va), min(nsample, len(Va)), replace=False)
        d = np.array([ (t.find_nearest(Vector(Va[i].tolist()))[3] or 0.0) for i in idx])
        out[nm] = dict(mean=float(d.mean()), p99=float(np.percentile(d, 99)), max=float(d.max()))
    return out

def inside_parity(t, p, zmax):
    hs = zhits(t, p[0], p[1], p[2] - 1e-9, zmax)
    return len(hs)

# ---------- main ----------
def place(V, M):
    return V @ M[:3, :3].T + M[:3, 3]

def print_orient(V, F, mirror=False):
    """local -> print: optional mirror x, then rotate 180 deg about x (y->-y, z->-z), lowest point to z=0"""
    V = V.copy(); F = F.copy()
    if mirror:
        V[:, 0] *= -1; F = F[:, ::-1]
    V[:, 1] *= -1; V[:, 2] *= -1
    F = F[:, ::-1] if False else F      # a proper rotation keeps the winding
    V[:, 2] -= V[:, 2].min()
    return V, F

def keyset(V, tol=1e-4):
    return {tuple(r) for r in np.round(V / tol).astype(np.int64).tolist()}

rep = {"params": dict(radius=R_CUT, segments=NSEG, circumradius=R_POLY, flat_inradius=R_CUT)}
for k in KEYS:
    z = np.load(os.path.join(MESH, "raw_%s.npz" % k))
    V0, F0 = weld(z["V"], z["F"]); ax = np.array(info[k]["axis"]); M = np.array(info[k]["placement"]).reshape(4, 4)
    r = {"axis_local": ax.tolist(), "world_z_in_local": info[k]["world_z_in_local"], "yaw_deg": info[k]["yaw_deg"],
         "brep_volume": info[k]["brep_volume"], "raw_topology": topo(V0, F0)}
    n, pts = self_hits(V0, F0)
    r["raw_self_intersecting_tri_pairs"] = n
    if n:
        r["raw_self_int_z_range"] = [float(pts[:, 2].min()), float(pts[:, 2].max())]
        r["raw_self_int_min_dist_to_axis"] = float(np.hypot(*(pts[:, :2] - ax).T).min())
    zlo, zhi = float(V0[:, 2].min()) - 1, float(V0[:, 2].max()) + 1
    # lateral symmetry of the source cap (x -> -x) vs itself
    Vm = V0.copy(); Vm[:, 0] *= -1
    r["mirror_symmetry_dev_mm"] = deviation(V0, F0, Vm, F0[:, ::-1], 4000)
    # repair: exact re-solve with self-intersection handling, then drop zero-volume membranes
    Vr, Fr = boolean(V0, F0, far_cutter((200, 200, 200)), True)
    r["repaired_topology"] = topo(Vr, Fr)
    r["repaired_self_intersecting_tri_pairs"] = self_hits(Vr, Fr)[0]
    r["repair_deviation_mm"] = deviation(V0, F0, Vr, Fr, 8000)
    r["repair_volume_change"] = r["repaired_topology"]["volume"] - r["raw_topology"]["volume"]
    cut = make_cutter(ax, zlo, zhi)
    VA, FA = boolean(V0, F0, cut, True)         # cut on the raw mesh, self-intersection solver
    V1, F1 = boolean(Vr, Fr, cut, False)        # cut on the repaired mesh (kept)
    r["cutA_raw_use_self_topology"] = topo(VA, FA)
    r["cutA_vs_kept_deviation_mm"] = deviation(VA, FA, V1, F1, 3000)
    T = topo(V1, F1); r["result_topology"] = T
    # distance checks
    d = np.hypot(*(V1[:, :2] - ax).T); r["min_vertex_dist_to_axis"] = float(d.min())
    r["min_edge_dist_to_axis"] = seg_min_dist(V1, F1, ax)
    r["bbox_raw"] = [V0.min(0).tolist(), V0.max(0).tolist()]; r["bbox_result"] = [V1.min(0).tolist(), V1.max(0).tolist()]
    # untouched geometry: raw vertices outside the cutter are all kept, kept vertices off the cut face were in raw
    k0, k1 = keyset(V0), keyset(V1)
    out0 = V0[d_ := np.hypot(*(V0[:, :2] - ax).T) > R_POLY + 0.01]
    r["raw_verts_outside_cutter"] = len(out0)
    r["raw_verts_outside_cutter_missing_in_result"] = sum(1 for q in keyset(out0) if q not in k1)
    far = V1[np.hypot(*(V1[:, :2] - ax).T) > R_POLY + 0.01]
    r["result_verts_off_cut_not_in_raw"] = sum(1 for q in keyset(far) if q not in k0 and q not in keyset(Vr))
    stem = lambda V: V[(np.abs(V[:, 0]) < 4.0) & (np.abs(V[:, 1]) < 4.0) & (V[:, 2] < 3.2)]
    r["stem_verts_raw_vs_result"] = [len(stem(V0)), len(stem(V1)), len(keyset(stem(V0)) - k1)]
    # volume removed: boolean vs independent ray integral on the raw mesh
    t0 = bvh(V0, F0); t1 = bvh(V1, F1)
    ov, bad = overlap_volume(t0, ax, zlo, zhi)
    ov1, bad1 = overlap_volume(t1, ax, zlo, zhi, h=0.06, r=R_CUT - 0.02)
    r["removed_volume_boolean"] = volume(V0, F0) - T["volume"]
    r["removed_volume_independent_raycast"] = ov; r["raycast_odd_hit_rays"] = bad
    r["material_left_inside_r4.73_raycast"] = ov1
    r["removed_volume_repaired_mesh"] = r["repaired_topology"]["volume"] - T["volume"]
    # wall opening on the cut face, sampled just outside the cut surface
    rim_z = float(V0[np.maximum(np.abs(V0[:, 0]), np.abs(V0[:, 1])) > 8.5][:, 2].min())
    tq = V0[F0]; nq = np.cross(tq[:, 1] - tq[:, 0], tq[:, 2] - tq[:, 0]); aq = np.linalg.norm(nq, axis=1)
    dn = (nq[:, 2] < -0.99 * aq) & (tq[:, :, 2].mean(1) > rim_z + 0.3)
    zb = np.round(tq[dn][:, :, 2].mean(1) / 0.05).astype(int)
    ceil_z = float(np.bincount(zb, weights=aq[dn] / 2).argmax() * 0.05)   # cavity ceiling = biggest down-facing plane
    th0 = math.atan2(-ax[1], -ax[0])           # direction from the axis to the cap centre
    rs = R_CUT + 0.006; dth = math.radians(0.3); dz = 0.04
    ths = th0 + np.arange(-math.pi / 2, math.pi / 2, dth)
    zs = np.arange(rim_z, ceil_z + 0.6, dz) + dz / 2
    area = 0.0; colmax = np.zeros(len(ths)); mid = (rim_z + ceil_z) / 2
    mat_mid = []
    for ia, th in enumerate(ths):
        x = ax[0] + rs * math.cos(th); y = ax[1] + rs * math.sin(th)
        if abs(x) > 9.0 or abs(y) > 9.0: continue
        hs = zhits(t1, x, y, rim_z - 0.2, zhi)
        # in cavity at z: air with material above (even count of hits above z, at least one)
        for zz in zs:
            above = [h for h in hs if h > zz]
            if len(above) > 0 and len(above) % 2 == 0:
                area += rs * dth * dz; colmax[ia] += dz
        a_mid = [h for h in hs if h > mid]
        mat_mid.append((th, len(a_mid) % 2 == 1))
    open_cols = colmax > 0.5 * (ceil_z - rim_z)
    r["rim_z"] = rim_z; r["cavity_ceiling_z"] = ceil_z
    r["opening_area_mm2"] = area
    r["opening_arc_len_mm"] = float(open_cols.sum() * rs * dth)
    r["opening_height_max_mm"] = float(colmax.max())
    runs = []; cur = 0.0
    for th, m in mat_mid:
        if m: cur += rs * dth
        elif cur > 0: runs.append(cur); cur = 0.0
    if cur > 0: runs.append(cur)
    r["cut_face_wall_strip_arc_lengths_mm_at_mid_cavity"] = [round(x, 3) for x in runs]
    # wall thickness near the cut (ray along inward normal from wall faces within 9 mm of the axis)
    tr = V1[F1]; nn = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); ar = np.linalg.norm(nn, axis=1); nn /= (ar[:, None] + 1e-30)
    cc = tr.mean(1); dc = np.hypot(*(cc[:, :2] - ax).T)
    sel = np.where((dc > R_CUT + 0.05) & (dc < 8) & (np.abs(nn[:, 2]) < 0.5) & (cc[:, 2] > rim_z + 0.05) & (cc[:, 2] < ceil_z - 0.05) & (ar > 1e-4))[0]
    th_ = []
    for i in sel:
        o = Vector(cc[i] - nn[i] * 1e-4); dv = Vector(-nn[i])
        loc, _, _, dist = t1.ray_cast(o, dv, 5.0)
        if loc is not None and math.hypot(loc.x - ax[0], loc.y - ax[1]) > R_CUT + 0.01: th_.append(dist)
    th_ = np.array(th_)
    r["wall_thickness_near_cut_mm"] = dict(n=len(th_), min=float(th_.min()), p5=float(np.percentile(th_, 5)), median=float(np.median(th_)))
    sel = np.where((dc > 11) & (np.abs(nn[:, 2]) < 0.5) & (cc[:, 2] > rim_z + 0.05) & (cc[:, 2] < ceil_z - 0.05) & (ar > 1e-4))[0]
    th_ = []
    for i in np.random.default_rng(1).permutation(sel)[:3000]:
        o = Vector(cc[i] - nn[i] * 1e-4); loc, _, _, dist = t1.ray_cast(o, Vector(-nn[i]), 5.0)
        if loc is not None: th_.append(dist)
    th_ = np.array(th_); r["wall_thickness_far_from_cut_mm"] = dict(n=len(th_), min=float(th_.min()), median=float(np.median(th_)))
    rep[k] = r
    # ---- exports
    Vp, Fp = print_orient(V1, F1)
    write_stl(os.path.join(STL, "nipboard_%s.stl" % k), Vp, Fp)
    Vq, Fq = print_orient(V1, F1, mirror=True)
    write_stl(os.path.join(STL, "nipboard_%s.stl" % MIRROR[k]), Vq, Fq)
    r["print_z_height"] = float(Vp[:, 2].max())
    r["export_checks"] = {k: topo(*weld(*print_orient(V1, F1, False))), MIRROR[k]: topo(*weld(*print_orient(V1, F1, True)))}
    write_stl(os.path.join(WORLD, "world_%s.stl" % k), place(V1, M), F1)
    write_stl(os.path.join(WORLD, "world_uncut_%s.stl" % k), place(Vr, M), Fr)
    print(k, "done", flush=True)
json.dump(rep, open(os.path.join(MESH, "report.json"), "w"), indent=1)
print("report saved")
