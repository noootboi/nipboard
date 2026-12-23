"""Lay the connections a routed board still misses, one at a time, by the shortest free path.

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/connect.py BOARD.kicad_pcb DRC.json [OUT.kicad_pcb]

DRC.json is kicad-cli's report on the board: it names the two ends of every missing connection. Nothing
already on the board is moved. A path keeps the net's own width and via, or the next smaller one if
there is no room, and stays out of the areas where tracks or vias aren't allowed.
"""
import heapq
import itertools
import json
import math
import re
import sys

import numpy as np
import pcbnew

mm = pcbnew.FromMM
GRID, AROUND = 0.1, (12, 40)                        # mm searched beyond the two ends: first a little, then more
X0 = Y0 = W = H = 0                                 # the part of the page searched, set by window()
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu)
CLEAR, HOLE_CLEAR, EDGE, SPARE = 0.2, 0.25, 0.3, 0.015
EDGES = (0.6, EDGE)                                 # mm from the board's edge: the first that leaves a path
ROUND = pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS
PAD_GAP = 0.3                                       # mm from a power via to the bare solder pads of other nets
VIA, TURN = 25, 3                                   # what a via and a bend cost, in grid steps
SIZES = {"Power": [(0.5, 0.8, 0.4), (0.4, 0.6, 0.3), (0.3, 0.6, 0.3), (0.25, 0.6, 0.3)], "Ground": [(0.4, 0.6, 0.3), (0.25, 0.6, 0.3)], "Default": [(0.25, 0.6, 0.3)]}


def window(ends, around):
    global X0, Y0, W, H
    x, y = ([e["pos"][k] for e in ends] for k in "xy")
    X0, Y0 = round(min(x) - around, 1), round(min(y) - around, 1)
    W, H = round((max(x) + around - X0) / GRID), round((max(y) + around - Y0) / GRID)


def inside(item, more=1.5):
    """Is any of this item in the window?"""
    b = item.GetBoundingBox()
    return b.GetRight() / 1e6 > X0 - more and b.GetLeft() / 1e6 < X0 + W * GRID + more and b.GetBottom() / 1e6 > Y0 - more and b.GetTop() / 1e6 < Y0 + H * GRID + more


def fill(polys, out):
    """Mark the grid points inside a set of polygons."""
    polys = pcbnew.SHAPE_POLY_SET(polys)
    polys.Fracture()
    for i in range(polys.OutlineCount()):
        o = polys.Outline(i)
        p = np.array([((o.CPoint(k).x / 1e6 - X0) / GRID, (o.CPoint(k).y / 1e6 - Y0) / GRID) for k in range(o.PointCount())])
        q = np.roll(p, -1, 0)
        for r in range(max(0, int(p[:, 1].min())), min(H - 1, int(p[:, 1].max()) + 1) + 1):
            m = (p[:, 1] <= r) != (q[:, 1] <= r)
            xs = np.sort(p[m, 0] + (r - p[m, 1]) * (q[m, 0] - p[m, 0]) / (q[m, 1] - p[m, 1]))
            for a, b in zip(xs[::2], xs[1::2]):
                out[r, max(0, math.ceil(a)):max(0, min(W - 1, math.floor(b)) + 1)] = True


def shape(item, layer, grow, out):
    p = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(p, layer, mm(max(0, grow)), mm(0.005), pcbnew.ERROR_OUTSIDE if grow > 0 else pcbnew.ERROR_INSIDE)
    if grow < 0:
        p.Deflate(mm(-grow), ROUND, mm(0.005))
    fill(p, out)


blank = lambda: np.zeros((H, W), bool)
cell = lambda x, y: (round((y - Y0) / GRID), round((x - X0) / GRID))
point = lambda r, c: pcbnew.VECTOR2I(mm(round(X0 + c * GRID, 3)), mm(round(Y0 + r * GRID, 3)))


