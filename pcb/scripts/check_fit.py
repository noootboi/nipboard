"""Check a finished reversible board against both halves of the case.

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/check_fit.py [board.kicad_pcb]

Default board: pcb/board/nipboard.kicad_pcb. Needs KiCad's Python (pcbnew). Reads pcb/positions_left.json,
pcb/positions_right.json and, if it exists, pcb/space_below.json. All geometry is compared in page
coordinates (mm, y down): left half (x, y) -> (30 + x, 90 - y), right half (x, y) -> (30 - x, 90 - y).
Importing this module needs no pcbnew; the names at the top are used by make_board.py.
"""
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
GAP_TO_CASE = 0.4        # between the board's edge and the case wall (what make_board draws)
EDGE = 0.3               # copper to any board edge
STEM_HOLE = 3.5          # radius of the hole round the TrackPoint stem (what make_board draws)
ENCODER_GAP, CLIP_GAP = 0.6, 0.5
CONNECTOR_HEIGHT = 2.95  # J3 and J4 below the board: JST SM05B-SRSS-TB
# Choc V2, in the switch's own axes (y up): name, x, y, smallest hole, largest hole.
SWITCH = [("post", 0, 0, 4.9, 5.1), ("pin1", 0, -5.9, 3.0, 99), ("pin2", -5, -3.8, 3.0, 99), ("leg", 5, 5.15, 1.55, 99)]
# Outline of the hot-swap socket with its two solder tabs, in the switch's own axes.
SOCKET_BODY = [(-9.1, -4.7), (-7.6, -4.7), (-7.6, -6), (-2.5, -6), (-2.5, -8.3), (2.3, -8.3), (2.3, -6.9), (4.1, -6.9),
               (4.1, -4.9), (2.3, -4.9), (2.3, -3.6), (-2.8, -3.6), (-2.8, -1.3), (-7.6, -1.3), (-7.6, -2.7), (-9.1, -2.7)]
# Checks (mm).
MIN_CASE, MIN_COPPER_EDGE, MIN_HOLE_EDGE, MIN_ENCODER, MIN_STEM, MIN_BELOW, TOL = 0.35, 0.3, 0.5, 0.5, 3.0, 0.3, 0.1
PCB_BOTTOM = -1.2
# Height below the board by reference.
HEIGHTS = [(r"SW\d+$", 1.95), (r"D\d+$", 1.35), (r"R\d+$", 0.65), (r"J[LR]\d*$", 0.4), (r"J[34]$", CONNECTOR_HEIGHT),
           (r"S1$", 1.6), (r"S2$", 1.35)]     # power switch, reset button
FAR = 5.0                # distances are only measured up to this


def edge_distance(p, poly):
    best = 1e9
    for a, b in zip(poly, poly[1:] + poly[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = dx * dx + dy * dy
        t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n)) if n else 0
        best = min(best, math.dist(p, (a[0] + t * dx, a[1] + t * dy)))
    return best


def inside(p, poly):
    hit = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            hit = not hit
    return hit


def box_distance(p, b):
    return math.hypot(max(b[0] - p[0], 0, p[0] - b[2]), max(b[1] - p[1], 0, p[1] - b[3]))


def screws(d):
    """Centres of the plate's five 2.8 mm screw holes."""
    return [[sum(p[i] for p in o["points"]) / len(o["points"]) for i in (0, 1)]
            for o in d["plate_openings"] if 6.0 < o["area"] < 6.3 and len(o["points"]) > 8]


# ---- plain geometry on lists of (x, y) ----

def bbox(poly):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def near(a, b, m=0.0):
    return a[0] - m <= b[2] and b[0] - m <= a[2] and a[1] - m <= b[3] and b[1] - m <= a[3]


def edges(poly):
    return list(zip(poly, poly[1:] + poly[:1]))


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def crossing(a, b, c, d):
    return cross(a, b, c) * cross(a, b, d) < 0 and cross(c, d, a) * cross(c, d, b) < 0


def poly_dist(a, b, far=FAR):
    """Closest distance between the outlines of two polygons (far if more than that)."""
    if not near(bbox(a), bbox(b), far):
        return far
    best = far
    for p in a:
        best = min(best, edge_distance(p, b))
    for p in b:
        best = min(best, edge_distance(p, a))
    return best


