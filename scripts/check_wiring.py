"""Checks that the firmware, the docs and the wiring diagrams name the same pins.

Run with any Python 3, no packages needed:
    python scripts/check_wiring.py

The firmware is the reference. Every key is traced the way ZMK scans it, from
the pin through the matrix transform to its position in nipboard_keys.h, on both
halves. The result is compared with:

  - the pin comments in the firmware files
  - the pin tables and lists in FIRMWARE.md and WIRING.md
  - images/wiring/make_wiring.py, and every SVG it draws

It doesn't read ordinary sentences, so "a wire to D8" in a paragraph can still
go out of date.

ZMK's own nice!nano pin file turns D numbers into nRF52840 pins. It is downloaded
at the ZMK version in config/west.yml. Use --zmk-pins FILE to work offline.
"""
import argparse
import os
import re
import sys
import tempfile
import time
import urllib.request

sys.dont_write_bytecode = True

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHIELD = "boards/shields/nipboard/"
DIAGRAMS = "images/wiring/"
ZMK_PINS = ("https://raw.githubusercontent.com/zmkfirmware/zmk/{}/"
            "app/module/boards/nicekeyboards/nice_nano/arduino_pro_micro_pins.dtsi")

COLS = [f"Col {i}" for i in range(6)]
ROWS = [f"Row {i}" for i in range(3)]
THUMBS = ["Outer thumb", "Inner thumb"]
DISPLAY = ["Display CS", "Display SDA", "Display SCL"]
ENCODER = ["Encoder A", "Encoder B", "Encoder push"]
TRACKPOINT = ["TrackPoint CLK", "TrackPoint DATA", "TrackPoint RESET"]
FUNCTIONS = COLS + ROWS + ["5-way COM"] + THUMBS + DISPLAY + ENCODER + TRACKPOINT
DIRECTIONS = ["left", "down", "press", "up", "right"]      # on columns 0 to 4

PIN = r"(?:pad )?(D\d+|10[127])\b"
NRF = r"(P\d\.\d\d)"

errors = []


def error(source, message):
    errors.append(f"{source}: {message}")


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def find(pattern, text, what):
    """The only match of pattern. Stops the check if the file has changed shape."""
    hits = re.findall(pattern, text)
    if len(hits) != 1:
        sys.exit(f"Can't check: expected one {what}, found {len(hits)}. "
                 "If the file was rearranged, update scripts/check_wiring.py.")
    return hits[0]


def compare(source, found, firmware, functions):
    """found is [(function, pin)]. Each function must be there and match the firmware."""
    for f in functions:
        if f not in dict(found):
            error(source, f"{f} is missing")
    for f, pin in found:
        if f not in firmware:
            error(source, f"unknown function {f!r}")
        elif pin != firmware[f]:
            error(source, f"{f} is on {pin}, but the firmware uses {firmware[f]}")


# ---------------------------------------------------------------- pin names
class Pins:
    """Turns devicetree pins into D numbers, using ZMK's pin file."""

    def __init__(self, text):
        body = find(r"pro_micro: connector \{([\s\S]*?)\};", text, "pro_micro connector in ZMK's pin file")
        self.nrf = {f"D{d}": f"P{port}.{int(bit):02d}"
                    for d, port, bit in re.findall(r"<(\d+) 0 &gpio(\d) (\d+) 0>", body)}
        # The pads between the pin rows have no D number. The label is the nRF pin.
        self.nrf.update({"101": "P1.01", "102": "P1.02", "107": "P1.07"})
        self.name = {v: k for k, v in self.nrf.items()}

    def port(self, port, bit):
        nrf = f"P{port}.{int(bit):02d}"
        return self.name.get(nrf, nrf)

    def gpios(self, text):
        return [f"D{n}" if c == "pro_micro" else self.port(c[-1], n)
                for c, n in re.findall(r"<&(pro_micro|gpio[01])\s+(\d+)", text)]


def zmk_version():
    west = find(r"- name: zmk\n\s+remote: \S+\n\s+revision: (\S+)", read("config/west.yml"), "ZMK version in config/west.yml")
    build = find(r"build-user-config\.yml@(\S+)", read(".github/workflows/build.yml"), "ZMK version in build.yml")
    if west != build:
        error(".github/workflows/build.yml", f"builds with ZMK {build}, but config/west.yml has {west}")
    return west


