"""Place every part on both boards. Run it with KiCad's own Python:

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/make_board.py

Starts a fresh .kicad_pcb for each half from its schematic and the positions
measured from the CAD model, so it DELETES any tracks. Run route.py after it.
"""
import json
import math
import pathlib
import sys

import pcbnew

PCB = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PCB / "scripts"))
import check_fit as fit
import check_netlist

STOCK = pathlib.Path(sys.executable).parent.parent / "share/kicad/footprints"
OX = {"left": 30, "right": 170}         # moves the model's axes onto KiCad's page
OY = 90
mm = pcbnew.FromMM


def to_page(side, x, y):
    return OX[side] + x, OY - y


def vec(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def rotate(x, y, deg):
    """KiCad's rotation: anticlockwise on screen, with y pointing down."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return x * c + y * s, -x * s + y * c


# ------------------------------------------------------------------ outline
def polygon(points):
    p = pcbnew.SHAPE_POLY_SET()
    p.NewOutline()
    for x, y in points:
        p.Append(vec(x, y))
    return p


def circle(x, y, r):
    return polygon([(x + r * math.cos(a * math.pi / 32), y + r * math.sin(a * math.pi / 32)) for a in range(64)])


def outline(side, d):
    page = lambda pts: [to_page(side, *p) for p in pts]
    grow = lambda p, by: p.Inflate(mm(by), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
    board = polygon(page(d["case_opening"]))
    grow(board, -fit.GAP_TO_CASE - 1)       # shrinking and growing again removes
    grow(board, 1)                          # spurs less than 2 mm wide
    encoder = polygon(page(d["encoder_body"]))
    grow(encoder, fit.ENCODER_GAP)
    cuts = [encoder]
    s = d["in_board_space"]["TrackpointExtension"][0]
    cuts.append(circle(*to_page(side, (s[0] + s[2]) / 2, (s[1] + s[3]) / 2), fit.STEM_HOLE))
    g = fit.CLIP_GAP
    for x0, y0, x1, y1 in d["in_board_space"]["FiveWayBase"]:
        cuts.append(polygon(page([(x0 - g, y0 - g), (x1 + g, y0 - g), (x1 + g, y1 + g), (x0 - g, y1 + g)])))
    for x, y in fit.screws(d):
        # The rear one is at the edge, so its hole is widened into a notch.
        cuts.append(circle(*to_page(side, x, y), 1.4))
        if y > 50:
            X, Y = to_page(side, x, y)
            cuts.append(polygon([(X - 1.4, Y), (X + 1.4, Y), (X + 1.4, Y - 8), (X - 1.4, Y - 8)]))
    for c in cuts:
        board.BooleanSubtract(c)
    board.Simplify()
    # Drop slivers that a notch may have cut off.
    while board.OutlineCount() > 1:
        areas = [abs(board.Outline(i).Area()) for i in range(board.OutlineCount())]
        board.DeletePolygon(areas.index(min(areas)))
    return board


def chains(poly):
    for ring in [poly.Outline(0)] + [poly.Hole(0, i) for i in range(poly.HoleCount(0))]:
        yield [ring.CPoint(i) for i in range(ring.PointCount())]


# ------------------------------------------------------------------ placement
class Placer:
    def __init__(self, side):
        self.side = side
        self.d = json.loads((PCB / f"positions_{side}.json").read_text(encoding="utf-8"))
        self.sch = PCB / side / f"nipboard_{side}.kicad_sch"
        self.file = str(PCB / side / f"nipboard_{side}.kicad_pcb")
        self.board = pcbnew.NewBoard(self.file)
        self.rules()
        self.load()
        self.poly = outline(side, self.d)
        for ring in chains(self.poly):
            for a, b in zip(ring, ring[1:] + ring[:1]):
                s = pcbnew.PCB_SHAPE(self.board, pcbnew.SHAPE_T_SEGMENT)
                s.SetStart(a), s.SetEnd(b), s.SetLayer(pcbnew.Edge_Cuts), s.SetWidth(mm(0.1))
                self.board.Add(s)

    def rules(self):
        """Ordinary two-layer limits, with some room to spare."""
        s = self.board.GetDesignSettings()
        s.m_CopperEdgeClearance = mm(fit.EDGE)
        s.m_MinClearance, s.m_TrackMinWidth = mm(0.2), mm(0.2)
        s.m_ViasMinSize, s.m_MinThroughDrill = mm(0.6), mm(0.3)
        c = s.m_NetSettings.GetDefaultNetclass()
        c.SetClearance(mm(0.2)), c.SetTrackWidth(mm(0.25)), c.SetViaDiameter(mm(0.6)), c.SetViaDrill(mm(0.3))

    def load(self):
        """Read parts and nets from the schematic's netlist."""
        root = check_netlist.netlist_xml(self.sch)
        self.parts = {}
        for c in root.iter("comp"):
            ref = c.get("ref")
            lib, name = c.findtext("footprint").split(":")
            folder = PCB / "lib/nipboard.pretty" if lib == "nipboard" else STOCK / f"{lib}.pretty"
            fp = pcbnew.FootprintLoad(str(folder), name)
            fp.SetFPID(pcbnew.LIB_ID(lib, name))
            fp.SetReference(ref), fp.SetValue(c.findtext("value"))
            fp.SetPath(pcbnew.KIID_PATH(f"/{c.findtext('tstamps')}"))
            fp.SetSheetname("/"), fp.SetSheetfile(self.sch.name)
            key = [f.text for f in c.iter("field") if f.get("name") == "Key"]
            fp.SetDNP(any(p.get("name") == "dnp" for p in c.iter("property")))
            fp.Reference().SetLayer(pcbnew.F_Fab), fp.Value().SetVisible(False)
            self.board.Add(fp)
            self.parts[ref] = (fp, key[0] if key else None)
        for net in root.iter("net"):
            item = pcbnew.NETINFO_ITEM(self.board, net.get("name"))
            self.board.Add(item)
            for node in net.iter("node"):
                for pad in self.parts[node.get("ref")][0].Pads():
                    if pad.GetNumber() == node.get("pin"):
                        pad.SetNet(item)
                        pad.SetPinFunction(node.get("pinfunction") or "")
        self.board.BuildListOfNets()

    def put(self, ref, X, Y, angle, below=False):
        fp = self.parts[ref][0]
        if below and not fp.IsFlipped():
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(angle)
        fp.SetPosition(vec(X, Y))
        return fp

    def page(self, x, y):
        return to_page(self.side, x, y)

    def place_fixed(self):
        d = self.d
        for ref, (fp, key) in self.parts.items():
            if key:
                k = d["keys"][key]
                X, Y = self.page(k["x"], k["y"])
                self.put(ref, X, Y, k["rot"])
                if not key.startswith("thumb"):     # its diode, underneath, anode next to switch pin 2
                    dx, dy = rotate(-5.3, -0.35, k["rot"])
                    self.put("D" + ref[2:], X + dx, Y + dy, k["rot"] + 90, below=True)
        pins = {}
        for name, x, y in d["nano_pins"]:
            pins.setdefault(name, (x, y))
        a, b = pins["D9"], pins["D10"]
        self.tilt = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        c = pins["D1"]
        e = pins["RAW"]
        self.nano = self.page((a[0] + e[0]) / 2, (a[1] + e[1]) / 2)
        self.put("U1", *self.nano, self.tilt)
        v = d["view_pins"]
        self.put("J2", *self.page(*v[0]), self.tilt + 90)
        for ref, area in (("J1", 10.6), ("J5", 23.2)):      # centred on their slots in the plate
            slot = [o["points"] for o in d["plate_openings"] if o["area"] == area][0]
            X, Y = self.page(sum(p[0] for p in slot) / 4, sum(p[1] for p in slot) / 4)
            i = max(range(4), key=lambda i: math.dist(slot[i], slot[(i + 1) % 4]))
            p, q = sorted((slot[i], slot[(i + 1) % 4]))
            angle = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) + 90
            off = (0, 2.54) if ref == "J1" else (1.27, 2.54)
            dx, dy = rotate(*off, angle)
            self.put(ref, X - dx, Y - dy, angle)

    # Parts with no fixed place go to the free spot nearest to a target.
    def obstacles(self, skip):
        out = []
        for ref, (fp, _) in self.parts.items():
            if ref in skip:
                continue
            for pad in fp.Pads():
                if pad.IsOnLayer(pcbnew.B_Cu) or pad.GetDrillSizeX():
                    out.append(pad.GetEffectivePolygon(pcbnew.B_Cu))
        return out

    def free(self, ref):
        fp = self.parts[ref][0]
        fp.BuildCourtyardCaches()
        out = pcbnew.SHAPE_POLY_SET(fp.GetCourtyard(pcbnew.B_CrtYd))
        if not out.OutlineCount():
            raise SystemExit(f"{ref} has no courtyard underneath")
        out.BooleanSubtract(self.allowed)
        return out.Area() < 1

    def nearest(self, ref, X, Y, angles, gap=0.25, reach=26, step=0.5):
        self.allowed = pcbnew.SHAPE_POLY_SET(self.poly)
        self.allowed.Inflate(-mm(0.35), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
        for p in self.obstacles({ref} | self.waiting):
            p = pcbnew.SHAPE_POLY_SET(p)
            p.Inflate(mm(gap), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
            self.allowed.BooleanSubtract(p)
        k = int(reach / step)
        for _, i, j in sorted((math.hypot(i, j), i, j) for i in range(-k, k + 1) for j in range(-k, k + 1) if math.hypot(i, j) <= k):
            for a in angles:
                self.put(ref, X + i * step, Y + j * step, a, below=True)
                if self.free(ref):
                    self.waiting.discard(ref)
                    print(f"  {self.side} {ref}: {math.hypot(i, j) * step:.1f} mm from its target, at {a:.0f} degrees")
                    return
        raise SystemExit(f"no room for {ref}")

    def place_loose(self):
        self.waiting = {"J3", "J4", "J6", "R1", "R2"} | {f"D{i}" for i in range(19, 24)}
        t = self.tilt
        m = 1 if self.side == "left" else -1
        local = lambda x, y: (self.nano[0] + rotate(x, y, t)[0], self.nano[1] + rotate(x, y, t)[1])
        for i in range(5):                                  # 5-way diodes, behind the 5-way switch
            self.nearest(f"D{19 + i}", *self.page(m * (56 + 2.8 * i), 0.8), [90, -90, 0, 180], gap=0.5)
        self.nearest("J4", *local(0, -2), [t, t + 180, t + 90, t - 90])
        self.nearest("R1", *local(-3, 3), [t, t + 90, t + 180, t - 90], gap=0.5)
        self.nearest("R2", *local(3, 3), [t, t + 90, t + 180, t - 90], gap=0.5)
        self.nearest("J6", *local(3, -11.5), [t, t + 180, t + 90, t - 90])
        self.nearest("J3", *self.page(m * 103, -8 if self.side == "left" else -10.5), [t + 90, t - 90, t, t + 180])

    def text(self, words, X, Y, angle=0, size=0.9, justify=pcbnew.GR_TEXT_H_ALIGN_CENTER):
        """Printed on the underside, where the soldering is done."""
        t = pcbnew.PCB_TEXT(self.board)
        t.SetText(words), t.SetLayer(pcbnew.B_SilkS), t.SetMirrored(True)
        t.SetTextSize(vec(size, size)), t.SetTextThickness(mm(0.15))
        t.SetHorizJustify(justify), t.SetTextAngleDegrees(angle), t.SetPosition(vec(X, Y))
        self.board.Add(t)

    def labels(self):
        for ref, out, title in (("J1", 1.4, None), ("J3", 2.0, "ENCODER"), ("J4", 2.0, "TRACKPOINT"), ("J5", 1.4, None), ("J6", 2.0, None)):
            pads = [(pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y), p.GetPinFunction())
                    for p in self.parts[ref][0].Pads()]
            cx, cy = sum(p[0] for p in pads) / len(pads), sum(p[1] for p in pads) / len(pads)
            rows = 2 if ref == "J5" else 1
            a, b = pads[0], pads[-rows]
            ux, uy = (b[0] - a[0]) / math.dist(a[:2], b[:2]), (b[1] - a[1]) / math.dist(a[:2], b[:2])
            vx, vy = -uy, ux
            if rows == 1 and vy > 0 and ref != "J1":         # labels towards the back, away from the encoder
                vx, vy = -vx, -vy
            if ref == "J3" and abs(ux) < 0.7:
                away = self.page(95 if self.side == "left" else -95, -8)
                if (away[0] - cx) * vx + (away[1] - cy) * vy < 0:
                    vx, vy = -vx, -vy
            for X, Y, name in pads:
                s = 1 if rows == 1 or (X - cx) * vx + (Y - cy) * vy > 0 else -1
                angle = math.degrees(math.atan2(-vy * s, vx * s))
                flip = not -90 < angle <= 90
                # Seen from below, left and right change places.
                just = pcbnew.GR_TEXT_H_ALIGN_LEFT if flip else pcbnew.GR_TEXT_H_ALIGN_RIGHT
                self.text(name.split("_")[-1], X + vx * s * out, Y + vy * s * out, angle + 180 if flip else angle, 0.8, just)
        self.text(f"nipboard {self.side}  draft 1", *self.page(28.5 if self.side == "left" else -28.5, 21), 90, 1.4)
        self.keep_pours_off_antenna()

    def keep_pours_off_antenna(self):
        """No ground copper between the pin rows at the front end, where the aerial is."""
        z = pcbnew.ZONE(self.board)
        z.SetIsRuleArea(True), z.SetZoneName("nice!nano aerial")
        z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowTracks(False), z.SetDoNotAllowVias(False), z.SetDoNotAllowPads(False), z.SetDoNotAllowFootprints(False)
        layers = pcbnew.LSET()
        layers.AddLayer(pcbnew.F_Cu), layers.AddLayer(pcbnew.B_Cu)
        z.SetLayerSet(layers)
        for x, y in ((-6.4, 9.8), (6.4, 9.8), (6.4, 16.5), (-6.4, 16.5)):
            dx, dy = rotate(x, y, self.tilt)
            z.AppendCorner(vec(self.nano[0] + dx, self.nano[1] + dy), -1)
        self.board.Add(z)

    def run(self):
        self.place_fixed()
        self.place_loose()
        self.labels()
        if not pcbnew.SaveBoard(self.file, self.board):
            raise SystemExit(f"couldn't save {self.file}")
        b = self.board.GetBoardEdgesBoundingBox()
        print(f"{self.side}: {len(self.parts)} parts, board {pcbnew.ToMM(b.GetWidth()):.1f} x {pcbnew.ToMM(b.GetHeight()):.1f} mm, "
              f"{self.poly.HoleCount(0)} openings")


if __name__ == "__main__":
    for half in ("left", "right"):
        Placer(half).run()
