"""Find the narrowest copper on the way from the battery to everything it feeds, on both halves.

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/check_power.py [board.kicad_pcb]

For each stretch between two parts it shaves every edge of the net's copper back until the two
pads are no longer joined. Twice what was shaved off is the width of the narrowest place. That
counts tracks, pads, pours and the vias between the faces, whichever way round is widest.
Then it works out the resistance of the copper from the battery's plug lead to the controller, and
prints how many vias join the two ground pours, and the tracks under the aerial.
"""
import collections
import math
import pathlib
import sys

import numpy as np
import pcbnew

PCB = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PCB / "scripts"))
import make_schematic

FACES = (pcbnew.F_Cu, pcbnew.B_Cu)
mm = pcbnew.FromMM
# Narrowest copper allowed, in mm. The board can carry no more than S1, which is rated 0.3 A, and
# 0.25 mm of 35 um copper carries more than twice that. The tracks are 0.5 mm wherever there is room.
NEED = {"battery": 0.25, "small": 0.25}
MAX_OHM = 0.25                              # battery + to the controller's RAW pin: 75 mV at 0.3 A
SHEET, VIA_OHM = 0.0172 / 35, 0.001         # ohm per square of 35 um copper, and one via
MIN_STITCH = 25
# The tracks under the aerial, mm and vias, that revision 3 had: there is no other way to the last pins
AERIAL_MAX = 90.0, 8
AERIAL_CLEAR = 3.95                         # mm round the aerial's area without any poured ground
VIA_TO_PAD = 0.295                          # mm from a battery via to the bare jumper pads of other nets
GROUND_VIAS = 2                             # vias that take a half's ground current from its one jumper


class Copper:
    def __init__(self, board):
        self.board, self.nets = board, {}

    def net(self, name):
        """The net's copper on each face, and the places where the faces are joined."""
        if name not in self.nets:
            faces = {}
            for face in FACES:
                p = pcbnew.SHAPE_POLY_SET()
                for f in self.board.GetFootprints():
                    for pad in f.Pads():
                        if pad.GetNetname() == name and pad.IsOnLayer(face):
                            p.Append(pad.GetEffectivePolygon(face))
                for t in self.board.GetTracks():
                    if t.GetNetname() == name and t.IsOnLayer(face):
                        t.TransformShapeToPolygon(p, face, 0, mm(0.002), pcbnew.ERROR_INSIDE)
                for z in self.board.Zones():
                    if z.GetNetname() == name and z.IsOnLayer(face):
                        p.Append(z.GetFilledPolysList(face))
                p.Simplify()
                faces[face] = p
            joins = [t.GetPosition() for t in self.board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == name]
            joins += [p.GetPosition() for f in self.board.GetFootprints() for p in f.Pads()
                      if p.GetNetname() == name and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
            self.nets[name] = faces, joins
        return self.nets[name]

    def joined(self, name, a, b, width):
        """Is there a way from pad a to pad b that is this wide everywhere?"""
        faces, joins = self.net(name)
        group, islands = {}, []
        for face in FACES:
            p = pcbnew.SHAPE_POLY_SET(faces[face])
            p.Inflate(-mm(width / 2), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.002))
            for i in range(p.OutlineCount()):
                one = pcbnew.SHAPE_POLY_SET(p.Outline(i))
                for h in range(p.HoleCount(i)):
                    one.AddHole(p.Hole(i, h))
                group[len(islands)] = len(islands)
                islands.append((face, one))

        def top(i):
            while group[i] != i:
                i = group[i]
            return i

        def at(point, only=None):
            return [i for i, (face, p) in enumerate(islands) if only in (None, face) and p.Contains(point)]

        for j in joins:
            here = at(j)
            for i in here[1:]:
                group[top(i)] = top(here[0])
        ends = [{top(i) for i in at(p.GetPosition(), None if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else face)} for p, face in (a, b)]
        return bool(ends[0] & ends[1])

    def narrowest(self, name, a, b):
        low, high = 0.0, 3.0
        if not self.joined(name, a, b, 0.02):
            return 0.0
        while high - low > 0.02:
            m = (low + high) / 2
            low, high = (m, high) if self.joined(name, a, b, m) else (low, m)
        return low