def zmk_pin_file(path, version):
    if path:
        with open(path, encoding="utf-8") as f:
            return f.read()
    url = ZMK_PINS.format(version)
    for wait in (2, 5, None):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                return r.read().decode("utf-8")
        except OSError as e:
            if wait is None or getattr(e, "code", None) == 404:
                sys.exit(f"Can't check: couldn't download {url} ({e})")
            time.sleep(wait)


# ---------------------------------------------------------------- firmware
def devicetree(name):
    """A firmware file without comments, with its pin macros filled in."""
    text = re.sub(r"//.*|/\*[\s\S]*?\*/", "", read(SHIELD + name))
    for macro, value in re.findall(r"#define (\w+)\s+(<.*>)", text):
        text = re.sub(rf"(?<!#define )\b{macro}\b", lambda _: value, text)
    return text


def node(text, name, where):
    """The inside of the one node whose opening line is `name {`."""
    find(rf"(?<![\w&]){re.escape(name)} \{{", text, f"{name!r} in {where}")
    start = i = re.search(rf"(?<![\w&]){re.escape(name)} \{{", text).end()
    depth = 1
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[start:i - 1]


def prop(text, name, where):
    return find(rf"(?<![\w-]){name}\s*=([^;]*);", text, f"{name} in {where}")


def trace(side, pins):
    """{function: pin} for one half, plus the keymap positions it reaches."""
    over = f"nipboard_{side}.overlay"
    base, ps2, o = devicetree("nipboard.dtsi"), devicetree("nipboard-ps2.dtsi"), devicetree(over)
    S = side[0].upper()
    number = lambda t, name, where: int(prop(t, name, where).strip(" <>"))

    # --- keys: (row pin, column pin) in the matrix, (None, pin) for a direct key
    rows = pins.gpios(prop(base, "row-gpios", "nipboard.dtsi"))
    cols = pins.gpios(prop(node(o, "&kscan_matrix", over), "col-gpios", over))
    direct = pins.gpios(prop(node(o, "&kscan_direct", over), "input-gpios", over))
    direct_row = number(node(base, "direct_keys: direct", "nipboard.dtsi"), "row-offset", "direct_keys")
    direct_col = number(node(o, "&direct_keys", over), "col-offset", over)
    first_col = number(node(o, "&default_transform", over), "col-offset", over) if "&default_transform" in o else 0
    if direct_row < len(rows):
        error("nipboard.dtsi", f"the direct keys' row-offset {direct_row} overlaps the {len(rows)} matrix rows")
    contact = {}
    for i, (r, c) in enumerate(re.findall(r"RC\((\d+),(\d+)\)", base)):
        r, c = int(r), int(c) - first_col
        if r < len(rows) and 0 <= c < len(cols):
            contact[i] = rows[r], cols[c]
        elif r == direct_row and 0 <= c - direct_col < len(direct):
            contact[i] = None, direct[c - direct_col]

    position = {k: int(v) for k, v in re.findall(r"#define (\w+)\s+(\d+)", read(SHIELD + "include/nipboard_keys.h"))}
    found = {}

    def key(name, row, col):
        """Each key must sit on the same row and column pin as its neighbours."""
        if position[name] not in contact:
            error(over, f"nothing scans key {name} (position {position[name]})")
            return
        for f, pin in zip((row, col), contact[position[name]]):
            if f and found.setdefault(f, pin) != pin:
                error(over, f"key {name} is on {pin}, but the other {f} keys are on {found[f]}")
            elif not f and pin:
                error(over, f"key {name} is in the matrix, not on its own pin")

    for r, letter in enumerate("TMB"):
        for c in range(6):
            key(f"{S}{letter}{5 - c}", f"Row {r}", f"Col {c}")
    for c, d in enumerate(DIRECTIONS):
        key(f"{S}J_{d.upper()}", "5-way COM", f"Col {c}")
    key(S + "H1", None, "Outer thumb")
    key(S + "H0", None, "Inner thumb")
    key(S + "EC", None, "Encoder push")

    # --- everything else
    enc = node(base, f"{side}_encoder: {side}_encoder", "nipboard.dtsi")
    single = {"Encoder A": (enc, "a-gpios"), "Encoder B": (enc, "b-gpios"), "Display CS": (base, "cs-gpios"),
              "TrackPoint CLK": (ps2, "scl-gpios"), "TrackPoint DATA": (ps2, "sda-gpios"),
              "TrackPoint RESET": (ps2, "rst-gpios")}
    for f, (text, name) in single.items():
        found[f], = pins.gpios(prop(text, name, "the firmware"))
    parked = []
    for where, text in (("nipboard.dtsi", base), ("nipboard-ps2.dtsi", ps2)):
        for state in re.findall(r"psels = ([^;]*);", text):
            for signal, port, bit in re.findall(r"NRF_PSEL\((\w+), (\d), (\d+)\)", state):
                f = {"SPIM_SCK": "Display SCL", "SPIM_MOSI": "Display SDA", "UART_RX": "TrackPoint DATA"}.get(signal)
                pin = pins.port(port, bit)
                if not f or pin not in pins.nrf:         # MISO, TX and the idle RX go to pins with no pad
                    parked.append((signal, pin))
                elif found.setdefault(f, pin) != pin:
                    error(where, f"{signal} is on {pin}, but {f} is on {found[f]} elsewhere")
        if where == "nipboard-ps2.dtsi" and pins.nrf[found["TrackPoint DATA"]] not in {
                f"P{p}.{int(b):02d}" for p, b in re.findall(r"UART_RX, (\d), (\d+)", node(ps2, "uart0_ps2_default: uart0_ps2_default", where))}:
            error(where, f"the UART doesn't receive on the TrackPoint DATA pin {found['TrackPoint DATA']}")
    for signal, pin in parked:
        if pin in pins.nrf:
            error(over, f"{signal} should be parked on a pin with no pad, not {pin}")

    used = {}
    for f in FUNCTIONS:
        if f not in found:
            error(over, f"{f} isn't set")
        elif used.setdefault(found[f], f) != f:
            error(over, f"{found[f]} is used for both {used[found[f]]} and {f}")
    if {"D10", "D16"} & set(used) and "nfct-pins-as-gpios;" not in base:
        error("nipboard.dtsi", "D10 and D16 are the NFC pins, so nfct-pins-as-gpios is needed")
    return found, set(contact)


