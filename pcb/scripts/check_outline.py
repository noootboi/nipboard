"""Check the finished board's edge: smooth, makeable, and inside the case with real tolerances.

    "C:/Program Files/FreeCAD 26.3/bin/python.exe" pcb/scripts/check_outline.py [board.kicad_pcb]
    ... check_outline.py --drawn        the shape in outline.py, before there is a board
    ... check_outline.py --self-test    break copies of the board on purpose: each must be noticed

Reads the Edge.Cuts lines, arcs and circles straight from the board file, so it
doesn't rely on outline.py or on pcbnew. Needs shapely, which FreeCAD's Python has.

0. The board file has exactly the edge and the openings of outline.py, and no part brings an
   edge of its own.
1. The edge is only straight lines, true arcs and circles. They join exactly, run
   smoothly into each other, and none is a tiny piece.
2. Rounded corners in the openings are big enough for the maker's router bit, and
   the strips left between openings and the edge are wide enough. (check_fit.py does the
   drilled holes and the copper.)
3. The gap to the case, on both halves, is more than the worst errors added up. The case
   has two kinds of edge: the walls the plate slides in, and the ledges that hold it up.
4. Every way the board can shift and turn in the plate, with the other errors at their
   worst: nothing may touch.
5. What passes through the board (encoder, 5-way clips, TrackPoint stem) has room too.
"""
import contextlib
import io
import json
import math
import pathlib
import random
import re
import sys
import tempfile

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points

PCB = pathlib.Path(__file__).resolve().parent.parent
# Errors (mm). Routing and slot width: JLCPCB's ordinary tolerance. Print: a hole in a
# filament print comes out up to this much small on each side. Place: the switches' 4.8 mm
# posts in the board's 5.05 mm holes, which is what lines the board up with the plate.
# A ledge may also sit a little off from the walls it was printed with.
ROUTING, PRINT, PLACE, LEDGE = 0.2, 0.2, 0.125, 0.1
MIN_ROOM = {"encoder": 0.5, "5-way clips": 0.3, "TrackPoint stem": 0.8}
MIN_LINE = 1.0          # shortest straight piece
MIN_OUTER_R, MIN_INNER_R = 1.0, 0.5
MIN_WEB = 1.0           # narrowest strip of board
KINK = 0.5              # degrees: how far from smooth a joint may be


def read_edges(path):
    """[(kind, points...)] from the board file, in the CAD model's left-half axes."""
    text = pathlib.Path(path).read_text(encoding="utf-8")
    out, xy = [], lambda s: (float(s[0]) - 30, 90 - float(s[1]))
    for m in re.finditer(r"\n\t\(gr_(\w+)(.*?)\n\t\)", text, re.S):
        if '(layer "Edge.Cuts")' not in m[2]:
            continue
        p = {k: xy(v.split()) for k, v in re.findall(r"\((start|mid|end|center) ([-\d. ]+)\)", m[2])}
        if m[1] == "line":
            out.append(("line", p["start"], p["end"]))
        elif m[1] == "arc":
            out.append(("arc", p["start"], p["mid"], p["end"]))
        elif m[1] == "circle":
            out.append(("circle", p["center"], p["end"]))
        else:
            out.append((m[1],))
    return out


def circle3(a, b, c):
    """Centre and radius of the circle through three points."""
    d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
    s = [p[0] ** 2 + p[1] ** 2 for p in (a, b, c)]
    x = (s[0] * (b[1] - c[1]) + s[1] * (c[1] - a[1]) + s[2] * (a[1] - b[1])) / d
    y = (s[0] * (c[0] - b[0]) + s[1] * (a[0] - c[0]) + s[2] * (b[0] - a[0])) / d
    return (x, y), math.dist((x, y), a)


