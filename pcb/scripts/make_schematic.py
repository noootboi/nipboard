"""Write the KiCad 9 schematics, symbols and footprints for both halves.

    python pcb/scripts/make_schematic.py

Makes pcb/left, pcb/right and pcb/lib. Change this script, not the files it
writes. The connections follow WIRING.md; check_netlist.py checks the result
against the firmware.
"""
import json
import pathlib
import uuid

PCB = pathlib.Path(__file__).resolve().parent.parent
G = 1.27
KEYS = {  # value shown on each switch, by column (0 = outer pinky), top to bottom
    "left": ["L outer top,L outer home,L outer bottom", "Q,A,Z", "W,S,X", "E,D,C", "R,F,V", "T,G,B"],
    "right": ["R outer top,R outer home,R outer bottom", "P,;,/", "O,L,.", "I,K,comma", "U,J,M", "Y,H,N"],
}
NANO = ["D1", "D0", "GND", "GND", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9",
        "RAW", "GND", "RST", "VCC", "D21", "D20", "D19", "D18", "D15", "D14", "D16", "D10"]
NET = {"D0": "COL0", "D4": "COL1", "D5": "COL2", "D9": "COL3", "D14": "COL4", "D18": "COL5",
       "D19": "ROW0", "D20": "ROW1", "D21": "ROW2", "D15": "FIVEWAY_COM", "D16": "THUMB_OUTER", "D10": "THUMB_INNER",
       "D1": "DISP_CS", "D2": "DISP_SDA", "D3": "DISP_SCL", "D6": "TP_DATA", "D7": "TP_CLK", "D8": "TP_RESET",
       "RST": "RESET", "VCC": "VCC", "GND": "GND", "RAW": None}