# ---------------------------------------------------------------- comments and docs
def function(name):
    """One name for a function, however the docs write it."""
    name = re.sub(r"\(.*?\)|\bkey\b", "", name).replace("nice!view", "Display").strip()
    name = name[:1].upper() + name[1:]
    return "5-way COM" if name in ("Row 3", "5-way switch COM") else name


def check_pin_names(source, text, pins):
    """Every 'D0 ... P0.08' pair must match ZMK's pin file."""
    pairs = re.findall(rf"{PIN}\W{{1,8}}{NRF}", text) + [(d, p) for p, d in re.findall(rf"{NRF} \({PIN}", text)]
    for d, nrf in pairs:
        if pins.nrf.get(d) != nrf:
            error(source, f"{d} is {pins.nrf.get(d, 'not a pin')}, not {nrf}")
    return len(pairs)


def check_comments(fw, pins):
    files = ["nipboard.dtsi", "nipboard-ps2.dtsi", "nipboard_left.overlay", "nipboard_right.overlay"]
    for name in files:
        text = read(SHIELD + name)
        check_pin_names(name, text, pins)
        # a pin with its function in a comment on the same line
        for cell, f in re.findall(r"(<&\w+\s+\d+)[^>\n]*>\s*// (row \d|col \d|outer thumb|inner thumb|encoder push)", text):
            compare(name, [(function(f), pins.gpios(cell)[0])], fw, [])
    head = read(SHIELD + files[0]).split("*/")[0]
    found = [(function(f), p) for f, p in re.findall(rf"(row \d|col \d|(?:outer|inner) thumb|encoder push) +{PIN}", head)]
    for label, names in (("nice!view", DISPLAY), ("Encoder", ENCODER[:2]), ("TrackPoint", TRACKPOINT)):
        line = find(rf"\* +{label} +(.*)", head, f"{label} line in the nipboard.dtsi header")
        found += [(f"{names[0].split()[0]} {s}", p) for s, p in re.findall(rf"(\w+)(?:/\w+)? {PIN} \(", line)]
    compare("nipboard.dtsi header", found, fw, FUNCTIONS)
    ps2 = " ".join(re.sub(r"\n \*", " ", read(SHIELD + files[1]).split("*/")[0]).split())
    found = [("TrackPoint " + s, p) for s, p in re.findall(rf"(CLK|DATA|RESET) on {PIN}", ps2)]
    compare("nipboard-ps2.dtsi header", found, fw, TRACKPOINT)


