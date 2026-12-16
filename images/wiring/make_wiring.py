"""Draws the nipboard wiring diagrams (SVG) used by WIRING.md.

Run with any Python 3, no packages needed:
    python images/wiring/make_wiring.py

PINS below is the pin map. The close-up figures, COLS and ROWS also name pins
themselves, so run scripts/check_wiring.py after a change: it compares them all
with the firmware. check() stops the script if a pin is used twice or a fast
signal sits on a pin Nordic rates for slow signals only.
"""
import math
import os

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- pin map
# (pin, silkscreen) in board order, USB end first, as seen FROM ABOVE.
LEFT = [("B-", "B-"), ("D1", "006"), ("D0", "008"), ("GND", "GND"), ("GND", "GND"),
        ("D2", "017"), ("D3", "020"), ("D4", "022"), ("D5", "024"), ("D6", "100"),
        ("D7", "011"), ("D8", "104"), ("D9", "106")]
RIGHT = [("B+", "B+"), ("RAW", "RAW"), ("GND", "GND"), ("RST", "RST"), ("VCC", "VCC"),
         ("D21", "031"), ("D20", "029"), ("D19", "002"), ("D18", "115"), ("D15", "113"),
         ("D14", "111"), ("D16", "010"), ("D10", "009")]
MID = [("101", 1), ("102", 2), ("107", 3)]   # (pad, pitches in from the D7 column)
MID_ROW = 10                                  # in line with D7 and D14

FAST_OK = {"D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"}   # blue in the pinout picture

GREY = "#8b949e"
C = dict(gnd="#20262d", vcc="#d4252c", col="#d97700", row="#1668dc", enc="#7b3ff2",
         disp="#00857a", tp="#cf1f6b", thumb="#5c8a00", rst="#6b7683", bat="#d4252c")

# pin: (net colour, short function)
PINS = {
    "D0": ("col", "Col 0"), "D4": ("col", "Col 1"), "D5": ("col", "Col 2"),
    "D9": ("col", "Col 3"), "D14": ("col", "Col 4"), "D18": ("col", "Col 5"),
    "D19": ("row", "Row 0"), "D20": ("row", "Row 1"), "D21": ("row", "Row 2"),
    "D15": ("row", "5-way COM"),
    "D1": ("disp", "Display CS"), "D2": ("disp", "Display SDA"), "D3": ("disp", "Display SCL"),
    "D6": ("tp", "TrackPoint DATA"), "D7": ("tp", "TrackPoint CLK"), "D8": ("tp", "TrackPoint RESET"),
    "107": ("enc", "A"), "102": ("enc", "B"), "101": ("enc", "push"),
    "D16": ("thumb", "Outer thumb"), "D10": ("thumb", "Inner thumb"),
}
POWER = {"B+": ("bat", "Battery +"), "B-": ("gnd", "Battery -"), "GND": ("gnd", "Ground"),
         "VCC": ("vcc", "3.3 V"), "RST": ("rst", "Reset button"), "RAW": (None, "not used")}
COLS = ["D0", "D4", "D5", "D9", "D14", "D18"]
ROWS = ["D19", "D20", "D21"]


def check():
    every = {p for p, _ in LEFT + RIGHT if p.startswith("D")} | {m for m, _ in MID}
    assert set(PINS) == every and len(PINS) == 21, "a pin is missing or unknown"
    funcs = [f for _, f in PINS.values()]
    assert len(set(funcs)) == 21, "a function has two pins"
    for p in ("D2", "D3", "D6", "D7"):       # display SPI and PS/2
        assert p in FAST_OK, p + " carries a fast signal on a slow pin"


# ---------------------------------------------------------------- svg helpers
FONT = "Inter,'Segoe UI',Helvetica,Arial,sans-serif"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=15, fill="#20262d", anchor="start", weight=400, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}" {extra}>{esc(s)}</text>')


def rect(x, y, w, h, fill="none", stroke="none", r=0, sw=1.5, extra=""):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def circ(x, y, r, fill="none", stroke="none", sw=1.5):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def path(pts, r=10):
    """Polyline with rounded corners."""
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        la, lc = math.dist(a, b), math.dist(b, c)
        k = min(r, la / 2, lc / 2)
        p = (b[0] + (a[0] - b[0]) * k / la, b[1] + (a[1] - b[1]) * k / la)
        q = (b[0] + (c[0] - b[0]) * k / lc, b[1] + (c[1] - b[1]) * k / lc)
        d += f"L{p[0]:.1f} {p[1]:.1f}Q{b[0]:.1f} {b[1]:.1f} {q[0]:.1f} {q[1]:.1f}"
    return d + f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"


def wire(pts, net, w=4, r=10, halo=True):
    """A wire. The white edge makes crossings read as 'passes over, not joined'."""
    d = path(pts, r)
    s = f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w + 5}"/>' if halo else ""
    return s + (f'<path d="{d}" fill="none" stroke="{C[net]}" stroke-width="{w}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>')


def dot(x, y, net):
    return circ(x, y, 6, C[net])


def diode(x, y, ang=0, s=1.0):
    """Diode body centred on x, y. The white band is at the far end along ang."""
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f}) scale({s})">'
            '<rect x="-17" y="-8" width="34" height="16" rx="3" fill="#20262d"/>'
            '<rect x="7" y="-8" width="5" height="16" fill="#fff"/></g>')


def pill(x, y, s, net, anchor="middle", size=14):
    w = len(s) * size * 0.58 + 16
    x0 = x - w / 2 if anchor == "middle" else x if anchor == "start" else x - w
    return (rect(x0, y - size * 0.85, w, size * 1.7, C[net], r=6)
            + text(x0 + w / 2, y + size * 0.36, s, size, "#fff", "middle", 600))


