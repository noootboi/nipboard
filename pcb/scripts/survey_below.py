"""Free height under the PCB (z below -1.2), on a 1 mm grid inside the case opening.

    "C:/Program Files/FreeCAD 26.3/bin/python.exe" pcb/scripts/survey_below.py LEFT.FCStd RIGHT.FCStd pcb/space_below.json

Give it COPIES of the models. Both halves are put in the left half's
coordinates (right x -> -x, as the right model is already mirrored), and at each
grid point the higher of the two tops is kept. A top is found by slicing every
0.25 mm (below -1.5; 0.2 / 0.3 first), so it is only known to the next level
up, i.e. it is conservative by up to 0.25 mm.
"""
import os
import sys

sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD
import Part

# These come after FreeCAD, which clears earlier names when it loads.
import concurrent.futures
import json
import numpy as np

V = FreeCAD.Vector
PCB_BOTTOM = -1.2
LEVELS = [-1.3, -1.5] + [-1.5 - 0.25 * i for i in range(1, 45)]   # down to -12.5
LEVELS = [z for z in LEVELS if z >= -12.75]
PROBE = -1.19            # anything here reaches into the board space
BELOW_NAMES = ["Body001", "NiceNano", "NiceView", "EC11", "FiveWaySwitch", "TrackpointModule",
               "Battery", "TrackpointExtension", "FiveWayBase"]
OTHER_NAMES = ["NanoSpacerL", "NanoSpacerR", "FiveWayBezel", "TrackpointCap", "TrackpointKeepOut"]
# From plate revision 7 on, the 5-way switch has another holder. The old parts are still in those models, but hidden.
HOLDER = {"FiveWayBase": "FiveWayCap", "FiveWaySwitch": "FiveWaySwitchMeasured"}
LEFT_OUT = ["Body (plate)", "SW_* switches", "KC_* keycaps", "NanoSocketL/R", "NanoPins",
            "ViewSocket", "ViewPins", "ViewHeader"]


def polys(shape, z):
    """Outlines cut by a horizontal plane as arrays of (x, y) points."""
    out = []
    for w in shape.slice(V(0, 0, 1), z):
        pts = []
        for e in w.OrderedEdges:
            if e.Curve.__class__.__name__ in ("Line", "LineSegment"):
                p = e.discretize(2)
            else:
                p = e.discretize(max(6, int(e.Length / 0.6)))
            if e.Orientation == "Reversed":
                p = p[::-1]
            pts += p[:-1]
        if len(pts) >= 3:
            out.append(np.array([[p.x, p.y] for p in pts]))
    return out


def inside(polylist, X, Y):
    """Even-odd test of grid points against all outlines (holes work)."""
    res = np.zeros(X.shape, bool)
    for P in polylist:
        x0, y0 = P[:, 0], P[:, 1]
        x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
        keep = y0 != y1
        x0, y0, x1, y1 = x0[keep], y0[keep], x1[keep], y1[keep]
        px, py = X.ravel()[:, None], Y.ravel()[:, None]
        cnt = np.zeros(px.shape[0], int)
        for s in range(0, len(x0), 200):
            a, b, c, d = (v[s:s + 200][None, :] for v in (x0, y0, x1, y1))
            m = (b > py) != (d > py)
            xi = a + (py - b) * (c - a) / (d - b)
            cnt += (m & (px < xi)).sum(axis=1)
        res ^= (cnt % 2 == 1).reshape(X.shape)
    return res


def get(doc, name, right):
    if right:
        name = {"Body": "PlateRight", "Body001": "CaseRight", "FiveWayBase": "FiveWayBaseRight",
                "FiveWayBezel": "FiveWayBezelRight", "FiveWayCap": "FiveWayCapRight",
                "FiveWaySwitchMeasured": "FiveWaySwitchMeasuredRight"}.get(name, name + "_R")
    o = doc.getObject(name)
    return None if o is None else o


def opening(path):
    return np.array(json.load(open(path))["case_opening"])