class Board:
    def __init__(self, board):
        self.board = board
        self.pads = [p for f in self.board.GetFootprints() for p in f.Pads()]
        self.no_track, self.no_via = [], []
        for z in self.board.Zones():
            if z.GetIsRuleArea():
                if z.GetDoNotAllowTracks():
                    self.no_track.append(z)
                if z.GetDoNotAllowVias():
                    self.no_via.append(z)
        self.edge = pcbnew.SHAPE_POLY_SET()
        self.board.GetBoardPolygonOutlines(self.edge)

    def items(self):
        return [i for i in self.pads + list(self.board.GetTracks()) if inside(i)]

    def taken(self, net, half, edge=EDGE):
        """Where the middle of a round of this radius can't be, on each layer."""
        out = [blank(), blank()]
        for it in self.items():
            hole = isinstance(it, pcbnew.PAD) and it.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
            if it.GetNetname() == net and not hole:
                continue
            for k, layer in enumerate(LAYERS):
                if it.IsOnLayer(layer) or hole:
                    shape(it, layer, half + SPARE + (HOLE_CLEAR if hole else CLEAR), out[k])
        room = pcbnew.SHAPE_POLY_SET(self.edge)
        room.Deflate(mm(edge + half + SPARE), ROUND, mm(0.005))
        on_board = blank()
        fill(room, on_board)
        for z in self.no_track:
            p = pcbnew.SHAPE_POLY_SET(z.Outline())
            p.Inflate(mm(half), ROUND, mm(0.005))
            [fill(p, o) for o in out]
        return [o | ~on_board for o in out]

    def via_taken(self, net, size, edge=EDGE):
        out = self.taken(net, size / 2, edge)
        bad = out[0] | out[1]
        power = "Power" in self.board.FindNet(net).GetNetClassName()
        for z in self.no_via:
            p = pcbnew.SHAPE_POLY_SET(z.Outline())
            p.Inflate(mm(size / 2), ROUND, mm(0.005))
            fill(p, bad)
        for it in self.items():                     # not in or against a solder pad, nor another hole
            if isinstance(it, pcbnew.PAD) or it.Type() == pcbnew.PCB_VIA_T:
                for layer in LAYERS:
                    if it.IsOnLayer(layer):
                        other = power and isinstance(it, pcbnew.PAD) and it.GetNetname() != net
                        shape(it, layer, size / 2 + (PAD_GAP + SPARE if other else 0.05), bad)
        return bad

    def island(self, net, end):
        """The points where a track can join the copper that already reaches this end."""
        own, core = [blank(), blank()], [blank(), blank()]
        through = blank()
        for it in self.items():
            if it.GetNetname() != net:
                continue
            both = all(it.IsOnLayer(layer) for layer in LAYERS)
            for k, layer in enumerate(LAYERS):
                if it.IsOnLayer(layer):
                    shape(it, layer, 0, own[k])
                    if it.Type() == pcbnew.PCB_TRACE_T:
                        a, b = it.GetStart(), it.GetEnd()
                        n = max(1, int(math.dist((a.x, a.y), (b.x, b.y)) / mm(GRID / 2)))
                        for i in range(n + 1):
                            r, c = cell((a.x + (b.x - a.x) * i / n) / 1e6, (a.y + (b.y - a.y) * i / n) / 1e6)
                            if 0 <= r < H and 0 <= c < W:
                                core[k][r, c] = True
                    else:
                        shape(it, layer, -0.15, core[k])
            if both:
                shape(it, LAYERS[0], 0, through)
        r, c = cell(end["pos"]["x"], end["pos"]["y"])
        text = end["description"]
        both = "PTH" in text or text.startswith("Via")
        seen = [blank(), blank()]
        for k, name in enumerate(("F.Cu", "B.Cu")):
            if both or name in text:
                seen[k][r - 1:r + 2, c - 1:c + 2] = own[k][r - 1:r + 2, c - 1:c + 2]
        while True:
            new = []
            for s, o in zip(seen, own):
                g = s.copy()
                g[1:] |= s[:-1]; g[:-1] |= s[1:]; g[:, 1:] |= s[:, :-1]; g[:, :-1] |= s[:, 1:]
                new.append(g & o)
            x = (new[0] | new[1]) & through
            new = [n | (x & o) for n, o in zip(new, own)]
            if all((n == s).all() for n, s in zip(new, seen)):
                return [s & c for s, c in zip(seen, core)]
            seen = new