def save(name, w, h, title, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'role="img" aria-label="{esc(title)}" font-family="{FONT}">'
           f'<title>{esc(title)}</title>' + rect(0, 0, w, h, "#fff") + "".join(body) + "</svg>\n")
    with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


# ---------------------------------------------------------------- nice!nano
P = 36          # px between pins along the board
PX = 48         # px between pins across it (wider than scale, so pad 101 clears the D7 label)


class Nano:
    """The nice!nano, USB at the top. below=True is the side you solder."""

    def __init__(self, x, y, used=(), below=True):
        self.x, self.y, self.below = x, y, below
        self.l, self.r = (RIGHT, LEFT) if below else (LEFT, RIGHT)
        self.used = set(used)
        self.R = x + 6 * PX
        self.bottom = y + 12 * P + 30

    def at(self, pin, n=0):
        """Pad position. n picks one when the name repeats (GND)."""
        hits = [(self.x, self.y + i * P) for i, (p, _) in enumerate(self.l) if p == pin]
        hits += [(self.R, self.y + i * P) for i, (p, _) in enumerate(self.r) if p == pin]
        for m, k in MID:
            if m == pin:
                hits.append((self.R - k * PX if self.below else self.x + k * PX, self.y + MID_ROW * P))
        return hits[n]

    def draw(self, silk=True):
        x, y, R = self.x, self.y, self.R
        o = [rect(x - 22, y - 26, R - x + 44, 12 * P + 56, "#1b2026", r=12),
             rect((x + R) / 2 - 56, y - 46, 112, 78, "#c9ced4", "#8b949e", 8),
             text((x + R) / 2, y - 10, "USB-C", 14, "#3a424b", "middle", 600)]
        seen = {}
        for side, (cx, pins) in enumerate(((x, self.l), (R, self.r))):
            for i, (p, s) in enumerate(pins):
                n = seen.get(p, 0)
                seen[p] = n + 1
                cy = y + i * P
                on = p in self.used or (p, n) in self.used
                net = (PINS.get(p) or POWER[p])[0] if on else None
                o.append(circ(cx, cy, 10, C[net] if on else "#4a525b", "#e3bd62" if on else "#7a6a3f", 3))
                o.append(text(cx + (17 if side == 0 else -17), cy + 5, p.replace("-", "−"), 14,
                              "#fff" if on else "#8b949e", "start" if side == 0 else "end",
                              700 if on else 400))
                if silk and p.startswith("D"):
                    o.append(text(cx + (-27 if side == 0 else 27), cy - 6, s, 12,
                                  "#57606a" if on else "#aeb5bd", "end" if side == 0 else "start"))
        for m, _ in MID:
            cx, cy = self.at(m)
            on = m in self.used
            o.append(circ(cx, cy, 9, C["enc"] if on else "#4a525b", "#e3bd62" if on else "#7a6a3f", 3))
            o.append(text(cx, cy - 16, m, 13, "#fff" if on else "#8b949e", "middle", 700 if on else 400))
        return "".join(o)

    def pads(self):
        """The used pads again, to sit on top of the wires that end on them."""
        o = []
        for u in self.used:
            p, n = u if isinstance(u, tuple) else (u, 0)
            o.append(circ(*self.at(p, n), 9 if p in ("101", "102", "107") else 10,
                          C[(PINS.get(p) or POWER[p])[0]], "#e3bd62", 3))
        return "".join(sorted(o))


def view_note(x, y, s="Seen from below, the side you solder"):
    return text(x, y, s, 14, "#57606a")


# ---------------------------------------------------------------- figures
def fig_pinmap(below):
    n = Nano(232, 70, list(PINS) + list(POWER), below)
    n.used.discard("RAW")
    b = [n.draw(silk=False)]
    for side, (cx, pins) in enumerate(((n.x, n.l), (n.R, n.r))):
        sgn = -1 if side == 0 else 1
        for i, (p, s) in enumerate(pins):
            net, f = PINS.get(p) or POWER[p]
            cy = n.y + i * P
            if p.startswith("D"):
                b.append(text(cx + sgn * 30, cy + 5, s, 13, "#57606a", "end" if side == 0 else "start"))
                xx = cx + sgn * 62
            else:
                xx = cx + sgn * 30
            if net:
                b.append(pill(xx, cy, f.replace(" -", " −"), net, "end" if side == 0 else "start"))
            else:
                b.append(text(xx, cy + 5, f, 14, GREY, "end" if side == 0 else "start"))
    for m, _ in MID:
        cx, cy = n.at(m)
        b.append(text(cx, cy + 27, PINS[m][1], 14, "#d9c8ff", "middle", 700))
    cx = n.at("102")[0]
    b.append(text(cx, n.at("102")[1] + 47, "encoder", 14, "#d9c8ff", "middle", 600))
    side = "below (the side you solder)" if below else "above (chips facing you)"
    b.append(text(376, 558, "Seen from " + side, 16, "#20262d", "middle", 600))
    save("pin_map_" + ("below" if below else "above"), 752, 576,
         "nice!nano pin map seen from " + side, b)