def section(md, heading, source):
    return find(rf"(?m)^#+ {re.escape(heading)}\n([\s\S]*?)(?=^#+ |\Z)", md, f"{heading!r} section in {source}")


def table(text):
    lines = [[c.strip() for c in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]
    return [cells for cells in lines if not set("".join(cells)) <= set("- ")]


def check_firmware_md(fw, pins):
    src = "FIRMWARE.md"
    md = read(src)
    if check_pin_names(src, md, pins) < len(FUNCTIONS):
        error(src, "the pin map doesn't give an nRF52840 pin for every function")
    bare = lambda cell: cell.replace("pad ", "")
    compare(src + " pin map", [(function(r[0]), bare(r[1])) for r in table(section(md, "Pin map", src))[1:]], fw, FUNCTIONS)

    matrix = section(md, "Key matrix", src)
    compare(src + " key matrix", [(function(f), p) for f, p in re.findall(rf"\b((?:row|col) \d) \({PIN}\)", matrix)],
            fw, COLS + ROWS + ["5-way COM"])
    cells = [r[1:] for r in table(matrix) if r[0].startswith("row 3")]
    if cells != [["5-way " + d for d in DIRECTIONS] + ["-"]]:
        error(src + " key matrix", "the 5-way directions aren't in the firmware's column order")
    five = section(md, "5-way switch", src)
    if re.findall(r"(\w+) → col (\d)", five) != [(d, str(i)) for i, d in enumerate(DIRECTIONS)]:
        error(src + " 5-way switch", "the directions don't match the firmware's columns")
    compare(src + " 5-way switch", [(function(f), p) for f, p in re.findall(rf"(row \d) \({PIN}\)", five)], fw, ["5-way COM"])
    enc = section(md, "Rotary encoder (EC11)", src)
    compare(src + " encoder", [("Encoder " + s, p) for s, p in re.findall(rf"\b([AB]) → {PIN}", enc)]
            + [("Encoder push", p) for p in re.findall(rf"Push switch: one pin → {PIN}", enc)], fw, ENCODER)
    for heading, names in (("nice!view", DISPLAY), ("TrackPoint", TRACKPOINT)):
        compare(f"{src} {heading}", [(f"{names[0].split()[0]} {s}", p) for s, p in table(section(md, heading, src))[1:]
                                    if s not in ("GND", "VCC")], fw, names)


def check_wiring_md(fw, pins):
    src = "WIRING.md pin map"
    found = []
    for a, b, goes_to in table(section(read("WIRING.md"), "Pin map", "WIRING.md"))[1:]:
        pads, printed = a.split(", "), b.split(", ")
        if a == "Middle pads":
            pads = printed
        else:
            for p, silk in zip(pads, printed):
                check_printed(src, p, silk, pins)
        names = re.sub(r" \(.*", "", goes_to).split(", ")
        group = re.match(r"(Col|Row)\w* (\d) to (\d)$", names[0])
        if group:
            names = [f"{group[1]} {i}" for i in range(int(group[2]), int(group[3]) + 1)]
        elif names[0].split()[0] in ("nice!view", "TrackPoint", "Encoder"):
            names = names[:1] + [f"{names[0].split()[0]} {n}" for n in names[1:]]
        if not len(names) == len(pads) == len(printed):
            error(src, f"the row for {a} has {len(pads)} pins, {len(printed)} labels and {len(names)} uses")
        found += zip(map(function, names), pads)
    compare(src, found, fw, FUNCTIONS)


def check_printed(source, pin, silk, pins):
    """The board prints P0.08 as 008."""
    if pins.nrf.get(pin, "").replace("P", "").replace(".", "") != silk:
        error(source, f"{pin} is {pins.nrf.get(pin, 'not a pin')}, so the board prints something other than {silk}")


# ---------------------------------------------------------------- diagrams
def check_diagrams(fw, pins):
    sys.path.insert(0, os.path.join(ROOT, DIAGRAMS))
    import make_wiring as m
    src = DIAGRAMS + "make_wiring.py"
    name = {"A": "Encoder A", "B": "Encoder B", "push": "Encoder push"}
    compare(src + " PINS", [(name.get(f, f), p) for p, (_, f) in m.PINS.items()], fw, FUNCTIONS)
    for p, silk in m.LEFT + m.RIGHT:
        if p.startswith("D"):
            check_printed(src, p, silk, pins)

    # Draw them again and compare with the saved files.
    def load(folder):
        svgs = {}
        for f in os.listdir(folder):
            if f.endswith(".svg"):
                with open(os.path.join(folder, f), encoding="utf-8") as fh:
                    svgs[f[:-4]] = fh.read()
        return svgs

    with tempfile.TemporaryDirectory() as tmp:
        m.OUT = tmp
        try:
            m.draw_all()
        except (AssertionError, KeyError, IndexError) as e:
            error(src, f"can't draw the diagrams ({type(e).__name__}: {e})")
            return
        fresh = load(tmp)
    saved = load(os.path.join(ROOT, DIAGRAMS))
    for f in sorted(set(fresh) | set(saved)):
        if fresh.get(f) != saved.get(f):
            error(f"{DIAGRAMS}{f}.svg", "isn't what make_wiring.py draws. Run make_wiring.py again")

    # Several figures name their pins themselves, so read what each one says.
    said = {f: re.findall(r"<(?:title|text)[^>]*>([^<]*)<", s) for f, s in fresh.items()}

    def figure(f, pattern, names, flip=False, prefix=""):
        hits = [h for t in said[f] for h in re.findall(pattern, t)]
        compare(f"{src} {f}", [(function(prefix + (b if flip else a)), a if flip else b) for a, b in hits], fw, names)

    figure("trackpoint", rf"(DATA|CLK|RESET) to {PIN}", TRACKPOINT, prefix="TrackPoint ")
    figure("encoder", rf"([AB]|push)(?: switch)? to {PIN}", ENCODER, prefix="Encoder ")
    figure("encoder", rf"{PIN} → (\w+)", ENCODER, True, "Encoder ")
    figure("thumb_keys", rf"((?:outer|inner) thumb) from {PIN}", THUMBS)
    figure("nice_view", rf"(CS|SDA|SCL) to {PIN}", DISPLAY, prefix="Display ")
    figure("nice_view", rf"{PIN} → (CS|SDA|SCL)", DISPLAY, True, "Display ")
    figure("five_way_switch", rf"(COM) to {PIN}", ["5-way COM"], prefix="5-way ")
    texts = said["five_way_switch"]
    wired = [(b, a) for a, b in zip(texts, texts[1:]) if b.lower() in DIRECTIONS + ["com"]]
    want = [(d.title(), fw[f"Col {i}"]) for i, d in enumerate(DIRECTIONS)] + [("COM", fw["5-way COM"])]
    if wired != want:
        error(f"{src} five_way_switch", f"draws {wired}, but the firmware has {want}")
    for half in "left", "right":
        f = "key_matrix_" + half
        figure(f, rf"((?:Row|Col) \d) → {PIN}", COLS + ROWS)
        thumbs = [p for t in said[f] for p in re.findall(rf"{PIN} \+ GND", t)]
        if thumbs != [fw[t] for t in THUMBS]:
            error(f"{src} {f}", f"outer and inner thumb are on {thumbs}, but the firmware has {[fw[t] for t in THUMBS]}")


# ----------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--zmk-pins", metavar="FILE", help="a saved copy of ZMK's arduino_pro_micro_pins.dtsi")
    version = zmk_version()
    pins = Pins(zmk_pin_file(ap.parse_args().zmk_pins, version))

    fw, left = trace("left", pins)
    other, right = trace("right", pins)
    for f in FUNCTIONS:
        if fw.get(f) != other.get(f):
            error("nipboard_right.overlay", f"{f} is on {other.get(f)}, but the left half uses {fw.get(f)}")
    if left & right or left | right != set(range(52)):
        error("nipboard.dtsi", "the two halves don't share out all 52 keys exactly once")

    if all(f in fw for f in FUNCTIONS):
        check_comments(fw, pins)
        check_firmware_md(fw, pins)
        check_wiring_md(fw, pins)
        check_diagrams(fw, pins)
    if errors:
        print(f"{len(errors)} problem{'s' * (len(errors) > 1)} found:")
        print("\n".join("  " + e for e in errors))
        return 1
    print(f"OK: {len(left | right)} keys and {len(FUNCTIONS)} pins per half agree in the firmware, docs and diagrams "
          f"(ZMK {version} pin names).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
