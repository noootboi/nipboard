"""Write the KiCad 9 schematic, symbols and footprints for the reversible board.

    python pcb/scripts/make_schematic.py

Makes pcb/board and pcb/lib. Change this script, not the files it writes. The
connections follow WIRING.md; check_sides.py checks the finished board against
the firmware, as a left half and as a right half.

The same board is the left half with F.Cu up and the right half with B.Cu up.
Parts go underneath, so each has pads on both faces. The nice!nano and display
are the exception: they plug in from above and are not mirrored, so turning the
board over swaps their pins. Solder jumpers put that right: JL on the left
half's underside (B.Cu), JR on the right half's underside (F.Cu). Only the
jumpers on the socket side are ever closed.
"""
import json
import math
import pathlib
import uuid

PCB = pathlib.Path(__file__).resolve().parent.parent
G = 1.27
KEYS = [  # value shown on each switch, left/right half, by column (0 = outer pinky), top to bottom
    "outer top,outer home,outer bottom", "Q/P,A/;,Z//", "W/O,S/L,X/.", "E/I,D/K,C/comma", "R/U,F/J,V/M", "T/Y,G/H,B/N"]
NANO = ["D1", "D0", "GND", "GND", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9",
        "RAW", "GND", "RST", "VCC", "D21", "D20", "D19", "D18", "D15", "D14", "D16", "D10"]
NET = {"D0": "COL0", "D4": "COL1", "D5": "COL2", "D9": "COL3", "D14": "COL4", "D18": "COL5",
       "D19": "ROW0", "D20": "ROW1", "D21": "ROW2", "D15": "FIVEWAY_COM", "D16": "THUMB_OUTER", "D10": "THUMB_INNER",
       "D1": "DISP_CS", "D2": "DISP_SDA", "D3": "DISP_SCL", "D6": "TP_DATA", "D7": "TP_CLK", "D8": "TP_RESET",
       "RST": "RESET", "VCC": "VCC", "GND": "GND", "RAW": "RAW"}
# The controller's holes: A1-A12 is the row with D1 to D9 on the left half, B1-B12
# the row with RAW to D10. On the right half the two rows change places.
HOLES = [f"{r}{i + 1}" for r in "AB" for i in range(12)]
VIEW = ["DISP_SDA", "DISP_SCL", "VCC", "GND", "DISP_CS"]        # display header, same order on both halves


def jumpers():
    """(side, pin 1 net, pin 2 net) of every jumper: L ones closed on the left half, R ones on the right.

    Ground comes only from row 3. The controller's other GND pins stay
    unconnected, so that closing the wrong face can't tie VCC to ground. RAW has
    a jumper too: the battery reaches it through the power switch.
    """
    out = []
    for i in range(12):
        for a, side in (("A", "L"), ("B", "L"), ("A", "R"), ("B", "R")):
            name = NANO[i + 12 * ((a == "B") != (side == "R"))]
            if not (name == "GND" and i != 2):
                out.append((side, f"HOLE_{a}{i + 1}", NET[name]))
    for i in (0, 1, 3, 4):
        out += [("L", f"VIEW_{i + 1}", VIEW[i]), ("R", f"VIEW_{i + 1}", VIEW[4 - i])]
    return out