def fig_trackpoint():
    n = Nano(120, 80, [("GND", 2), "D6", "D7", "D8", "VCC"])
    g, d, c, r, v = n.at("GND", 2), n.at("D6"), n.at("D7"), n.at("D8"), n.at("VCC")
    px = 610
    ys = [d[1] - P, d[1], c[1], r[1], r[1] + P]
    b = [n.draw(), wire([g, (520, g[1]), (520, ys[0]), (px, ys[0])], "gnd"),
         wire([d, (px, ys[1])], "tp"), wire([c, (px, ys[2])], "tp"), wire([r, (px, ys[3])], "tp"),
         wire([v, (56, v[1]), (56, 590), (520, 590), (520, ys[4]), (px, ys[4])], "vcc"),
         n.pads()]
    # module, stick side up, pads on the left edge
    b += [rect(px - 18, ys[0] - 34, 128, 4 * P + 68, "#2f6b4a", r=8),
          rect(px + 96, ys[0] - 52, 138, 4 * P + 104, "#cfd4da", "#8b949e", 10),
          circ(px + 165, ys[0] - 30, 9, "#fff", "#8b949e"), circ(px + 165, ys[4] + 30, 9, "#fff", "#8b949e"),
          rect(px + 130, ys[2] - 35, 70, 70, "#b3bac2", "#8b949e", 6),
          rect(px + 153, ys[2] - 12, 24, 24, "#cf1f3a", "#8a1226", 3)]
    for y, s, k in zip(ys, ["GND", "DATA", "CLK", "RESET", "VCC"], ["gnd", "tp", "tp", "tp", "vcc"]):
        b += [rect(px - 14, y - 10, 28, 20, "#e3bd62", "#8a6d24", 3), circ(px, y, 5, C[k]),
              text(px + 22, y + 5, s, 14, "#fff", weight=700)]
    b += [text(px - 18, ys[0] - 84, "Lenovo T430 TrackPoint", 18, weight=700),
          text(px - 18, ys[0] - 63, "stick side facing you", 14, "#57606a"),
          view_note(120 - 22, 26)]
    # optional pull-ups
    x0, y0 = 470, 90
    b += [rect(x0, y0 - 22, 386, 118, "#f6f7f9", "#d0d6dd", 8),
          text(x0 + 16, y0 + 2, "Only if the module has no pull-ups of its own:", 14, weight=600)]
    for i, s in enumerate(("DATA", "CLK")):
        y = y0 + 30 + i * 34
        b += [text(x0 + 16, y + 5, "VCC", 14, C["vcc"], weight=700),
              wire([(x0 + 54, y), (x0 + 120, y)], "vcc", 3, halo=False),
              rect(x0 + 120, y - 10, 80, 20, "#fff", "#20262d", 3), text(x0 + 160, y + 5, "4.7 kΩ", 13, anchor="middle"),
              wire([(x0 + 200, y), (x0 + 266, y)], "tp", 3, halo=False),
              text(x0 + 276, y + 5, s, 14, C["tp"], weight=700)]
    save("trackpoint", 900, 620, "TrackPoint wiring: GND to GND, DATA to D6, CLK to D7, RESET to D8, VCC to VCC", b)


def fig_encoder():
    n = Nano(306, 80, ["101", "102", "107", ("GND", 0)])
    a, bb, p, g = n.at("107"), n.at("102"), n.at("101"), n.at("GND", 0)
    cx, top, bot = 450, 640, 768
    A, Cc, B = (cx - PX, top), (cx, top), (cx + PX, top)
    S1, S2 = (cx - PX, bot), (cx + PX, bot)
    lane = 226
    b = [n.draw(),
         wire([g, (lane, g[1]), (lane, 806), (S1[0], 806), S1], "gnd"),
         wire([Cc, (Cc[0], 612), (lane, 612)], "gnd"), dot(lane, 612, "gnd"),
         wire([a, (a[0], 578), (A[0], 578), A], "enc"),
         wire([bb, B], "enc"),
         wire([p, (p[0], 578), (640, 578), (640, 806), (S2[0], 806), S2], "enc"), n.pads()]
    b += [rect(cx - 80, top + 8, 160, 112, "#cfd4da", "#8b949e", 8),
          circ(cx, (top + bot) / 2, 34, "#b3bac2", "#8b949e"),
          text(cx, (top + bot) / 2 + 5, "EC11", 15, anchor="middle", weight=700)]
    for q, net in ((A, "enc"), (Cc, "gnd"), (B, "enc"), (S1, "gnd"), (S2, "enc")):
        b += [rect(q[0] - 6, q[1] - 10, 12, 20, "#e3bd62", "#8a6d24", 2), circ(q[0], q[1], 4, C[net])]
    b += [text(A[0] - 12, top - 14, "A", 16, C["enc"], "end", 700),
          text(Cc[0] + 9, top - 14, "C", 16, C["gnd"], weight=700),
          text(B[0] + 12, top - 14, "B", 16, C["enc"], weight=700),
          text(cx + 94, bot - 2, "push", 15, C["enc"], weight=700),
          text(cx - 94, bot - 2, "push", 15, C["gnd"], "end", 700)]
    b += [text(lane - 14, 400, "GND", 15, C["gnd"], "end", 700),
          text(660, 300, "The three middle pads", 18, weight=700),
          text(660, 324, "107 → A", 15, C["enc"], weight=600),
          text(660, 346, "102 → B", 15, C["enc"], weight=600),
          text(660, 368, "101 → push", 15, C["enc"], weight=600),
          text(660, 398, "No diode, no matrix pins.", 14, "#57606a"),
          view_note(24, 30), text(24, 50, "Three-leg side faces the nice!nano", 14, "#57606a")]
    save("encoder", 900, 830, "Encoder wiring: A to pad 107, B to pad 102, push switch to pad 101, C and the other push leg to GND", b)


def choc(x, y, name, net_l, net_r):
    return (rect(x - 62, y - 62, 124, 124, "#e9ecef", "#8b949e", 10) + circ(x, y, 22, "#fff", "#8b949e")
            + text(x, y + 47, name, 15, anchor="middle", weight=700)
            + rect(x - 50, y - 8, 20, 16, "#e3bd62", "#8a6d24", 3) + circ(x - 40, y, 5, C[net_l])
            + rect(x + 30, y - 8, 20, 16, "#e3bd62", "#8a6d24", 3) + circ(x + 40, y, 5, C[net_r]))


