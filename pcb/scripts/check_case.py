"""Lower the finished board, with every part on it, straight down into the real case, on both halves.

    "C:/Program Files/FreeCAD 26.3/bin/python.exe" pcb/scripts/check_case.py LEFT.FCStd RIGHT.FCStd [board.kicad_pcb]

Give it COPIES of the models. check_outline.py and check_fit.py compare flat outlines at one
height, or on a 1 mm grid. This one cuts the case itself every 0.1 mm, from the floor to the rim:

  sideways  on its way down each part passes everything of the case that is above its lower
            end, so its distance to all of that together is the room it has
  below     the height between a part and whatever is under it: case, battery, TrackPoint

Positions come from the board file, sizes from the makers' drawings (upper limits). The board
is taken 10 percent thicker than drawn, which the maker allows, so all parts sit lower.
"""
import sys

sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD
import MeshPart

# These come after FreeCAD, which clears earlier names when it loads.
import concurrent.futures
import pathlib
import re
import sys

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

PCB = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PCB / "scripts"))
import check_fit
import check_outline

THICK = 1.32                    # 1.2 mm plus 10 percent
FLOOR, RIM, STEP = -12.4, 8.0, 0.1
# Room needed (mm). Sideways: a print's error 0.2 and the board in the plate 0.125, and some for how
# straight a part is soldered on. Below: the battery and the board lie on the case, so only its print counts.
MIN_SIDE, MIN_BELOW, MIN_BOARD_BELOW = 0.4, 0.2, 0.05
RIGHT = {"Body001": "CaseRight"}
UNDER = ["Battery", "TrackpointModule"]     # they lie in the case before the board goes in

flat = lambda x0, y0, x1, y1: box(x0, y0, x1, y1)
socket = Polygon([(x, -y) for x, y in check_fit.SOCKET_BODY])
# reference: [(name, outline in the footprint's axes with y down, height below the board)]. A
# negative number is the height of its lower end in the case: a switch hangs from the plate, and
# its posts end at z = -2.9 whatever the board's thickness.
PARTS = {
    r"SW\d+$": [("socket", socket, 1.95), ("leg", Point(5, -5.15).buffer(0.8), -3.0), ("post", Point(0, 0).buffer(2.4), -3.0)],
    r"D\d+$": [("diode", flat(-2.0, -0.9, 2.0, 0.9), 1.35)],
    r"R\d+$": [("resistor", flat(-1.5, -0.75, 1.5, 0.75), 0.65)],
    r"J[LR]\d+$": [("solder", flat(-1.05, -0.65, 1.05, 0.65), 0.6)],
    r"J[34]$": [("connector", flat(-4.15, -3.05, 4.15, 3.05), check_fit.CONNECTOR_HEIGHT)],
    r"J6$": [("solder", flat(-2.2, -1.5, 2.2, 1.5), 1.0)],
    r"U1$": [("socket tail", None, 2.0)],
    r"J[125]$": [("wire end", None, 1.0)],
    # the handle in every position; the slot in the wall is made for it
    r"S1$": [("body", flat(-3.35, -1.0, 3.35, 1.6), 1.5), ("leads", flat(-4.15, -2.18, 4.15, 1.73), 0.4), ("handle", flat(-1.4, 1.6, 1.4, 3.16), 1.2)],
    r"S2$": [("body", flat(-1.75, -1.45, 1.75, 1.45), 1.35), ("leads", flat(-2.5, -1.25, 2.5, 1.25), 0.4), ("plunger", flat(-0.85, 1.45, 0.85, 2.1), 1.2)],
}


def footprints(path):
    """[(reference, x, y, angle, on B.Cu, [(pad x, pad y)])] in the footprint's own axes."""
    out = []
    for block in re.split(r"\n\t\(footprint ", pathlib.Path(path).read_text(encoding="utf-8"))[1:]:
        block = block.split("\n\t)")[0]
        at = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", block)
        pads = [(float(m[1]), float(m[2])) for m in re.finditer(r'\n\t\t\(pad "[^"]*" thru_hole \w+\s+\(at ([-\d.]+) ([-\d.]+)', block)]
        out.append((re.search(r'\(property "Reference" "([^"]+)"', block)[1], float(at[1]), float(at[2]), float(at[3] or 0),
                    '\n\t\t(layer "B.Cu")' in block, pads))
    return out


