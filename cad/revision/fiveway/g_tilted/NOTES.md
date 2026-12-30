# g_tilted: the compact 5-way holder, further back, steeper and stronger

Made on 29 December 2026 from `f_compact`, after the owner's first print. Same idea: the leaning wall is part of the plate, and one clip-on cap holds the switch. Changed on 30 December: thicker top hooks and a smooth pocket. **Not printed yet.** `cad/scripts/revise_rev10.py` puts it in the plates.

| | f_compact | g_tilted |
| --- | --- | --- |
| The stick points up by | 17° | 27° |
| Foot of the wall | | 2 mm further back, away from the thumb keys |
| Tip of the stick | | about 3.7 mm further back and 2.4 mm higher |
| Wall thickness | 3.6 mm | 4.4 mm |
| Bottom hook: reach below its ledge | 0.30 mm | 0.65 mm |
| Bottom hook: thickness of its root in the cap | 1.2 mm | 2.0 mm |
| Top clips: catch | 0.3 mm | 0.5 mm |
| Top clips: thickness | 0.8 mm (1.2 since revision 8) | 1.8 mm at the front, 1.2 mm at the back |
| Top clips: length of the head behind the wall | 0.9 mm | 1.5 mm |
| Inside of the pocket | 8 ribs and 4 pins | smooth, 10.2 x 10.7 mm |
| Highest point, above the plate's underside | 16.6 mm | 18.4 mm |

- **Old caps don't fit this plate, and this cap doesn't fit an older plate.**
- **Fitting the cap:** it has to tilt more than before, about 25 degrees, top toward you. Put the hook into the slot, then swing the top back until both clips click. A search in 2D slices finds a free way in with 0.03 mm to spare on every side. The same search calls the old cap, which works in print, just too tight.
- **Clips:** the strain when they snap over is about 2.3 % by hand estimate. The cap with 1.2 mm clips and a 0.6 mm catch that the owner tried comes to 3.0 % the same way. They take about 4 times the force of the 1.1 mm ones to bend, so the cap needs a firm push. Print it in PETG.
- **Play:** without the ribs the switch has 0.1 mm of room on each side, by its measured size.
- **Strength:** no stress study was made. The thicker sections are the only basis for "stronger".
- **Wire hole:** it moved back with the wall. Two grooves under the plate lead from it to the circuit board's front two J5 holes, which it no longer covers.
- **Dimples in the wall behind the switch** (in the plate, not in the cap) are still there, in case the switch has pegs on its back.
- **Print:** as `f_compact`. Print `stl/*_test_piece.stl` and `stl/*_cap.stl` first.