def fig_thumbs():
    n = Nano(520, 80, ["D16", "D10", ("GND", 0)])
    g, o, i = n.at("GND", 0), n.at("D16"), n.at("D10")
    sx, y1, y2 = 260, 320, 512
    b = [n.draw(), choc(sx, y1, "Outer thumb", "gnd", "thumb"), choc(sx, y2, "Inner thumb", "gnd", "thumb"),
         wire([g, (90, g[1]), (90, y2), (sx - 40, y2)], "gnd"), wire([(90, y1), (sx - 40, y1)], "gnd"),
         dot(90, y1, "gnd"),
         wire([o, (430, o[1]), (430, y1), (sx + 40, y1)], "thumb"),
         wire([i, (sx + 40, y2)], "thumb"), n.pads(),
         text(106, g[1] - 12, "GND, shared with the encoder", 15, C["gnd"], weight=600),
         text(340, y1 - 14, "D16", 15, C["thumb"], weight=700), text(340, y2 - 14, "D10", 15, C["thumb"], weight=700),
         view_note(24, 30), text(24, 50, "Either leg of a switch can be the ground side. No diodes.", 14, "#57606a")]
    save("thumb_keys", 900, 620, "Thumb key wiring: outer thumb from D16 to GND, inner thumb from D10 to GND", b)


def fig_display():
    n = Nano(306, 80, ["D1", "D2", "D3", "VCC", ("GND", 1)])
    hy = 652
    xs = {k: 450 + (i - 2) * P for i, k in enumerate(("CS", "GND", "VCC", "SCL", "SDA"))}
    cs, da, cl, v, g = n.at("D1"), n.at("D2"), n.at("D3"), n.at("VCC"), n.at("GND", 1)
    b = [n.draw(),
         wire([v, (226, v[1]), (226, 596), (xs["VCC"], 596), (xs["VCC"], hy)], "vcc"),
         wire([cs, (756, cs[1]), (756, 742), (xs["CS"], 742), (xs["CS"], hy)], "disp"),
         wire([g, (726, g[1]), (726, 722), (xs["GND"], 722), (xs["GND"], hy)], "gnd"),
         wire([cl, (666, cl[1]), (666, 702), (xs["SCL"], 702), (xs["SCL"], hy)], "disp"),
         wire([da, (696, da[1]), (696, 682), (xs["SDA"], 682), (xs["SDA"], hy)], "disp"), n.pads(),
         rect(450 - 2.5 * P - 4, hy - 16, 5 * P + 8, 32, "#20262d", r=5)]
    for k, x in xs.items():
        net = {"GND": "gnd", "VCC": "vcc"}.get(k, "disp")
        b += [circ(x, hy, 9, C[net], "#e3bd62", 3), text(x, hy - 24, k, 14, C[net], "middle", 700,
              'stroke="#fff" stroke-width="5" paint-order="stroke"')]
    b += [text(776, 300, "D1 → CS", 15, C["disp"], weight=700), text(776, 324, "D2 → SDA", 15, C["disp"], weight=700),
          text(776, 348, "D3 → SCL", 15, C["disp"], weight=700),
          text(776, 372, "GND → GND", 15, C["gnd"], weight=700), text(776, 396, "VCC → VCC", 15, C["vcc"], weight=700),
          text(340, hy + 5, "nice!view header", 15, anchor="end", weight=700),
          text(340, hy + 25, "screen is on the far side", 14, "#57606a", "end"), view_note(24, 30)]
    save("nice_view", 900, 764, "nice!view wiring: CS to D1, SDA to D2, SCL to D3, GND to GND, VCC to VCC", b)


def fig_fiveway():
    pins = [("D0", "Left"), ("D4", "Down"), ("D5", "Press"), ("D9", "Up"), ("D14", "Right"), ("D15", "COM")]
    n = Nano(130, 80, [p for p, _ in pins])
    ys = [226, 290, 354, 418, 482, 546]
    tx = 662
    q = {p: n.at(p) for p, _ in pins}
    b = [n.draw(), wire([q["D0"], (515, q["D0"][1]), (515, ys[0]), (tx, ys[0])], "col"),
         wire([q["D4"], (488, q["D4"][1]), (488, ys[1]), (tx, ys[1])], "col"),
         wire([q["D5"], (488, q["D5"][1]), (488, ys[2]), (tx, ys[2])], "col"),
         wire([q["D9"], (515, q["D9"][1]), (515, ys[3]), (tx, ys[3])], "col"),
         wire([q["D14"], (72, q["D14"][1]), (72, 590), (534, 590), (534, ys[4]), (tx, ys[4])], "col"),
         wire([q["D15"], (42, q["D15"][1]), (42, 616), (556, 616), (556, ys[5]), (tx, ys[5])], "row"), n.pads()]
    b += [rect(tx - 10, 190, 190, 392, "#e9ecef", "#8b949e", 12),
          circ(tx + 128, 386, 34, "#b3bac2", "#8b949e"), circ(tx + 128, 386, 15, "#20262d")]
    for (p, s), y in zip(pins, ys):
        net = "row" if s == "COM" else "col"
        if s != "COM":
            b += [diode(592, y), text(538, y - 12, p, 14, C["col"], weight=700, extra='stroke="#fff" stroke-width="4" paint-order="stroke"')]
        else:
            b.append(text(566, y - 12, p, 14, C["row"], weight=700))
        b += [rect(tx - 14, y - 10, 28, 20, "#e3bd62", "#8a6d24", 3), circ(tx, y, 5, C[net]),
              text(tx + 22, y + 5, s, 15, weight=700)]
    b += [text(tx - 10, 150, "5-way switch", 18, weight=700),
          text(tx - 10, 172, "find each pad with a meter", 14, "#57606a"),
          text(540, 110, "Diode band (white) towards the switch", 15, weight=600), view_note(108, 24)]
    save("five_way_switch", 900, 640, "5-way switch wiring: each direction through a diode to its column, COM to D15", b)


