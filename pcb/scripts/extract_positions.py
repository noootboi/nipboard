"""Measure everything the PCB has to fit, from the FreeCAD model of one half.

    "C:/Program Files/FreeCAD 26.3/bin/python.exe" pcb/scripts/extract_positions.py MODEL.FCStd left  pcb/positions_left.json
    "C:/Program Files/FreeCAD 26.3/bin/python.exe" pcb/scripts/extract_positions.py MODEL.FCStd right pcb/positions_right.json

Give it a COPY of the model. It saves nothing back, but opening the original
could clash with FreeCAD. All numbers are millimetres in the model's own axes
(x right, y towards the back, z up, seen from above), with z = 0 at the
underside of the plate. Angles are anticlockwise. KiCad's y axis points down,
so flip y and keep the angle when placing parts.
"""
import sys

sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD
import Part

# These come after FreeCAD, which clears earlier names when it loads.
import json
import math
import sys

V = FreeCAD.Vector
BOARD = (-1.6, 0.0)      # the space the board takes
BELOW = (-3.5, -1.6)     # the space for parts soldered underneath


def r(v, n=3):
    return round(v, n) + 0.0


def solid_boxes(shape, z0, z1):
    """Bounding boxes of whatever part of the shape lies between z0 and z1."""
    b = shape.BoundBox
    if b.ZMin >= z1 - 0.01 or b.ZMax <= z0 + 0.01:
        return []
    cut = shape.common(Part.makeBox(400, 400, z1 - z0 - 0.02, V(-200, -200, z0 + 0.01)))
    return [[r(s.BoundBox.XMin, 2), r(s.BoundBox.YMin, 2), r(s.BoundBox.XMax, 2), r(s.BoundBox.YMax, 2)]
            for s in cut.Solids]


def loops(shape, z):
    """Outlines cut by a horizontal plane, largest first, as points."""
    out = []
    for w in shape.slice(V(0, 0, 1), z):
        pts = []
        for e in w.OrderedEdges:
            n = 2 if isinstance(e.Curve, (Part.Line, Part.LineSegment)) else max(4, int(e.Length / 0.5))
            p = e.discretize(n)
            if e.Orientation == "Reversed":
                p = p[::-1]
            pts += p[:-1]
        out.append((abs(Part.Face(w).Area), [[r(p.x), r(p.y)] for p in pts]))
    return sorted(out, key=lambda t: -t[0])


def pose(doc, name, right):
    """Centre and angle of a switch. A right-half part is a link that moves the
    already placed left-half part, so the two placements are combined."""
    p = doc.getObject(name).Placement
    if right:
        p = doc.getObject(name + "_R").Placement * p
    d = p.Rotation.multVec(V(1, 0, 0))
    return r(p.Base.x), r(p.Base.y), r(math.degrees(math.atan2(d.y, d.x)), 2)