# Wires that come down through a slot in the plate go into holes. The rest come
# from below, so they get flat pads or a connector: the plate lies on the top side.
HDR = "nipboard:Holes_{}"
WIRES = "nipboard:WirePads_1x{:02d}"
PLUG = "nipboard:JST_Reversible_1x05"
# J3 and J4 take the same plug. Their pins are ordered so that swapping the two
# plugs does no harm: the encoder's contacts then never join VCC to ground.
# reference, symbol, value, footprint, [(pin name, net)]
CONNECTORS = [
    ("J1", "MiddlePads", "nice!nano middle pads", "nipboard:Holes_MiddlePads",
     [("101", "ENC_PUSH"), ("102", "ENC_B"), ("107", "ENC_A")]),
    ("J2", "NiceView", "nice!view", HDR.format("1x05"),
     [(f"V{i + 1}", "VCC" if i == 2 else f"VIEW_{i + 1}") for i in range(5)]),
    ("J3", "Encoder", "Encoder", PLUG,
     [("A", "ENC_A"), ("C", "GND"), ("B", "ENC_B"), ("PUSH", "ENC_PUSH"), ("PUSH_GND", "GND"), ("MP", "GND")]),
    ("J4", "TrackPoint", "TrackPoint", PLUG,
     [("DATA", "TP_DATA"), ("VCC", "VCC"), ("CLK", "TP_CLK"), ("RESET", "TP_RESET"), ("GND", "GND"), ("MP", "GND")]),
    ("J5", "FiveWay", "5-way switch", HDR.format("2x03"),
     [("COM", "FIVEWAY_COM")] + [(d, "FW_" + d) for d in ("LEFT", "DOWN", "PRESS", "UP", "RIGHT")]),
    # On the board's edges, facing the case wall. None: not connected. The battery's lead keeps
    # its in-line JST PH plug and is soldered to J6: a PH socket on the board has no room underneath.
    ("S1", "PowerSwitch", "PCM12SMTR", "nipboard:PCM12_Reversible", [("BAT", "BAT_PLUS"), ("COM", "RAW")]),
    ("S2", "ResetButton", "EVQ-P7C01P", "nipboard:EVQP7C_Reversible", [("RST", "RESET"), ("GND", "GND")]),
    ("J6", "Battery", "Battery lead", WIRES.format(2), [("+", "BAT_PLUS"), ("-", "GND")]),
]


def uid(*a):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "nipboard/" + "/".join(map(str, a))))


def n(v):
    return f"{round(v, 3):g}"


def effects(extra=""):
    return f"(effects (font (size 1.27 1.27)){extra})"


def prop(name, value, x, y, hide=False, extra=""):
    return f'(property "{name}" "{value}" (at {n(x)} {n(y)} 0) {effects(extra + (" (hide yes)" if hide else ""))})'


# ------------------------------------------------------------------ symbols
def pin(x, y, rot, length, name, num):
    return (f'(pin passive line (at {n(x)} {n(y)} {rot}) (length {n(length)}) '
            f'(name "{name}" {effects()}) (number "{num}" {effects()}))')


def line(*pts):
    return f'(polyline (pts {" ".join(f"(xy {n(x)} {n(y)})" for x, y in pts)}) (stroke (width 0.254) (type default)) (fill (type none)))'


def symbol(name, ref, body, pins, box_h=2.54, show=False, bom=True):
    hide = "" if show else "(pin_numbers (hide yes)) "
    names = "(pin_names (offset 1.016))" if show else "(pin_names (offset 0) (hide yes))"
    return (f'(symbol "{name}" {hide}{names} (exclude_from_sim no) (in_bom {"yes" if bom else "no"}) (on_board yes) '
            + prop("Reference", ref, 0, box_h + 1.27) + prop("Value", name, 0, -box_h - 1.27)
            + prop("Footprint", "", 0, 0, True) + prop("Datasheet", "", 0, 0, True) + prop("Description", "", 0, 0, True)
            + f'(symbol "{name}_0_1" {body}) (symbol "{name}_1_1" {" ".join(pins)}))')


def box(w, h):
    return f'(rectangle (start {n(-w)} {n(h)}) (end {n(w)} {n(-h)}) (stroke (width 0.254) (type default)) (fill (type background)))'


SYMBOLS, PINS = {}, {}      # PINS: symbol -> {number: (x, y)}, y up


def add(name, ref, body, pins, **kw):
    PINS[name] = {num: (x, y) for x, y, _, _, _, num in pins}
    SYMBOLS[name] = (body, pins, ref, kw)


add("KeySwitch", "SW", line((-2.54, 0), (2.032, 1.778)) + line((2.54, 0), (2.032, 0)),
    [(-5.08, 0, 0, 2.54, "1", "1"), (5.08, 0, 180, 2.54, "2", "2")])