def survey(path, side, X, Y, mask, names):
    """Per grid point: top z and name, for some parts of one half, in left coordinates."""
    right = side == "right"
    doc = FreeCAD.openDocument(path)
    top = np.full(X.shape, -np.inf)
    who = np.full(X.shape, "", dtype=object)
    info = {}
    shapes = []
    new = doc.getObject("FiveWayCap") is not None
    for n in names:
        if new and n == "FiveWayBezel":
            continue                    # the new cap is one part
        n = HOLDER.get(n, n) if new else n
        o = get(doc, n, right)
        if o is None:
            info[n] = "missing"
            continue
        sh = o.Shape.copy()
        if right:                       # mirror this half's x so it shares left coordinates
            sh = sh.mirror(V(0, 0, 0), V(1, 0, 0))
        b = sh.BoundBox
        info[n] = [round(b.XMin, 2), round(b.YMin, 2), round(b.ZMin, 2), round(b.XMax, 2), round(b.YMax, 2), round(b.ZMax, 2)]
        if b.ZMin < PCB_BOTTOM:
            shapes.append((n, sh))
    for n, sh in shapes:
        lv = [PROBE] + LEVELS
        prev = PCB_BOTTOM
        for z in lv:
            if sh.BoundBox.ZMin > z or sh.BoundBox.ZMax < z:
                prev = PCB_BOTTOM if z == PROBE else z
                continue
            pl = polys(sh, z)
            if pl:
                upper0 = PCB_BOTTOM if z == PROBE else prev
                cand = mask & (top < upper0)
                hit = np.zeros(X.shape, bool)
                if cand.any():
                    hit[cand] = inside(pl, X[cand], Y[cand])
                upper = PCB_BOTTOM if z == PROBE else prev
                # a part that reaches into the board space is recorded at -1.2
                better = hit & (top < upper)
                top[better] = upper
                who[better] = n
            prev = PCB_BOTTOM if z == PROBE else z
    FreeCAD.closeDocument(doc.Name)
    return top, who, info