def search(start, goal, taken, via_bad):
    """Shortest path in steps of 45 degrees. Returns [(layer, row, column), ...]."""
    size = W * H
    if not any(g.any() for g in goal) or not any(s.any() for s in start):
        return None
    free = np.concatenate([(~taken[k]).ravel() for k in (0, 1)]).tolist()
    via = np.tile((~via_bad).ravel(), 2).tolist()
    aim = np.concatenate([g.ravel() for g in goal]).tolist()
    rows, cols = np.nonzero(goal[0] | goal[1])
    r0, r1, c0, c1 = rows.min(), rows.max(), cols.min(), cols.max()
    far = lambda n: (lambda dr, dc: max(dr, dc) + 0.41 * min(dr, dc))(max(r0 - n % size // W, 0, n % size // W - r1), max(c0 - n % W, 0, n % W - c1))
    best, back, queue = {}, {}, []
    for n in np.nonzero(np.concatenate([s.ravel() for s in start]))[0].tolist():
        best[n] = 0
        queue.append((far(n), 0, n, 0))
    heapq.heapify(queue)
    steps = [(d, 1.414 if abs(d) not in (1, W) else 1.0) for d in (1, -1, W, -W, W + 1, W - 1, -W + 1, -W - 1)]
    while queue:
        _, cost, n, way = heapq.heappop(queue)
        if cost > best[n]:
            continue
        if aim[n]:
            path = [n]
            while path[-1] in back:
                path.append(back[path[-1]])
            return [(n // size, n % size // W, n % W) for n in reversed(path)]
        col = n % W
        if not 1 <= col < W - 1 or not W <= n % size < size - W:
            continue
        for d, length in steps:
            m = n + d
            if free[m]:
                new = cost + length + (TURN if way and way != d else 0)
                if new < best.get(m, 1e9):
                    best[m], back[m] = new, n
                    heapq.heappush(queue, (new + far(m), new, m, d))
        if via[n]:
            m = (n + size) % (2 * size)
            if free[m] and cost + VIA < best.get(m, 1e9):
                best[m], back[m] = cost + VIA, n
                heapq.heappush(queue, (cost + VIA + far(m), cost + VIA, m, 0))
    return None


def lay(b, net, path, width, via, drill):
    code = b.board.FindNet(net)
    keep = [path[0]]
    for p, q, s in zip(path, path[1:], path[2:]):   # only the corners
        if (q[0] - p[0], q[1] - p[1], q[2] - p[2]) != (s[0] - q[0], s[1] - q[1], s[2] - q[2]):
            keep.append(q)
    keep.append(path[-1])
    for p, q in zip(keep, keep[1:]):
        if p[0] != q[0]:
            t = pcbnew.PCB_VIA(b.board)
            t.SetPosition(point(*p[1:])), t.SetDrill(mm(drill)), t.SetWidth(pcbnew.F_Cu, mm(via))
        else:
            t = pcbnew.PCB_TRACK(b.board)
            t.SetStart(point(*p[1:])), t.SetEnd(point(*q[1:])), t.SetWidth(mm(width)), t.SetLayer(LAYERS[p[0]])
        t.SetNet(code)
        b.board.Add(t)
    return sum(1 for p, q in zip(keep, keep[1:]) if p[0] != q[0])


def connect(b, net, ends):
    kind = next((c for c in SIZES if c in b.board.FindNet(net).GetNetClassName()), "Default")
    for around in AROUND:
        window(ends, around)
        start, goal = (b.island(net, e) for e in ends)
        if any((s & g).any() for s, g in zip(start, goal)):
            return "already joined"
        for (width, via, drill), edge in itertools.product(SIZES[kind], EDGES):
            taken = b.taken(net, width / 2, edge)
            # a wide track may only start where there is room for one, not on a thin track in a narrow place
            path = search(*([e & ~t for e, t in zip(end, taken)] for end in (start, goal)), taken, b.via_taken(net, via, edge))
            if path:
                vias = lay(b, net, path, width, via, drill)
                return f"{len(path) * GRID:.0f} mm at {width} mm, {vias} vias, {edge} from the edge or more"
    return None


def connect_all(board, report, leave=(), first=()):
    """Lay every connection that KiCad's report calls missing: the nets in first, then the power
    tracks, then the shortest. Returns how many have no path."""
    b, failed = Board(board), 0
    missing = [(re.search(r"\[(.*?)\]", v["items"][0]["description"])[1], v["items"]) for v in report["unconnected_items"]]
    missing = [m for m in missing if m[0] not in leave]
    rank = lambda m: (m[0] not in first, not b.board.FindNet(m[0]).GetNetClassName().startswith("Power"), math.dist(*[(i["pos"]["x"], i["pos"]["y"]) for i in m[1]]))
    for net, ends in sorted(missing, key=rank):
        got = connect(b, net, ends)
        failed += got is None
        print(f"{net:16} {' to '.join('(%.1f, %.1f)' % (e['pos']['x'], e['pos']['y']) for e in ends):36} {got or 'NO PATH'}", flush=True)
    return failed


def main(path, report, out=None):
    board = pcbnew.LoadBoard(str(path))
    failed = connect_all(board, json.load(open(report, encoding="utf-8")))
    pcbnew.SaveBoard(str(out or path), board)
    return failed


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:4]))
