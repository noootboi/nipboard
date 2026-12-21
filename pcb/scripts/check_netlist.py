"""Run KiCad's own checks on the schematic and the board: ERC, DRC, and that the two match.

    python pcb/scripts/check_netlist.py

Also works out the connections the firmware needs, from the pins in the shield
files (read by scripts/check_wiring.py) and the key positions measured from the
CAD model. check_sides.py uses that to test the board as a left and a right half.
Needs kicad-cli.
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
                   ("J4", "GND"), ("S2", "GND"), ("J6", "-"), (switch["thumb1"], "2"), (switch["thumb2"], "2")}
    nets["VCC"] = {("U1", "VCC"), ("J2", "VCC"), ("J4", "VCC"), ("R1", "2"), ("R2", "2")}
    nets["RST"] = {("U1", "RST"), ("S2", "RST")}
    nets["RAW"] = {("U1", "RAW"), ("S1", "COM")}       # battery > power switch > RAW
    nets["BAT+"] = {("J6", "+"), ("S1", "BAT")}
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


def report(kind, *args):
    """Every violation KiCad finds, as text."""
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "report.json"
        file = PCB / "board" / ("nipboard.kicad_sch" if kind == "sch" else "nipboard.kicad_pcb")
        subprocess.run([CLI, kind, "erc" if kind == "sch" else "drc", "--severity-all", "--format", "json", *args, "-o", str(out), str(file)],
                       check=True, capture_output=True)
        r = json.loads(out.read_text(encoding="utf-8"))
    found = [v for s in r.get("sheets", []) for v in s["violations"]]
    for k in ("violations", "unconnected_items", "schematic_parity"):
        found += r.get(k, [])
    return [v["description"] + ": " + ", ".join(i["description"] for i in v["items"]) for v in found]


if __name__ == "__main__":
    problems = [f"ERC: {v}" for v in report("sch")] + [f"DRC: {v}" for v in report("pcb", "--schematic-parity")]
    print("\n".join(problems) or "OK: ERC and DRC find nothing, and the board matches the schematic.")
    raise SystemExit(bool(problems))
