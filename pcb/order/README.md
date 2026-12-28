# Order files, rev 5

`nipboard-rev5-gerbers.zip` is what a board maker such as JLCPCB asks for. Nothing has been ordered or tried on real parts, so do the [paper fit test](../fit_test/README.md) first.

**This board needs the current plate and case for the PCB version:** `stl/nipboard_left_plate_for_pcb.stl` and `stl/nipboard_left_case_for_pcb.stl`, and the same with `right`. Don't order the older boards: `nipboard-rev4-gerbers.zip` has the holes for the middle pins' wires in the wrong place for the plate, and `nipboard-rev3-gerbers.zip` also has the jagged edge.

| Setting | Value |
| --- | --- |
| Boards needed | 2 (one design for both halves) |
| Layers | 2 |
| Size | 146.4 × 96.0 mm |
| **Thickness** | **1.2 mm**, not the usual 1.6: the hot-swap sockets would touch the battery |
| Copper | 1 oz (35 µm) |
| Outline tolerance | ±0.1 mm ("precision") if it is offered. The fit allows for the normal ±0.2 mm. |
| Smallest track, gap and hole | 0.25 mm, 0.2 mm, 0.3 mm |

The parts to buy are listed in [PLAN.md](../PLAN.md).

Remake the files after any change to the board, zip them, and check that the zip is the board:

```
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,F.Paste,B.Paste,Edge.Cuts --subtract-soldermask --no-protel-ext -o out/ pcb/board/nipboard.kicad_pcb
kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-units mm --excellon-separate-th -o out/ pcb/board/nipboard.kicad_pcb
"C:/Program Files/KiCad/9.0/bin/python.exe" pcb/scripts/check_order.py pcb/order/nipboard-rev5-gerbers.zip
```
