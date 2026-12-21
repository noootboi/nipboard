# Paper fit test

Print each PDF on A4 at 100 % (not "fit to page") and check that the board outline is 147.5 mm wide. Cut it out and lay it under the plate, seen from above, to check the outline, the switch and socket holes, the stem hole and the 5-way clip holes.

- `left_from_above.pdf`: the left half, seen from above.
- `right_from_above.pdf`: the same board turned over for the right half, seen from above (a mirrored print).

Made from `pcb/board/nipboard.kicad_pcb` with:

```
kicad-cli pcb export pdf --mode-single --layers Edge.Cuts,F.Fab,B.Fab --sketch-pads-on-fab-layers --drill-shape-opt 2 --black-and-white --include-border-title -o pcb/fit_test/left_from_above.pdf pcb/board/nipboard.kicad_pcb
kicad-cli pcb export pdf --mode-single --layers Edge.Cuts,F.Fab,B.Fab --sketch-pads-on-fab-layers --drill-shape-opt 2 --black-and-white --include-border-title --mirror -o pcb/fit_test/right_from_above.pdf pcb/board/nipboard.kicad_pcb
```