def fig_power():
    n = Nano(500, 130, ["B+", "B-", "RST", ("GND", 0)])
    bp, bm, g, r = n.at("B+"), n.at("B-"), n.at("GND", 0), n.at("RST")
    b = [n.draw(), wire([bm, (848, bm[1]), (848, 50), (262, 50), (262, 78), (196, 78)], "gnd"),
         wire([(196, 130), (340, 130)], "bat"), n.pads(),
         rect(30, 50, 136, 108, "#dfe5ea", "#8b949e", 8), rect(166, 60, 34, 88, "#fff", "#8b949e", 4),
         text(98, 96, "Battery", 16, anchor="middle", weight=700), text(98, 117, "755060", 14, "#57606a", "middle"),
         text(183, 174, "JST", 14, "#57606a", "middle"),
         text(152, 83, "−", 18, C["gnd"], "end", 700), text(152, 136, "+", 18, C["bat"], "end", 700),
         circ(190, 78, 5, C["gnd"]), circ(190, 130, 5, C["bat"]),
         rect(314, 110, 130, 40, "#cfd4da", "#8b949e", 6)]
    for x, on in ((340, True), (379, True), (418, False)):
        b.append(circ(x, 130, 8, C["bat"] if on else "#fff", "#8a6d24", 2.5))
    b += [wire([(418 - 39, 130), (340, 130)], "bat", 4, halo=False),
          text(466, 174, "Power switch (middle + one end)", 14, "#57606a", "end"),
          text(300, 40, "Battery − → B−", 15, C["gnd"], weight=600),
          wire([g, (400, g[1]), (400, 330), (250, 330)], "gnd"),
          wire([r, (440, r[1]), (440, 390), (250, 390)], "rst"), n.pads(),
          rect(130, 300, 120, 120, "#e9ecef", "#8b949e", 10), circ(190, 360, 26, "#20262d"),
          circ(250, 330, 7, C["gnd"], "#8a6d24", 2.5), circ(250, 390, 7, C["rst"], "#8a6d24", 2.5),
          text(190, 444, "Reset button", 15, anchor="middle", weight=700),
          text(266, 318, "GND", 14, C["gnd"], weight=700), text(266, 412, "RST", 14, C["rst"], weight=700),
          text(130, 486, "Use two legs that only connect", 14, "#57606a"),
          text(130, 505, "while the button is pressed.", 14, "#57606a"),
          text(24, 606, "Seen from below, the side you solder", 14, "#57606a")]
    # the switch's outgoing wire starts at its middle leg
    b.insert(2, wire([(379, 130), bp], "bat"))
    save("power_and_reset", 900, 624, "Power wiring: battery plus through the power switch to B+, battery minus to B-, reset button between RST and GND", b)


def fig_key():
    b = [wire([(30, 60), (770, 60)], "col"), wire([(30, 250), (770, 250)], "row"),
         wire([(250, 60), (250, 150), (300, 150)], "col"), dot(250, 60, "col"),
         wire([(380, 150), (560, 150), (560, 250)], "row"), dot(560, 250, "row"),
         choc(340, 150, "", "col", "row"), text(340, 200, "switch", 15, anchor="middle", weight=700),
         diode(480, 150), text(480, 130, "1N4148", 14, anchor="middle", weight=600),
         text(480, 180, "band towards the row", 14, "#57606a", "middle"),
         text(40, 46, "Column wire", 16, C["col"], weight=700), text(40, 238, "Row wire", 16, C["row"], weight=700)]
    save("one_key", 800, 290, "One letter key: column wire to switch, switch to diode, diode band to row wire", b)


# real positions, left half, from cad/nipboard_left.FCStd (mm)
SW = {(0, 2): (0, 0, 5), (0, 1): (-1.66, 18.93, 5), (0, 0): (-3.31, 37.85, 5),
      (1, 2): (18.93, 1.66, 5), (1, 1): (17.27, 20.58, 5), (1, 0): (15.62, 39.51, 5),
      (2, 2): (38.49, 11.8, -4), (2, 1): (39.81, 30.75, -4), (2, 0): (41.14, 49.7, -4),
      (3, 2): (58.73, 17.53, -9), (3, 1): (61.7, 36.3, -9), (3, 0): (64.67, 55.07, -9),
      (4, 2): (76.09, 5.67, -13), (4, 1): (80.36, 24.19, -13), (4, 0): (84.64, 42.7, -13),
      (5, 2): (94.6, 1.4, -13), (5, 1): (98.87, 19.91, -13), (5, 0): (103.15, 38.42, -13)}
THUMBS = {"outer": (86.91, -16.54, -14), "inner": (103.96, -23.18, -30.4)}
OUTLINE = [(75.8, 61), (74.6, 62.8), (57.7, 65.8), (56, 64.6), (55, 59.6), (53.4, 58.4), (33, 59.8), (31.4, 58.8),
           (28.7, 51.1), (27.4, 50.1), (-12.6, 46.6), (-14, 45), (-9.3, -8.8), (-7.6, -10.2), (41.9, -6), (43.1, -6.4),
           (52.8, -16.5), (53.5, -16.9), (93.8, -27.8), (94.2, -27.9), (105.3, -34.3), (107, -34.1), (120.2, -21.7),
           (120.6, -21), (135.1, 40.8), (134, 42.6), (76.4, 56), (75.3, 57.7)]
LEGEND = {"left": ["[ ] Shift", "Q A Z", "W S X", "E D C", "R F V", "T G B"],
          "right": ["= ' \\", "P ; /", "O L .", "I K ,", "U J M", "Y H N"]}


