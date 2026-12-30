"""Make room on a crowded board: lay what is still missing, and move signal tracks that are in the way.

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/reroute.py [SEED]

For when route.py finds no free path after a part has moved. Run it after make_board.py, in place of
route.py. It starts from routes.json like route.py. A new track may cross signal tracks at a price;
those it crosses are taken away and laid again. A place that several nets want gets dearer each time,
until they agree. Power and ground tracks never give way. If everything is connected it pours the
ground, saves the board and writes routes.json; otherwise it changes nothing.
"""
import collections
import heapq
import math
import random
import re
import sys

import numpy as np
import pcbnew

import connect
import route

PRICE, ROUNDS = 6.0, 90


def fixed(board, t):
    return t.GetNetname() == "GND" or "Power" in board.FindNet(t.GetNetname()).GetNetClassName()


class Soft(connect.Board):
    """A board whose items are only what can't move; the rest is in soft()."""
    def items(self):
        return [i for i in self.pads + [t for t in self.board.GetTracks() if fixed(self.board, t)] if connect.inside(i)]

    def soft(self, net):
        return [t for t in self.board.GetTracks() if not fixed(self.board, t) and t.GetNetname() != net and connect.inside(t)]

    def island(self, net, end):
        keep, self.items = self.items, lambda: [i for i in self.pads + list(self.board.GetTracks()) if connect.inside(i)]
        out = super().island(net, end)
        self.items = keep
        return out


def search(start, goal, taken, via_bad, dear, via_dear):
    """connect.search with a price for each place."""
    W, H = connect.W, connect.H
    size = W * H
    if not any(g.any() for g in goal) or not any(s.any() for s in start):
        return None
    free = np.concatenate([(~t).ravel() for t in taken]).tolist()
    via = np.tile((~via_bad).ravel(), 2).tolist()
    price = np.concatenate([d.ravel() for d in dear]).tolist()
    vprice = np.tile(via_dear.ravel(), 2).tolist()
    aim = np.concatenate([g.ravel() for g in goal]).tolist()
    rows, cols = np.nonzero(goal[0] | goal[1])
    r0, r1, c0, c1 = (int(v) for v in (rows.min(), rows.max(), cols.min(), cols.max()))

    def far(n):
        r, c = n % size // W, n % W
        dr, dc = max(r0 - r, 0, r - r1), max(c0 - c, 0, c - c1)
        return max(dr, dc) + 0.41 * min(dr, dc)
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
        if not 1 <= n % W < W - 1 or not W <= n % size < size - W:
            continue
        for d, length in steps:
            m = n + d
            if free[m]:
                new = cost + length * (1 + price[m]) + (connect.TURN if way and way != d else 0)
                if new < best.get(m, 1e9):
                    best[m], back[m] = new, n
                    heapq.heappush(queue, (new + far(m), new, m, d))
        if via[n]:
            m = (n + size) % (2 * size)
            new = cost + connect.VIA + vprice[n]
            if free[m] and new < best.get(m, 1e9):
                best[m], back[m] = new, n
                heapq.heappush(queue, (new + far(m), new, m, 0))
    return None


def one(b, net, ends, past):
    """Lay one connection. Returns the nets that had to give way, or None if there is no path at all."""
    width, via, drill = connect.SIZES["Default"][0]
    for around in (8, 25):
        connect.window(ends, around)
        start, goal = (b.island(net, e) for e in ends)
        if any((s & g).any() for s, g in zip(start, goal)):
            return set()
        grown, vgrown = [], []
        dear, vdear = [np.zeros((connect.H, connect.W)) for _ in range(2)], np.zeros((connect.H, connect.W))
        for t in b.soft(net):
            masks, vmask = [None, None], connect.blank()
            for k, layer in enumerate(connect.LAYERS):
                if t.IsOnLayer(layer):
                    masks[k] = connect.blank()
                    connect.shape(t, layer, width / 2 + connect.CLEAR + connect.SPARE, masks[k])
                    dear[k][masks[k]] = PRICE
                    connect.shape(t, layer, via / 2 + connect.CLEAR + connect.SPARE, vmask)
            vdear[vmask] = PRICE * 8
            grown.append((t, masks, vmask))
        for (k, x, y), n in past.items():
            r, c = connect.cell(x, y)
            if 0 <= r < connect.H and 0 <= c < connect.W:
                dear[k][max(0, r - 2):r + 3, max(0, c - 2):c + 3] += n
        for edge in connect.EDGES:
            taken = b.taken(net, width / 2, edge)
            path = search(*([e & ~t for e, t in zip(end, taken)] for end in (start, goal)), taken, b.via_taken(net, via, edge), dear, vdear)
            if not path:
                continue
            out = set()
            for t, masks, vmask in grown:
                hit = [p for p in path if masks[p[0]] is not None and masks[p[0]][p[1], p[2]]]
                hit += [p for p, q in zip(path, path[1:]) if p[0] != q[0] and vmask[p[1], p[2]]]
                if hit:
                    out.add(t.GetNetname())
                    for k, r, c in hit[::3]:
                        past[k, round(connect.X0 + c * connect.GRID, 1), round(connect.Y0 + r * connect.GRID, 1)] += 1.5
                    b.board.Delete(t)
            connect.lay(b, net, path, width, via, drill)
            return out
    return None


def main(seed=1):
    random.seed(seed)
    board = pcbnew.LoadBoard(str(route.FILE))
    if board.GetTracks():
        raise SystemExit("Run make_board.py first.")
    route.lay_routes(board)
    for _ in range(4):
        gone = route.drop(board, route.drc(board))
        if not gone:
            break
        print("taken away, they broke a rule:", dict(gone))
    past = collections.Counter()
    for n in range(ROUNDS):
        route.loose_ends(board)
        missing = [(re.search(r"\[(.*?)\]", v["items"][0]["description"])[1], v["items"]) for v in route.drc(board)["unconnected_items"]]
        missing = [m for m in missing if m[0] != "GND"]
        if not missing:
            break
        random.shuffle(missing)
        net, ends = missing[0]
        out = one(Soft(board), net, ends, past)
        print(n, len(missing), net, "no path" if out is None else "moved " + ", ".join(sorted(out)) if out else "laid", flush=True)
        if out is None:
            raise SystemExit("no path even with every signal track out of the way; the board is not changed")
    else:
        raise SystemExit("still not connected; the board is not changed")
    left = [v for v in route.drc(board)["violations"] if "dangling" not in v["type"] and "silk" not in v["type"]]
    print(len(left), "rules broken", [v["type"] for v in left][:10])
    print("power tracks:")
    route.widen(board)
    route.finish(board)
    # the ground's own stubs, and slivers, that lead nowhere now that the pours are there
    for _ in range(30):
        dead = {i["uuid"] for v in route.drc(board)["violations"] if v["type"] in ("track_dangling", "via_dangling") for i in v["items"]}
        dead = [t for t in board.GetTracks() if t.m_Uuid.AsString() in dead]
        if not dead:
            break
        for t in dead:
            board.Delete(t)
        board.BuildConnectivity()
    route.save_routes(board)
    print("Now run make_board.py and route.py again: they build the board from the new routes.json")


if __name__ == "__main__":
    main(*map(int, sys.argv[1:2]))
