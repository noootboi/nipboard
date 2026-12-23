"""Lay the tracks, then pour the ground areas. Run with KiCad's Python, after make_board.py:

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/route.py
    ... route.py --pour         keep the tracks, and make the pours and the vias between them again
    ... route.py --save         write the board's tracks to routes.json, for the next time
    ... route.py PATH/TO/freerouting-cli.exe        route the whole board from nothing instead

Without a router it lays the tracks in routes.json, takes away the pieces that break one of the
board's rules, reconnects what that left open by the shortest free path, and widens the tracks that
carry the battery's current. Freerouting must be 2.6.0 or newer, the command-line build:
https://github.com/freerouting/freerouting/releases
"""
import collections
import json
import math
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
import pcbnew

import connect

PCB = pathlib.Path(__file__).resolve().parent.parent
FILE = PCB / "board/nipboard.kicad_pcb"
ROUTES = PCB / "routes.json"
CLI = pathlib.Path(sys.executable).with_name("kicad-cli.exe")
FACES = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}
# Tracks to lay again though they break no rule, because a neighbour needs their place: net and page
# area. FIRST names the nets that are laid before the others. Revision 4 began as revision 3's tracks
# with [("RAW", 147.0, 49.0, 156.5, 52.5)] and ("DISP_CS",): by the USB end, RAW's crossing left no
# room for DISP_CS beside the new edge. The result is saved in routes.json, so both are empty again.
AGAIN = []
FIRST = ()
PAD_GAP = 0.3           # mm from a widened power track to the bare solder pads of other nets: a slip of the iron
POWER_WIDTHS = (0.5, 0.45, 0.4, 0.35, 0.3)          # what a power track is widened to, the first that fits
mm = pcbnew.FromMM


