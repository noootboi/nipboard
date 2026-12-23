"""Check that the order files really are the board: read the zip back and compare it with the design.

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/check_order.py pcb/order/FILE.zip [board.kicad_pcb]

A small Gerber reader draws each file again: copper, solder mask, paste, printed labels and edge.
Whatever is in one but not in the other, by more than 0.01 mm, is a fault. The holes are compared one by one: place, size and
whether they are plated.
"""
import math
import pathlib
import re
import sys
import zipfile

import pcbnew

PCB = pathlib.Path(__file__).resolve().parent.parent
mm = pcbnew.FromMM
ROUND, FINE = pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.002)
LAYERS = {"F_Cu": pcbnew.F_Cu, "B_Cu": pcbnew.B_Cu, "F_Mask": pcbnew.F_Mask, "B_Mask": pcbnew.B_Mask, "F_Paste": pcbnew.F_Paste,
          "B_Paste": pcbnew.B_Paste, "F_Silkscreen": pcbnew.F_SilkS, "B_Silkscreen": pcbnew.B_SilkS, "Edge_Cuts": pcbnew.Edge_Cuts}
PRINT = {pcbnew.F_SilkS: pcbnew.F_Mask, pcbnew.B_SilkS: pcbnew.B_Mask}


def ring(points):
    p = pcbnew.SHAPE_POLY_SET()
    p.NewOutline()
    for x, y in points:
        p.Append(pcbnew.VECTOR2I(round(x), round(y)))
    return p


def disc(x, y, d, n=96):
    # drawn a little large, so that its sides and not its corners are on the circle's middle
    r = d / 2 * (1 + 0.5 * (1 - math.cos(math.pi / n)))
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def stroke(a, b, w):
    t = math.atan2(b[1] - a[1], b[0] - a[0])
    half = lambda c, t0: [(c[0] + w / 2 * math.cos(t0 + math.pi * k / 32), c[1] + w / 2 * math.sin(t0 + math.pi * k / 32)) for k in range(33)]
    return half(b, t - math.pi / 2) + half(a, t + math.pi / 2)