add("Diode", "D", line((-1.27, 1.27), (-1.27, -1.27), (1.27, 0), (-1.27, 1.27)) + line((1.27, 1.27), (1.27, -1.27)),
    [(-3.81, 0, 0, 2.54, "A", "2"), (3.81, 0, 180, 2.54, "K", "1")])
add("Resistor", "R", box(2.54, 1.016), [(-5.08, 0, 0, 2.54, "1", "1"), (5.08, 0, 180, 2.54, "2", "2")])
add("Jumper", "J", line((-2.54, 0), (-0.508, 0)) + line((0.508, 0), (2.54, 0)) + box(1.27, 1.016),
    [(-5.08, 0, 0, 2.54, "1", "1"), (5.08, 0, 180, 2.54, "2", "2")], bom=False)
add("NiceNano", "U", box(10.16, 16.51),     # pin names: what is there on the left half / on the right half
    [(-12.7, 13.97 - 2.54 * i, 0, 2.54, f"{NANO[i]}/{NANO[12 + i]}", HOLES[i]) for i in range(12)]
    + [(12.7, 13.97 - 2.54 * i, 180, 2.54, f"{NANO[12 + i]}/{NANO[i]}", HOLES[12 + i]) for i in range(12)], box_h=16.51, show=True)
for _, _name, _, _, _pins in CONNECTORS:
    _h = G * len(_pins) + 1.27
    add(_name, "J", box(7.62, _h), [(-10.16, _h - 2.54 - 2.54 * i, 0, 2.54, p, p if p == "MP" else str(i + 1)) for i, (p, _) in enumerate(_pins)],
        box_h=_h, show=True)


def symbol_text(name, lib=""):
    body, pins, ref, kw = SYMBOLS[name]
    t = symbol(name, ref, body, [pin(*p) for p in pins], **kw)
    return t.replace(f'(symbol "{name}" ', f'(symbol "{lib}{name}" ', 1)


# ------------------------------------------------------------------ schematic
class Sheet:
    def __init__(self):
        self.side, self.project, self.root, self.items = "board", "nipboard", uid("board", "root"), []

    def part(self, ref, name, value, x, y, fp, dnp=False, small=False, **extra):
        h = SYMBOLS[name][3].get("box_h", 2.54)
        props = [prop("Reference", ref, x, y - (1.905 if small else h + 1.27)), prop("Value", value, x, y + h + 1.27, small),
                 prop("Footprint", fp, x, y, True), prop("Datasheet", "", x, y, True), prop("Description", "", x, y, True)]
        props += [prop(k, v, x, y, True) for k, v in extra.items()]
        self.items.append(
            f'(symbol (lib_id "nipboard:{name}") (at {n(x)} {n(y)} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if small else "yes"}) (on_board yes) '
            f'(dnp {"yes" if dnp else "no"}) (uuid "{uid(self.side, ref)}") {" ".join(props)} '
            + " ".join(f'(pin "{k}" (uuid "{uid(self.side, ref, k)}"))' for k in PINS[name])
            + f' (instances (project "{self.project}" (path "/{self.root}" (reference "{ref}") (unit 1)))))')
        return {k: (x + px, y - py) for k, (px, py) in PINS[name].items()}

    def wire(self, a, b):
        self.items.append(f'(wire (pts (xy {n(a[0])} {n(a[1])}) (xy {n(b[0])} {n(b[1])})) (stroke (width 0) (type default)) '
                          f'(uuid "{uid(self.side, "wire", a, b)}"))')

    def label(self, net, at, left):
        """A net name on a short wire from a pin, pointing away from the part."""
        end = (at[0] + (-2.54 if left else 2.54), at[1])
        self.wire(at, end)
        self.items.append(f'(global_label "{net}" (shape passive) (at {n(end[0])} {n(end[1])} {180 if left else 0}) '
                          f'(effects (font (size 1.27 1.27)) (justify {"right" if left else "left"})) (uuid "{uid(self.side, net, at)}"))')

    def no_connect(self, at):
        self.items.append(f'(no_connect (at {n(at[0])} {n(at[1])}) (uuid "{uid(self.side, "nc", at)}"))')

    def note(self, text, x, y, size=2.0):
        self.items.append(f'(text "{text}" (exclude_from_sim no) (at {n(x)} {n(y)} 0) (effects (font (size {size} {size})) (justify left)) '
                          f'(uuid "{uid(self.side, "note", text)}"))')

    def write(self):
        libs = " ".join(symbol_text(s, "nipboard:") for s in SYMBOLS)
        return (f'(kicad_sch (version 20250114) (generator "make_schematic") (generator_version "9.0") (uuid "{self.root}") (paper "A2")\n'
                f'(title_block (title "nipboard, both halves") (rev "4") (comment 1 "Made by pcb/scripts/make_schematic.py"))\n'
                f'(lib_symbols {libs})\n' + "\n".join(self.items)
                + '\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n')