class Piece:
    def __init__(self, e, back=False):
        self.kind, pts = e[0], list(e[1:])
        if back:
            pts.reverse()
        self.a, self.b = pts[0], pts[-1]
        if self.kind == "line":
            self.pts, self.r = [self.a, self.b], None
            self.din = self.dout = math.atan2(self.b[1] - self.a[1], self.b[0] - self.a[0])
        else:
            c, self.r = circle3(*pts)
            t = [math.atan2(p[1] - c[1], p[0] - c[0]) for p in pts]
            turn = lambda u, v: (v - u + math.pi) % (2 * math.pi) - math.pi
            self.sweep = turn(t[0], t[1]) + turn(t[1], t[2])
            n = max(8, math.ceil(abs(self.sweep) * self.r / 0.03))
            self.pts = [(c[0] + self.r * math.cos(t[0] + self.sweep * i / n), c[1] + self.r * math.sin(t[0] + self.sweep * i / n)) for i in range(n + 1)]
            s = math.copysign(math.pi / 2, self.sweep)
            self.din, self.dout = t[0] + s, t[2] + s
        self.length = sum(map(math.dist, self.pts, self.pts[1:]))


def rings(edges, put):
    """Join the pieces end to end. Returns [(pieces, polygon)], biggest first."""
    left, out = [e for e in edges if e[0] in ("line", "arc")], []
    for e in edges:
        if e[0] == "circle":
            out.append(([], Point(e[1]).buffer(math.dist(*e[1:]), 128)))
        elif e[0] not in ("line", "arc"):
            put(f"the edge has a {e[0]}, not a line, arc or circle")
    while left:
        ring = [Piece(left.pop(0))]
        while math.dist(ring[-1].b, ring[0].a) > 2e-3:
            i = next((i for i, e in enumerate(left) if min(math.dist(ring[-1].b, e[1]), math.dist(ring[-1].b, e[-1])) <= 2e-3), None)
            if i is None:
                put(f"the edge has a gap at ({ring[-1].b[0]:.2f}, {ring[-1].b[1]:.2f})")
                break
            e = left.pop(i)
            ring.append(Piece(e, back=math.dist(ring[-1].b, e[1]) > 2e-3))
        pts = [p for q in ring for p in q.pts[:-1]] + [ring[-1].b]
        if len(pts) > 3:
            out.append((ring, Polygon(pts)))
    return sorted(out, key=lambda r: -r[1].area)


def move(shape, dx, dy, deg, centre):
    return affinity.translate(affinity.rotate(shape, deg, origin=centre), dx, dy)


def ways(rnd, switches, centre, tries=6000, keep=700):
    """Shifts and turns of the board in which every switch's posts still fit its holes, most extreme first."""
    out = []
    for _ in range(tries):
        a, r, t = rnd.uniform(0, 2 * math.pi), PLACE * math.sqrt(rnd.random()), rnd.uniform(-1, 1) * PLACE / 40
        dx, dy = r * math.cos(a), r * math.sin(a)
        far = max(math.hypot(dx - t * (y - centre.y), dy + t * (x - centre.x)) for x, y in switches)
        if far <= PLACE:
            out.append((far, (dx, dy, math.degrees(t), centre)))
    return [w for _, w in sorted(out, key=lambda o: -o[0])[:keep]]


def drawn():
    """The shape in outline.py, as read_edges() would give it."""
    import outline
    out = []
    for c in [outline.EDGE] + [outline.rounded(*o) for o in outline.openings().values() if len(o) == 6]:
        out += [p[:3] if p[0] == "line" else p[:4] for p in outline.pieces(c)]
    return out + [("circle", o[:2], (o[0] + o[2], o[1])) for o in outline.openings().values() if len(o) == 3]


