"""Check that the one reversible board works as the left half and, turned over, as the right half.

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/check_sides.py [board.kicad_pcb] [--self-test]

Everything is worked out from the copper that is really there: pads, tracks,
vias and filled zones that overlap on a layer are joined, and a solder jumper
(JL on B.Cu for the left build, JR on F.Cu for the right build) joins its pads
1 and 2. Net names are never read. For each half the pins found under the
measured positions are grouped and compared with exactly what the firmware
needs (the nets from check_netlist.expected). Then four solder states are
tried for short circuits at the nano's VCC, RAW, RST and GND.
Needs KiCad's Python, and the internet for ZMK's pin names (like check_netlist).

--self-test breaks fresh copies of the board one way at a time and reports
whether the check noticed.
"""
import argparse
import concurrent.futures
import json
import math
import os
import pathlib
import re
import subprocess
import sys

import numpy as np
import pcbnew

PCB = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PCB.parent / "scripts"))
sys.path.insert(0, str(PCB / "scripts"))
import check_netlist as cn
import check_wiring as cw

mm = pcbnew.FromMM
# The underside layer of each build, its silkscreen, and which way the page x runs for measured points.
SIDES = {"left": dict(under=pcbnew.B_Cu, silk=pcbnew.B_SilkS, mine="JL", other="JR", sx=1),
         "right": dict(under=pcbnew.F_Cu, silk=pcbnew.F_SilkS, mine="JR", other="JL", sx=-1)}
VIEW = ["SDA", "SCL", "VCC", "GND", "CS"]
J1 = {"1": "101", "2": "102", "3": "107"}
J5 = {"1": "COM", "2": "LEFT", "3": "DOWN", "4": "PRESS", "5": "UP", "6": "RIGHT"}
S1 = {"1": "BAT", "2": "COM"}      # pad 3 is the switch's unused throw
S2 = {"1": "RST", "2": "GND"}
J6 = {"1": "+", "2": "-"}             # the battery lead
J3 = ["A", "C", "B", "PUSH", "PUSH_GND"]
J4 = ["DATA", "VCC", "CLK", "RESET", "GND"]
HOLES = [((0, -5.9), 3.0), ((-5, -3.8), 3.0), ((5, 5.15), 1.55), ((0, 0), 5.0)]    # in the switch's own axes
TABS = [(3.5, -6.0), (-8.5, -3.8)]
STATES = [("own jumpers", "mine"), ("all open", None), ("wrong face", "other"), ("both faces", "both")]


def page(side, x, y):
    return 30 + SIDES[side]["sx"] * x, 90 - y


def at(item):
    p = item.GetPosition()
    return p.x / 1e6, p.y / 1e6


def near(a, b):
    return math.dist(a, b)