def main(left, right, out):
    ol = opening(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "positions_left.json"))
    xs = np.arange(int(np.floor(ol[:, 0].min())), int(np.ceil(ol[:, 0].max())) + 1)
    ys = np.arange(int(np.floor(ol[:, 1].min())), int(np.ceil(ol[:, 1].max())) + 1)
    X, Y = np.meshgrid(xs.astype(float), ys.astype(float))
    mask = inside([ol], X, Y)
    halves = {}
    # each half's case, and its other parts, in a process of its own; later parts win only where higher
    groups = [["Body001"], [n for n in BELOW_NAMES + OTHER_NAMES if n != "Body001"]]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        jobs = {side: [pool.submit(survey, path, side, X, Y, mask, g) for g in groups]
                for side, path in (("left", left), ("right", right))}
        for side, js in jobs.items():
            (t, w, i), (t2, w2, i2) = (j.result() for j in js)
            use = t2 > t
            halves[side] = np.where(use, t2, t), np.where(use, w2, w), i | i2
    (tl, wl, il), (tr, wr, ir) = halves["left"], halves["right"]
    # no material at all below the board: a hole through the case floor; call it the case bottom
    for t, w in ((tl, wl), (tr, wr)):
        gone = mask & ~np.isfinite(t)
        t[gone] = -12.5
        w[gone] = "open_hole"
    use_r = tr > tl
    top = np.where(use_r, tr, tl)
    who = np.where(use_r, np.array(["R:" + w for w in wr], dtype=object), wl)
    pts = [[int(X[j, i]), int(Y[j, i]), round(float(top[j, i]), 2), str(who[j, i])]
           for j in range(X.shape[0]) for i in range(X.shape[1]) if mask[j, i]]
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write('{"step": 1, "points": [\n')
        f.write(",\n".join(json.dumps(p, separators=(",", ":")) for p in pts))
        f.write("\n]}\n")
    print("grid points", len(pts))
    print("bboxes left ", json.dumps(il))
    print("bboxes right", json.dumps(ir))
    # --- report ---
    depth = np.where(mask, np.maximum(0, PCB_BOTTOM - top), -1)
    floor_l = sorted(set(round(float(v), 2) for v in tl[mask & (wl == "Body001")]))
    floor_r = sorted(set(round(float(v), 2) for v in tr[mask & (wr == "Body001")]))
    print("case floor tops left", floor_l, "right", floor_r)
    for name in sorted(set(who[mask])):
        sel = mask & (who == name)
        print("TOP", name, "n=%d" % sel.sum(), "x %g..%g y %g..%g" % (X[sel].min(), X[sel].max(), Y[sel].min(), Y[sel].max()),
              "highest z %g" % top[sel].max(), "lowest z %g" % top[sel].min())
    # difference between halves
    d = mask & (np.abs(tl - tr) > 0.3)
    print("points where halves differ >0.3 mm:", int(d.sum()))
    for nm in sorted(set(wl[d]) | set(wr[d])):
        pass
    for a in sorted(set(zip(wl[d], wr[d]))):
        s = d & (wl == a[0]) & (wr == a[1])
        print(" left", a[0], "right", a[1], "n=%d" % s.sum(), "x %g..%g y %g..%g" % (X[s].min(), X[s].max(), Y[s].min(), Y[s].max()),
              "zl %g..%g zr %g..%g" % (tl[s].min(), tl[s].max(), tr[s].min(), tr[s].max()))
    # text map, 5 mm cells: the minimum free depth in the cell (digit, 0 = blocked, capped at 9)
    print("MAP free depth below -1.2, min per 5 mm cell, digit=floor(mm) ('.'=outside opening); x across, y up")
    x0, y0 = int(xs[0]) // 5 * 5, int(ys[0]) // 5 * 5
    cols = list(range(x0, int(xs[-1]) + 1, 5))
    print("      x0=%d, one column per 5 mm" % x0)
    for yy in range(int(ys[-1]) // 5 * 5, y0 - 1, -5):
        row = ""
        for xx in cols:
            sel = (X >= xx) & (X < xx + 5) & (Y >= yy) & (Y < yy + 5) & mask
            row += "." if not sel.any() else str(min(9, int(depth[sel].min())))
        print("%5d " % yy + row)
    print("      " + "".join(str((c // 5) % 10) for c in cols) + "   (column label = x/5 mod 10; x of first col %d)" % x0)
    # free rectangles
    ok = depth >= 6.5
    H, W = ok.shape
    found = []
    for need_w, need_h in ((14, 9), (9, 14)):
        for j0 in range(H):
            run = np.ones(W, bool)
            for j1 in range(j0, H):
                run &= ok[j1]
                if not run.any():
                    break
                h = j1 - j0 + 1
                if h < need_h:
                    continue
                i = 0
                while i < W:
                    if run[i]:
                        k = i
                        while k + 1 < W and run[k + 1]:
                            k += 1
                        if k - i + 1 >= need_w:
                            found.append((i, j0, k, j1))
                        i = k + 1
                    else:
                        i += 1
    maxi = [r for r in set(found) if not any(o != r and o[0] <= r[0] and o[1] <= r[1] and o[2] >= r[2] and o[3] >= r[3] for o in set(found))]
    print("FREE RECTANGLES (cells are 1 mm squares centred on grid points; >=6.5 mm free), maximal:")
    for i0, j0, i1, j1 in sorted(maxi, key=lambda r: (-(r[2] - r[0] + 1) * (r[3] - r[1] + 1))):
        print(" x %g..%g (%d wide) y %g..%g (%d tall)  min depth %.2f" % (
            X[0, i0] - 0.5, X[0, i1] + 0.5, i1 - i0 + 1, Y[j0, 0] - 0.5, Y[j1, 0] + 0.5, j1 - j0 + 1, depth[j0:j1 + 1, i0:i1 + 1].min()))


if __name__ == "__main__":
    main(*sys.argv[1:4])
