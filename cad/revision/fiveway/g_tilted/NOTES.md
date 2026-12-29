# g_tilted: the compact 5-way holder, further back, steeper and stronger

Made on 29 December 2026 from `f_compact`, after the owner's first print. Same idea: the leaning wall is part of the plate, and one clip-on cap holds the switch. **Not printed yet.** `cad/scripts/revise_rev8.py` puts it in the plates.

| | f_compact | g_tilted |
| --- | --- | --- |
| The stick points up by | 17° | 27° |
| Foot of the wall | | 2 mm further back, away from the thumb keys |
| Tip of the stick | | about 3.7 mm further back and 2.4 mm higher |
| Wall thickness | 3.6 mm | 4.4 mm |
| Bottom hook: reach below its ledge | 0.30 mm | 0.65 mm |
| Bottom hook: thickness of its root in the cap | 1.2 mm | 2.0 mm |
| Top clips: catch | 0.3 mm | 0.5 mm |
| Top clips: thickness | 0.8 mm | 1.1 mm at the front, 0.65 mm at the back |
| Highest point, above the plate's underside | 16.6 mm | 17.8 mm |

- **Old caps don't fit this plate, and this cap doesn't fit an older plate.**
- **Fitting the cap:** it has to tilt more than before, about 25 degrees, top toward you. Put the hook into the slot, then swing the top back until both clips click. A search in 2D slices finds a free way in with 0.03 mm to spare on every side. The same search calls the old cap, which works in print, just too tight.
- **Clips:** the strain when they snap over is about 1.2 % by hand estimate (1.0 % before). They thin out toward the back to keep it there.
- **Strength:** no stress study was made. The thicker sections are the only basis for "stronger".
- **Wire hole:** it moved back with the wall. Two grooves under the plate lead from it to the circuit board's front two J5 holes, which it no longer covers.
- **Print:** as `f_compact`. Print `stl/*_test_piece.stl` and `stl/*_cap.stl` first.
