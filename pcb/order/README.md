# Order files, rev 3

`nipboard-rev3-gerbers.zip` is what a board maker such as JLCPCB asks for. Nothing has been ordered or tried on real parts, so do the [paper fit test](../fit_test/README.md) first.

| Setting | Value |
| --- | --- |
| Boards needed | 2 (one design for both halves) |
| Layers | 2 |
| Size | 147.5 × 97.8 mm |
| **Thickness** | **1.2 mm**, not the usual 1.6: the hot-swap sockets would touch the battery |
| Smallest track, gap and hole | 0.25 mm, 0.2 mm, 0.3 mm |

The parts to buy are listed in [PLAN.md](../PLAN.md).

Remake the files after any change to the board, then zip them:

```
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,F.Paste,B.Paste,Edge.Cuts --subtract-soldermask --no-protel-ext -o out/ pcb/board/nipboard.kicad_pcb
kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-units mm --excellon-separate-th -o out/ pcb/board/nipboard.kicad_pcb
```
