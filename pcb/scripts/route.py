"""Route the board with Freerouting, then pour the ground areas. Run with KiCad's Python:

    "C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/route.py PATH/TO/freerouting-cli.exe

Run make_board.py first. Freerouting 2.6.0 or newer, the command-line build:
https://github.com/freerouting/freerouting/releases
"""
import pathlib
import subprocess
import sys
import tempfile

import pcbnew

PCB = pathlib.Path(__file__).resolve().parent.parent
FILE = PCB / "board/nipboard.kicad_pcb"
mm = pcbnew.FromMM


def pour_ground(board):
    edges = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edges)
    ring = edges.Outline(0)
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer), z.SetNet(board.FindNet("GND")), z.SetZoneName("GND")
        z.SetLocalClearance(mm(0.25)), z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.3)), z.SetThermalReliefSpokeWidth(mm(0.4))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        for i in range(ring.PointCount()):
            z.AppendCorner(ring.CPoint(i), -1)
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def shrink_edges(board, by):
    """Pull the board's edges in a little. Freerouting keeps tracks only its normal
    clearance from an edge, and this makes that up to the board's edge clearance."""
    edges = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edges)
    for d in list(board.GetDrawings()):
        if d.GetLayer() == pcbnew.Edge_Cuts:
            board.Delete(d)
    edges.Inflate(-mm(by), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
    for ring in [edges.Outline(0)] + [edges.Hole(0, i) for i in range(edges.HoleCount(0))]:
        pts = [ring.CPoint(i) for i in range(ring.PointCount())]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(a), s.SetEnd(b), s.SetLayer(pcbnew.Edge_Cuts), s.SetWidth(mm(0.1))
            board.Add(s)


def main(router, passes="100"):
    board = pcbnew.LoadBoard(str(FILE))
    if board.GetTracks():
        raise SystemExit(f"{FILE.name} already has tracks. Run make_board.py first.")
    with tempfile.TemporaryDirectory() as tmp:
        dsn, ses = pathlib.Path(tmp) / "nipboard.dsn", pathlib.Path(tmp) / "nipboard.ses"
        smaller = pcbnew.LoadBoard(str(FILE))
        shrink_edges(smaller, 0.13)
        if not pcbnew.ExportSpecctraDSN(smaller, str(dsn)):
            raise SystemExit("KiCad couldn't export the board for routing")
        run = subprocess.run([router, "-de", str(dsn), "-do", str(ses), "--gui.enabled=false",
                              "--usage_and_diagnostic_data.disable_analytics=true", f"--router.autorouter.max_passes={passes}"],
                             capture_output=True, text=True, cwd=tmp, timeout=1500)
        if not ses.exists():
            raise SystemExit(run.stdout[-3000:] + run.stderr[-3000:])
        print("\n".join(line for line in run.stdout.splitlines() if "ERROR" in line or "completed" in line.lower())[-1500:])
        if not pcbnew.ImportSpecctraSES(board, str(ses)):
            raise SystemExit("KiCad couldn't read the routed board")
    for t in board.GetTracks():         # it narrows a few short pieces: KiCad's check says if that was needed
        if t.Type() != pcbnew.PCB_VIA_T and t.GetWidth() < mm(0.2):
            t.SetWidth(mm(0.2))
    pour_ground(board)
    board.BuildConnectivity()
    tracks = [t for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
    print(f"{sum(t.GetLength() for t in tracks) / 1e6:.0f} mm of track, {len(board.GetTracks()) - len(tracks)} vias, "
          f"{board.GetConnectivity().GetUnconnectedCount(True)} left unconnected")
    if not pcbnew.SaveBoard(str(FILE), board):
        raise SystemExit(f"couldn't save {FILE}")


if __name__ == "__main__":
    main(*sys.argv[1:])
