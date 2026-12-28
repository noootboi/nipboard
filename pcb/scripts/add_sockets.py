"""Put a simple model of each Kailh hot-swap socket into a half's CAD model, and look for clashes.

    "C:/Program Files/FreeCAD 26.3/bin/python.exe" pcb/scripts/add_sockets.py pcb/board/nipboard.kicad_pcb MODEL.FCStd left|right

Give it a COPY of the model: it saves the sockets into that file, as one object called
PCB_Sockets. Run it once per file.

The socket is the Kailh CPG135001S30 (for Choc switches), drawn from Kailh's drawing
KH-PS-1702-35: 9.55 x 6.85 mm overall, as two overlapping blocks, 1.85 mm below the
board (the drawing says 1.80 +/- 0.1, so this allows for the top of the range). The
two pin barrels (2.9 mm across) go 1.2 mm up into the board's holes, and the two
contacts are 0.2 mm thick tabs on the pads. It is near enough to find clashes, not to
make the part.

The board is 1.2 mm thick with its top against the plate (z = 0). The left half has
its sockets on B.Cu, the right half (the same board turned over) on F.Cu.
"""
import sys

sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD as App
import Part

import re  # after FreeCAD, whose import removes an earlier one from this module

V = App.Vector
BOARD = 1.2
DEPTH = 1.85
ORIGIN = (30, 90)  # the board's (30, 90) is the model's (0, 0), as in check_3d.py
# Things the sockets must not touch, as in check_3d.py. The right model's names follow.
NAMES = ["Body", "Body001", "EC11", "TrackpointModule", "TrackpointExtension", "FiveWayBase", "FiveWaySwitch",
         "Battery", "JST_PH", "PowerSwitch", "ResetButton", "NiceNano", "NiceView"]
RIGHT = {"Body": "PlateRight", "Body001": "CaseRight", "FiveWayBase": "FiveWayBaseRight",
         "FiveWayCap": "FiveWayCapRight", "FiveWaySwitchMeasured": "FiveWaySwitchMeasuredRight"}
# From plate revision 7 on, the 5-way switch has another holder. The old parts are still in those models, but hidden.
HOLDER = {"FiveWayBase": "FiveWayCap", "FiveWaySwitch": "FiveWaySwitchMeasured"}


def sockets(pcb):
    """(reference, x, y, angle) of every switch footprint on the board."""
    text = open(pcb, encoding="utf-8").read()
    found = []
    for m in re.finditer(r'\n\t\(footprint "nipboard:Choc_V2_Hotswap(?:_Outer)?"', text):
        end = text.find("\n\t(footprint ", m.end())
        block = text[m.start():end if end > 0 else len(text)]
        at = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", block)
        ref = re.search(r'\(property "Reference" "([^"]+)"', block).group(1)
        found.append((ref, float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)))
    return found


def box(x0, x1, v0, v1, z0, z1):
    """A box in footprint coordinates (v is KiCad's y, pointing down)."""
    return Part.makeBox(x1 - x0, v1 - v0, z1 - z0, V(x0, -v1, z0))


def socket(s):
    """One socket for the B.Cu face (s = 1) or F.Cu face (s = -1), with the board face at z = 0
    and the socket below it. Coordinates are the footprint's, with y turned to point up."""
    parts = [box(-7.45, -2.7, 1.35, 6.0, -DEPTH, 0),     # the block round the pin at (-5, 3.8)
             box(-4.8, 2.15, 3.6, 8.35, -DEPTH, 0),      # the block round the pin at (0, 5.9)
             box(-8.6, -7.45, 2.5, 5.1, -0.2, 0),        # contact 2, on the pad at (-8.5, 3.8)
             box(2.15, 3.6, 4.9, 7.0, -0.2, 0)]          # contact 1, on the pad round (3.5, 5.95)
    for x, v in ((-5, 3.8), (0, 5.9)):
        parts.append(Part.makeCylinder(1.45, 1.2, V(x, -v, 0)))
    shape = parts[0].multiFuse(parts[1:]).removeSplitter()
    if s < 0:
        shape = shape.mirror(V(0, 0, 0), V(1, 0, 0))
    return shape


def main(pcb, model, side):
    right = side == "right"
    one = socket(-1 if right else 1)
    placed = []
    for ref, x, y, angle in sockets(pcb):
        s = one.copy()
        s.rotate(V(0, 0, 0), V(0, 0, 1), angle)                  # KiCad turns anticlockwise as seen from above
        s.translate(V(x - ORIGIN[0], -(y - ORIGIN[1]), 0))
        if right:                                                # the board turned over: x changes sign
            s = s.mirror(V(0, 0, 0), V(1, 0, 0))
        s.translate(V(0, 0, -BOARD))
        placed.append((ref, s))
    doc = App.openDocument(model)
    if doc.getObject("PCB_Sockets"):
        raise SystemExit(f"{model} already has PCB_Sockets")
    obj = doc.addObject("Part::Feature", "PCB_Sockets")
    obj.Shape = Part.makeCompound([s for _, s in placed])
    bad = 0
    new = doc.getObject("FiveWayCap") is not None
    for n in NAMES:
        n = HOLDER.get(n, n) if new else n
        o = doc.getObject(RIGHT.get(n, n + "_R") if right else n)
        if o is None:
            raise SystemExit(f"{side}: {n} is not in the model")
        for ref, s in placed:
            v = sum(s.common(p).Volume for p in o.Shape.Solids if p.BoundBox.intersect(s.BoundBox))
            if v > 0.01:
                print(f"  CLASH {ref} with {n}: {v:.3f} mm3")
                bad += 1
    battery = doc.getObject("Battery_R" if right else "Battery")
    gap = min(battery.Shape.distToShape(s)[0] for _, s in placed)
    low = min(s.BoundBox.ZMin for _, s in placed)
    print(f"{side}: {len(placed)} sockets, lowest at z {low:.2f}, closest to the battery {gap:.2f} mm")
    doc.recompute()
    doc.save()
    App.closeDocument(doc.Name)
    print("CLASH" if bad else "OK: no socket touches anything.")
    return bad


if __name__ == "__main__":
    raise SystemExit(bool(main(*sys.argv[1:4])))
