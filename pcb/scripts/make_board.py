"""Place every part on the reversible board. Run it with KiCad's own Python:

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/make_board.py

Starts a fresh pcb/board/nipboard.kicad_pcb from the schematic and the positions
measured from the CAD model, so it DELETES any tracks. Run route.py after it.
To renew only the printed labels and keep the routing, add --labels.

The page shows the left half from above, F.Cu up. The right half is the same
board turned over, so a point (x, y) of the right model is at (-x, y) here.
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

STOCK = pathlib.Path(sys.executable).parent.parent / "share/kicad/footprints"
OX, OY = 30, 90         # moves the model's axes onto KiCad's page
THICKNESS = 1.2         # with 1.6 the hot-swap sockets would touch the battery
UNDER = {"J3": 2.95, "J4": 2.95}     # height of the tall parts underneath
PLUG_ROOM = 4           # free space in front of a connector, to push the plug in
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


def circle(x, y, r):
    return polygon([(x + r * math.cos(a * math.pi / 32), y + r * math.sin(a * math.pi / 32)) for a in range(64)])


def outline(halves):
    """The left half's outline, cut back wherever the right half needs it."""
    grow = lambda p, by: p.Inflate(mm(by), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
    board, cuts = None, []
    for m, d in halves:                 # m = -1 turns the right half's positions over
        page = lambda pts: [to_page(m * p[0], p[1]) for p in pts]
        case = polygon(page(d["case_opening"]))
        grow(case, -fit.GAP_TO_CASE - 1)        # shrinking and growing again removes
        grow(case, 1)                           # spurs less than 2 mm wide
        if board is None:
            board = case
        else:
            board.BooleanIntersection(case)
        encoder = polygon(page(d["encoder_body"]))
        grow(encoder, fit.ENCODER_GAP)
        cuts.append(encoder)
        s = d["in_board_space"]["TrackpointExtension"][0]
        cuts.append(circle(*page([((s[0] + s[2]) / 2, (s[1] + s[3]) / 2)])[0], fit.STEM_HOLE))
        g = fit.CLIP_GAP
        for x0, y0, x1, y1 in d["in_board_space"]["FiveWayBase"]:
            cuts.append(polygon(page([(x0 - g, y0 - g), (x1 + g, y0 - g), (x1 + g, y1 + g), (x0 - g, y1 + g)])))
        for x, y in fit.screws(d):
            # The rear one is at the edge, so its hole is widened into a notch.
            X, Y = page([(x, y)])[0]
            cuts.append(circle(X, Y, 1.4))
            if y > 50:
                cuts.append(polygon([(X - 1.4, Y), (X + 1.4, Y), (X + 1.4, Y - 8), (X - 1.4, Y - 8)]))
    for c in cuts:
        board.BooleanSubtract(c)
    grow(board, -0.1)       # the halves differ by a hundredth or so: smooth that away
    grow(board, 0.1)
    board.Simplify()
    # Drop slivers that a notch may have cut off.
    while board.OutlineCount() > 1:
        areas = [abs(board.Outline(i).Area()) for i in range(board.OutlineCount())]
        board.DeletePolygon(areas.index(min(areas)))
    return board


def chains(poly):
    for ring in [poly.Outline(0)] + [poly.Hole(0, i) for i in range(poly.HoleCount(0))]:
        pts = []
        for p in (ring.CPoint(i) for i in range(ring.PointCount())):
            if not pts or (p - pts[-1]).EuclideanNorm() > mm(0.02):
                pts.append(p)
        yield pts[:-1] if (pts[0] - pts[-1]).EuclideanNorm() < mm(0.02) else pts


# ------------------------------------------------------------------ placement
class Placer:
    def __init__(self):
        self.d, right = (json.loads((PCB / f"positions_{s}.json").read_text(encoding="utf-8")) for s in ("left", "right"))
        self.sch = PCB / "board/nipboard.kicad_sch"
        self.file = str(PCB / "board/nipboard.kicad_pcb")
        self.board = pcbnew.NewBoard(self.file)
        self.rules()
        self.load()
        self.poly = outline([(1, self.d), (-1, right)])
        for ring in chains(self.poly):
            for a, b in zip(ring, ring[1:] + ring[:1]):
                s = pcbnew.PCB_SHAPE(self.board, pcbnew.SHAPE_T_SEGMENT)
                s.SetStart(a), s.SetEnd(b), s.SetLayer(pcbnew.Edge_Cuts), s.SetWidth(mm(0.1))
                self.board.Add(s)

    def rules(self):
        """Ordinary two-layer limits, with some room to spare."""
        s = self.board.GetDesignSettings()
        s.SetBoardThickness(mm(THICKNESS))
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

    # Parts with no fixed place go to the free spot nearest to a target.
    def obstacles(self, skip):
        """Everything on either face, with the socket bodies and the jumper area."""
        out = []
        for ref, (fp, key) in self.parts.items():
            if ref in skip:
                continue
            for pad in fp.Pads():
                for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                    if pad.IsOnLayer(layer) or pad.GetDrillSizeX():
                        out.append(pad.GetEffectivePolygon(layer))
            if key or ref == "U1" or ref in UNDER:
                a, b, c, e = (-9.3, 1.2, 9.3, 8.4) if key else (-7, -16, 7, 16) if ref == "U1" else (-4.15, -3.05, 4.15, 3.05 + PLUG_ROOM)
                at, turn = fp.GetPosition(), fp.GetOrientationDegrees()
                box = [rotate(x, y, turn) for x, y in ((a, b), (c, b), (c, e), (a, e))]
                out.append(polygon([(pcbnew.ToMM(at.x) + x, pcbnew.ToMM(at.y) + y) for x, y in box]))
        return out

    def too_low(self, ref):
        """Whole millimetres of the page where the case leaves no room for a tall part."""
        file = PCB / "space_below.json"
        if ref not in UNDER or not file.exists():
            return set()
        return {tuple(map(round, self.page(x, y))) for x, y, z, _ in json.loads(file.read_text(encoding="utf-8"))["points"]
                if z > -THICKNESS - UNDER[ref] - 0.3}

    def corners(self, ref):
        """The courtyard's corners at angle 0, from the part's own origin."""
        fp = self.put(ref, 0, 0, 0)
        fp.BuildCourtyardCaches()
        ring = fp.GetCourtyard(pcbnew.F_CrtYd).Outline(0)
        pts = [(pcbnew.ToMM(ring.CPoint(i).x), pcbnew.ToMM(ring.CPoint(i).y)) for i in range(ring.PointCount())]
        return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts),
                max(p[1] for p in pts) + (PLUG_ROOM if ref in UNDER else 0))

    def free(self, box, X, Y, angle):
        """Is the whole courtyard on free board? Tested every 0.5 mm or so."""
        x0, y0, x1, y1 = box
        nx, ny = math.ceil((x1 - x0) / 0.5), math.ceil((y1 - y0) / 0.5)
        spots = sorted(((i, j) for i in range(nx + 1) for j in range(ny + 1)), key=lambda q: -(q[0] in (0, nx)) - (q[1] in (0, ny)))
        for i, j in spots:
            dx, dy = rotate(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, angle)
            spot = round((X + dx) * 5), round((Y + dy) * 5)
            if spot not in self.seen:
                self.seen[spot] = ((round(spot[0] / 5), round(spot[1] / 5)) not in self.low
                                   and self.allowed.Contains(vec(spot[0] / 5, spot[1] / 5)))
            if not self.seen[spot]:
                return False
        return True

    def nearest(self, ref, X, Y, angles, gap=0.25, reach=26, step=0.5):
        self.allowed = pcbnew.SHAPE_POLY_SET(self.poly)
        self.allowed.Inflate(-mm(0.35), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
        for p in self.obstacles({ref} | self.waiting):
            p = pcbnew.SHAPE_POLY_SET(p)
            p.Inflate(mm(gap), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
            self.allowed.BooleanSubtract(p)
        self.seen, self.low, box = {}, self.too_low(ref), self.corners(ref)
        k = int(reach / step)
        for _, i, j in sorted((math.hypot(i, j), i, j) for i in range(-k, k + 1) for j in range(-k, k + 1) if math.hypot(i, j) <= k):
            for a in angles:
                if self.free(box, X + i * step, Y + j * step, a):
                    self.put(ref, X + i * step, Y + j * step, a)
                    self.waiting.discard(ref)
                    print(f"  {ref}: {math.hypot(i, j) * step:.1f} mm from its target, at {a:.0f} degrees")
                    return
        raise SystemExit(f"no room for {ref} within {reach} mm")

    def edge_at(self, x, y, dx, dy):
        """The first point of the board met coming from CAD (x, y), off the board, in the direction (dx, dy)."""
        for k in range(1500):
            X, Y = self.page(x + dx * 0.02 * k, y + dy * 0.02 * k)
            if self.poly.Contains(vec(X, Y)):
                return X, Y
        raise SystemExit(f"no board edge from ({x}, {y})")

    def on_edge(self, ref, x, y, dx, dy, front, body, reach=8):
        """A part worked through a case wall: square to the board's edge, its actuator
        (local +y) out over the edge and its front copper (local y = front) 0.35 mm
        inside it. The edge is found from CAD (x, y) going (dx, dy); the part slides
        along the edge to the nearest place where its pads and body (x0, y0, x1, y1)
        touch nothing else."""
        blocked = pcbnew.SHAPE_POLY_SET()
        for p in self.obstacles({ref} | self.waiting):
            p = pcbnew.SHAPE_POLY_SET(p)
            p.Inflate(mm(0.25), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
            blocked.BooleanAdd(p)
        tx, ty = -dy, dx                                   # along the edge, CAD
        for d in sorted((i * 0.2 for i in range(-5 * reach, 5 * reach + 1)), key=abs):
            a, b, e = (self.edge_at(x + tx * (d + s), y + ty * (d + s), dx, dy) for s in (-2, 2, 0))
            ux, uy = b[0] - a[0], b[1] - a[1]
            nx, ny = uy / math.hypot(ux, uy), -ux / math.hypot(ux, uy)
            if nx * dx - ny * dy > 0:                          # make it point out of the board
                nx, ny = -nx, -ny
            angle = math.degrees(math.atan2(nx, ny))
            X, Y = e[0] - nx * (front + 0.35), e[1] - ny * (front + 0.35)
            fp = self.put(ref, X, Y, angle)
            shape = pcbnew.SHAPE_POLY_SET()
            for pad in fp.Pads():
                for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                    if pad.IsOnLayer(layer) or pad.GetDrillSizeX():
                        shape.BooleanAdd(pad.GetEffectivePolygon(layer))
            x0, y0, x1, y1 = body
            shape.BooleanAdd(polygon([(X + u, Y + v) for u, v in (rotate(*c, angle) for c in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))]))
            shape.BooleanIntersection(blocked)
            if shape.OutlineCount() == 0:
                self.waiting.discard(ref)
                print(f"  {ref}: on the board edge {d:+.1f} mm from its target, at {angle:.1f} degrees")
                return
        raise SystemExit(f"no room for {ref} on the board edge near ({x}, {y})")

    def place_loose(self):
        self.waiting = {"J4", "J6", "R1", "R2", "S1", "S2"} | {f"D{i}" for i in range(19, 24)}
        t = self.tilt
        # Worked through the case wall. The power switch on the inner side, where the wall
        # is 2 mm thin, the reset button on the back wall, beside the old one's place.
        # Front copper: the switch's mounting pads; for the button, 0.5 mm from its locating
        # hole to the edge. Body: as drawn on Fab.
        self.on_edge("S1", 135, -8, -1, 0, 1.83, (-3.35, -1.0, 3.35, 1.6))
        self.on_edge("S2", 95.8, 58, 0, -1, 1.4, (-1.75, -1.45, 1.75, 1.45))
        for i in range(5):                                  # 5-way diodes, behind the 5-way switch
            self.nearest(f"D{19 + i}", *self.page(53 + 2.8 * i, 1.5), [90, -90, 0, 180], gap=0.4)
        self.nearest("J4", *self.page(76, -8), [t, t + 15, t - 15])     # cable towards the front
        # The battery lead's pads, beyond the battery's end, where its plug lies.
        self.nearest("J6", *self.page(74, 40), [t, t + 180, t + 90, t - 90])
        near = self.parts["J4"][0].GetPosition()
        for ref in ("R1", "R2"):
            self.nearest(ref, pcbnew.ToMM(near.x), pcbnew.ToMM(near.y), [t, t + 90, t + 180, t - 90], gap=0.4)

    def text(self, words, X, Y, face, angle=0, size=0.9, justify=pcbnew.GR_TEXT_H_ALIGN_CENTER):
        t = pcbnew.PCB_TEXT(self.board)
        t.SetText(words), t.SetLayer(pcbnew.B_SilkS if face == "B" else pcbnew.F_SilkS), t.SetMirrored(face == "B")
        t.SetTextSize(vec(size, size)), t.SetTextThickness(mm(0.15))   # the thinnest line JLCPCB prints clearly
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
                    # only 1 mm apart, and J5's DOWN would reach a clip opening. J6: the battery's + and -.
                    word = name.split("_")[-1]
                    size = 1.0 if ref in ("J1", "J6") or ref == "J5" and word != "DOWN" else 0.8
                    self.text(word, X + vx * out, Y + vy * out, face, angle + 180 if back else angle, size, just)
            half, j = ("LEFT", "JL") if face == "B" else ("RIGHT", "JR")
            self.text("nipboard rev 3", *self.page(28.6, 33), face, 86, 1.2)
            self.text(f"{half} HALF underside", *self.page(39, 0.9), face, -4, 1.0)
            self.text(f"close all {j} jumpers", *self.page(39, -0.9), face, -4, 1.0)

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
        self.keep_pours_off_antenna()
        if not pcbnew.SaveBoard(self.file, self.board):
            raise SystemExit(f"couldn't save {self.file}")
        b = self.board.GetBoardEdgesBoundingBox()
        print(f"{len(self.parts)} parts, board {pcbnew.ToMM(b.GetWidth()):.1f} x {pcbnew.ToMM(b.GetHeight()):.1f} x {THICKNESS} mm, "
              f"{self.poly.HoleCount(0)} openings")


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
