"""Place every part on the reversible board. Run it with KiCad's own Python:

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/make_board.py

Starts a fresh pcb/board/nipboard.kicad_pcb from the schematic and the positions
measured from the CAD model, so it DELETES any tracks. Run route.py after it.
To renew only the printed labels and keep the routing, add --labels.

The page shows the left half from above, F.Cu up. The right half is the same
board turned over, so a point (x, y) of the right model is at (-x, y) here.
The edge and the openings come from outline.py.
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
import make_schematic
import outline

STOCK = pathlib.Path(sys.executable).parent.parent / "share/kicad/footprints"
OX, OY = 30, 90         # moves the model's axes onto KiCad's page
THICKNESS = 1.2         # with 1.6 the hot-swap sockets would touch the battery
# Net classes: name, nets, track width, via width and hole. Power is every net that carries the
# battery's current: the battery, the switched battery and 3.3 V, and the controller holes that
# they and the ground reach through the solder jumpers.
CLASSES = [
    ("Power", ["BAT_PLUS", "RAW", "VCC", "HOLE_A1", "HOLE_B1", "HOLE_A3", "HOLE_B3", "HOLE_A4", "HOLE_B4"], 0.5, 0.8, 0.4),
    ("Ground", ["GND"], 0.4, 0.6, 0.3),
]
AERIAL_GAP = 4          # mm round the controller's aerial, on every side, without poured ground
CONTACT_GAP = 0.5       # no via, pad or print this near to where the board rests on the case
# Parts with a place of their own: x, y in the CAD model, angle. S1 and S2 sit behind the slot
# and the pin hole in the case, so they move only together with those. The rest stand where
# they are easy to reach and route: the 5-way switch's diodes in a row behind it, J4's cable
# towards the front, J6 beyond the battery's end, where the battery's plug lies.
FIXED = {
    "S1": (121.1378, -7.5013, 76.775), "S2": (95.3997, 47.2364, 166.775),
    "J4": (76.0, -8.0, 1.832), "J6": (71.5, 40.0, -103.168),
    "R1": (83.0, -8.0, -13.168), "R2": (70.0, -12.0, 76.832),
    "D19": (53.0, 1.5, 90), "D20": (55.8, 1.5, 90), "D21": (58.6, 1.5, 90), "D22": (61.4, 1.5, 90), "D23": (63.7, 1.5, 90),
}
mm = pcbnew.FromMM


def to_page(x, y):
    return OX + x, OY - y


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


def edge_shapes(board):
    """The edge from outline.py as true lines, arcs and circles."""
    def shape(kind):
        s = pcbnew.PCB_SHAPE(board, kind)
        s.SetLayer(pcbnew.Edge_Cuts), s.SetWidth(mm(0.1))
        return s
    at = lambda q: vec(*to_page(*q))
    for o in [outline.EDGE, *outline.openings().values()]:
        if len(o) == 3:                         # a circle: centre and radius
            c = shape(pcbnew.SHAPE_T_CIRCLE)
            c.SetCenter(at(o[:2])), c.SetEnd(at((o[0] + o[2], o[1])))
            yield c
            continue
        for p in outline.pieces(o if o is outline.EDGE else outline.rounded(*o)):
            if p[0] == "line":
                s = shape(pcbnew.SHAPE_T_SEGMENT)
                s.SetStart(at(p[1])), s.SetEnd(at(p[2]))
            else:
                s = shape(pcbnew.SHAPE_T_ARC)
                s.SetArcGeometry(*map(at, p[1:4]))
            yield s


# ------------------------------------------------------------------ placement
class Placer:
    def __init__(self):
        self.d = json.loads((PCB / "positions_left.json").read_text(encoding="utf-8"))
        self.sch = PCB / "board/nipboard.kicad_sch"
        self.file = str(PCB / "board/nipboard.kicad_pcb")
        self.board = pcbnew.NewBoard(self.file)
        self.rules()
        self.load()
        for s in edge_shapes(self.board):
            self.board.Add(s)

    def rules(self):
        """Ordinary two-layer limits, with some room to spare."""
        s = self.board.GetDesignSettings()
        s.SetBoardThickness(mm(THICKNESS))
        s.m_MinClearance, s.m_TrackMinWidth = mm(0.2), mm(0.2)
        s.m_ViasMinSize, s.m_MinThroughDrill = mm(0.6), mm(0.3)
        c = s.m_NetSettings.GetDefaultNetclass()
        c.SetClearance(mm(0.2)), c.SetTrackWidth(mm(0.25)), c.SetViaDiameter(mm(0.6)), c.SetViaDrill(mm(0.3))

    def project(self):
        """The rules that pcbnew doesn't save from a script go into the project file, which
        KiCad and route.py read: the net classes and copper to the board's edge."""
        file = pathlib.Path(self.file).with_suffix(".kicad_pro")
        data = json.loads(file.read_text(encoding="utf-8"))
        nets = data["net_settings"]
        default = next(c for c in nets["classes"] if c["name"] == "Default")
        nets["classes"] = [default] + [
            default | {"name": name, "track_width": track, "via_diameter": via, "via_drill": drill, "priority": i}
            for i, (name, _, track, via, drill) in enumerate(CLASSES)]
        nets["netclass_patterns"] = [{"netclass": name, "pattern": net} for name, names, *_ in CLASSES for net in names]
        data["board"]["design_settings"]["rules"]["min_copper_edge_clearance"] = fit.EDGE
        file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")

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
        return to_page(x, y)

    def place_fixed(self):
        d = self.d
        for ref, (fp, key) in self.parts.items():
            if key:
                k = d["keys"][key]
                X, Y = self.page(k["x"], k["y"])
                # The inner thumb switch is turned round, or its socket would stick out of the board.
                angle = k["rot"] + (180 if key == "thumb2" else 0)
                self.put(ref, X, Y, angle)
                if not key.startswith("thumb"):     # its diode, behind the switch's centre post
                    dx, dy = rotate(0, -4.7, angle)
                    self.put("D" + ref[2:], X + dx, Y + dy, angle)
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
        # J1 goes under the middle-pad slot: the opening round pad 107, which is at
        # the same place on both halves, so the slot is centred on it. J5 by its area.
        p107 = pins["107"]
        middle = min(d["plate_openings"], key=lambda o: math.dist(
            p107, (sum(p[0] for p in o["points"]) / len(o["points"]), sum(p[1] for p in o["points"]) / len(o["points"]))))
        for ref, slot in (("J1", middle["points"]),
                          ("J5", [o["points"] for o in d["plate_openings"] if o["area"] == 23.2][0])):  # under their slots in the plate
            if len(slot) != 4:
                raise SystemExit("%s: expected a 4-cornered slot, got %d points" % (ref, len(slot)))
            X, Y = self.page(sum(p[0] for p in slot) / 4, sum(p[1] for p in slot) / 4)
            i = max(range(4), key=lambda i: math.dist(slot[i], slot[(i + 1) % 4]))
            p, q = sorted((slot[i], slot[(i + 1) % 4]))
            angle = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) + 90
            off = (0, 0) if ref == "J1" else (1.27, 2.54)        # J1: centred between the two rows of jumpers
            dx, dy = rotate(*off, angle)
            self.put(ref, X - dx, Y - dy, angle)
        # The encoder's connector goes under the controller, at the USB end of the gap
        # between the jumpers, with its cable towards the encoder.
        dx, dy = rotate(0, -9.4, self.tilt)
        self.put("J3", self.nano[0] + dx, self.nano[1] + dy, self.tilt)
        self.place_jumpers()

    def place_jumpers(self):
        """Each jumper sits 2.17 mm from its hole: towards the middle of the
        controller, or from the display's holes towards the controller."""
        hole = {}
        for ref in ("U1", "J2"):
            for p in self.parts[ref][0].Pads():
                hole["HOLE_" + p.GetNumber() if ref == "U1" else "VIEW_" + p.GetNumber()] = p.GetPosition()
        count = {"L": 0, "R": 0}
        for side, name, _ in make_schematic.jumpers():
            count[side] += 1
            at = hole[name]
            view = name.startswith("VIEW")
            dx, dy = rotate(*((0, -2.17) if view else (2.17 if name[5] == "A" else -2.17, 0)), self.tilt)
            X, Y = pcbnew.ToMM(at.x) + dx, pcbnew.ToMM(at.y) + dy
            for turn in (0, 180):
                fp = self.put(f"J{side}{count[side]}", X, Y, self.tilt + (90 if view else 0) + turn, below=side == "L")
                one, two = sorted(fp.Pads(), key=lambda p: p.GetNumber())
                if (one.GetPosition() - at).EuclideanNorm() < (two.GetPosition() - at).EuclideanNorm():
                    break

    def place_loose(self):
        for ref, (x, y, angle) in FIXED.items():
            self.put(ref, *self.page(x, y), angle)

    def text(self, words, X, Y, face, angle=0, size=0.9, justify=pcbnew.GR_TEXT_H_ALIGN_CENTER):
        t = pcbnew.PCB_TEXT(self.board)
        t.SetText(words), t.SetLayer(pcbnew.B_SilkS if face == "B" else pcbnew.F_SilkS), t.SetMirrored(face == "B")
        t.SetTextSize(vec(*size) if isinstance(size, tuple) else vec(size, size)), t.SetTextThickness(mm(0.15))   # the thinnest line JLCPCB prints clearly
        t.SetHorizJustify(justify), t.SetTextAngleDegrees(angle), t.SetPosition(vec(X, Y))
        self.board.Add(t)

    def labels(self):
        """Signal names beside every pad that gets a wire or plug, on both faces."""
        for face, layer in (("F", pcbnew.F_Cu), ("B", pcbnew.B_Cu)):
            for ref, out in (("J1", 1.1), ("J3", 1.2), ("J4", 5.2), ("J5", 1.2), ("J6", 2.3)):
                fp = self.parts[ref][0]
                pads = [(pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y), p.GetPinFunction())
                        for p in fp.Pads() if p.IsOnLayer(layer) and p.GetNumber() != "MP" and p.GetDrillSizeX() != mm(0.3)]
                turn = fp.GetOrientationDegrees()
                for X, Y, name in pads:
                    if ref == "J5":     # two columns of holes: names on the outer sides
                        x = rotate(X - pcbnew.ToMM(fp.GetPosition().x), Y - pcbnew.ToMM(fp.GetPosition().y), -turn)[0]
                        vx, vy = rotate(-1 if x < 1.27 else 1, 0, turn)
                    else:
                        vx, vy = rotate(*((1, 0) if ref == "J1" else (0, 1) if ref in ("J4", "J6") else (0, -1)), turn)
                    angle = math.degrees(math.atan2(-vy, vx))
                    back = not -90 < angle <= 90
                    # Seen from below, left and right change places.
                    just = pcbnew.GR_TEXT_H_ALIGN_RIGHT if back != (face == "B") else pcbnew.GR_TEXT_H_ALIGN_LEFT
                    # 1 mm text is JLCPCB's clear minimum. Smaller where 1 mm doesn't fit: the JST pins are
                    # only 1 mm apart, and J5's DOWN would reach the board's edge. J6: the battery's + and -.
                    word = name.split("_")[-1]
                    size = 1.0 if ref in ("J1", "J6") or ref == "J5" and word != "DOWN" else (0.68, 0.8) if word == "DOWN" else 0.8
                    self.text(word, X + vx * out, Y + vy * out, face, angle + 180 if back else angle, size, just)
            half, j = ("LEFT", "JL") if face == "B" else ("RIGHT", "JR")
            self.text("nipboard rev 4", *self.page(28.6, 33), face, 86, 1.2)
            self.text(f"{half} HALF underside", *self.page(39, 0.9), face, -4, 1.0)
            self.text(f"close all {j} jumpers", *self.page(39, -0.9), face, -4, 1.0)

    def rule_area(self, name, corners, tracks=False, vias=False, pour=False, pads=True):
        """An area on both faces. Say what is allowed in it."""
        z = pcbnew.ZONE(self.board)
        z.SetIsRuleArea(True), z.SetZoneName(name)
        z.SetDoNotAllowTracks(not tracks), z.SetDoNotAllowVias(not vias)
        z.SetDoNotAllowCopperPour(not pour), z.SetDoNotAllowPads(not pads), z.SetDoNotAllowFootprints(False)
        layers = pcbnew.LSET()
        layers.AddLayer(pcbnew.F_Cu), layers.AddLayer(pcbnew.B_Cu)
        z.SetLayerSet(layers)
        for x, y in corners:
            z.AppendCorner(vec(x, y), -1)
        self.board.Add(z)

    def keep_out(self):
        """The controller's aerial, at its front end between the pin rows, and the places where
        the board rests on the case. Tracks may cross both. Under the aerial there is no other way
        to the last pins; on the case, S1's pads can't be reached otherwise, and solder mask covers them."""
        x0, y0, y1 = 6.4 + AERIAL_GAP, 9.8 - AERIAL_GAP, 16.5 + AERIAL_GAP
        corners = [rotate(x, y, self.tilt) for x, y in ((-x0, y0), (x0, y0), (x0, y1), (-x0, y1))]
        self.rule_area("nice!nano aerial, no pour", [(self.nano[0] + x, self.nano[1] + y) for x, y in corners], tracks=True, vias=True)
        board = polygon([self.page(*q) for q in outline.points(outline.EDGE)])
        for i, pts in enumerate(self.d["under_board"], 1):
            p = polygon([self.page(*q) for q in pts])
            over = pcbnew.SHAPE_POLY_SET(p)
            over.BooleanIntersection(board)
            if not over.OutlineCount():         # beside the board, not under it
                continue
            p.Inflate(mm(CONTACT_GAP), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.05))
            ring = p.Outline(0)
            self.rule_area(f"case touches here {i}", [(pcbnew.ToMM(ring.CPoint(k).x), pcbnew.ToMM(ring.CPoint(k).y))
                                                      for k in range(ring.PointCount())], tracks=True, pour=True, pads=False)

    def run(self):
        self.place_fixed()
        self.place_loose()
        self.labels()
        self.keep_out()
        if not pcbnew.SaveBoard(self.file, self.board):
            raise SystemExit(f"couldn't save {self.file}")
        self.project()
        b = self.board.GetBoardEdgesBoundingBox()
        print(f"{len(self.parts)} parts, board {pcbnew.ToMM(b.GetWidth()):.1f} x {pcbnew.ToMM(b.GetHeight()):.1f} x {THICKNESS} mm, "
              f"{len(outline.openings())} openings")


def renew_labels(file=PCB / "board/nipboard.kicad_pcb"):
    """Print the labels again on a finished board. Parts, tracks and pours stay as they are."""
    p = Placer.__new__(Placer)
    p.board = pcbnew.LoadBoard(str(file))
    p.parts = {fp.GetReference(): (fp, None) for fp in p.board.GetFootprints()}
    silk = (pcbnew.F_SilkS, pcbnew.B_SilkS)
    old = [d for d in p.board.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetLayer() in silk]
    for d in old:
        p.board.Delete(d)
    p.labels()
    new = sum(d.GetClass() == "PCB_TEXT" and d.GetLayer() in silk for d in p.board.GetDrawings())
    if not pcbnew.SaveBoard(str(file), p.board):
        raise SystemExit(f"couldn't save {file}")
    print(f"{len(old)} labels removed, {new} printed, {len(p.board.GetTracks())} tracks and vias kept")


if __name__ == "__main__":
    renew_labels() if "--labels" in sys.argv else Placer().run()
