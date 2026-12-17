"""Check that the planned holes fit: inside the case, clear of the cutouts and each other.

    python pcb/scripts/check_fit.py

Needs only Python. Reads pcb/positions_left.json and pcb/positions_right.json.
"""
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
GAP_TO_CASE = 0.4        # between the board's edge and the case wall
EDGE = 0.3               # copper to any board edge
STEM_HOLE = 3.5          # radius of the hole round the TrackPoint stem
ENCODER_GAP, CLIP_GAP = 0.6, 0.5
# Choc V2, in the switch's own axes (y up): name, x, y, pad radius.
SWITCH = [("post", 0, 0, 2.525), ("pin1", 0, -5.9, 1.1), ("pin2", -5, -3.8, 1.1), ("leg", 5, 5.15, 1.0)]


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


def holes(d):
    out = []
    for name, k in d["keys"].items():
        c, s = math.cos(math.radians(k["rot"])), math.sin(math.radians(k["rot"]))
        out += [(name, n, k["x"] + x * c - y * s, k["y"] + x * s + y * c, rad) for n, x, y, rad in SWITCH]
    out += [("nano", n, x, y, 0.85) for n, x, y in d["nano_pins"]]
    out += [("view", str(i + 1), x, y, 0.85) for i, (x, y) in enumerate(d["view_pins"])]
    # The screw hole nearest the back wall is left out: it would break the board's
    # edge, so the board gets a notch there instead.
    return out + [(f"screw{i + 1}", "hole", x, y, 1.4) for i, (x, y) in enumerate(screws(d)) if y < 50]


def check(side):
    d = json.loads((HERE / f"positions_{side}.json").read_text(encoding="utf-8"))
    hs, bad, tight = holes(d), [], {}

    def need(what, gap, label):
        tight[what] = min(tight.get(what, (9e9, "")), (round(gap, 2), label))
        if gap < 0:
            bad.append(f"{side}: {label} is {-gap:.2f} mm too close ({what})")

    if len(d["keys"]) != 20 or len(d["nano_pins"]) != 27 or len(d["view_pins"]) != 5 or len(screws(d)) != 5:
        bad.append(f"{side}: wrong number of keys or pins")
    stem = d["in_board_space"]["TrackpointExtension"][0]
    stem = ((stem[0] + stem[2]) / 2, (stem[1] + stem[3]) / 2)
    for own, n, x, y, rad in hs:
        p, label = (x, y), f"{own} {n}"
        if not inside(p, d["case_opening"]) or inside(p, d["encoder_body"]):
            bad.append(f"{side}: {label} is outside the board")
        need("case wall", edge_distance(p, d["case_opening"]) - rad - EDGE - GAP_TO_CASE, label)
        need("TrackPoint stem", math.dist(p, stem) - STEM_HOLE - rad - EDGE, label)
        need("encoder", edge_distance(p, d["encoder_body"]) - ENCODER_GAP - rad - EDGE, label)
        for b in d["in_board_space"]["FiveWayBase"]:
            need("5-way clips", box_distance(p, b) - CLIP_GAP - rad - EDGE, label)
    for i, a in enumerate(hs):
        for b in hs[i + 1:]:
            if a[0] != b[0]:
                need("each other", math.dist(a[2:4], b[2:4]) - a[4] - b[4] - 0.2, f"{a[0]} {a[1]} / {b[0]} {b[1]}")
    for what, (gap, label) in tight.items():
        print(f"{side:5} spare room, {what}: {gap:.2f} mm at {label}")
    return bad


if __name__ == "__main__":
    problems = check("left") + check("right")
    print("\n".join(problems) or "OK: every hole fits on both halves.")
    raise SystemExit(bool(problems))