def overlap(a, b):
    """True if two polygons share area (touching does not count)."""
    if not near(bbox(a), bbox(b)):
        return False
    if any(crossing(p, q, r, s) for p, q in edges(a) for r, s in edges(b)):
        return True
    return inside(a[0], b) or inside(b[0], a) or any(inside(p, b) for p in a) or any(inside(p, a) for p in b)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle(c, r, n=24):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def stadium(c, w, h, deg, n=12):
    """Outline of an oval hole w x h turned by deg."""
    r, ln = min(w, h) / 2, abs(w - h) / 2
    pts = [(-ln - r * math.sin(math.pi * i / n), r * math.cos(math.pi * i / n)) for i in range(n + 1)]
    pts += [(ln + r * math.sin(math.pi * i / n), -r * math.cos(math.pi * i / n)) for i in range(n + 1)]
    if w < h:
        pts = [(y, x) for x, y in pts]
    a = math.radians(deg)
    return [(c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)) for x, y in pts]


class Solid:
    """The board: outer outlines minus cutouts (even-odd over all rings)."""

    def __init__(self, outers, holes):
        self.outers, self.holes = outers, holes
        self.rings = outers + holes
        self.segs = [(a, b, bbox([a, b])) for r in self.rings for a, b in edges(r)]

    def has(self, p):
        return sum(inside(p, r) for r in self.rings) % 2 == 1

    def edge_gap(self, poly):
        """Distance from a shape to the board edge; -1 if it is not on the board."""
        if not all(self.has(p) for p in poly):
            return -1.0
        return self.dist(poly)

    def dist(self, poly):
        bb, best = bbox(poly), FAR
        for a, b, sb in self.segs:
            if near(bb, sb, best):
                for p in poly:
                    best = min(best, edge_distance(p, [a, b]))
                for q in (a, b):
                    best = min(best, edge_distance(q, poly))
        return best

    def gap_to(self, poly):
        """Clearance from board material to a shape (0 if it overlaps material)."""
        if any(self.has(p) for p in poly) or any(crossing(a, b, c, d) for a, b, _ in self.segs for c, d in edges(poly)):
            return 0.0
        if any(inside(a, poly) for a, b, _ in self.segs):
            return 0.0
        return self.dist(poly)


# ---- from the board file ----

def pts(chain):
    return [(chain.GetPoint(i).x / 1e6, chain.GetPoint(i).y / 1e6) for i in range(chain.PointCount())]


def read_board(path):
    import pcbnew
    b = pcbnew.LoadBoard(str(path))
    ps = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ps)
    outers, cut = [], []
    for i in range(ps.OutlineCount()):
        outers.append(pts(ps.Outline(i)))
        cut += [pts(ps.Hole(i, j)) for j in range(ps.HoleCount(i))]
    out = {"solid": Solid(outers, cut), "outers": outers, "cut": cut, "holes": [], "copper": [], "parts": []}
    # Round board cutouts count as holes when keys are matched.
    for r in cut:
        x0, y0, x1, y1 = bbox(r)
        if abs((x1 - x0) - (y1 - y0)) < 0.05:
            out["holes"].append({"ref": "cutout", "pos": ((x0 + x1) / 2, (y0 + y1) / 2), "d": x1 - x0, "kind": "cutout", "poly": r, "own": None})
    layers = [(pcbnew.F_Cu, "F.Cu"), (pcbnew.B_Cu, "B.Cu")]
    for f in b.GetFootprints():
        ref = f.GetReference()
        for p in f.Pads():
            c = (p.GetPosition().x / 1e6, p.GetPosition().y / 1e6)
            for lay, ln in layers:
                if p.IsOnLayer(lay):
                    g = p.GetEffectivePolygon(lay)
                    if g.OutlineCount():
                        out["copper"].append((f"{ref} pad {p.GetNumber()} {ln}", pts(g.Outline(0))))
            ds = p.GetDrillSize()
            if ds.x > 0:
                w, h = ds.x / 1e6, (ds.y or ds.x) / 1e6
                poly = circle(c, w / 2) if abs(w - h) < 1e-3 else stadium(c, w, h, p.GetOrientationDegrees())
                kind = "pth" if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else "npth"
                out["holes"].append({"ref": f"{ref} pad {p.GetNumber()}", "pos": c, "d": min(w, h), "kind": kind, "poly": poly, "own": ref})
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            c = (t.GetPosition().x / 1e6, t.GetPosition().y / 1e6)
            out["copper"].append(("via", circle(c, t.GetWidth(pcbnew.F_Cu) / 2e6)))
            out["holes"].append({"ref": "via", "pos": c, "d": t.GetDrillValue() / 1e6, "kind": "via",
                                 "poly": circle(c, t.GetDrillValue() / 2e6), "own": None})
    for f in b.GetFootprints():
        ref = f.GetReference()
        low = f.GetLayer() == pcbnew.B_Cu
        out.setdefault("layers", {})[ref] = "B.Cu" if low else "F.Cu"
        f.BuildCourtyardCaches()
        cy = f.GetCourtyard(pcbnew.B_CrtYd if low else pcbnew.F_CrtYd)
        court = pts(cy.Outline(0)) if cy.OutlineCount() else None
        allp = [q for _, g in [(0, pts(pp.GetEffectivePolygon(pcbnew.B_Cu if low else pcbnew.F_Cu).Outline(0)))
                              for pp in f.Pads() if pp.GetEffectivePolygon(pcbnew.B_Cu if low else pcbnew.F_Cu).OutlineCount()]
                for q in g]
        out["parts"].append({"ref": ref, "layer": "B.Cu" if low else "F.Cu", "pos": (f.GetX() / 1e6, f.GetY() / 1e6),
                             "court": court, "pads": rect(*bbox(allp)) if allp else None})
    return out