def fig_matrix(half):
    S, mx, my = 5.6, 40, 92
    left = half == "left"

    def T(x, y):      # CAD mm to screen, seen from below (the right half is the left one mirrored)
        return ((135.1 - x) * S + mx if left else (x + 14) * S + mx, (65.8 - y) * S + my)

    def loc(c, dx, dy):
        x, y, a = c
        a = math.radians(a)
        return T(x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a))

    b = ['<path d="M' + "L".join("%.1f %.1f" % T(*p) for p in OUTLINE) + 'Z" fill="#f3f5f7" stroke="#aeb5bd" stroke-width="2"/>']

    def key(c, name, net=None):
        x, y = T(c[0], c[1])
        a = c[2] if left else -c[2]
        h = 7 * S
        return (f'<g transform="rotate({a:.1f} {x:.1f} {y:.1f})">' + rect(x - h, y - h, 2 * h, 2 * h, "#fff", "#8b949e", 8)
                + "</g>" + text(x, y + 5, name, 16 if len(name) < 3 else 13, "#57606a", "middle", 600))

    # other parts, for orientation
    for (x, y, w, h), s in (((68.2, -10.8, 11, 11), "5-way"), ((87.5, 12.8, 5, 5), ""), ((111.9, -5.6, 14, 14), "")):
        X, Y = T(x, y)
        if s:
            b.append(rect(X - w * S / 2, Y - h * S / 2, w * S, h * S, "#e1e5ea", "#aeb5bd", 8)
                     + text(X, Y + 5, s, 13, "#57606a", "middle"))
        elif w == 14:
            b.append(circ(X, Y, 6 * S, "#e1e5ea", "#aeb5bd") + text(X, Y + 5, "encoder", 13, "#57606a", "middle"))
    for (c, r), k in SW.items():
        b.append(key(k, LEGEND[half][c].split(" ")[r]))
    for t, k in THUMBS.items():
        b.append(key(k, {"left": {"outer": "Tab", "inner": "Space"}, "right": {"outer": "Enter", "inner": "Bksp"}}[half][t]))

    # nice!nano in its real place; the D1-D9 column is always on the right from below
    o, vx, vy = (108.57, 13.67), math.cos(math.radians(76.824)), math.sin(math.radians(76.824))
    ux, uy = vy, -vx

    def N(u, v):
        return T(o[0] + u * ux + v * vx, o[1] + u * uy + v * vy)
    b.append('<path d="M' + "L".join("%.1f %.1f" % N(*p) for p in ((-1.4, -2), (16.7, -2), (16.7, 32), (-1.4, 32)))
             + 'Z" fill="#1b2026"/>')
    for i in range(13):
        for p, dcol in ((LEFT[i][0], True), (RIGHT[i][0], False)):
            on = p in PINS and PINS[p][0] in ("col", "row") and p != "D15" or p in ("D16", "D10")
            u = 0 if dcol == left else 15.24
            X, Y = N(u, (12 - i) * 2.54)
            b.append(circ(X, Y, 5.5, C[PINS[p][0]] if on else "#4a525b", "#e3bd62" if on else "#7a6a3f", 2))
    X, Y = N(7.62, 22)
    b.append(text(X, Y, "nice!nano", 13, "#fff", "middle", 600))

    # matrix wires
    for c in range(6):
        pts = [loc(SW[c, r], -4.6, 2.6) for r in range(3)]
        e = loc(SW[c, 0], -4.6, 11.5)
        b.append(wire([e] + pts, "col", 3.5, 4))
        b += [circ(x, y, 4.5, C["col"]) for x, y in pts]
        ex, ey = e
        b.append(pill(ex, ey - 12, f"Col {c} \u2192 {COLS[c]}", "col", size=14))
    for r in range(3):
        pts = [loc(SW[c, r], 4.6, -8.6) for c in range(6)]
        b.append(wire(pts, "row", 3.5, 4))
        for c in range(6):
            s0, s1 = loc(SW[c, r], 4.6, 2.6), loc(SW[c, r], 4.6, -8.6)
            b.append(wire([s0, s1], "row", 2.5, halo=False))
            m = loc(SW[c, r], 4.6, -4)
            b += [circ(*s0, 4.5, C["row"]), circ(*s1, 4, C["row"]),
                  diode(*m, math.degrees(math.atan2(s1[1] - s0[1], s1[0] - s0[0])), 0.62)]
    for r in range(3):
        x, y = loc(SW[0, r], 4.6, -8.6)
        x2 = T(-14, 0)[0]
        b.append(wire([(x, y), (x2 + (26 if left else -26), y)], "row", 3.5))
        b.append(pill(x2 + (22 if left else -22), y, f"Row {r} \u2192 {ROWS[r]}", "row", "start" if left else "end"))
    for t, p in (("outer", "D16"), ("inner", "D10")):
        x, y = T(*THUMBS[t][:2])
        b.append(pill(x, y + 7.9 * S + (14 if t == "outer" else 18), p + " + GND", "thumb"))
    title = f"{half.capitalize()} half, seen from below"
    b += [text(24, 34, title, 20, weight=700),
          text(24, 56, "True positions from the CAD model. Diode bands (white) point to the row wire.", 14, "#57606a")]
    W = 149.1 * S + 2 * mx + 100
    body = b if left else [f'<g transform="translate(100 0)">'] + b[:-2] + ["</g>"] + b[-2:]
    save("key_matrix_" + half, round(W), 712, f"Key matrix, {half} half seen from below, with column and row wires and diodes", body)