# Wires that come down through a slot in the plate go into holes. The rest come
# from below, so they get flat pads: the plate lies on the board's top side.
HDR = "nipboard:Holes_{}"
WIRES = "nipboard:WirePads_1x{:02d}"
# reference, symbol, value, footprint, [(pin name, net)]
CONNECTORS = [
    ("J1", "MiddlePads", "nice!nano middle pads", HDR.format("1x03"),
     [("101", "ENC_PUSH"), ("102", "ENC_B"), ("107", "ENC_A")]),
    ("J2", "NiceView", "nice!view", HDR.format("1x05"),
     [("SDA", "DISP_SDA"), ("SCL", "DISP_SCL"), ("VCC", "VCC"), ("GND", "GND"), ("CS", "DISP_CS")]),
    ("J3", "Encoder", "Encoder", WIRES.format(5),
     [("A", "ENC_A"), ("C", "GND"), ("B", "ENC_B"), ("PUSH", "ENC_PUSH"), ("PUSH_GND", "GND")]),
    ("J4", "TrackPoint", "TrackPoint", WIRES.format(5),
     [("VCC", "VCC"), ("GND", "GND"), ("DATA", "TP_DATA"), ("CLK", "TP_CLK"), ("RESET", "TP_RESET")]),
    ("J5", "FiveWay", "5-way switch", HDR.format("2x03"),
     [("COM", "FIVEWAY_COM")] + [(d, "FW_" + d) for d in ("LEFT", "DOWN", "PRESS", "UP", "RIGHT")]),
    ("J6", "ResetButton", "Reset button", WIRES.format(2), [("RST", "RESET"), ("GND", "GND")]),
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
add("NiceNano", "U", box(10.16, 16.51),
    [(-12.7, 13.97 - 2.54 * i, 0, 2.54, NANO[i], str(i + 1)) for i in range(12)]
    + [(12.7, 13.97 - 2.54 * i, 180, 2.54, NANO[12 + i], str(13 + i)) for i in range(12)], box_h=16.51, show=True)
for _, _name, _, _, _pins in CONNECTORS:
    _h = G * len(_pins) + 1.27
    add(_name, "J", box(7.62, _h), [(-10.16, _h - 2.54 - 2.54 * i, 0, 2.54, p, str(i + 1)) for i, (p, _) in enumerate(_pins)],
        box_h=_h, show=True)


def symbol_text(name, lib=""):
    body, pins, ref, kw = SYMBOLS[name]
    t = symbol(name, ref, body, [pin(*p) for p in pins], **kw)
    return t.replace(f'(symbol "{name}" ', f'(symbol "{lib}{name}" ', 1)


# ------------------------------------------------------------------ schematic
class Sheet:
    def __init__(self, side):
        self.side, self.project, self.root, self.items = side, f"nipboard_{side}", uid(side, "root"), []

    def part(self, ref, name, value, x, y, fp, dnp=False, **extra):
        h = SYMBOLS[name][3].get("box_h", 2.54)
        props = [prop("Reference", ref, x, y - h - 1.27), prop("Value", value, x, y + h + 1.27),
                 prop("Footprint", fp, x, y, True), prop("Datasheet", "", x, y, True), prop("Description", "", x, y, True)]
        props += [prop(k, v, x, y, True) for k, v in extra.items()]
        self.items.append(
            f'(symbol (lib_id "nipboard:{name}") (at {n(x)} {n(y)} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) '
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
        return (f'(kicad_sch (version 20250114) (generator "make_schematic") (generator_version "9.0") (uuid "{self.root}") (paper "A3")\n'
                f'(title_block (title "nipboard, {self.side} half") (rev "draft 1") (comment 1 "Made by pcb/scripts/make_schematic.py"))\n'
                f'(lib_symbols {libs})\n' + "\n".join(self.items)
                + '\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n')


def grid(v):
    return round(v / G) * G


def draw(side):
    s = Sheet(side)
    SW, DI = "nipboard:Choc_V2_Solder", "Diode_SMD:D_SOD-123"
    s.note("Letter keys: column > switch > diode > row", 15.24, 15.24)
    for c in range(6):
        for r, letter in enumerate(KEYS[side][c].split(",")):
            x, y, i = grid(38.1 + 63.5 * c), grid(27.94 + 17.78 * r), 3 * c + r + 1
            sw = s.part(f"SW{i}", "KeySwitch", letter, x, y, SW, Key=f"c{c}r{2 - r}")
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
        at = u[str(i + 1)]
        s.label(NET[name], at, i < 12) if NET[name] else s.no_connect(at)
    s.note("Parts on wires, and the display", 210.82, 88.9)
    for i, (ref, name, value, fp, pins) in enumerate(CONNECTORS):
        j = s.part(ref, name, value, grid(246.38 + 63.5 * (i % 2)), grid(109.22 + 35.56 * (i // 2)), fp)
        for k, (_, net) in enumerate(pins):
            s.label(net, j[str(k + 1)], True)
    s.note("TrackPoint pull-ups: fit only if the module has none", 116.84, 152.4)
    for i, net in enumerate(("TP_CLK", "TP_DATA")):
        q = s.part(f"R{i + 1}", "Resistor", "4.7k", grid(144.78), grid(165.1 + 12.7 * i), "Resistor_SMD:R_0805_2012Metric", dnp=True)
        s.label(net, q["1"], True)
        s.label("VCC", q["2"], False)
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


def wire_pads(count):
    pads = [f'(pad "{i + 1}" smd roundrect (at {n(2.54 * (i - (count - 1) / 2))} 0) (size 1.8 3) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.2))'
            for i in range(count)]
    w = 1.27 * count
    return footprint(f"WirePads_1x{count:02d}", f"{count} flat pads for soldering wires to",
                     "\n".join(pads + [fp_box(w, 1.75, "F.CrtYd", 0.05)]), -3, "smd")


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


FOOTPRINTS = {
    "Choc_V2_Solder": footprint(
        "Choc_V2_Solder", "Kailh Choc V2 (PG1353), soldered. Hole positions as in kiswitch and siderakb key-switches",
        "\n".join([pad("", 0, 0, 5.05, 5.05, "np_thru_hole"), pad("1", 0, 5.9, 2.2, 1.2), pad("2", -5, 3.8, 2.2, 1.2),
                   pad("", 5, -5.15, 2.0, 1.6), fp_box(7, 7, "F.Fab", 0.1), fp_box(7.25, 7.25, "F.CrtYd", 0.05)]), -3.5),
    "NiceNano_Sockets": footprint(
        "NiceNano_Sockets", "nice!nano v2, components up, on two 12-pin sockets. USB end at the top. Pins 1-12 are D1 to D9, 13-24 are RAW to D10",
        "\n".join([pad(str(i + 1), -7.62 if i < 12 else 7.62, -13.97 + 2.54 * (i % 12), 1.7, 1.0, shape="rect" if i == 0 else "circle")
                   for i in range(24)] + [fp_box(9.0, 16.5, "F.Fab", 0.1, 0, -0.8), fp_box(1.1, 15.1, "F.CrtYd", 0.05, -7.62), fp_box(1.1, 15.1, "F.CrtYd", 0.05, 7.62)]), 0),
    "Holes_1x03": holes(1, 3),
    "Holes_1x05": holes(1, 5),
    "Holes_2x03": holes(2, 3),
    "WirePads_1x02": wire_pads(2),
    "WirePads_1x05": wire_pads(5),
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
    for side in KEYS:
        sheet, where = draw(side), PCB / side
        put(where / f"nipboard_{side}.kicad_sch", sheet.write())
        pro = where / f"nipboard_{side}.kicad_pro"
        if not pro.exists():        # KiCad keeps the design rules here, so never overwrite it
            put(pro, json.dumps({"meta": {"filename": pro.name, "version": 3}}, indent=2) + "\n")
        put(where / "sym-lib-table", '(sym_lib_table (version 7)\n  (lib (name "nipboard") (type "KiCad") (uri "${KIPRJMOD}/../lib/nipboard.kicad_sym") (options "") (descr ""))\n)\n')
        put(where / "fp-lib-table", '(fp_lib_table (version 7)\n  (lib (name "nipboard") (type "KiCad") (uri "${KIPRJMOD}/../lib/nipboard.pretty") (options "") (descr ""))\n)\n')


if __name__ == "__main__":
    main()