def pour_ground(board):
    edges = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edges)
    ring = edges.Outline(0)
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer), z.SetNet(board.FindNet("GND")), z.SetZoneName("GND")
        z.SetLocalClearance(mm(0.25)), z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.3)), z.SetThermalReliefSpokeWidth(mm(0.5))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)        # until stitch() has joined them
        for i in range(ring.PointCount()):
            z.AppendCorner(ring.CPoint(i), -1)
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def stitch(board, spacing=9.0):
    """Vias that join the two ground pours: first beside the pads that carry the ground
    current, then wherever the nearest one is more than spacing (mm) away, then where a loose
    patch of pour can be joined to the rest. Patches that stay loose are taken away."""
    room = pcbnew.SHAPE_POLY_SET()
    pours = [z.GetFilledPolysList(z.GetFirstLayer()) for z in board.Zones() if not z.GetIsRuleArea()]
    room.Append(pours[0])
    room.BooleanIntersection(pours[1])
    room.Inflate(-mm(0.36), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))   # a 0.6 mm via, all of it on both pours
    keep = pcbnew.SHAPE_POLY_SET()
    for f in board.GetFootprints():
        for p in f.Pads():
            for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                if p.IsOnLayer(layer):
                    keep.Append(p.GetEffectivePolygon(layer))
        if f.GetReference() in ("S1", "S2", "J4"):              # bare metal of a part may lie here
            f.BuildCourtyardCaches()
            keep.Append(f.GetCourtyard(pcbnew.F_CrtYd)), keep.Append(f.GetCourtyard(pcbnew.B_CrtYd))
    for t in board.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            t.TransformShapeToPolygon(keep, pcbnew.F_Cu, 0, mm(0.01), pcbnew.ERROR_INSIDE)
    for d in board.GetDrawings():                           # a hole under a letter makes a label hard to read
        if d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            d.TransformShapeToPolygon(keep, d.GetLayer(), 0, mm(0.01), pcbnew.ERROR_INSIDE)
    keep.Simplify()
    keep.Inflate(mm(0.6), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
    for z in board.Zones():
        if z.GetIsRuleArea() and (z.GetDoNotAllowVias() or z.GetDoNotAllowCopperPour()):
            area = pcbnew.SHAPE_POLY_SET(z.Outline())
            area.Inflate(mm(0.31), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
            keep.BooleanAdd(area)
    room.BooleanSubtract(keep)
    close = pcbnew.SHAPE_POLY_SET(room)         # beside a jumper a via may also be under J3's plastic body
    j3 = board.FindFootprintByReference("J3")
    j3.BuildCourtyardCaches()
    for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        body = pcbnew.SHAPE_POLY_SET(j3.GetCourtyard(layer))
        body.Inflate(mm(0.6), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
        room.BooleanSubtract(body)
    box, step = board.GetBoardEdgesBoundingBox(), mm(0.5)
    free = np.array([(x, y) for x in range(box.GetLeft(), box.GetRight(), step) for y in range(box.GetTop(), box.GetBottom(), step)
                     if room.Contains(pcbnew.VECTOR2I(x, y))], float)
    far = lambda p: np.hypot(free[:, 0] - p.x, free[:, 1] - p.y)
    jumper_vias = []
    for f in board.GetFootprints():             # two vias where one jumper carries all of a half's ground
        for p in f.Pads() if f.GetReference()[:2] in ("JL", "JR") else ():
            if p.GetNetname() != "GND":
                continue
            side = 0 if p.IsOnLayer(pcbnew.F_Cu) else 1
            pad, at = p.GetEffectivePolygon((pcbnew.F_Cu, pcbnew.B_Cu)[side]), p.GetPosition()
            for i in range(pours[side].OutlineCount()):
                patch = pcbnew.SHAPE_POLY_SET(pours[side].Outline(i))
                for h in range(pours[side].HoleCount(i)):
                    patch.AddHole(pours[side].Hole(i, h))
                if not patch.Collide(pad, 0):
                    continue
                there = [t.GetPosition() for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND"] + jumper_vias
                have = sum(patch.Contains(q) or patch.Collide(q, mm(0.32)) for q in there)
                grid = [pcbnew.VECTOR2I(at.x + mm(x / 5), at.y + mm(y / 5)) for x in range(-25, 26) for y in range(-25, 26)]
                spots = sorted((q for q in grid if close.Contains(q) and patch.Contains(q)), key=lambda q: math.hypot(q.x - at.x, q.y - at.y))
                for q in spots:
                    if have < 2 and all(math.hypot(q.x - o.x, q.y - o.y) > mm(1.0) for o in there):
                        there.append(q), jumper_vias.append(q)
                        have += 1
    nearest = np.full(len(free), 1e12)      # from each free place to the nearest ground via
    for t in board.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND":
            nearest = np.minimum(nearest, far(t.GetPosition()))
    for q in jumper_vias:
        nearest = np.minimum(nearest, far(q))
    new = list(jumper_vias)

    def add(i):
        nonlocal nearest
        new.append(pcbnew.VECTOR2I(int(free[i, 0]), int(free[i, 1])))
        nearest = np.minimum(nearest, far(new[-1]))

    for f in board.GetFootprints():
        if f.GetReference()[:2] in ("JL", "JR", "J3", "J4", "J6", "S2"):
            for p in f.Pads():
                if p.GetNetname() == "GND" and len(free):
                    d = np.where(nearest > mm(1.2), far(p.GetPosition()), 1e12)
                    if d.min() < mm(5):
                        add(d.argmin())
    while len(free) and nearest.max() > mm(spacing):
        add(nearest.argmax())
    # Join the patches of both pours into one: a via where a loose patch lies over another one.
    patches = []
    for pour in pours:
        for i in range(pour.OutlineCount()):
            one = pcbnew.SHAPE_POLY_SET(pour.Outline(i))
            for h in range(pour.HoleCount(i)):
                one.AddHole(pour.Hole(i, h))
            patches.append((pour is pours[1], one))
    group = list(range(len(patches)))

    def top(i):
        while group[i] != i:
            i = group[i]
        return i

    def under(p):
        """The patch on each face at this point."""
        return [next((i for i, (back, one) in enumerate(patches) if back == face and one.Contains(p)), None) for face in (False, True)]

    old = [t.GetPosition() for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND"]
    old += [p.GetPosition() for f in board.GetFootprints() for p in f.Pads() if p.GetNetname() == "GND" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
    for p in old + new:
        a, b = under(p)
        if a is not None and b is not None:
            group[top(a)] = top(b)
    over = collections.defaultdict(list)                    # patch in front, patch behind -> the free places
    for i, (x, y) in enumerate(free):
        over[tuple(under(pcbnew.VECTOR2I(int(x), int(y))))].append(i)
    for (a, b), places in sorted(over.items(), key=lambda o: -len(o[1])):
        if a is not None and b is not None and top(a) != top(b):
            add(places[int(nearest[places].argmax())])
            group[top(a)] = top(b)
    main = top(max(range(len(patches)), key=lambda i: patches[i][1].Area()))
    new = [p for p in new if main in [top(i) for i in under(p) if i is not None]]       # not in a patch that stays loose
    net = board.FindNet("GND")
    for p in new:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(p), v.SetNet(net), v.SetWidth(pcbnew.F_Cu, mm(0.6)), v.SetDrill(mm(0.3)), v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        board.Add(v)
    for z in board.Zones():
        if not z.GetIsRuleArea():
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    print(f"{len(new)} vias added between the ground pours")


def finish(board):
    """Pours, the vias between them, a count, and save."""
    pour_ground(board)
    stitch(board)
    board.BuildConnectivity()
    tracks = [t for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
    print(f"{sum(t.GetLength() for t in tracks) / 1e6:.0f} mm of track, {len(board.GetTracks()) - len(tracks)} vias, "
          f"{board.GetConnectivity().GetUnconnectedCount(True)} left unconnected")
    if not pcbnew.SaveBoard(str(FILE), board):
        raise SystemExit(f"couldn't save {FILE}")


def drc(board):
    """KiCad's own check, on a copy."""
    with tempfile.TemporaryDirectory() as tmp:
        here = pathlib.Path(tmp)
        for end in (".kicad_pro", ".kicad_dru"):
            (here / FILE.name).with_suffix(end).write_bytes(FILE.with_suffix(end).read_bytes())
        pcbnew.SaveBoard(str(here / FILE.name), board)
        subprocess.run([str(CLI), "pcb", "drc", "--severity-all", "--format", "json", "-o", str(here / "drc.json"), str(here / FILE.name)],
                       check=True, capture_output=True, timeout=120)
        return json.loads((here / "drc.json").read_text(encoding="utf-8"))


def save_routes(board, file=ROUTES):
    """Every track and via but the vias that stitch() adds, in nanometres."""
    ends = {(p.x, p.y) for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T for p in (t.GetStart(), t.GetEnd())}
    rows = []
    for t in board.GetTracks():
        a, b = t.GetStart(), t.GetEnd()
        if t.Type() != pcbnew.PCB_VIA_T:
            rows.append([t.GetNetname(), "F" if t.GetLayer() == pcbnew.F_Cu else "B", a.x, a.y, b.x, b.y, t.GetWidth()])
        elif t.GetNetname() != "GND" or (a.x, a.y) in ends:
            rows.append([t.GetNetname(), "via", a.x, a.y, t.GetWidth(pcbnew.F_Cu), t.GetDrillValue()])
    pathlib.Path(file).write_text("[\n" + ",\n".join(json.dumps(r) for r in sorted(rows, key=lambda r: [str(v) for v in r])) + "\n]\n", encoding="utf-8")
    print(f"{len(rows)} tracks and vias saved in {pathlib.Path(file).name}")


def lay_routes(board):
    for net, kind, *n in json.loads(ROUTES.read_text(encoding="utf-8")):
        if kind == "via":
            t = pcbnew.PCB_VIA(board)
            t.SetPosition(pcbnew.VECTOR2I(n[0], n[1])), t.SetWidth(pcbnew.F_Cu, n[2]), t.SetDrill(n[3]), t.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        else:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(n[0], n[1])), t.SetEnd(pcbnew.VECTOR2I(n[2], n[3])), t.SetWidth(n[4]), t.SetLayer(FACES[kind])
        code = board.FindNet(net)
        if not code:
            raise SystemExit(f"{ROUTES.name} has a net that the board doesn't: {net}")
        t.SetNet(code)
        board.Add(t)


def drop(board, report, kinds=None, leave=()):
    """Take away the tracks and vias that a report complains about. Returns how many, by net."""
    named = {i["uuid"] for v in report["violations"] if (v["type"] in kinds if kinds else "dangling" not in v["type"]) for i in v["items"]}
    gone = collections.Counter()
    for t in [t for t in board.GetTracks() if t.m_Uuid.AsString() in named and t.GetNetname() not in leave]:
        gone[t.GetNetname()] += 1
        board.Delete(t)
    return gone


def loose_ends(board):
    """Take away tracks and vias that lead nowhere, and cut a track that goes on past its last
    joint back to that joint. The ground's stubs wait for the pours."""
    n = 0
    while True:
        nets, gone, cut = collections.defaultdict(list), [], 0
        for i in [p for f in board.GetFootprints() for p in f.Pads()] + list(board.GetTracks()):
            nets[i.GetNetname()].append(i)
        for t in board.GetTracks():
            if t.GetNetname() == "GND":
                continue
            others = [i for i in nets[t.GetNetname()] if i.m_Uuid.AsString() != t.m_Uuid.AsString() and i.GetBoundingBox().Intersects(t.GetBoundingBox())]
            if t.Type() == pcbnew.PCB_VIA_T:
                faces = {k for k in FACES.values() for i in others if i.IsOnLayer(k) and i.HitTest(t.GetPosition())}
                if len(faces) < 2:
                    gone.append(t)
                continue
            here = [i for i in others if i.IsOnLayer(t.GetLayer())]
            ends = [pcbnew.VECTOR2I(p.x, p.y) for p in (t.GetStart(), t.GetEnd())]     # copies: KiCad's own change with the track
            loose = [p for p in ends if not any(i.HitTest(p) for i in here)]
            if len(loose) == 2:
                gone.append(t)
            elif loose:
                a, b = ends if loose[0] == ends[0] else ends[::-1]
                dx, dy = b.x - a.x, b.y - a.y
                at = [((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy) for i in here
                      for p in ((i.GetStart(), i.GetEnd()) if i.Type() == pcbnew.PCB_TRACE_T else (i.GetPosition(),)) if t.HitTest(p)]
                at = min(at, default=1)
                if (1 - at) * math.hypot(dx, dy) < mm(0.05):    # nothing joins it on the way
                    gone.append(t)
                elif at * math.hypot(dx, dy) > 2:
                    t.SetStart(pcbnew.VECTOR2I(round(a.x + dx * at), round(a.y + dy * at))), t.SetEnd(b)
                    cut += 1
        if not gone and not cut:
            return n
        n += len(gone) + cut
        for t in gone:
            board.Delete(t)


def widen(board):
    """Make each piece of a power track as wide as its neighbours and the board's edge allow."""
    b = connect.Board(board)
    room = {}
    for w in POWER_WIDTHS:
        p = pcbnew.SHAPE_POLY_SET(b.edge)
        p.Deflate(mm(connect.EDGE + 0.005), connect.ROUND, mm(0.005))
        room[w] = p
    pads = [(p, k, p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH) for p in b.pads for k in FACES.values() if p.IsOnLayer(k) or p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH]
    near = lambda q, box: q.GetBoundingBox().Intersects(box)

    def fits(track, width):
        track.SetWidth(mm(width))
        face, box = track.GetLayer(), track.GetBoundingBox()
        box.Inflate(mm(0.4))
        me = pcbnew.SHAPE_POLY_SET()
        track.TransformShapeToPolygon(me, face, 0, mm(0.005), pcbnew.ERROR_OUTSIDE)
        out = pcbnew.SHAPE_POLY_SET(me)
        out.BooleanSubtract(room[width])
        if out.OutlineCount():
            return False
        for q, k, hole in pads:
            if k == face and near(q, box) and (hole or q.GetNetname() != track.GetNetname()):
                p = pcbnew.SHAPE_POLY_SET()
                q.TransformShapeToPolygon(p, k, mm(0.255 if hole else PAD_GAP + 0.005), mm(0.005), pcbnew.ERROR_OUTSIDE)
                p.BooleanIntersection(me)
                if p.OutlineCount():
                    return False
        for q in board.GetTracks():
            if q.IsOnLayer(face) and q.GetNetname() != track.GetNetname() and near(q, box):
                p = pcbnew.SHAPE_POLY_SET()
                q.TransformShapeToPolygon(p, face, mm(0.205), mm(0.005), pcbnew.ERROR_OUTSIDE)
                p.BooleanIntersection(me)
                if p.OutlineCount():
                    return False
        return True

    total = collections.Counter()
    for t in [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and "Power" in t.GetNetClassName()]:
        old, a, c = t.GetWidth(), t.GetStart(), t.GetEnd()
        n = max(1, round(t.GetLength() / mm(1.0)))
        cut = [pcbnew.VECTOR2I(round(a.x + (c.x - a.x) * i / n), round(a.y + (c.y - a.y) * i / n)) for i in range(n + 1)]
        parts = []                      # in 1 mm steps, then equal neighbours joined again
        for p, q in zip(cut, cut[1:]):
            t.SetStart(p), t.SetEnd(q)
            w = next((mm(w) for w in POWER_WIDTHS if mm(w) > old and fits(t, w)), old)
            if parts and parts[-1][2] == w:
                parts[-1][1] = q
            else:
                parts.append([p, q, w])
        for i, (p, q, w) in enumerate(parts):
            s = t if i == 0 else pcbnew.PCB_TRACK(board)
            s.SetStart(p), s.SetEnd(q), s.SetWidth(w)
            if i:
                s.SetLayer(t.GetLayer()), s.SetNet(t.GetNet()), board.Add(s)
            total[t.GetNetname(), w / 1e6] += s.GetLength() / 1e6
    for net in sorted({n for n, _ in total}):
        print(f"  {net:9}" + ", ".join(f"{mm_:.0f} mm at {w}" for (n, w), mm_ in sorted(total.items(), key=lambda i: -i[0][1]) if n == net))


def reuse():
    board = pcbnew.LoadBoard(str(FILE))
    if board.GetTracks():
        raise SystemExit(f"{FILE.name} already has tracks. Run make_board.py first.")
    lay_routes(board)
    for _ in range(4):
        gone = drop(board, drc(board))
        if not gone:
            break
        print("taken away, they broke a rule: " + ", ".join(f"{n} {k}" for n, k in gone.items()))
    for net, x0, y0, x1, y1 in AGAIN:
        for t in [t for t in board.GetTracks() if t.GetNetname() == net]:
            if all(x0 < p.x / 1e6 < x1 and y0 < p.y / 1e6 < y1 for p in (t.GetStart(), t.GetEnd())):
                board.Delete(t)
    failed = connect.connect_all(board, drc(board), leave=("GND",), first=FIRST)     # the pours connect the ground
    print(f"{loose_ends(board)} loose pieces taken away or cut short")
    if failed:
        raise SystemExit("some connections have no free path; the board is not changed")
    print("power tracks:")
    widen(board)
    finish(board)


def pour_again():
    """Take off the pours and the ground vias that stitch() added, and do both again."""
    board = pcbnew.LoadBoard(str(FILE))
    ends = {(p.x, p.y) for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T for p in (t.GetStart(), t.GetEnd())}
    for t in [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND"
              and (t.GetPosition().x, t.GetPosition().y) not in ends]:
        board.Delete(t)
    for z in [z for z in board.Zones() if not z.GetIsRuleArea()]:
        board.Delete(z)
    finish(board)


def shrink_edges(board, by):
    """Pull the board's edges in a little. Freerouting keeps tracks only its normal
    clearance from an edge, and this makes that up to the board's edge clearance."""
    edges = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edges)
    for d in list(board.GetDrawings()):
        if d.GetLayer() == pcbnew.Edge_Cuts:
            board.Delete(d)
    edges.Inflate(-mm(by), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
    for ring in [edges.Outline(0)] + [edges.Hole(0, i) for i in range(edges.HoleCount(0))]:
        pts = [ring.CPoint(i) for i in range(ring.PointCount())]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(a), s.SetEnd(b), s.SetLayer(pcbnew.Edge_Cuts), s.SetWidth(mm(0.1))
            board.Add(s)


def main(router, passes="100"):
    board = pcbnew.LoadBoard(str(FILE))
    if board.GetTracks():
        raise SystemExit(f"{FILE.name} already has tracks. Run make_board.py first.")
    with tempfile.TemporaryDirectory() as tmp:
        dsn, ses = pathlib.Path(tmp) / "nipboard.dsn", pathlib.Path(tmp) / "nipboard.ses"
        smaller = pcbnew.LoadBoard(str(FILE))
        shrink_edges(smaller, 0.17)
        if not pcbnew.ExportSpecctraDSN(smaller, str(dsn)):
            raise SystemExit("KiCad couldn't export the board for routing")
        run = subprocess.run([router, "-de", str(dsn), "-do", str(ses), "--gui.enabled=false",
                              "--usage_and_diagnostic_data.disable_analytics=true", f"--router.autorouter.max_passes={passes}"],
                             capture_output=True, text=True, cwd=tmp, timeout=1500)
        if not ses.exists():
            raise SystemExit(run.stdout[-3000:] + run.stderr[-3000:])
        print("\n".join(line for line in run.stdout.splitlines() if "ERROR" in line or "completed" in line.lower())[-1500:])
        if not pcbnew.ImportSpecctraSES(board, str(ses)):
            raise SystemExit("KiCad couldn't read the routed board")
    for t in board.GetTracks():         # it narrows a few short pieces: KiCad's check says if that was needed
        if t.Type() != pcbnew.PCB_VIA_T and t.GetWidth() < mm(0.2):
            t.SetWidth(mm(0.2))
    finish(board)


if __name__ == "__main__":
    if sys.argv[1:] == ["--save"]:
        save_routes(pcbnew.LoadBoard(str(FILE)))
    elif sys.argv[1:] == ["--pour"]:
        pour_again()
    else:
        main(*sys.argv[1:]) if sys.argv[1:] else reuse()