def main(path):
    bad, put = [], lambda s: bad.append(s)
    found, want = (rings(e, put) for e in (drawn() if path == "--drawn" else read_edges(path), drawn()))
    if len(found) != len(want):
        put(f"the board has {len(found) - 1} openings, outline.py has {len(want) - 1}")
    for _, p in found:
        q = min((q for _, q in want), key=lambda q: q.centroid.distance(p.centroid) + abs(q.area - p.area))
        if p.is_valid and p.symmetric_difference(q).area > 0.02:
            put(f"the shape at ({p.centroid.x:.1f}, {p.centroid.y:.1f}) isn't the one in outline.py: {p.symmetric_difference(q).area:.2f} mm2 differ")
    if path != "--drawn":
        text = pathlib.Path(path).read_text(encoding="utf-8")
        if re.search(r"\n\t\t+\(fp_\w+(?:(?!\n\t\t\)).)*?Edge\.Cuts", text, re.S) or text.count('"Edge.Cuts"') != text.count('(layer "Edge.Cuts")') + 1:
            put("something other than a plain drawing, such as a part, is on the Edge.Cuts layer")
    outer, openings = found[0], found[1:]
    if bad:             # the rest needs whole rings
        print("\n".join(bad))
        return True
    # 1 and 2: the pieces
    for k, (ring, poly) in enumerate(found):
        name = "board edge" if k == 0 else f"opening at ({poly.centroid.x:.1f}, {poly.centroid.y:.1f})"
        if not poly.is_valid:
            put(f"{name}: crosses itself")
        ccw = sum(math.remainder(q.dout - p.dout, 2 * math.pi) for p, q in zip(ring, ring[1:] + ring[:1])) > 0
        for p, q in zip(ring, ring[1:] + ring[:1]):
            kink = abs(math.degrees(math.remainder(q.din - p.dout, 2 * math.pi)))
            if kink > KINK:
                put(f"{name}: a {kink:.1f} degree corner at ({p.b[0]:.2f}, {p.b[1]:.2f})")
            if p.kind == "line" and p.length < MIN_LINE:
                put(f"{name}: a {p.length:.2f} mm piece at ({p.a[0]:.2f}, {p.a[1]:.2f})")
            if p.kind == "arc":
                hollow = (p.sweep > 0) != ccw if k == 0 else (p.sweep > 0) == ccw
                least = MIN_INNER_R if k or hollow else MIN_OUTER_R
                if p.r < least - 1e-3:
                    put(f"{name}: a {p.r:.2f} mm radius at ({p.a[0]:.2f}, {p.a[1]:.2f}), needs {least}")
        lines, arcs = sum(p.kind == "line" for p in ring), sum(p.kind == "arc" for p in ring)
        w, h = poly.bounds[2] - poly.bounds[0], poly.bounds[3] - poly.bounds[1]
        print(f"{name}: " + (f"{lines} straight lines, {arcs} arcs" if ring else "a circle") + f", {w:.2f} x {h:.2f} mm")
    board = outer[1]
    webs = [(p.distance(board.exterior), f"opening at ({p.centroid.x:.1f}, {p.centroid.y:.1f}) to the board edge") for _, p in openings]
    webs += [(p.distance(q), f"openings at ({p.centroid.x:.1f}, {p.centroid.y:.1f}) and ({q.centroid.x:.1f}, {q.centroid.y:.1f})")
             for i, (_, p) in enumerate(openings) for _, q in openings[i + 1:]]
    for _, p in openings:
        if not board.contains(p):
            put(f"the opening at ({p.centroid.x:.1f}, {p.centroid.y:.1f}) isn't inside the board")
    print("narrowest strip: %.2f mm, %s" % min(webs))
    bad += [f"only {w:.2f} mm of board: {t}" for w, t in webs if w < MIN_WEB]
    # 3 to 5: the case and the parts, on both halves
    rnd = random.Random(1)
    ring = LineString(board.exterior.coords).simplify(0.002)
    for side, m in (("left", 1), ("right", -1)):
        d = json.loads((PCB / f"positions_{side}.json").read_text(encoding="utf-8"))
        flip = lambda pts: [(m * x, y) for x, y in pts]
        case, plate = (Polygon(flip(d[k])).buffer(0) for k in ("case_opening", "plate_outline"))
        if not case.contains(board):
            put(f"{side}: the board isn't inside the case")
        # A ledge reaches in under the plate. All the rest is wall, grooves in it included.
        ledge = case.exterior.intersection(plate.buffer(-0.15))
        wall = case.exterior.difference(plate.buffer(-0.15))
        poses = ways(rnd, [(m * k["x"], k["y"]) for k in d["keys"].values()], board.centroid)
        for name, part, worst in (("walls", wall, ROUTING + PRINT), ("ledges", ledge, ROUTING + PRINT + LEDGE)):
            gap, spare = ring.distance(part), min(move(ring, *w).distance(part) for w in poses) - worst
            near = nearest_points(ring, part)[0]
            print(f"{side}: gap to the {name} {gap:.3f} mm, smallest near ({near.x:.1f}, {near.y:.1f}); "
                  f"the worst of {len(poses)} builds leaves {spare:.3f} mm")
            if spare <= 0:
                put(f"{side}: with the worst errors the board touches the {name} ({spare:.3f} mm)")
        inside = d["in_board_space"]
        parts = {"encoder": [Polygon(flip(d["encoder_body"]))],
                 "5-way clips": [Polygon([(m * x, y) for x, y in c]) for c in d["clip_outlines"]],
                 "TrackPoint stem": [Point(m * (b[0] + b[2]) / 2, (b[1] + b[3]) / 2).buffer((b[2] - b[0]) / 2) for b in inside["TrackpointExtension"]]}
        for name, shapes in parts.items():
            room = []
            for q in shapes:
                around = [p for _, p in openings if p.contains(q)]
                room.append(around[0].exterior.distance(q) if around else -1)
            print(f"{side}: room round the {name}: " + ", ".join(f"{r:.2f}" for r in room) + " mm")
            if min(room) < MIN_ROOM[name]:
                put(f"{side}: only {min(room):.2f} mm round the {name}, needs {MIN_ROOM[name]}")
    print("\n".join(bad) or "OK: the edge is smooth, can be made, and clears the case.")
    return bool(bad)