def grid(v):
    return round(v / G) * G


def draw():
    s = Sheet()
    SW, DI = "nipboard:Choc_V2_Hotswap", "nipboard:D_SOD-123_Reversible"
    s.note("Letter keys: column > switch > diode > row", 15.24, 15.24)
    for c in range(6):
        for r, letter in enumerate(KEYS[c].split(",")):
            x, y, i = grid(38.1 + 63.5 * c), grid(27.94 + 17.78 * r), 3 * c + r + 1
            sw = s.part(f"SW{i}", "KeySwitch", letter, x, y, SW if c else SW + "_Outer", Key=f"c{c}r{2 - r}")
            di = s.part(f"D{i}", "Diode", "1N4148W", grid(x + 12.7), y, DI)
            s.label(f"COL{c}", sw["1"], True)
            s.wire(sw["2"], di["2"])
            s.label(f"ROW{r}", di["1"], False)
    s.note("Thumb keys: own pins, no diodes", 15.24, 88.9)
    for i, (where, key) in enumerate((("OUTER", "thumb1"), ("INNER", "thumb2"))):
        sw = s.part(f"SW{19 + i}", "KeySwitch", f"{where.title()} thumb", grid(43.18), grid(101.6 + 17.78 * i), SW, Key=key)
        s.label("THUMB_" + where, sw["1"], True)
        s.label("GND", sw["2"], False)
    s.note("5-way switch: one diode per direction, bands towards the switch", 15.24, 139.7)
    for i, d in enumerate(("LEFT", "DOWN", "PRESS", "UP", "RIGHT")):
        di = s.part(f"D{19 + i}", "Diode", "1N4148W", grid(43.18), grid(152.4 + 12.7 * i), DI)
        s.label(f"COL{i}", di["2"], True)
        s.label("FW_" + d, di["1"], False)
    s.note("Controller", 116.84, 88.9)
    u = s.part("U1", "NiceNano", "nice!nano v2", grid(144.78), grid(115.57), "nipboard:NiceNano_Sockets")
    for i, name in enumerate(NANO):
        s.label("HOLE_" + HOLES[i], u[HOLES[i]], i < 12)
    s.note("Parts on wires, and the display", 210.82, 88.9)
    for i, (ref, name, value, fp, pins) in enumerate(CONNECTORS):
        j = s.part(ref, name, value, grid(246.38 + 63.5 * (i % 2)), grid(109.22 + 35.56 * (i // 2)), fp)
        for k, (_, net) in enumerate(pins):
            at = j["MP" if pins[k][0] == "MP" else str(k + 1)]
            s.no_connect(at) if net is None else s.label(net, at, True)
    s.note("TrackPoint pull-ups: fit only if the module has none", 116.84, 152.4)
    for i, net in enumerate(("TP_CLK", "TP_DATA")):
        q = s.part(f"R{i + 1}", "Resistor", "4.7k", grid(144.78), grid(165.1 + 12.7 * i), "nipboard:R_0805_Reversible", dnp=True)
        s.label(net, q["1"], True)
        s.label("VCC", q["2"], False)
    s.note("Solder jumpers: close every JL for a left half, or every JR for a right half. Never both.", 15.24, 218.44)
    for k, (side, hole, net) in enumerate(jumpers()):
        n_ = 1 + sum(1 for q in jumpers()[:k] if q[0] == side)
        x, y = grid(40.64 + 63.5 * (k // 12) + 0), grid(226.06 + 5.08 * (k % 12))
        j = s.part(f"J{side}{n_}", "Jumper", "open", x, y, "nipboard:Jumper", small=True)
        s.label(hole, j["1"], True)
        s.label(net, j["2"], False)
    return s


# ------------------------------------------------------------------ footprints (y down, seen from above)
def fp_line(x1, y1, x2, y2, layer, w=0.12):
    return f'(fp_line (start {n(x1)} {n(y1)}) (end {n(x2)} {n(y2)}) (stroke (width {w}) (type solid)) (layer "{layer}"))'


def fp_box(x, y, layer, w=0.12, cx=0, cy=0):
    p = [(cx - x, cy - y), (cx + x, cy - y), (cx + x, cy + y), (cx - x, cy + y)]
    return " ".join(fp_line(*a, *b, layer, w) for a, b in zip(p, p[1:] + p[:1]))


def pad(num, x, y, size, drill, kind="thru_hole", shape="circle"):
    layers = '"*.Mask"' if kind == "np_thru_hole" else '"*.Cu" "*.Mask"'
    return f'(pad "{num}" {kind} {shape} (at {n(x)} {n(y)}) (size {size} {size}) (drill {drill}) (layers {layers}))'


def smd(num, x, y, w, h, face, ratio=0.15):
    """A flat pad. ratio 0: a plain rectangle."""
    shape = f"roundrect (at {n(x)} {n(y)})" if ratio else f"rect (at {n(x)} {n(y)})"
    return (f'(pad "{num}" smd {shape} (size {n(w)} {n(h)}) (layers "{face}.Cu" "{face}.Mask" "{face}.Paste")'
            + (f' (roundrect_rratio {ratio}))' if ratio else ')'))


def link(num, x, y):
    """A small hole that joins the pads on the two faces. Covered by solder mask."""
    return f'(pad "{num}" thru_hole circle (at {n(x)} {n(y)}) (size 0.6 0.6) (drill 0.3) (layers "*.Cu") (remove_unused_layers no))'


def both_faces(name, descr, x, w, h, via, band=False):
    """Two flat pads, the same on both faces. Pad 1 is at -x."""
    pads = [f(s) for s, num in ((-1, "1"), (1, "2")) for f in (
        lambda s: smd(num, s * x, 0, w, h, "F"), lambda s: smd(num, s * x, 0, w, h, "B"), lambda s: link(num, s * via, 0))]
    c = via + 0.45
    if band:        # a bar beside pad 1, like the one on the diode
        pads += [fp_line(-c - 0.15, -0.65, -c - 0.15, 0.65, f + ".SilkS", 0.2) for f in "FB"]
    return footprint(name, descr, "\n".join(pads + [fp_box(c, h / 2 + 0.2, f + ".CrtYd", 0.05) for f in "FB"]), -2, "smd")


def wire_pads(count):
    pads = []
    for i in range(count):
        x = 2.54 * (i - (count - 1) / 2)
        pads += [smd(i + 1, x, 0, 1.8, 3, "F"), smd(i + 1, x, 0, 1.8, 3, "B"), link(i + 1, x, 1.7)]
    return footprint(f"WirePads_1x{count:02d}", f"{count} flat pads for soldering wires to, the same on both faces",
                     "\n".join(pads + [fp_box(1.27 * count, 2.1, f + ".CrtYd", 0.05, 0, 0.2) for f in "FB"]), -3, "smd")


def plug(pitch, pad_w, pad_h, pad_y, mp_x, mp_y, mp_w, mp_h, name, part, count=5):
    """A side-entry JST connector that can be soldered to either face. Looking at
    the face it is on, with the cable side towards you, pin 1 is on the left. So
    the pins on B.Cu run the other way and no jumpers are needed."""
    pads = []
    for face, s in (("F", 1), ("B", -1)):
        pads += [smd(k + 1, s * pitch * (k - (count - 1) / 2), pad_y, pad_w, pad_h, face) for k in range(count)]
        pads += [smd("MP", m * mp_x, mp_y, mp_w, mp_h, face) for m in (-1, 1)]
    top, low = pad_y - pad_h / 2 - 0.25, mp_y + mp_h / 2 + 0.25
    box_ = [fp_box(mp_x + mp_w / 2 + 0.25, (low - top) / 2, f + ".CrtYd", 0.05, 0, (low + top) / 2) for f in "FB"]
    return footprint(name, f"{part}, pads on both faces", "\n".join(pads + box_), top - 1, "smd")


def socket(outer=False):
    """Kailh CPG135001S30 hot-swap socket for Choc V2, for either face.

    Hole and pad positions from Kailh's drawing KHA-PG1350-005EN and the owner's
    keyswitch library (SW_Hotswap_Kailh_Choc_V1V2), plus the mirror image. The
    mirrored hole for contact 2 cuts into contact 1's pad, so that corner goes.
    outer=True takes 0.65 mm off one pad, for column 0, which is next to the case wall."""
    hole = lambda x, y, d: pad("", x, y, d, d, "np_thru_hole")
    body = [hole(0, 0, 5.05), hole(0, 5.9, 3.05)] + [hole(s * 5, 3.8, 3.05) for s in (-1, 1)] + [hole(s * 5, -5.15, 1.6) for s in (-1, 1)]
    r = 1.525 + 0.27
    for face, s in (("B", 1), ("F", -1)):
        # Contact 1: 2.6 x 2.6 around (3.5, 5.95), less a circle round the hole at (5, 3.8).
        x0, x1, y0, y1 = 2.2, 4.8, 4.65, 7.25
        arc = [(5 + r * math.cos(a), 3.8 + r * math.sin(a)) for a in (math.pi * k / 48 for k in range(97))]
        arc = sorted((x, y) for x, y in arc if x0 < x < x1 and y > y0)
        ends = [(5 - math.sqrt(r * r - (y0 - 3.8) ** 2), y0)] + arc + [(x1, 3.8 + math.sqrt(r * r - (x1 - 5) ** 2))]
        pts = [(x0, y0)] + ends + [(x1, y1), (x0, y1)]
        ax, ay = 3.2, 6.35
        body.append(f'(pad "1" smd custom (at {n(s * ax)} {n(ay)}) (size 1 1) (layers "{face}.Cu" "{face}.Mask" "{face}.Paste") '
                    '(options (clearance outline) (anchor circle)) (primitives (gr_poly (pts '
                    + " ".join(f"(xy {n(s * (x - ax))} {n(y - ay)})" for x, y in pts) + ') (width 0) (fill yes))))')
        cut = 0.65 if outer and face == "B" else 0
        body.append(smd(2, -s * (8.5 - cut / 2), 3.8, 2.6 - cut, 2.6, face, 0.1))
        body += [fp_box(4.8, 3.5, face + ".Fab", 0.1, -s * 2.65, 4.85),     # the socket
                 fp_box(6.75, 3.6, face + ".CrtYd", 0.05, -s * 2.5, 4.8)]
    return footprint("Choc_V2_Hotswap" + "_Outer" * outer, "Kailh Choc V2 (PG1353) in a CPG135001S30 hot-swap socket, on either face", "\n".join(body), -3.5, "smd")


def slide_switch():
    """C&K PCM12SMTR, a right-angle slide switch, on either face. Pads from KiCad's
    SW_SPDT_PCM12, plus the mirror image on B.Cu. The handle points to +y, past the
    board's edge. Pad 2 is the common; the switch joins it to 1 or to the third
    terminal, which is only soldered down: it is unnumbered, like the mounting pads,
    so that its pads on the two faces aren't one net to be joined."""
    body = [pad("", s * 1.5, 0.33, 0.9, 0.9, "np_thru_hole") for s in (-1, 1)]
    for face, s in (("F", 1), ("B", -1)):
        body += [smd(num, s * x, -1.43, 0.7, 1.5, face, 0) for num, x in (("1", -2.25), ("2", 0.75), ("", 2.25))]
        # the two in front are 0.1 mm shorter than KiCad's, to stay clear of the board's edge
        body += [smd("", m * 3.65, y, 1.0, h, face, 0) for m in (-1, 1) for y, h in ((-0.78, 0.8), (1.38, 0.7))]
        body += [fp_box(3.35, 1.3, face + ".Fab", 0.1, 0, 0.3), fp_box(0.65, 0.78, face + ".Fab", 0.1, s * -0.75, 2.38),
                 fp_box(4.42, 2.95, face + ".CrtYd", 0.05, 0, 0.47)]
    return footprint("PCM12_Reversible", "C&K PCM12SMTR right-angle slide switch, on either face. Handle towards +y",
                     "\n".join(body), -3.5, "smd")


def side_button():
    """Panasonic EVQ-P7C01P, a side-push tactile switch, on either face. Pads and
    locating holes from KiCad's SW_SPST_EVQP7C, which is the same both ways round.
    The plunger points to +y, past the board's edge."""
    body = [pad("", 0, s * 0.9, 0.7, 0.7, "np_thru_hole") for s in (-1, 1)]
    for face in "FB":
        body += [smd(num, x, y, 1.4, 1.05, face, 0.25) for num, y in (("1", -0.72), ("2", 0.72)) for x in (-1.8, 1.8)]
        body += [fp_box(1.75, 1.45, face + ".Fab", 0.1), fp_box(0.85, 0.325, face + ".Fab", 0.1, 0, 1.775),
                 fp_box(2.75, 2.025, face + ".CrtYd", 0.05, 0, 0.325)]
    return footprint("EVQP7C_Reversible", "Panasonic EVQ-P7C01P side-push switch, on either face. Plunger towards +y",
                     "\n".join(body), -2.5, "smd")


def holes(rows, count):
    """Numbered across the rows first, like KiCad's pin headers. Pin 1 is square."""
    pads = [pad(str(i * rows + j + 1), 2.54 * j, 2.54 * i, 1.7, 1.0, shape="circle" if i or j else "rect")
            for i in range(count) for j in range(rows)]
    w, h = 1.27 * (rows - 1), 1.27 * (count - 1)
    return footprint(f"Holes_{rows}x{count:02d}", f"{rows} x {count} holes, 2.54 mm apart, for wires or a socket",
                     "\n".join(pads + [fp_box(w + 1, h + 1, "F.CrtYd", 0.05, w, h)]), -2)


def footprint(name, descr, body, ref_y, kind="through_hole"):
    text = lambda kind, t, y, layer: (f'(property "{kind}" "{t}" (at 0 {n(y)} 0) (layer "{layer}") '
                                      '(effects (font (size 1 1) (thickness 0.15))))')
    return (f'(footprint "{name}" (version 20241229) (generator "make_schematic") (layer "F.Cu") (descr "{descr}") '
            f'{text("Reference", "REF**", ref_y, "F.Fab")} {text("Value", name, ref_y + 1.5, "F.Fab")} (attr {kind})\n{body})\n')


PLUG_TYPE = "SH"        # the bigger ones leave no room between the sockets to push a plug in
PLUGS = {   # pitch, signal pads (w, h, y), mounting pads (x, y, w, h): as in KiCad's own footprints
    "PH": (2.0, 1.0, 3.5, -2.85, 6.35, 2.9, 1.5, 3.4, "JST_Reversible_1x05", "JST S5B-PH-SM4-TB, 2.0 mm, side entry"),
    "SH": (1.0, 0.6, 1.55, -2.0, 2.0 + 1.3, 1.875, 1.2, 1.8, "JST_Reversible_1x05", "JST SM05B-SRSS-TB, 1.0 mm, side entry"),
    "GH": (1.25, 0.6, 1.7, -1.85, 4.35, 1.35, 1.0, 2.7, "JST_Reversible_1x05", "JST SM05B-GHS-TB, 1.25 mm, side entry"),
}
FOOTPRINTS = {
    "Choc_V2_Hotswap": socket(),
    "Choc_V2_Hotswap_Outer": socket(True),
    "D_SOD-123_Reversible": both_faces("D_SOD-123_Reversible", "SOD-123 diode on either face, pad 1 is the cathode (band)", 1.65, 1.1, 1.3, 2.45, band=True),
    "R_0805_Reversible": both_faces("R_0805_Reversible", "0805 resistor on either face", 0.95, 1.1, 1.45, 1.75),
    "Jumper": footprint("Jumper", "Solder jumper, open. Pad 1 goes to the hole, pad 2 to the signal",
                        "\n".join([smd(1, -0.6, 0, 0.9, 1.3, "F"), smd(2, 0.6, 0, 0.9, 1.3, "F"), fp_box(1.15, 0.75, "F.CrtYd", 0.05)]).replace(' "F.Paste"', ""), -1.5, "smd exclude_from_pos_files exclude_from_bom"),
    "JST_Reversible_1x05": plug(*PLUGS[PLUG_TYPE]),
    "PCM12_Reversible": slide_switch(),
    "EVQP7C_Reversible": side_button(),
    "Holes_MiddlePads": footprint("Holes_MiddlePads", "3 holes, 2 mm apart, for the wires to the nice!nano's middle pads",
                                  "\n".join([pad(str(i + 1), 0, 2 * (i - 1), 1.4, 0.8, shape="circle" if i else "rect") for i in range(3)] + [fp_box(1, 3, "F.CrtYd", 0.05)]), -4),
    "NiceNano_Sockets": footprint(
        "NiceNano_Sockets", "nice!nano v2, components up, on two 12-pin sockets. USB end at the top. Holes A1-A12 and B1-B12",
        "\n".join([pad(HOLES[i], -7.62 if i < 12 else 7.62, -13.97 + 2.54 * (i % 12), 1.6, 1.0, shape="rect" if i == 0 else "circle")
                   for i in range(24)] + [fp_box(9.0, 16.5, "F.Fab", 0.1, 0, -0.8), fp_box(0.95, 15.1, "F.CrtYd", 0.05, -7.62), fp_box(0.95, 15.1, "F.CrtYd", 0.05, 7.62)]), 0),
    "Holes_1x05": holes(1, 5),
    "Holes_2x03": holes(2, 3),
    "WirePads_1x02": wire_pads(2),
}


def main():
    def put(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    lib = PCB / "lib"
    put(lib / "nipboard.kicad_sym", '(kicad_symbol_lib (version 20241209) (generator "make_schematic") (generator_version "9.0")\n'
        + "\n".join(symbol_text(s) for s in SYMBOLS) + "\n)\n")
    for name, text in FOOTPRINTS.items():
        put(lib / "nipboard.pretty" / f"{name}.kicad_mod", text)
    where = PCB / "board"
    put(where / "nipboard.kicad_sch", draw().write())
    pro = where / "nipboard.kicad_pro"
    if not pro.exists():        # KiCad keeps the design rules here, so never overwrite it
        put(pro, json.dumps({"meta": {"filename": pro.name, "version": 3}}, indent=2) + "\n")
    put(where / "sym-lib-table", '(sym_lib_table (version 7)\n  (lib (name "nipboard") (type "KiCad") (uri "${KIPRJMOD}/../lib/nipboard.kicad_sym") (options "") (descr ""))\n)\n')
    put(where / "fp-lib-table", '(fp_lib_table (version 7)\n  (lib (name "nipboard") (type "KiCad") (uri "${KIPRJMOD}/../lib/nipboard.pretty") (options "") (descr ""))\n)\n')


if __name__ == "__main__":
    main()
