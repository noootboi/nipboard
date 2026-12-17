"""Check both schematics: KiCad's own rules, then every connection against the firmware.

    python pcb/scripts/check_netlist.py

The expected connections are worked out from the pins in the shield files (read
by scripts/check_wiring.py) and the key positions measured from the CAD model.
Needs kicad-cli, and the internet for ZMK's pin names.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

PCB = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PCB.parent / "scripts"))
import check_wiring as cw

CLI = shutil.which("kicad-cli") or r"C:\Program Files\KiCad\9.0\bin\kicad-cli.exe"
MIDDLE = {"101", "102", "107"}


def netlist_xml(sch):
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "net.xml"
        subprocess.run([CLI, "sch", "export", "netlist", "--format", "kicadxml", "-o", str(out), str(sch)],
                       check=True, capture_output=True)
        return ET.parse(out).getroot()


def netlist(sch):
    """(nets as sets of (part, pin name or number), {part: {field: value}})"""
    root = netlist_xml(sch)
    parts = {c.get("ref"): {"value": c.findtext("value"), **{f.get("name"): f.text for f in c.iter("field")}}
             for c in root.iter("comp")}
    nets = []
    for net in root.iter("net"):
        nodes = set()
        for node in net.iter("node"):
            ref, num, name = node.get("ref"), node.get("pin"), node.get("pinfunction")
            # The nice!nano has three GND pins, so those also keep their number.
            nodes.add((ref, num if ref[:2] == "SW" or ref[0] == "R" else f"{name}{num}" if ref == "U1" and name == "GND" else name))
        nets.append(frozenset(nodes))
    return nets, parts


def expected(fw, parts, keys):
    """The nets the firmware needs, given which CAD key each switch stands for."""
    switch = {p["Key"]: ref for ref, p in parts.items() if ref.startswith("SW")}
    if set(switch) != set(keys):
        raise SystemExit(f"the schematic's keys don't match the CAD model: {set(switch) ^ set(keys)}")
    at = lambda pin: ("J1" if pin in MIDDLE else "U1", pin)
    nets = {f: {at(pin)} for f, pin in fw.items()}
    nets["GND"] = {("U1", "GND3"), ("U1", "GND4"), ("U1", "GND14"), ("J2", "GND"), ("J3", "C"), ("J3", "PUSH_GND"),
                   ("J4", "GND"), ("J6", "GND"), (switch["thumb1"], "2"), (switch["thumb2"], "2")}
    nets["VCC"] = {("U1", "VCC"), ("J2", "VCC"), ("J4", "VCC"), ("R1", "2"), ("R2", "2")}
    nets["RST"] = {("U1", "RST"), ("J6", "RST")}
    nets["RAW"] = {("U1", "RAW")}
    for name, k in keys.items():
        if "net_col" in k:
            sw = switch[name]
            d = "D" + sw[2:]
            nets[f"Col {k['net_col']}"].add((sw, "1"))
            nets[name] = {(sw, "2"), (d, "A")}
            nets[f"Row {k['net_row']}"].add((d, "K"))
    nets["Outer thumb"].add((switch["thumb1"], "1"))
    nets["Inner thumb"].add((switch["thumb2"], "1"))
    nets["5-way COM"].add(("J5", "COM"))
    for i, d in enumerate(cw.DIRECTIONS):
        nets[f"Col {i}"].add((f"D{19 + i}", "A"))
        nets[d] = {(f"D{19 + i}", "K"), ("J5", d.upper())}
    for f, nodes in {"Display CS": [("J2", "CS")], "Display SDA": [("J2", "SDA")], "Display SCL": [("J2", "SCL")],
                     "Encoder A": [("J3", "A")], "Encoder B": [("J3", "B")], "Encoder push": [("J3", "PUSH")],
                     "TrackPoint CLK": [("J4", "CLK"), ("R1", "1")], "TrackPoint DATA": [("J4", "DATA"), ("R2", "1")],
                     "TrackPoint RESET": [("J4", "RESET")]}.items():
        nets[f].update(nodes)
    return {k: frozenset(v) for k, v in nets.items()}


def check(side, pins):
    sch = PCB / side / f"nipboard_{side}.kicad_sch"
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        rpt = pathlib.Path(tmp) / "erc.json"
        subprocess.run([CLI, "sch", "erc", "--severity-all", "--format", "json", "-o", str(rpt), str(sch)],
                       check=True, capture_output=True)
        for sheet in json.loads(rpt.read_text(encoding="utf-8"))["sheets"]:
            bad += [f"{side} ERC: {v['description']}" for v in sheet["violations"]]
    fw, _ = cw.trace(side, pins)
    nets, parts = netlist(sch)
    keys = json.loads((PCB / f"positions_{side}.json").read_text(encoding="utf-8"))["keys"]
    want = expected(fw, parts, keys)
    for name, nodes in want.items():
        if nodes not in nets:
            near = max(nets, key=lambda s: len(s & nodes))
            bad.append(f"{side} {name}: missing {sorted(nodes - near)}, extra {sorted(near - nodes)}")
    for s in set(nets) - set(want.values()):
        bad.append(f"{side}: unexpected connection {sorted(s)}")
    print(f"{side}: {len(parts)} parts, {len(nets)} nets, {sum(map(len, nets))} pins compared")
    return bad


if __name__ == "__main__":
    version = cw.zmk_version()
    pin_names = cw.Pins(cw.zmk_pin_file(None, version))
    problems = check("left", pin_names) + check("right", pin_names) + cw.errors
    print("\n".join(problems) or "OK: both schematics match the firmware, pin for pin.")
    raise SystemExit(bool(problems))