def spin(pts, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


class Gerber:
    """Draws the part of the Gerber language that KiCad writes. y points up here."""

    def __init__(self, text):
        self.macro, self.shape, self.area = {}, {}, pcbnew.SHAPE_POLY_SET()
        self.batch, self.dark = pcbnew.SHAPE_POLY_SET(), True      # drawing, or cutting away
        for name, body in re.findall(r"%AM(\w+)\*(.*?)%", text, re.S):
            self.macro[name] = [re.sub(r"\s", "", b) for b in body.split("*") if b.strip() and not b.strip().startswith("0 ")]
        for num, kind, args in re.findall(r"%ADD(\d+)(\w+),?([^*]*)\*%", text):
            self.shape[int(num)] = kind, [float(a) for a in args.split("X") if a]
        if "%MOMM*%" not in text or "%FSLAX46Y46*%" not in text:
            raise SystemExit("not in millimetres with 6 decimals")
        self.draw(re.sub(r"%A[MD].*?%", "", text, flags=re.S))
        self.flush()

    def flush(self):
        self.batch.Simplify()
        (self.area.BooleanAdd if self.dark else self.area.BooleanSubtract)(self.batch)
        self.batch = pcbnew.SHAPE_POLY_SET()

    def outlines(self, num):
        kind, a = self.shape[num]
        if kind == "C":
            return [disc(0, 0, mm(a[0]))]
        if kind == "R":
            w, h = mm(a[0]) / 2, mm(a[1]) / 2
            return [[(-w, -h), (w, -h), (w, h), (-w, h)]]
        out = []
        for line in self.macro[kind]:
            v = [eval(re.sub(r"\$(\d+)", lambda m: repr(a[int(m[1]) - 1]), q), {"__builtins__": {}}) if re.fullmatch(r"[-+$\d.]+", q)
                 else sys.exit(f"can't read {line}") for q in line.split(",")]
            if v[0] == 1:
                out.append(disc(mm(v[3]), mm(v[4]), mm(v[2])))
            elif v[0] == 4:
                pts = [(mm(v[3 + 2 * k]), mm(v[4 + 2 * k])) for k in range(int(v[2]))]
                out.append(spin(pts, v[-1]))
            elif v[0] == 20:
                (x0, y0), (x1, y1), w = (mm(v[3]), mm(v[4])), (mm(v[5]), mm(v[6])), mm(v[2])
                n = math.hypot(x1 - x0, y1 - y0) or 1
                u, q = (y0 - y1) / n * w / 2, (x1 - x0) / n * w / 2
                out.append(spin([(x0 + u, y0 + q), (x0 - u, y0 - q), (x1 - u, y1 - q), (x1 + u, y1 + q)], v[7]))
            elif v[0] == 21:
                w, h, x, y = mm(v[2]) / 2, mm(v[3]) / 2, mm(v[4]), mm(v[5])
                out.append(spin([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], v[6]))
            else:
                raise SystemExit(f"can't read {line}")
        return out

    def draw(self, text):
        x = y = 0
        tool, mode, region, path = None, "G01", False, []
        for word in re.findall(r"%[^%]*%|[^*%\s][^*%]*\*", text):
            if word.startswith("%"):
                if word.startswith("%LP"):
                    if self.dark != (word[3] == "D"):
                        self.flush()
                    self.dark = word[3] == "D"
                continue
            word = word[:-1]
            if word.startswith("G04") or word in ("G75", "M02"):
                continue
            m = re.match(r"(G0?[123])(?=[XYID*]|$)", word)
            if m:
                mode, word = "G0" + m[1][-1], word[len(m[1]):]
            if word == "G36":
                region, path = True, []
            elif word == "G37":
                region = False
                self.put(path)
            elif re.fullmatch(r"D\d\d+", word):
                tool = int(word[1:])
            elif word:
                m = re.fullmatch(r"(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?D0([123])", word)
                if not m:
                    raise SystemExit(f"can't read {word}")
                nx, ny = int(m[1]) if m[1] else x, int(m[2]) if m[2] else y
                if m[5] == "1":
                    pts = [(x, y), (nx, ny)]
                    if mode != "G01":
                        cx, cy = x + int(m[3] or 0), y + int(m[4] or 0)
                        r, t0, t1 = math.hypot(x - cx, y - cy), math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
                        d = (t1 - t0) % (2 * math.pi) if mode == "G03" else -((t0 - t1) % (2 * math.pi))
                        d = d or (2 * math.pi if mode == "G03" else -2 * math.pi)
                        k = max(8, math.ceil(abs(d) * r / mm(0.03)))
                        pts = [(cx + r * math.cos(t0 + d * i / k), cy + r * math.sin(t0 + d * i / k)) for i in range(k)] + [(nx, ny)]
                    if region:
                        path += pts[1:]
                    else:
                        kind, a = self.shape[tool]
                        if kind != "C":
                            raise SystemExit("a line drawn with something that isn't round")
                        for p, q in zip(pts, pts[1:]):
                            self.put(stroke(p, q, mm(a[0])))
                elif m[5] == "2" and region:
                    self.put(path)
                    path = [(nx, ny)]
                elif m[5] == "3":
                    for o in self.outlines(tool):
                        self.put([(px + nx, py + ny) for px, py in o])
                x, y = nx, ny

    def put(self, pts):
        if len(pts) > 2:
            self.batch.Append(ring(pts))


def designed(board, layer):
    """What the design has on a layer, with y pointing up."""
    p = pcbnew.SHAPE_POLY_SET()
    for f in board.GetFootprints():
        for pad in f.Pads():
            if pad.IsOnLayer(layer):
                pad.TransformShapeToPolygon(p, layer, 0, FINE, pcbnew.ERROR_INSIDE)
    if layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        for t in board.GetTracks():
            if t.IsOnLayer(layer):
                t.TransformShapeToPolygon(p, layer, 0, FINE, pcbnew.ERROR_INSIDE)
        for z in board.Zones():
            if z.IsOnLayer(layer) and not z.GetIsRuleArea():
                p.Append(z.GetFilledPolysList(layer))
    parts = [d for f in board.GetFootprints() for d in list(f.GraphicalItems()) + [t for t in f.GetFields() if t.IsVisible()]]
    for d in list(board.GetDrawings()) + parts:
        if d.GetLayer() == layer:
            if isinstance(d, pcbnew.PCB_TEXT):      # the letters; the other call gives a box round them
                d.TransformTextToPolySet(p, 0, FINE, pcbnew.ERROR_INSIDE)
            else:
                d.TransformShapeToPolygon(p, layer, 0, FINE, pcbnew.ERROR_INSIDE)
    p.Simplify()
    if layer in PRINT:                          # nothing is printed on bare metal
        q = pcbnew.SHAPE_POLY_SET()
        for f in board.GetFootprints():
            for pad in f.Pads():
                if pad.IsOnLayer(PRINT[layer]):
                    pad.TransformShapeToPolygon(q, PRINT[layer], pad.GetSolderMaskExpansion(PRINT[layer]), FINE, pcbnew.ERROR_INSIDE)
        q.Simplify()
        p.BooleanSubtract(q)
    p.Mirror(pcbnew.VECTOR2I(0, 0), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    return p


def extra(a, b):
    """Area (mm2) of a that is more than 0.01 mm outside b, and a place where it is."""
    a, b = pcbnew.SHAPE_POLY_SET(a), pcbnew.SHAPE_POLY_SET(b)
    b.Inflate(mm(0.01), ROUND, FINE)
    a.BooleanSubtract(b)
    if not a.OutlineCount():
        return 0.0, ""
    c = a.BBox().Centre()
    return a.Area() / 1e12, f"near page ({c.x / 1e6:.2f}, {-c.y / 1e6:.2f})"


def holes(text):
    size, now, out = {}, None, []
    for line in text.splitlines():
        if m := re.fullmatch(r"T(\d+)C([\d.]+)", line):
            size[m[1]] = float(m[2])
        elif m := re.fullmatch(r"T(\d+)", line):
            now = m[1]
        elif m := re.fullmatch(r"X([-\d.]+)Y([-\d.]+)", line):
            out.append((round(float(m[1]), 2), round(-float(m[2]), 2), round(size[now], 3)))
        elif line and not re.match(r"M48|M30|;|FMAT|METRIC|%|G90|G05|T0", line):
            raise SystemExit(f"can't read the drill line {line}")
    return out


def main(order, path=PCB / "board/nipboard.kicad_pcb"):
    board, bad = pcbnew.LoadBoard(str(path)), []
    z = zipfile.ZipFile(order)
    files = {pathlib.Path(n).name: n for n in z.namelist()}
    read = lambda end: next((z.read(n).decode() for f, n in files.items() if f.endswith(end)), None)
    for w in [w + ".gbr" for w in LAYERS] + ["-PTH.drl", "-NPTH.drl"]:
        if read(w) is None:
            bad.append(f"the zip has no {w}")
    if bad:
        print("\n".join(bad))
        return True
    for name, layer in LAYERS.items():
        got, want = Gerber(read(name + ".gbr")).area, designed(board, layer)
        (more, a), (less, b) = extra(got, want), extra(want, got)
        print(f"{name:12} {got.Area() / 1e12:8.1f} mm2 in the file, {want.Area() / 1e12:8.1f} in the design; {more:.3f} too much, {less:.3f} missing")
        if more > 0.002 or less > 0.002:
            bad.append(f"{name}: the file and the design differ, {a or b}")
    want = {True: [], False: []}
    for f in board.GetFootprints():
        for p in f.Pads():
            if p.GetDrillSizeX():
                q = p.GetPosition()
                want[p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH].append((round(q.x / 1e6, 2), round(q.y / 1e6, 2), round(p.GetDrillSizeX() / 1e6, 3)))
    for t in board.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            q = t.GetPosition()
            want[True].append((round(q.x / 1e6, 2), round(q.y / 1e6, 2), round(t.GetDrillValue() / 1e6, 3)))
    for plated, end in ((True, "-PTH.drl"), (False, "-NPTH.drl")):
        got, left = holes(read(end)), list(want[plated])
        lost = []
        for h in got:
            i = next((i for i, w in enumerate(left) if abs(w[2] - h[2]) < 1e-6 and math.dist(w[:2], h[:2]) < 0.02), None)
            left.pop(i) if i is not None else lost.append(h)
        print(f"{end[1:-4]:12} {len(got)} holes in the file, {len(want[plated])} in the design")
        if left or lost:
            bad.append(f"{end[1:]}: {len(left)} holes missing, {len(lost)} too many: {(left + lost)[:3]}")
    print("\n".join(bad) or "OK: the order files are this board, exactly.")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
