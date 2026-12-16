"""Check STL files for printing: size, watertight, normals, shells, flat contact.

Run with FreeCAD's Python (it has numpy):
  "C:/Program Files/FreeCAD 26.3/bin/python.exe" cad/scripts/check_stl.py [files...]
With no files, checks every stl/*.stl in the repo.
Reads binary and ASCII STL. Vertices are merged at 1e-4 mm before the topology checks.
"""
import glob
import os
import struct
import sys

import numpy as np

MERGE = 1e-4      # mm, vertex merge tolerance
FLAT_TOL = 1e-3   # mm, triangles this close to the lowest z count as contact


def read_stl(path):
    with open(path, "rb") as f:
        data = f.read()
    is_ascii = data[:5] == b"solid" and b"facet" in data[:1000]
    if is_ascii:
        verts = []
        for line in data.decode("ascii", "replace").splitlines():
            parts = line.split()
            if len(parts) == 4 and parts[0] == "vertex":
                verts.append([float(p) for p in parts[1:]])
        tris = np.array(verts, dtype=float).reshape(-1, 3, 3)
    else:
        n = struct.unpack("<I", data[80:84])[0]
        dt = np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])
        rec = np.frombuffer(data, dtype=dt, count=n, offset=84)
        tris = rec["v"].astype(float).reshape(-1, 3, 3)
    return tris


def merged(tris):
    flat = tris.reshape(-1, 3)
    keys = np.round(flat / MERGE).astype(np.int64)
    uniq, inv = np.unique(keys, axis=0, return_inverse=True)
    idx = inv.reshape(-1, 3)
    return idx, len(uniq)


def shells(idx, nverts):
    parent = np.arange(nverts)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in idx:
        for x, y in ((a, b), (b, c)):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[rx] = ry
    roots = {find(t[0]) for t in idx}
    return len(roots)


def check(path):
    tris = read_stl(path)
    n = len(tris)
    bmin = tris.reshape(-1, 3).min(axis=0)
    bmax = tris.reshape(-1, 3).max(axis=0)
    size = bmax - bmin

    # Signed volume (divergence theorem); positive when normals point out.
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    volume = float(np.einsum("ij,ij->i", v0, np.cross(v1, v2)).sum() / 6.0)

    idx, nverts = merged(tris)
    directed = {}
    for a, b, c in idx:
        if a == b or b == c or a == c:
            continue  # sliver that collapsed when its corners were merged
        for x, y in ((a, b), (b, c), (c, a)):
            directed[(x, y)] = directed.get((x, y), 0) + 1
    undirected = {}
    for (x, y), k in directed.items():
        key = (min(x, y), max(x, y))
        undirected[key] = undirected.get(key, 0) + k
    bad_edges = sum(1 for k in undirected.values() if k != 2)
    watertight = bad_edges == 0
    # Consistent normals: every directed edge has its reverse, once each.
    reversed_ok = all(directed.get((y, x), 0) == k and k == 1 for (x, y), k in directed.items())
    normals_ok = reversed_ok and volume > 0
    nshell = shells(idx, nverts)

    zmin = bmin[2]
    flat = np.all(np.abs(tris[:, :, 2] - zmin) < FLAT_TOL, axis=1)
    cross = np.cross(v1 - v0, v2 - v0)
    area = 0.5 * np.linalg.norm(cross, axis=1)
    contact = float(area[flat].sum())

    return {
        "file": os.path.basename(path),
        "tris": n,
        "bbox": f"{size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f}",
        "min": f"{bmin[0]:.2f},{bmin[1]:.2f},{bmin[2]:.2f}",
        "volume_cm3": volume / 1000.0,
        "watertight": "yes" if watertight else f"no ({bad_edges} bad edges)",
        "normals": "ok" if normals_ok else "FLIPPED/INCONSISTENT",
        "shells": nshell,
        "contact_mm2": contact,
    }


def main(argv):
    root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    files = argv[1:] or sorted(glob.glob(os.path.join(root, "stl", "*.stl")))
    print("| File | Tris | Size X x Y x Z (mm) | Min xyz | Volume (cm3) | Watertight | Normals | Shells | Flat contact at lowest z (mm2) |")
    print("| --- | ---: | --- | --- | ---: | --- | --- | ---: | ---: |")
    for f in files:
        r = check(f)
        print(f"| {r['file']} | {r['tris']} | {r['bbox']} | {r['min']} | {r['volume_cm3']:.2f} | {r['watertight']} | {r['normals']} | {r['shells']} | {r['contact_mm2']:.1f} |")


if __name__ == "__main__":
    main(sys.argv)