# ---- the check ----

def to_page(side, x, y):
    return (30 + x if side == "left" else 30 - x, 90 - y)


def check(board, side, space):
    d = json.loads((HERE / f"positions_{side}.json").read_text(encoding="utf-8"))
    pg = lambda x, y: to_page(side, x, y)
    pl = lambda poly: [pg(*p) for p in poly]
    bad, tight = [], {}

    def need(what, value, least, label):
        if what not in tight or value - least < tight[what][0] - tight[what][3]:
            tight[what] = (value, label, "", least)
        if value < least:
            bad.append(f"{side}: {what}: {label} is {value:.2f} mm, needs {least:g}")

    solid, case = board["solid"], pl(d["case_opening"])
    enc = pl(d["encoder_body"])
    stem_box = d["in_board_space"]["TrackpointExtension"][0]
    stem = pg((stem_box[0] + stem_box[2]) / 2, (stem_box[1] + stem_box[3]) / 2)
    stem_poly = pl(rect(*stem_box))
    clips = [pl(rect(*c)) for c in d["in_board_space"]["FiveWayBase"]]
    keys, below = {}, "B.Cu" if side == "left" else "F.Cu"

    # 1. outline against the case wall
    for i, o in enumerate(board["outers"]):
        if not all(inside(p, case) for p in o):
            bad.append(f"{side}: outline {i + 1} sticks out of the case opening")
        need("outline to case wall", poly_dist(o, case), MIN_CASE, f"outline {i + 1}")

    # 2. every hole and copper pad
    def keep_clear(poly, label, edge):
        g = solid.edge_gap(poly)
        if g < 0:
            bad.append(f"{side}: {label} is not on the board")
        else:
            need("copper to edge" if edge == MIN_COPPER_EDGE else "hole to edge", g, edge, label)
        need("encoder body", poly_dist(poly, enc), MIN_ENCODER, label)
        need("stem", min(math.dist(p, stem) for p in poly), MIN_STEM, label)
        if overlap(poly, stem_poly):
            bad.append(f"{side}: {label} is over the stem")
        for c in clips:
            need("5-way clips", poly_dist(poly, c), CLIP_GAP, label)

    for label, poly in board["copper"]:
        keep_clear(poly, label, MIN_COPPER_EDGE)
    for h in board["holes"]:
        if h["kind"] != "cutout":
            keep_clear(h["poly"], h["ref"] + " hole", MIN_HOLE_EDGE)

    # 3. encoder cutout and stem hole
    need("board to encoder", solid.gap_to(enc), MIN_ENCODER, "encoder")
    need("free radius round stem", 0.0 if solid.has(stem) else solid.dist(circle(stem, 1e-6, 4)), MIN_STEM, "stem")

    # 4. switch holes and pins
    def find(p, least, most, plated=False):
        best = None
        for h in board["holes"]:
            if (not plated or h["kind"] == "pth") and (best is None or math.dist(p, h["pos"]) < math.dist(p, best["pos"])):
                best = h
        return best

    def want(label, p, least, most, plated=False):
        h = find(p, least, most, plated)
        if h is None or math.dist(p, h["pos"]) > TOL:
            bad.append(f"{side}: {label} has no {'plated ' if plated else ''}hole within {TOL} mm "
                       f"(nearest {math.dist(p, h['pos']):.2f} mm away)" if h else f"{side}: {label} has no hole")
            return
        need("hole position margin (0.1 allowed)", TOL - math.dist(p, h["pos"]), 0, label)
        if least - 1e-3 <= h["d"] <= most:
            need("hole size margin", h["d"] - least, 0, label)
        else:
            bad.append(f"{side}: {label} hole is {h['d']:.2f} mm, needs {least:g} to {most:g}")

    for name, k in d["keys"].items():
        rot = k["rot"] + (180 if name == "thumb2" else 0)
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        keys[name] = (k["x"], k["y"], rot)
        for n, x, y, lo, hi in SWITCH:
            want(f"{name} {n}", pg(k["x"] + x * c - y * s, k["y"] + x * s + y * c), lo, hi)
    pins = d["nano_pins"]
    for i, (n, x, y) in enumerate(pins):
        if i < 24:
            want(f"nano pin {n}", pg(x, y), 0.9, 99, True)
    for i, (x, y) in enumerate(d["view_pins"]):
        want(f"view pin {i + 1}", pg(x, y), 0.9, 99, True)
    if len(d["keys"]) != 20 or len(pins) < 24 or len(d["view_pins"]) != 5:
        bad.append(f"{side}: wrong number of keys or pins")

    # 5. parts underneath
    under = []
    for p in board["parts"]:
        # Jumpers are on one face only. Every other part has pads on both faces
        # and is fitted to whichever one is underneath.
        if re.match(r"J[LR]", p["ref"]) and p["layer"] != below:
            continue
        h = next((h for rx, h in HEIGHTS if re.match(rx, p["ref"])), None)
        if h is None:
            continue
        poly = p["court"] or p["pads"]
        if re.match(r"SW\d+$", p["ref"]):
            k = min(keys.items(), key=lambda kv: math.dist(pg(kv[1][0], kv[1][1]), p["pos"]))[1]
            if math.dist(pg(k[0], k[1]), p["pos"]) > 1.0:
                bad.append(f"{side}: {p['ref']} is not at a key")
            c, s = math.cos(math.radians(k[2])), math.sin(math.radians(k[2]))
            poly = [pg(k[0] + x * c - y * s, k[1] + x * s + y * c) for x, y in SOCKET_BODY]
        if not poly:
            continue
        under.append((p["ref"], h, poly))
    if space:
        for x, y, ztop, name in space:
            if name in d["parts"]:          # the map is rounded up to the next 0.25 mm
                ztop = min(ztop, d["parts"][name]["max"][2])
            q = (30 + x, 90 - y)
            for ref, h, poly in under:
                if ztop is not None and inside(q, poly):
                    need("part bottom above what is below", PCB_BOTTOM - h - ztop, MIN_BELOW, f"{ref} over {name} ({x:g}, {y:g})")
    else:
        for name, pt in d["parts"].items():
            if pt["max"][2] > PCB_BOTTOM + 0.01:
                continue
            box = pl(rect(pt["min"][0], pt["min"][1], pt["max"][0], pt["max"][1]))
            for ref, h, poly in under:
                if overlap(poly, box):
                    need("part bottom above what is below", PCB_BOTTOM - h - pt["max"][2], MIN_BELOW, f"{ref} over {name}")

    # 6. parts on the same side against each other and against holes and cutouts
    for i, (ra, ha, a) in enumerate(under):
        for rb, hb, b in under[i + 1:]:
            if overlap(a, b):
                bad.append(f"{side}: {ra} and {rb} overlap underneath")
        for what, poly in [("encoder cutout", enc), ("stem", stem_poly), ("stem hole", circle(stem, MIN_STEM))] + \
                          [("5-way clip", c) for c in clips]:
            if overlap(a, poly):
                bad.append(f"{side}: {ra} is over the {what}")
        for h in board["holes"]:
            if h["own"] and h["own"] != ra and overlap(a, h["poly"]):
                bad.append(f"{side}: {ra} covers {h['ref']}")
    tight["number of parts underneath"] = (len(under), "", "", 0)

    for what, (v, label, _, least) in tight.items():
        print(f"{side:5} {what}: {v:.2f}" + (f" at {label}" if label else "") + (f" (min {least:g})" if least else ""))
    return bad


def main(path):
    board = read_board(path)
    sp = HERE / "space_below.json"
    space = json.loads(sp.read_text(encoding="utf-8"))["points"] if sp.exists() else None
    if space is None:
        print("no pcb/space_below.json: using the boxes in positions_*.json")
    problems = check(board, "left", space) + check(board, "right", space)
    print("\n".join(problems) or "OK: the board fits both halves.")
    return bool(problems)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else HERE / "board" / "nipboard.kicad_pcb"))
