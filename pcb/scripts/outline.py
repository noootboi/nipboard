"""The board's edge: straight lines and true arcs, from a short list of corners.

Coordinates are the CAD model's, left half, in mm: x right, y towards the back.
EDGE goes clockwise seen from above. Each corner is (x, y, radius). The rounding
is a real arc, so the board has no edge made of tiny straight pieces.

Change the shape here, then run make_board.py. check_outline.py measures the
result against the case, the parts and the board maker's limits.
"""
import math

# Gaps to the case (revision 4), as drawn: 0.53 mm or more to the walls the plate slides in, and
# 0.7 or more to the ledges that hold the plate up. See check_outline.py for why.
EDGE = [
    (-8.675, -9.493, 3),        # front left
    (-13.306, 43.435, 3),       # back left: one straight edge, over the three lowered ledges
    (31.081, 47.738, 1.5),      # step up to the middle finger's column
    (33.605, 57.238, 3),
    (57.349, 55.281, 1.5),      # step up to the ring finger's column
    (58.358, 63.309, 3),
    (73.190, 60.678, 3),
    (71.691, 54.656, 1.2),      # and down again
    (100.000, 47.966, 60),      # a 3 degree bend, to pass in front of the USB ledge
    (133.921, 38.100, 3),       # back right
    (120.169, -20.668, 3),      # front right
    (106.114, -33.894, 3),      # thumb corner
    (94.340, -27.068, 10),
    (80.832, -23.442, 6),       # past the end of the front ledge
    (74.573, -18.895, 4),
    (55.210, -13.780, 4),
    (44.434, -2.894, 3),
    (31.084, -3.585, 6),        # past the other end of the front ledge
    (24.007, -6.697, 6),
]


def turned(x0, x1, y0, y1, deg):
    """Centre of a box given in axes turned by deg."""
    a, x, y = math.radians(deg), (x0 + x1) / 2, (y0 + y1) / 2
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def slot(x0, x1, y0, y1, deg, r):
    return (*turned(x0, x1, y0, y1, deg), x1 - x0, y1 - y0, deg, r)


def openings():
    """Everything that passes through the board: rounded rectangles as centre x, centre y,
    width, height, angle (anticlockwise) and corner radius, and circles as x, y, radius."""
    clips = -15.5       # the 5-way switch's base
    return {
        "encoder": (111.885, -5.6185, 13.2, 13.2, -16, 1.0),        # its body is 12 mm square
        # The 5-way base's clips, with room for each leg to bend inwards while it snaps in.
        "clip under the tail": slot(51.40, 55.90, 5.60, 9.05, clips, 0.8),
        "front clip": slot(65.87, 68.97, 2.65, 5.72, clips, 0.8),
        "back clip": slot(65.87, 68.97, 8.90, 11.97, clips, 0.8),
        "TrackPoint stem": (87.480, 12.790, 3.5),
    }


def corner(p, q, s):
    """The arc at corner q: start, end, centre and how far each straight is cut back."""
    a, b = (p[0] - q[0], p[1] - q[1]), (s[0] - q[0], s[1] - q[1])
    la, lb = math.hypot(*a), math.hypot(*b)
    a, b = (a[0] / la, a[1] / la), (b[0] / lb, b[1] / lb)
    half = math.acos(max(-1, min(1, a[0] * b[0] + a[1] * b[1]))) / 2
    cut, far = q[2] / math.tan(half), q[2] / math.sin(half)
    m = a[0] + b[0], a[1] + b[1]
    k = far / math.hypot(*m)
    return ((q[0] + a[0] * cut, q[1] + a[1] * cut), (q[0] + b[0] * cut, q[1] + b[1] * cut),
            (q[0] + m[0] * k, q[1] + m[1] * k), cut)


def pieces(corners):
    """[('line', a, b) or ('arc', start, middle, end, radius)] all the way round."""
    n = len(corners)
    arcs = [corner(corners[i - 1], corners[i], corners[(i + 1) % n]) for i in range(n)]
    out = []
    for i, (a, b, c, cut) in enumerate(arcs):
        q, nxt = corners[i], (i + 1) % n
        if cut + arcs[nxt][3] > math.dist(q[:2], corners[nxt][:2]) + 1e-6:
            raise SystemExit(f"the arcs at corners {i} and {nxt} run into each other")
        k = q[2] / math.dist(q[:2], c)
        middle = (c[0] + (q[0] - c[0]) * k, c[1] + (q[1] - c[1]) * k)
        out.append(("arc", a, middle, b, q[2]))
        if math.dist(b, arcs[nxt][0]) > 1e-6:
            out.append(("line", b, arcs[nxt][0]))
    return out


def rounded(cx, cy, w, h, deg, r):
    """Corners of a rounded rectangle, for pieces()."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(cx + x * c - y * s, cy + x * s + y * c, r)
            for x, y in ((-w / 2, -h / 2), (-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2))]


def points(corners, step=0.05):
    """The same ring as points, with the arcs in pieces about step mm long."""
    out = []
    n = len(corners)
    for i, q in enumerate(corners):
        a, b, c, _ = corner(corners[i - 1], q, corners[(i + 1) % n])
        a0, a1 = math.atan2(a[1] - c[1], a[0] - c[0]), math.atan2(b[1] - c[1], b[0] - c[0])
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        k = max(2, math.ceil(abs(d) * q[2] / step))
        out += [(c[0] + q[2] * math.cos(a0 + d * j / k), c[1] + q[2] * math.sin(a0 + d * j / k)) for j in range(k + 1)]
    return out