def fig_everything():
    """Every part and wire of one half. GND and VCC are name tags; all other wires are drawn."""
    pin = {f: p for p, (_, f) in PINS.items()}
    n = Nano(700, 130, list(PINS) + ["B+", "B-", "RST", "VCC", ("GND", 0), ("GND", 1), ("GND", 2)])
    q = lambda f: n.at(pin[f])
    b = [n.draw()]
    over = []                       # parts, drawn on top of the wires

    def down(f, net, lane, turn, x, end):
        """From a nano pin out to a lane, down, across at `turn`, down to `end`."""
        a = q(f)
        return wire([a, (lane, a[1])] + ([(lane, turn), (x, turn)] if lane != x else []) + [(x, end)], net)

    def pad(x, y, net, r=0):
        over.append(rect(x - 11, y - 11, 22, 22, "#e3bd62", "#8a6d24", 3) + circ(x, y, 5, C[net]))

    # --- key matrix: columns first, rows cross over them
    X = {5: 350, 4: 560, 3: 770, 2: 980, 1: 1190, 0: 1400}
    lanes = {5: (350, 0), 4: (410, 905), 3: (1040, 905), 2: (1370, 925), 1: (1410, 945), 0: (1450, 965)}
    KY, RY = [1060, 1190, 1320], [1122, 1252, 1382]
    fy = 1500
    for c, x in X.items():
        b.append(down(f"Col {c}", "col", lanes[c][0], lanes[c][1], x, KY[2] if c == 5 else fy))
    b.append(wire([q("5-way COM"), (380, q("5-way COM")[1]), (380, 930), (518, 930), (518, 1420), (480, 1420), (480, fy)], "row"))
    for r, lane in enumerate((310, 280, 250)):
        a = q(f"Row {r}")
        b.append(wire([a, (lane, a[1]), (lane, RY[r]), (X[0] + 140, RY[r])], "row"))
    for c, x in X.items():
        for r in range(3):
            y = KY[r]
            b += [wire([(x, y), (x + 30, y)], "col", 3, halo=False), dot(x, y, "col"),
                  wire([(x + 96, y), (x + 140, y), (x + 140, RY[r])], "row", 3, 6, halo=False), dot(x + 140, RY[r], "row")]
            over += [rect(x + 24, y - 34, 78, 68, "#e9ecef", "#8b949e", 8), diode(x + 140, y + 32, 90, 0.85),
                     text(x + 63, y - 3, LEGEND["left"][c].split(" ")[r], 17, anchor="middle", weight=700),
                     text(x + 63, y + 20, LEGEND["right"][c].split(" ")[r], 16, "#57606a", "middle")]
        over.append(pill(x, 1000, f"Col {c}", "col"))
    for r in range(3):
        over.append(pill(X[0] + 154, RY[r], f"Row {r}", "row", "start"))

    # --- 5-way switch under columns 0-4
    over.append(rect(440, fy, 1010, 88, "#e9ecef", "#8b949e", 12))
    over.append(text(875, fy + 66, "5-way switch", 18, anchor="middle", weight=700))
    for x, s, net in ((480, "COM", "row"), (X[4], "Right", "col"), (X[3], "Up", "col"), (X[2], "Press", "col"),
                      (X[1], "Down", "col"), (X[0], "Left", "col")):
        pad(x, fy, net)
        over.append(text(x, fy + 34, s, 15, anchor="middle", weight=700))
        if s != "COM":
            over.append(diode(x, fy - 48, 90))

    # --- thumb keys and encoder, under the nice!nano
    ty = 700
    for f, x, s1, s2 in (("Outer thumb", 500, "Tab", "Enter"), ("Inner thumb", 630, "Space", "Backspace")):
        b += [wire([q(f), (x + 30, q(f)[1]), (x + 30, ty)], "thumb"), wire([(x - 30, ty - 40), (x - 30, ty)], "gnd")]
        over += [rect(x - 55, ty, 110, 104, "#e9ecef", "#8b949e", 8), pill(x - 30, ty - 46, "GND", "gnd", size=13),
                 text(x, ty + 38, f.split()[0] + " thumb", 14, anchor="middle", weight=600),
                 text(x, ty + 62, s1, 16, anchor="middle", weight=700), text(x, ty + 84, s2, 15, "#57606a", "middle")]
        pad(x - 30, ty, "gnd")
        pad(x + 30, ty, "thumb")
    ex, et, eb = 868, 700, 812
    A, G, B, S1, S2 = (ex - 48, et), (ex, et), (ex + 48, et), (ex - 48, eb), (ex + 48, eb)
    b += [wire([q("A"), (q("A")[0], 625), (A[0], 625), A], "enc"), wire([q("B"), (q("B")[0], 645), (B[0], 645), B], "enc"),
          wire([q("push"), (q("push")[0], 622), (985, 622), (985, 850), (S2[0], 850), S2], "enc"),
          wire([(ex, et - 30), G], "gnd"), wire([S1, (S1[0], eb + 34)], "gnd")]
    over += [rect(ex - 80, et, 160, eb - et, "#cfd4da", "#8b949e", 8), circ(ex, 756, 26, "#b3bac2", "#8b949e"),
             text(ex, 761, "EC11", 14, anchor="middle", weight=700), pill(ex, et - 36, "GND", "gnd", size=13),
             pill(S1[0], eb + 40, "GND", "gnd", size=13), text(ex - 88, et + 60, "Encoder", 15, anchor="end", weight=700),
             text(A[0], et + 28, "A", 14, anchor="middle", weight=700), text(G[0], et + 28, "C", 14, anchor="middle", weight=700),
             text(B[0], et + 28, "B", 14, anchor="middle", weight=700), text(ex, eb - 8, "push", 14, anchor="middle", weight=700)]
    for p, net in ((A, "enc"), (G, "gnd"), (B, "enc"), (S1, "gnd"), (S2, "enc")):
        pad(*p, net)

    # --- TrackPoint, pads up, stick side facing you
    px, py = 1110, 690
    for i, (s, f) in enumerate((("VCC", None), ("RESET", "TrackPoint RESET"), ("CLK", "TrackPoint CLK"),
                                ("DATA", "TrackPoint DATA"), ("GND", None))):
        x = px + i * 48
        net = "tp" if f else s.lower()
        b.append(wire([q(f), (x, q(f)[1]), (x, py)], "tp") if f else wire([(x, py - 40), (x, py)], net))
        if not f:
            over.append(pill(x, py - 46, s, net, size=13))
        over.append(text(x, py + 30, s, 13, "#fff", "middle", 700))
        pad(x, py, net)
    over[0:0] = [rect(px - 30, py - 14, 252, 74, "#2f6b4a", r=8), rect(px - 10, py + 46, 212, 140, "#cfd4da", "#8b949e", 10),
                 rect(px + 66, py + 62, 60, 60, "#b3bac2", "#8b949e", 6), rect(px + 85, py + 81, 22, 22, "#cf1f3a", "#8a1226", 3),
                 text(px + 96, py + 152, "T430 TrackPoint", 16, anchor="middle", weight=700),
                 text(px + 96, py + 173, "stick side facing you", 13, "#57606a", "middle")]

    # --- nice!view
    hx = 1560
    hy = {"CS": 150, "GND": 198, "VCC": 246, "SCL": 294, "SDA": 342}
    cs, da, cl = q("Display CS"), q("Display SDA"), q("Display SCL")
    b += [wire([cs, (1490, cs[1]), (1490, hy["CS"]), (hx, hy["CS"])], "disp", r=7),
          wire([da, (1512, da[1]), (1512, hy["SDA"]), (hx, hy["SDA"])], "disp"),
          wire([cl, (1482, cl[1]), (1482, hy["SCL"]), (hx, hy["SCL"])], "disp"),
          wire([(hx - 30, hy["GND"]), (hx, hy["GND"])], "gnd"), wire([(hx - 30, hy["VCC"]), (hx, hy["VCC"])], "vcc"),
          pill(hx - 22, hy["GND"], "GND", "gnd", "end", 13), pill(hx - 22, hy["VCC"], "VCC", "vcc", "end", 13)]
    over += [rect(hx - 18, 122, 190, 248, "#e9ecef", "#8b949e", 10), rect(hx + 60, 140, 96, 212, "#c4d1c6", "#8b949e", 4),
             text(hx + 77, 396, "nice!view", 16, anchor="middle", weight=700)]
    for s, y in hy.items():
        pad(hx, y, {"GND": "gnd", "VCC": "vcc"}.get(s, "disp"))
        over.append(text(hx + 18, y + 5, s, 14, weight=700))

    # --- power, reset and the supply name tags
    bp, bm, g, r = n.at("B+"), n.at("B-"), n.at("GND", 0), n.at("RST")
    b += [wire([bm, (1044, bm[1]), (1044, 62), (262, 62), (262, 88), (216, 88)], "gnd"),
          wire([(216, 130), (446, 130)], "bat"), wire([(446, 130), bp], "bat"),
          wire([g, (440, g[1])], "gnd"), wire([r, (440, r[1])], "rst"),
          wire([n.at("VCC"), (650, n.at("VCC")[1])], "vcc"), wire([n.at("GND", 1), (1040, n.at("GND", 1)[1])], "gnd"),
          wire([n.at("GND", 2), (1040, n.at("GND", 2)[1])], "gnd")]
    over += [rect(50, 66, 136, 88, "#dfe5ea", "#8b949e", 8), rect(186, 70, 36, 80, "#fff", "#8b949e", 4),
             text(108, 106, "Battery", 16, anchor="middle", weight=700), text(108, 127, "755060", 14, "#57606a", "middle"),
             text(176, 94, "\u2212", 18, C["gnd"], "end", 700), text(176, 136, "+", 18, C["bat"], "end", 700),
             text(204, 168, "JST", 13, "#57606a", "middle"), circ(204, 88, 6, C["gnd"]), circ(204, 130, 6, C["bat"]),
             rect(370, 110, 130, 40, "#cfd4da", "#8b949e", 6),
             wire([(396, 130), (435, 130)], "bat", halo=False), circ(396, 130, 8, C["bat"], "#8a6d24", 2.5),
             circ(435, 130, 8, C["bat"], "#8a6d24", 2.5), circ(474, 130, 8, "#fff", "#8a6d24", 2.5),
             text(435, 98, "Power switch", 15, anchor="middle", weight=700),
             rect(344, 176, 92, 88, "#e9ecef", "#8b949e", 8), circ(382, 220, 20, "#20262d"),
             text(334, 225, "Reset button", 15, anchor="end", weight=700),
             pill(650, n.at("VCC")[1], "VCC", "vcc", "end", 13), pill(1034, n.at("GND", 1)[1], "GND", "gnd", "start", 13),
             pill(1034, n.at("GND", 2)[1], "GND", "gnd", "start", 13)]
    pad(436, g[1], "gnd")
    pad(436, r[1], "rst")

    # --- how to read it
    lx, ly = 1530, 470
    over += [text(lx, ly, "How to read it", 18, weight=700)]
    for i, s in enumerate(("All GND tags are joined.", "All VCC tags are joined.", "A gap where wires cross", "means they don\u2019t touch.",
                           "A dot means they join.", "White diode bands point", "to the row wire, or to", "the 5-way switch.",
                           "Keys show the left half\u2019s", "letter, then the right\u2019s.")):
        over.append(text(lx, ly + 30 + i * 25, s, 15, "#3a424b"))
    W, H = 1760, 1620
    over += [text(24, 34, "nipboard: complete wiring for one half", 24, weight=700),
             text(700, 34, "Both halves are wired the same. nice!nano seen from below, the side you solder.", 15, "#57606a")]
    save("complete_wiring", W, H, "Complete wiring of one nipboard half: nice!nano, key matrix, 5-way switch, thumb keys, "
         "encoder, TrackPoint, nice!view, battery, power switch and reset button", b + [n.pads()] + over)


def draw_all():
    check()
    fig_pinmap(True)
    fig_pinmap(False)
    fig_trackpoint()
    fig_encoder()
    fig_thumbs()
    fig_display()
    fig_fiveway()
    fig_power()
    fig_key()
    fig_matrix("left")
    fig_matrix("right")
    fig_everything()


if __name__ == "__main__":
    draw_all()
    print("wrote", sorted(f for f in os.listdir(OUT) if f.endswith(".svg")))