def self_test():
    """Faults planted in copies of the board's edge and of the case. Returns True if one gets past."""
    text = (PCB / "board/nipboard.kicad_pcb").read_text(encoding="utf-8")
    # only the drawings on the edge layer are needed, so each copy is small
    drawings = [m[0] for m in re.finditer(r"\n\t\(gr_(?:line|arc|circle).*?\n\t\)", text, re.S) if '(layer "Edge.Cuts")' in m[0]]
    line, arc, circle = (next(i for i, d in enumerate(drawings) if d.startswith("\n\t(gr_" + k)) for k in ("line", "arc", "circle"))
    head = '(kicad_pcb\n\t(layers\n\t\t(25 "Edge.Cuts" user)\n\t)'
    shift = lambda d, by, what="start|mid|end|center": re.sub(rf"\(({what}) ([-\d.]+)", lambda m: f"({m[1]} {float(m[2]) + by:.4f}", d)
    swap = lambda i, new: drawings[:i] + [new] + drawings[i + 1:]
    straight = re.sub(r"\n\t\t\(mid [-\d. ]+\)", "", drawings[arc]).replace("gr_arc", "gr_line")
    hole = lambda r: f'\n\t(gr_circle\n\t\t(center 60 60)\n\t\t(end {60 + r} 60)\n\t\t(layer "Edge.Cuts")\n\t)'
    part = '\n\t(footprint "x"\n\t\t(fp_line\n\t\t\t(start 0 0)\n\t\t\t(end 1 0)\n\t\t\t(layer "Edge.Cuts")\n\t\t)\n\t)'
    faults = {
        "nothing (must pass)": drawings,
        "a line missing": drawings[:line] + drawings[line + 1:],
        "an arc made straight": swap(arc, straight),
        "the stem hole missing": drawings[:circle] + drawings[circle + 1:],
        "a stray 8 mm hole": drawings + [hole(4)],
        "a stray 0.4 mm hole": drawings + [hole(0.2)],
        "the whole edge moved 0.05 mm": [shift(d, 0.05) for d in drawings],
        "one end moved 0.02 mm": swap(line, shift(drawings[line], 0.02, "start")),
        "an edge line inside a part": drawings + [part],
        "a polygon on the edge layer": drawings + ['\n\t(gr_poly\n\t\t(pts (xy 60 60) (xy 61 60) (xy 61 61))\n\t\t(layer "Edge.Cuts")\n\t)'],
    }
    slipped = False
    with tempfile.TemporaryDirectory() as tmp:
        for name, d in faults.items():
            f = pathlib.Path(tmp) / "x.kicad_pcb"
            f.write_text(head + "".join(d) + "\n)\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                failed = main(f)
            wrong = failed == name.startswith("nothing")
            slipped |= wrong
            print(f"{'NOT NOTICED' if wrong else 'ok':12} {name}: {out.getvalue().strip().splitlines()[-1][:110]}")
    print("FAILED" if slipped else "OK: every planted fault was noticed.")
    return slipped


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        raise SystemExit(self_test())
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else PCB / "board" / "nipboard.kicad_pcb"))
