"""Put a 3D model of the bare board into both halves of the CAD model and look for clashes.

    kicad-cli pcb export step --board-only --user-origin 30x90mm -o board.step pcb/board/nipboard.kicad_pcb
    "C:/Program Files/FreeCAD 26.3/bin/python.exe" pcb/scripts/check_3d.py board.step LEFT.FCStd RIGHT.FCStd

Give it COPIES of the models. The plate may touch the board, nothing may cut into it.
"""
import sys

sys.path.append(r"C:\Program Files\FreeCAD 26.3\bin")
import FreeCAD
import Part

import sys

V = FreeCAD.Vector
THICKNESS = 1.2
NAMES = ["Body", "Body001", "EC11", "TrackpointModule", "TrackpointExtension", "FiveWayBase", "FiveWaySwitch",
         "Battery", "JST_PH", "PowerSwitch", "ResetButton", "NiceNano", "NiceView"]
RIGHT = {"Body": "PlateRight", "Body001": "CaseRight", "FiveWayBase": "FiveWayBaseRight",
         "FiveWayCap": "FiveWayCapRight", "FiveWaySwitchMeasured": "FiveWaySwitchMeasuredRight"}
# From plate revision 7 on, the 5-way switch has another holder. The old parts are still in those models, but hidden.
HOLDER = {"FiveWayBase": "FiveWayCap", "FiveWaySwitch": "FiveWaySwitchMeasured"}


def board(step, right):
    s = Part.Shape()
    s.read(step)
    s = max(s.Solids, key=lambda b: b.Volume)
    s = s.copy()
    s.translate(V(0, 0, -s.BoundBox.ZMax))          # top of the board against the plate
    if right:                                       # the same board turned over: left and right change places
        s.rotate(V(0, 0, 0), V(0, 1, 0), 180)
        s.translate(V(0, 0, -s.BoundBox.ZMax))
    b = s.BoundBox
    assert abs(b.ZLength - THICKNESS) < 0.25, f"the board is {b.ZLength:.2f} mm thick"
    return s


def main(step, *models):
    bad = 0
    for model, right in zip(models, (False, True)):
        side, b = ("left", "right")[right], board(step, right)
        box = b.BoundBox
        print(f"{side}: board x {box.XMin:.2f} to {box.XMax:.2f}, y {box.YMin:.2f} to {box.YMax:.2f}, {box.ZLength:.2f} mm thick")
        doc = FreeCAD.openDocument(model)
        new = doc.getObject("FiveWayCap") is not None
        for n in NAMES:
            n = HOLDER.get(n, n) if new else n
            o = doc.getObject(RIGHT.get(n, n + "_R") if right else n)
            if o is None:
                raise SystemExit(f"{side}: {n} is not in the model")
            v = sum(b.common(p).Volume for p in o.Shape.Solids if p.BoundBox.intersect(box))
            print(f"  {n:20} shared volume {v:.3f} mm3", flush=True)
            bad += v > 0.01
        FreeCAD.closeDocument(doc.Name)
    print("CLASH" if bad else "OK: nothing cuts into the board on either half.")
    return bad


raise SystemExit(bool(main(*sys.argv[1:4])))