def resistance(board, net, a, b):
    """Ohms from pad a to pad b through the net's tracks and vias, each track cut at its joints."""
    group = {}

    def top(i):
        while group.setdefault(i, i) != i:
            i = group[i]
        return i

    tracks = [t for t in board.GetTracks() if t.GetNetname() == net]
    lines = [t for t in tracks if t.Type() != pcbnew.PCB_VIA_T]
    vias = [t for t in tracks if t.Type() == pcbnew.PCB_VIA_T]
    pads = [p for f in board.GetFootprints() for p in f.Pads() if p.GetNetname() == net]
    joints = {i: [(0.0, (i, 0)), (1.0, (i, 1))] for i in range(len(lines))}
    ends = [(i, k, pcbnew.VECTOR2I(p.x, p.y)) for i, t in enumerate(lines) for k, p in enumerate((t.GetStart(), t.GetEnd()))]

    def meet(i, p, node):
        """Something joins track i at point p."""
        s, e = lines[i].GetStart(), lines[i].GetEnd()
        dx, dy = e.x - s.x, e.y - s.y
        f = min(1.0, max(0.0, ((p.x - s.x) * dx + (p.y - s.y) * dy) / (dx * dx + dy * dy or 1)))
        joints[i].append((f, node))

    for i, k, p in ends:
        for j, t in enumerate(lines):
            if i != j and t.GetLayer() == lines[i].GetLayer() and t.HitTest(p):
                meet(j, p, (i, k))
        for n, q in enumerate(pads):
            if q.IsOnLayer(lines[i].GetLayer()) and q.HitTest(p, lines[i].GetWidth() // 2):
                group[top((i, k))] = top(("pad", n))
    for n, q in enumerate(pads):                            # and tracks that run on across a pad
        for i, t in enumerate(lines):
            if q.IsOnLayer(t.GetLayer()) and t.HitTest(q.GetPosition()):
                meet(i, q.GetPosition(), ("pad", n))
    for n, q in enumerate(pads):                            # and pads that overlap, such as J6's with their plated hole
        for m, r in enumerate(pads[:n]):
            if any(q.IsOnLayer(k) and r.IsOnLayer(k) and q.GetEffectivePolygon(k).Collide(r.GetEffectivePolygon(k), 0) for k in FACES):
                group[top(("pad", n))] = top(("pad", m))
    parts = []                                              # node, node, ohm
    for n, v in enumerate(vias):
        for face in FACES:
            parts.append((("via", n, FACES[0]), ("via", n, FACES[1]), VIA_OHM)) if face == FACES[0] else None
            for i, t in enumerate(lines):
                if t.GetLayer() == face and t.HitTest(v.GetPosition()):
                    meet(i, v.GetPosition(), ("via", n, face))
    for i, js in joints.items():
        js.sort(key=lambda j: j[0])
        squares = lines[i].GetLength() / lines[i].GetWidth()
        parts += [(m, n, max(1e-9, (g - f) * squares * SHEET)) for (f, m), (g, n) in zip(js, js[1:])]
    nodes = collections.defaultdict(lambda: len(nodes))
    parts = [(nodes[top(m)], nodes[top(n)], r) for m, n, r in parts if top(m) != top(n)]
    find = lambda pad: nodes[top(("pad", next(n for n, q in enumerate(pads) if q.m_Uuid.AsString() == pad.m_Uuid.AsString())))]
    s, e = find(a[0]), find(b[0])
    g = np.zeros((len(nodes), len(nodes)))
    for m, n, r in parts:
        g[m, m] += 1 / r; g[n, n] += 1 / r; g[m, n] -= 1 / r; g[n, m] -= 1 / r
    current = np.zeros(len(nodes))
    current[s], current[e] = 1, -1
    volts = np.linalg.lstsq(g, current, rcond=1e-15)[0]
    if np.abs(g @ volts - current).max() > 1e-6:
        raise SystemExit(f"{net}: the two pads aren't joined by tracks")
    return volts[s] - volts[e]


def main(path=PCB / "board/nipboard.kicad_pcb"):
    board = pcbnew.LoadBoard(str(path))
    copper, bad, grounds = Copper(board), [], []
    fp = {f.GetReference(): f for f in board.GetFootprints()}
    for side, face, turned in (("left", pcbnew.B_Cu, False), ("right", pcbnew.F_Cu, True)):
        def pad(ref, number):
            return next((p, face) for p in fp[ref].Pads() if p.GetNumber() == number
                        and (p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and p.GetDrillSizeX() > mm(0.5) or p.IsOnLayer(face) and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD))
        # the jumpers that are closed on this half: signal -> (jumper, controller hole)
        jumper = {}
        k = 0
        for s, hole, net in make_schematic.jumpers():
            if s == ("R" if turned else "L"):
                k += 1
                if hole.startswith("HOLE_"):
                    jumper[net] = f"J{s}{k}", hole[5:]
        grounds.append((side, face, jumper["GND"][0]))
        ways = [("battery +, plug lead to switch", "BAT_PLUS", pad("J6", "1"), pad("S1", "1"), "battery")]
        for net, first, label in (("RAW", pad("S1", "2"), "switch"), ("GND", pad("J6", "2"), "battery -"), ("VCC", None, "")):
            j, hole = jumper[net]
            if first:
                ways.append((f"{label} to its jumper", net, first, pad(j, "2"), "battery"))
            ways.append((f"{net} jumper to the controller", "HOLE_" + hole, pad(j, "1"), pad("U1", hole), "battery"))
        v, g = pad(jumper["VCC"][0], "2"), pad(jumper["GND"][0], "2")
        ways += [("3.3 V to the display", "VCC", v, pad("J2", "3"), "battery"), ("3.3 V to the TrackPoint", "VCC", v, pad("J4", "2"), "small"),
                 ("ground to the TrackPoint", "GND", g, pad("J4", "5"), "small"), ("ground to the encoder", "GND", g, pad("J3", "2"), "small")]
        for label, net, a, b, kind in ways:
            w = copper.narrowest(net, a, b)
            print(f"{side:5} {label:36} {w:.2f} mm at its narrowest")
            if w < NEED[kind] - 0.02:           # the search stops within 0.02 mm
                bad.append(f"{side}: {label}: only {w:.2f} mm wide, needs {NEED[kind]}")
        ohm = [resistance(board, net, a, b) for label, net, a, b, kind in ways if "battery +" in label or "switch to" in label or "RAW jumper" in label]
        print(f"{side:5} battery + to the controller: {' + '.join('%.3f' % o for o in ohm)} = {sum(ohm):.3f} ohm, {sum(ohm) * 300:.0f} mV at 0.3 A")
        if sum(ohm) > MAX_OHM or len(ohm) != 3:
            bad.append(f"{side}: battery + to the controller is {sum(ohm):.3f} ohm, the limit is {MAX_OHM}")
    # ground vias that touch both pours
    pours = {z.GetFirstLayer(): z.GetFilledPolysList(z.GetFirstLayer()) for z in board.Zones() if not z.GetIsRuleArea()}
    both = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND"
            and len(pours) == 2 and all(p.Collide(t.GetPosition(), mm(0.32)) for p in pours.values())]
    print(f"{len(both)} vias join the two ground pours, which are " + " and ".join(f"{p.OutlineCount()} piece(s), {p.Area() / 1e12:.0f} mm2" for p in pours.values()))
    if len(both) < MIN_STITCH:
        bad.append(f"only {len(both)} vias join the ground pours, needs {MIN_STITCH}")
    # copper under the aerial
    u = fp["U1"]
    t, at = math.radians(u.GetOrientationDegrees()), u.GetPosition()

    def area(x, y0, y1):
        p = pcbnew.SHAPE_POLY_SET()
        p.NewOutline()
        for u, v in ((-x, y0), (x, y0), (x, y1), (-x, y1)):
            p.Append(pcbnew.VECTOR2I(int(at.x + mm(u) * math.cos(t) + mm(v) * math.sin(t)), int(at.y - mm(u) * math.sin(t) + mm(v) * math.cos(t))))
        return p

    under, round_it = area(4.15, 9.85, 16.45), area(6.4 + AERIAL_CLEAR, 9.8 - AERIAL_CLEAR, 16.5 + AERIAL_CLEAR)
    length = lambda t: sum(under.Contains(pcbnew.VECTOR2I(int(t.GetStart().x + (t.GetEnd().x - t.GetStart().x) * (i + 0.5) / 100), int(t.GetStart().y + (t.GetEnd().y - t.GetStart().y) * (i + 0.5) / 100)))
                           for i in range(100)) / 100 * t.GetLength() / 1e6
    tracks = sum(length(t) for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T)
    vias = sum(under.Contains(t.GetPosition()) for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    poured = 0
    for p in pours.values():
        p = pcbnew.SHAPE_POLY_SET(p)
        p.BooleanIntersection(round_it)
        poured += p.Area() / 1e12
    print(f"under the aerial: {tracks:.1f} mm of track, {vias} vias; {poured:.2f} mm2 of pour within {AERIAL_CLEAR:.0f} mm of it")
    if tracks > AERIAL_MAX[0] + 0.5 or vias > AERIAL_MAX[1] or poured > 0.01:
        bad.append("more copper at the aerial than there should be")
    # battery vias beside bare solder pads, where a slip of the iron could join them
    gaps = []
    for v in board.GetTracks():
        if v.Type() == pcbnew.PCB_VIA_T and v.GetNetname() in ("BAT_PLUS", "RAW"):
            for ref, f in fp.items():
                for p in f.Pads() if ref[:2] in ("JL", "JR") else ():
                    if p.GetNetname() != v.GetNetname():
                        face = next(k for k in FACES if p.IsOnLayer(k))
                        poly = p.GetEffectivePolygon(face)
                        away = math.sqrt(poly.SquaredDistance(v.GetPosition(), False)) / 1e6
                        gaps.append((away - v.GetWidth(face) / 2e6, v.GetNetname(), ref, p.GetNetname()))
    print("battery vias to the jumpers' bare pads: " + ", ".join(f"{g:.2f} {net} to {ref} ({other})" for g, net, ref, other in sorted(gaps)[:3]))
    bad += [f"a {net} via is only {g:.2f} mm from {ref}'s pad on {other}" for g, net, ref, other in sorted(gaps) if g < VIA_TO_PAD]
    # the one jumper that carries each half's ground
    for side, face, ref in grounds:
        pad = next(p for p in fp[ref].Pads() if p.GetNetname() == "GND").GetEffectivePolygon(face)
        n = 0
        for i in range(pours[face].OutlineCount()):
            patch = pcbnew.SHAPE_POLY_SET(pours[face].Outline(i))
            for h in range(pours[face].HoleCount(i)):
                patch.AddHole(pours[face].Hole(i, h))
            if patch.Collide(pad, 0):
                n += sum(patch.Contains(v.GetPosition()) or patch.Collide(v.GetPosition(), mm(0.32)) for v in both)
        print(f"{side:5} {ref} takes the controller's ground through {n} vias")
        if n < GROUND_VIAS:
            bad.append(f"{side}: only {n} vias at {ref}, needs {GROUND_VIAS}")
    print("\n".join(bad) or "OK: the power path is wide enough on both halves.")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:2]))