def shapes(path, right):
    """[(name, outline in left-half CAD axes, height)] of everything under the board."""
    out = []
    for ref, X, Y, angle, below, pads in footprints(path):
        if ref[:2] in ("JL", "JR") and (ref[:2] == "JR") != right:
            continue                        # only one side's jumpers are underneath
        found = [v for k, v in PARTS.items() if re.match(k, ref)]
        if not found:
            raise SystemExit(f"check_case.py doesn't know the size of {ref}")
        for name, shape, high in found[0]:
            shape = shape or unary_union([Point(p).buffer(0.8) for p in pads])
            if right:                       # soldered to the other face: seen from the page, mirrored
                shape = affinity.scale(shape, -1, 1, origin=(0, 0))
            shape = affinity.rotate(shape, -angle, origin=(0, 0))       # y points down here
            out.append((f"{ref} {name}", affinity.affine_transform(shape, [1, 0, 0, -1, X - 30, 90 - Y]), high))
    return out


def slices(shape, right):
    """[(z, area of the solid at that height)] from the floor up, in left-half axes."""
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.15)
    level = {round(f.BoundBox.ZMin, 4) for f in shape.Faces if f.BoundBox.ZLength < 1e-4}
    zs = {round(FLOOR + STEP * i + 0.0137, 4) for i in range(int((RIM - FLOOR) / STEP) + 1)}
    zs |= {round(z + e, 4) for z in level for e in (-0.003, 0.003)}
    b = shape.BoundBox
    zs = sorted(z for z in zs if b.ZMin < z < b.ZMax)
    up = FreeCAD.Vector(0, 0, 1)
    out = []
    for z, loops in zip(zs, mesh.crossSections([(FreeCAD.Vector(0, 0, z), up) for z in zs], 0.0005)):
        area = Polygon()
        for w in loops:
            if len(w) > 3:
                area = area.symmetric_difference(Polygon([(-p.x if right else p.x, p.y) for p in w]).buffer(0))
        out.append((z, area))
    return out


def gap(a, b):
    """Distance, or minus the overlapping area."""
    return a.distance(b) if not a.intersects(b) else -a.intersection(b).area


def half(model, side, path):
    right, bad, lines = side == "right", [], []
    doc = FreeCAD.openDocument(model)
    cut = {n: slices(doc.getObject((RIGHT.get(n, n + "_R")) if right else n).Shape, right) for n in ["Body001"] + UNDER}
    FreeCAD.closeDocument(doc.Name)
    case = cut["Body001"]
    above, total = [], Polygon()            # above[i]: everything of the case at height i or higher
    for z, area in reversed(case):
        total = total.union(area)
        above.append((z, total))
    above.reverse()
    found = check_outline.rings(check_outline.read_edges(path), bad.append)
    board = found[0][1]
    for _, p in found[1:]:
        board = board.difference(p)
    todo = [("board", board, 0.0)] + shapes(path, right)
    side_room, under_room = [], []
    for name, shape, high in todo:
        z0 = -THICK - high if high >= 0 else high
        side_room.append((gap(shape, next(a for z, a in above if z >= z0)), name))
        for n, levels in cut.items():       # the highest thing below the part's lower end
            near = shape.buffer(0.1 if name != "board" else 0)
            top = max((z for z, a in levels if z < z0 and a.intersects(near)), default=FLOOR)
            under_room.append((z0 - top, name, "case" if n == "Body001" else n))
            if n != "Body001" and any(z >= z0 and a.intersects(near) for z, a in levels):
                bad.append(f"{side}: {name} is inside the {n}")
    lines.append(f"{side}: {len(todo)} shapes, {len(case)} cuts through the case")
    for kind, room, least in (("sideways", side_room, MIN_SIDE), ("below", under_room, MIN_BELOW)):
        room.sort(key=lambda r: r[0])
        lines.append(f"  {kind}: " + ", ".join(f"{r[0]:.2f} {' over '.join(r[1:])}" for r in room[:7]))
        bad += [f"{side}: {' over '.join(r[1:])} has {r[0]:.3f} mm {kind}, needs {least if r[1] != 'board' or kind == 'sideways' else MIN_BOARD_BELOW}"
                for r in room if r[0] < (least if r[1] != "board" or kind == "sideways" else MIN_BOARD_BELOW)]
    return lines, bad


def main(left, right, path=str(PCB / "board" / "nipboard.kicad_pcb")):
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        jobs = [pool.submit(half, m, s, path) for m, s in ((left, "left"), (right, "right"))]
        out = [j.result() for j in jobs]
    for lines, _ in out:
        print("\n".join(lines))
    bad = [b for _, bs in out for b in bs]
    print("\n".join(bad) or "OK: the board and its parts go straight down into both halves.")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:4]))