# nice!nano pins seen from above, components up, USB at the back: each row from
# the USB end to the front. Neither half's controller is mirrored.
NANO_LEFT = ["D1", "D0", "GND", "GND", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9"]
NANO_RIGHT = ["RAW", "GND", "RST", "VCC", "D21", "D20", "D19", "D18", "D15", "D14", "D16", "D10"]
# The middle pads are level with D7, this far (in 2.54 mm steps) in from its row.
NANO_MIDDLE = {"101": 1, "102": 2, "107": 3}


def name_nano_pins(points):
    """Give the 24 pins and 3 middle pads their names, as a list of [name, x, y]."""
    pts = sorted(points)
    rows = [sorted(pts[:12], key=lambda p: -p[1]), sorted(pts[12:], key=lambda p: -p[1])]
    named = [[n, *p] for row, names in zip(rows, (NANO_LEFT, NANO_RIGHT)) for n, p in zip(names, row)]
    a, b = rows[0][9], rows[1][9]
    return named + [[n, r(a[0] + (b[0] - a[0]) * k / 6), r(a[1] + (b[1] - a[1]) * k / 6)]
                    for n, k in NANO_MIDDLE.items()]


def main(path, side, out):
    doc = FreeCAD.openDocument(path)
    right = side == "right"
    # From plate revision 7 on, the 5-way switch has another holder. The old parts are still in the model, but hidden.
    new = {"FiveWayBase": "FiveWayCap", "FiveWaySwitch": "FiveWaySwitchMeasured"} if doc.getObject("FiveWayCap") else {}

    def get(name):
        """The object for this half. The right model also holds the left half."""
        name = new.get(name, name)
        if right:
            name = {"Body": "PlateRight", "Body001": "CaseRight", "FiveWayBase": "FiveWayBaseRight", "FiveWayCap": "FiveWayCapRight",
                    "FiveWaySwitchMeasured": "FiveWaySwitchMeasuredRight"}.get(name, name + "_R")
        o = doc.getObject(name)
        if o is None:
            raise SystemExit("not in the model: " + name)
        return o

    keys = {}
    for o in doc.Objects:
        if not o.Name.startswith("SW_") or o.Name.endswith("_R"):
            continue
        name = o.Name[3:]
        x, y, rot = pose(doc, o.Name, right)
        k = {"x": x, "y": y, "rot": rot}
        if name.startswith("c"):
            # The model counts rows from the bottom, the wiring from the top.
            k["net_col"], k["net_row"] = int(name[1]), 2 - int(name[3])
        keys[name] = k

    centres = lambda n: [[r(s.BoundBox.Center.x), r(s.BoundBox.Center.y)] for s in get(n).Shape.Solids]
    parts = {}
    for n in ("NiceNano", "NiceView", "EC11", "FiveWaySwitch", "TrackpointModule", 
              "Battery", "JST_PH", "PowerSwitch", "ResetButton"):
        b = get(n).Shape.BoundBox
        parts[n] = {"min": [r(b.XMin, 2), r(b.YMin, 2), r(b.ZMin, 2)],
                    "max": [r(b.XMax, 2), r(b.YMax, 2), r(b.ZMax, 2)]}

    case = loops(get("Body001").Shape, BOARD[0] / 2)
    plate = loops(get("Body").Shape, 0.1)
    data = {
        "side": side,
        "keys": keys,
        "nano_pins": name_nano_pins(centres("NanoPins")),
        "view_pins": centres("ViewPins"),
        "parts": parts,
        "case_opening_area": r(case[1][0], 1),
        "case_opening": case[1][1],
        "plate_outline": plate[0][1],
        "encoder_body": loops(get("EC11").Shape, BOARD[0] / 2)[0][1],
        "plate_openings": [{"area": r(a, 1), "points": p} for a, p in plate[1:]],
        # the 5-way base's legs and hooks, where they are widest in the board's space
        "clip_outlines": [q for z in (-0.02, -0.1, -0.4, -0.8) for a, q in loops(get("FiveWayBase").Shape, z)],
        # what the board can rest on: the case's level faces just under it
        "under_board": [[[r(p.x), r(p.y)] for p in f.OuterWire.discretize(Deflection=0.02)[:-1]]
                        for f in get("Body001").Shape.Faces
                        if f.BoundBox.ZLength < 1e-4 and -1.5 < f.BoundBox.ZMin < -1.21 and f.Area > 0.5],
        "in_board_space": {}, "in_space_below": {},
    }
    for n in ("FiveWayBase", "TrackpointExtension") + tuple(parts) + (
            "NanoSocketL", "NanoSocketR", "NanoPins", "ViewSocket", "ViewPins"):
        for key, zone in (("in_board_space", BOARD), ("in_space_below", BELOW)):
            boxes = solid_boxes(get(n).Shape, *zone)
            if boxes:
                data[key][n] = boxes
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1)
    print(side, len(keys), "keys,", len(data["nano_pins"]), "nano pins, opening",
          data["case_opening_area"], "mm2, in board space:", data["in_board_space"])


main(*sys.argv[1:4])