# ---------------------------------------------------------------- copper
class Union:
    def __init__(self):
        self.p = []

    def add(self):
        self.p.append(len(self.p))
        return len(self.p) - 1

    def find(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def join(self, a, b):
        self.p[self.find(a)] = self.find(b)

    def copy(self):
        u = Union()
        u.p = list(self.p)
        return u


class Pour:
    """One patch of a pour. Its outline can have thousands of corners, so first look which of its
    edges come near the other shape: with none, one point tells inside from outside."""

    def __init__(self, polygon):
        self.p = polygon
        rings = [polygon.Outline(0)] + [polygon.Hole(0, h) for h in range(polygon.HoleCount(0))]
        ends = []
        for r in rings:
            q = np.array([(r.CPoint(i).x, r.CPoint(i).y) for i in range(r.PointCount())], float)
            ends.append(np.hstack([q, np.roll(q, -1, 0)]))
        e = np.vstack(ends)
        self.x0, self.x1 = np.minimum(e[:, 0], e[:, 2]), np.maximum(e[:, 0], e[:, 2])
        self.y0, self.y1 = np.minimum(e[:, 1], e[:, 3]), np.maximum(e[:, 1], e[:, 3])

    def BBox(self):
        return self.p.BBox()

    def Collide(self, other, clearance):
        polygon = isinstance(other, Pour)
        b = other.BBox()
        if not ((self.x1 >= b.GetLeft()) & (self.x0 <= b.GetRight()) & (self.y1 >= b.GetTop()) & (self.y0 <= b.GetBottom())).any():
            return self.p.Contains(b.GetPosition())
        return self.p.Collide(other.p if polygon else other, clearance)


class Copper:
    """Which pads, tracks, vias and zones touch, by shape overlap on each layer."""

    def __init__(self, board):
        self.u, self.node = Union(), {}
        layers = [l for l in board.GetEnabledLayers().Seq() if pcbnew.IsCopperLayer(l)]
        items = {l: [] for l in layers}

        def new(key, shape, ls, poly=False):
            n = self.node.get(key)
            if n is None:
                n = self.node[key] = self.u.add()
            for l in ls:
                s = shape(l)
                bb = s.BBox()
                items[l].append((bb.GetLeft(), bb.GetRight(), bb.GetTop(), bb.GetBottom(), n, s, poly))

        for fp in board.GetFootprints():
            for pad in fp.Pads():
                if pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                    new(("pad", pad.m_Uuid.AsString()), pad.GetEffectiveShape, [l for l in layers if pad.IsOnLayer(l)])
        for t in board.GetTracks():
            new(("track", t.m_Uuid.AsString()), lambda l, t=t: t.GetEffectiveShape(l), [l for l in layers if t.IsOnLayer(l)])
        for z in board.Zones():
            for l in layers:
                if z.IsOnLayer(l) and z.GetFilledPolysList(l).OutlineCount():
                    for k in range(z.GetFilledPolysList(l).OutlineCount()):     # each island of a pour on its own
                        new(("zone", z.m_Uuid.AsString(), l, k), lambda _, z=z, l=l, k=k: Pour(z.GetFilledPolysList(l).UnitSet(k)), [l], True)
        for its in items.values():
            its.sort(key=lambda i: i[0])
            for i, a in enumerate(its):
                for b in its[i + 1:]:
                    if b[0] > a[1]:
                        break
                    if a[2] <= b[3] and b[2] <= a[3] and self.u.find(a[4]) != self.u.find(b[4]):
                        x, y = (a[5], b[5]) if a[6] or not b[6] else (b[5], a[5])
                        if x.Collide(y, 0):
                            self.u.join(a[4], b[4])

    def of(self, pad):
        return self.node[("pad", pad.m_Uuid.AsString())]


# ---------------------------------------------------------------- the pins of one half
def pads_on(fp, layer):
    return [p for p in fp.Pads() if p.IsOnLayer(layer) and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]


def by_number(fp, layer):
    d = {}
    for p in pads_on(fp, layer):
        d.setdefault(p.GetNumber(), p)
    return d


def contains(pad, pt, margin=0.6):
    bb = pad.GetBoundingBox()
    bb.Inflate(mm(margin))
    return bb.Contains(pcbnew.VECTOR2I(mm(pt[0]), mm(pt[1])))


def local(side, key, rot, lx, ly):
    """Page position of a point given in a switch's own axes (y up, anticlockwise rotation)."""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return page(side, key["x"] + lx * c - ly * s, key["y"] + lx * s + ly * c)


def jst_order(pads, side, count=5):
    """Signal pads of a side-entry JST header, left to right as seen from its own face with the cable opening towards you."""
    sig = [p for p in pads if p.GetNumber().isdigit()]
    mp = [p for p in pads if not p.GetNumber().isdigit()]
    if len(sig) != count or not mp:
        return None
    view = lambda p: (-at(p)[0], at(p)[1]) if side == "left" else at(p)       # B.Cu is seen from behind
    mean = lambda ps: [sum(view(p)[i] for p in ps) / len(ps) for i in (0, 1)]
    (sx, sy), (mx, my) = mean(sig), mean(mp)
    fx, fy = sx - mx, sy - my                       # the way you look: from the mounting pads towards the signal pads
    right = (-fy, fx)                               # on a page with y down
    return sorted(sig, key=lambda p: view(p)[0] * right[0] + view(p)[1] * right[1])


def texts(board, layer):
    out = []
    for d in board.GetDrawings():
        if d.GetLayer() == layer and d.GetClass() == "PCB_TEXT":
            t = pcbnew.Cast_to_PCB_TEXT(d)
            c = t.GetBoundingBox().Centre()
            out.append((t.GetText(), (c.x / 1e6, c.y / 1e6)))
    return out


def half(board, cu, side, data, put):
    """{(part, pin): node} for every physical pin of one half, and the ties inside the nano."""
    L, tok, ties = SIDES[side]["under"], {}, []
    fp = board.FindFootprintByReference

    def hole(ref, name, x, y):
        f, p = fp(ref), page(side, x, y)
        pads = [q for q in f.Pads() if q.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and near(at(q), p) <= 0.3] if f else []
        if not pads:
            put(f"{side} {ref} has no plated hole within 0.3 mm of {name} at ({p[0]:.2f}, {p[1]:.2f})")
            return
        n = cu.of(pads[0])
        if ref == "U1" and name == "GND" and ("U1", "GND") in tok:
            ties.append((tok[("U1", "GND")], n))        # the nano's GND pins are one piece of copper inside
        tok.setdefault((ref, name), n)

    for name, x, y in data["nano_pins"]:
        if name not in cn.MIDDLE:
            hole("U1", name, x, y)
    for name, (x, y) in zip(VIEW, data["view_pins"]):
        hole("J2", name, x, y)
    for name, k in data["keys"].items():            # switches, matched to their key by position
        rot = k["rot"] + (180 if name == "thumb2" else 0)
        c = page(side, k["x"], k["y"])
        sw = min((f for f in board.GetFootprints() if f.GetReference().startswith("SW")), key=lambda f: near(at(f), c), default=None)
        if sw is None or near(at(sw), c) > 6:
            put(f"{side} {name}: no switch footprint near ({c[0]:.2f}, {c[1]:.2f})")
            continue
        ref = k["ref"] = sw.GetReference()
        for (lx, ly), size in HOLES:
            p = local(side, k, rot, lx, ly)
            if not any(max(q.GetDrillSizeX(), q.GetDrillSizeY()) / 1e6 >= size - 0.01 and near(at(q), p) <= 0.5 for q in sw.Pads()):
                put(f"{side} {ref} ({name}): no hole of {size} mm at ({p[0]:.2f}, {p[1]:.2f})")
        for i, (lx, ly) in enumerate(TABS):
            p = local(side, k, rot, lx, ly)
            q = [q for q in pads_on(sw, L) if q.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and contains(q, p)]
            if q:
                tok[(ref, str(i + 1))] = cu.of(min(q, key=lambda q: near(at(q), p)))
            else:
                put(f"{side} {ref} ({name}): no socket pad on the underside at ({p[0]:.2f}, {p[1]:.2f}) for contact {i + 1}")
    # diodes, resistors, wire pads: the underside pads, by number
    for ref, names in [(f"D{i}", {"1": "K", "2": "A"}) for i in range(1, 24)] + [(r, {"1": "1", "2": "2"}) for r in ("R1", "R2")] \
            + [("J1", J1), ("J5", J5), ("J6", J6), ("S1", S1), ("S2", S2)]:
        f = fp(ref)
        pads = by_number(f, L) if f else {}
        for num, name in names.items():
            if num in pads:
                tok[(ref, name)] = cu.of(pads[num])
            else:
                put(f"{side} {ref}: no pad {num} on the underside layer")
    for ref, names in (("J3", J3), ("J4", J4)):     # JST headers: the order is whatever the pads' places say
        f = fp(ref)
        order = jst_order(pads_on(f, L), side, len(names)) if f else None
        if not order:
            put(f"{side} {ref}: can't find its {len(names)} signal pads and mounting pads on the underside layer")
            continue
        for p, name in zip(order, names):
            tok[(ref, name)] = cu.of(p)
    return tok, ties


def labels(board, side, put):
    """Each wire pad has its label on the silkscreen of its face, nearer to it than to the part's other pads."""
    tx = texts(board, SIDES[side]["silk"])
    for ref, names in (("J1", J1), ("J5", J5), ("J6", J6)):
        f = board.FindFootprintByReference(ref)
        pads = by_number(f, SIDES[side]["under"]) if f else {}
        for num, word in names.items():
            if num in pads and not any(
                    re.search(rf"(?<![A-Za-z0-9]){re.escape(word)}(?![A-Za-z0-9])", t, re.I) and near(c, at(pads[num])) <= 8
                    and min(pads, key=lambda n: near(c, at(pads[n]))) == num for t, c in tx):
                put(f"{side} {ref} pad {num}: no label {word!r} on the silkscreen nearer to it than to the other pads")


# ---------------------------------------------------------------- the check of one half
def check(board, side, data, fw, cu, put):
    S = SIDES[side]
    tok, ties = half(board, cu, side, data, put)
    labels(board, side, put)
    jp = {pre: [f for f in board.GetFootprints() if f.GetReference().startswith(pre)] for pre in ("JL", "JR")}
    base = cu.u.copy()
    for a, b in ties:
        base.join(a, b)

    def state(which):
        u = base.copy()
        for pre in {"mine": [S["mine"]], "other": [S["other"]], "both": ["JL", "JR"], None: []}[which]:
            for f in jp[pre]:
                n = [cu.of(p) for p in f.Pads() if p.GetNumber() in ("1", "2")]
                for a in n:
                    u.join(a, n[0])
        return u

    # the firmware's nets against the pins that are really joined
    keys = data["keys"]
    parts = {k.setdefault("ref", f"SW[{n}]"): {"Key": n} for n, k in keys.items()}
    want = {n: frozenset((r, "GND" if r == "U1" and p.startswith("GND") else p) for r, p in v)
            for n, v in cn.expected(fw, parts, keys).items()}
    u = state("mine")
    groups = {}
    for t, n in tok.items():
        groups.setdefault(u.find(n), set()).add(t)
    groups = [frozenset(g) for g in groups.values()]
    for name, nodes in want.items():
        if nodes not in groups:
            best = max(groups, key=lambda g: len(g & nodes), default=frozenset())
            best = best if best & nodes else frozenset()
            put(f"{side} {name}: missing {sorted(nodes - best)}, extra {sorted(best - nodes)}")
    for g in groups:
        if len(g) > 1 and g not in want.values():
            put(f"{side}: unexpected connection {sorted(g)}")

    # short circuits in four solder states
    nano = ["VCC", "RAW", "RST", "GND"]
    gpio = [t for t in tok if (t[0] == "U1" and t[1] not in nano) or t[0] == "J1"]
    info = []
    for label, which in STATES:
        u = state(which)
        root = {n: u.find(tok[("U1", n)]) for n in nano if ("U1", n) in tok}
        joins = [f"{a}+{b}" for i, a in enumerate(nano) for b in nano[i + 1:] if a in root and b in root and root[a] == root[b]]
        vg = [t[1] for t in gpio if "VCC" in root and u.find(tok[t]) == root["VCC"]]
        raw = [f"{t[0]}.{t[1]}" for t in tok if t != ("U1", "RAW") and "RAW" in root and u.find(tok[t]) == root["RAW"]]
        info.append(f"{label}: " + (", ".join(joins + (["VCC reaches " + ",".join(vg)] if vg else [])) or "no joins"))
        if which in ("mine", None) and (joins or vg):
            put(f"{side} {label}: nano pins joined {joins}, VCC reaches {vg}")
        if which == "other":
            bad_join = {"VCC+GND", "RAW+GND", "VCC+RST", "RAW+RST", "VCC+RAW"} & set(joins)
            rawto = [r for r in raw if not r.startswith("J2.")]
            if bad_join or rawto:
                put(f"{side} {label}: nano pins joined {sorted(bad_join)}, RAW joined to {rawto}")
            if [r for r in raw if r.startswith("J2.")]:
                info.append(f"WARNING RAW reaches display pin(s) {[r for r in raw if r.startswith('J2.')]}")
    return (f"{side}: {len(want)} nets, {sum(map(len, want.values()))} pins compared, {len(tok)} pins found, "
            f"{len(jp[S['mine']])} {S['mine']} jumpers; " + "; ".join(info))


def analyse(board, ctx):
    """(problems, summaries) for the whole board."""
    cu, bad, summary = Copper(board), [], []
    for pre, layer in (("JL", pcbnew.B_Cu), ("JR", pcbnew.F_Cu)):
        for f in board.GetFootprints():
            if f.GetReference().startswith(pre) and f.GetLayer() != layer:
                bad.append(f"{f.GetReference()} is on {f.GetLayerName()}, but a {pre} jumper belongs on {board.GetLayerName(layer)}")
    for side in SIDES:
        data = json.loads(json.dumps(ctx["data"][side]))        # check() writes the matched refs into the keys
        summary.append(check(board, side, data, ctx["fw"][side], cu, bad.append))
    return list(dict.fromkeys(bad)), summary


def load(path):
    b = pcbnew.LoadBoard(str(path))
    if b.Zones():
        try:
            pcbnew.ZONE_FILLER(b).Fill(b.Zones())      # so the zones match the copper as it is now
        except Exception as e:
            print(f"(zones not refilled: {e})")
    return b


# ---------------------------------------------------------------- self test
class Skip(Exception):
    pass


def vec(p):
    return pcbnew.VECTOR2I(mm(p[0]), mm(p[1]))


def track(board, a, b, layer):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(vec(a))
    t.SetEnd(vec(b))
    t.SetWidth(mm(0.25))
    t.SetLayer(layer)
    board.Add(t)


def drag(board, moves):
    """Move pads to new places and take the copper that ends on them along, so the swap is real."""
    todo = []
    for pad, new in moves:
        bb, (x, y) = pad.GetBoundingBox(), at(pad)
        for tr in board.GetTracks():
            if tr.GetClass() == "PCB_VIA":
                if bb.Contains(tr.GetPosition()):
                    todo.append((tr, "p", new[0] - x, new[1] - y))
            else:
                for end in "SE":
                    if bb.Contains(getattr(tr, "Get" + {"S": "Start", "E": "End"}[end])()):
                        todo.append((tr, end, new[0] - x, new[1] - y))
        todo.append((pad, "p", new[0] - x, new[1] - y))
    for it, end, dx, dy in todo:
        name = {"p": "Position", "S": "Start", "E": "End"}[end]
        c = getattr(it, "Get" + name)()
        getattr(it, "Set" + name)(pcbnew.VECTOR2I(c.x + mm(dx), c.y + mm(dy)))


def first(board, prefix):
    fs = sorted((f for f in board.GetFootprints() if f.GetReference().startswith(prefix)), key=lambda f: f.GetReference())
    if not fs:
        raise Skip(f"no {prefix} footprint")
    return fs[0]


def break_tie(board, ctx):
    j = first(board, "JL")
    cu, pad = Copper(board), {p.GetNumber(): p for p in j.Pads()}.get("2")
    others = [p for f in board.GetFootprints() if f != j for p in pads_on(f, pcbnew.B_Cu)
              if cu.u.find(cu.of(p)) != cu.u.find(cu.of(pad))]
    if not pad or not others:
        raise Skip("no neighbour")
    track(board, at(pad), at(min(others, key=lambda p: near(at(p), at(pad)))), pcbnew.B_Cu)


def break_flip(board, ctx):
    j = first(board, "JL")
    j.Flip(j.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)


def break_jst(board, ctx):
    f = first(board, "J4")
    order = jst_order(pads_on(f, pcbnew.B_Cu), "left")
    if not order:
        raise Skip("J4 has no B.Cu pads")
    (x0, y0), (x1, y1) = at(order[0]), at(order[-1])
    d = ((x1 - x0) / math.hypot(x1 - x0, y1 - y0), (y1 - y0) / math.hypot(x1 - x0, y1 - y0))
    moves = []
    for p in pads_on(f, pcbnew.B_Cu):           # mirror along the row: the order from behind becomes the order from the front
        x, y = at(p)
        t = (x - (x0 + x1) / 2) * d[0] + (y - (y0 + y1) / 2) * d[1]
        moves.append((p, (x - 2 * t * d[0], y - 2 * t * d[1])))
    drag(board, moves)


def break_swap(board, ctx):
    ps = [p for p in first(board, "SW1").Pads() if p.IsOnLayer(pcbnew.F_Cu) and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
    if len(ps) != 2:
        raise Skip("SW1 has no two F.Cu socket pads")
    a, b = at(ps[0]), at(ps[1])
    drag(board, [(ps[0], b), (ps[1], a)])


def break_delete(board, ctx):
    pads = [p for r in ("SW1", "D1", "SW2", "D2") for f in [board.FindFootprintByReference(r)] if f for p in f.Pads()]
    for t in board.GetTracks():
        if t.GetClass() == "PCB_TRACK" and any(p.GetBoundingBox().Contains(t.GetStart()) or p.GetBoundingBox().Contains(t.GetEnd()) for p in pads):
            board.Remove(t)
            ctx["removed"] = t          # KiCad breaks if Python frees it while the board is in use
            return
    raise Skip("no track on a key")


def break_short(board, ctx):
    pos = {}
    for name, x, y in ctx["data"]["left"]["nano_pins"]:
        pos.setdefault(name, page("left", x, y))
    track(board, pos["VCC"], pos["GND"], pcbnew.F_Cu)


def break_label(layer):
    def run(board, ctx):
        tx = {}
        for d in board.GetDrawings():
            if d.GetLayer() == layer and d.GetClass() == "PCB_TEXT":
                t = pcbnew.Cast_to_PCB_TEXT(d)
                tx[t.GetText().strip().upper()] = t
        if "LEFT" not in tx or "DOWN" not in tx:
            raise Skip("no LEFT / DOWN labels on that face")
        tx["LEFT"].SetPosition(tx["DOWN"].GetPosition())
    return run


def break_diode(board, ctx):
    ps = [p for p in first(board, "D1").Pads() if p.IsOnLayer(pcbnew.B_Cu) and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
    if len(ps) != 2:
        raise Skip("D1 has no two B.Cu pads")
    a, b = ps[0].GetNumber(), ps[1].GetNumber()
    ps[0].SetNumber(b)
    ps[1].SetNumber(a)


BREAKS = [("JL pad 2 tied to a neighbouring signal", break_tie), ("a JL moved to F.Cu", break_flip),
          ("J4 pads in the same left-to-right order on both faces", break_jst),
          ("SW1's two F.Cu socket pads swapped", break_swap), ("a track on a key deleted", break_delete),
          ("a track joining VCC and GND", break_short),
          ("a label moved to the wrong pad (B.SilkS)", break_label(pcbnew.B_SilkS)),
          ("a label moved to the wrong pad (F.SilkS)", break_label(pcbnew.F_SilkS)),
          ("D1 reversed on B.Cu", break_diode)]


def one_break(path, ctx, number, base):
    """Break a fresh copy of the board in one way. Prints what the check says; returns 1 if nothing."""
    name, brk = BREAKS[number]
    b = load(path)
    try:
        brk(b, ctx)
    except Skip as e:
        print(f"  SKIPPED  {name}: {e}")
        return 0
    bad, _ = analyse(b, ctx)
    new, gone = [m for m in bad if m not in base], [m for m in base if m not in bad]
    if new or gone:
        print(f"  noticed  {name}: {len(new)} new problems, {len(gone)} gone, e.g. {(new or gone)[0]}")
        return 0
    print(f"  MISSED   {name}")
    return 1


def self_test(path, ctx):
    """Every fault in a process of its own, a few at a time."""
    base, _ = analyse(load(path), ctx)
    print(f"unbroken board: {len(base)} problems", flush=True)

    def run(number):
        r = subprocess.run([sys.executable, __file__, str(path), "--break", str(number)], input=json.dumps(base), capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        told = [line for line in r.stdout.splitlines() if line.startswith("  ")]
        print("\n".join(told) or f"  CRASHED  {BREAKS[number][0]}: {r.stderr[-300:]}", flush=True)
        return r.returncode != 0 or not told

    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        return sum(pool.map(run, range(len(BREAKS))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("board", nargs="?", default=str(PCB / "board" / "nipboard.kicad_pcb"))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--break", type=int, dest="number", help=argparse.SUPPRESS)       # used by --self-test
    a = ap.parse_args()
    pins = cw.Pins(cw.zmk_pin_file(None, cw.zmk_version()))
    ctx = {"data": {s: json.loads((PCB / f"positions_{s}.json").read_text(encoding="utf-8")) for s in SIDES},
           "fw": {s: cw.trace(s, pins)[0] for s in SIDES}}
    if a.number is not None:
        raise SystemExit(one_break(a.board, ctx, a.number, json.load(sys.stdin)))
    if a.self_test:
        raise SystemExit(bool(self_test(a.board, ctx)))
    bad, summary = analyse(load(a.board), ctx)
    bad += cw.errors
    print("\n".join(summary))
    print("\n".join(bad) or "OK: the board is wired correctly as the left half and, turned over, as the right half.")
    raise SystemExit(bool(bad))


if __name__ == "__main__":
    main()
