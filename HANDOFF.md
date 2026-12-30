# nipboard: handoff (2026-12-28, revision 8 is the main model)

DIY wireless split keyboard: FreeCAD 26.3 models, one reversible KiCad 9 PCB, ZMK firmware. Work folder: `C:\nipboard v2\nipboard-pcb`. History, findings and decisions: `REVISION.md`, section F for this round.

**Goal, in the owner's words:** "start a new sesion, fix all issues that you can, then use 10 subagents. 5 to create new possible versions of the 5 way switch holder, ensure that it is a solid fit and sturdy, you can change any and all aspects as long as it retains it's angle. then use 5 to inspect every other component of the 3d model for any improvements or issues. These models will be overseen by another 2 models"

## Revision 10 (30 December 2026): in `cad/revision/` only, not printed yet

The owner's fixes of 29 and 30 December, on top of revision 8. Six models `cad/revision/nipboard_*_rev10.FCStd` and their `*_rev10.stl`, made by `cad/scripts/revise_rev10.py` from the main models in `cad/`. `cad/`, `stl/`, `step/`, `images/` and the README still hold revision 8, until the owner says yes.

- TrackPoint screw holes 2.2 to 2.0 mm. They were 2.2 in every earlier model, so nothing in the history explains why they grew.
- Border above the plate 5.7 to 4.275 mm. In the bezel version it stays at full height under the display bezel, which stands on it.
- Both thumb keys 0.2 mm away from the front wall.
- Bezel case: the plate's ledge is gone under the thumb keys, for a small board there (asked for on 29 December in another session).
- 5-way holder `cad/revision/fiveway/g_tilted`: further back, 27 degrees instead of 17, thicker hooks. **The cap's pocket is smooth: the owner wants no ribs, pins or dimples in it.** Its cap goes with this plate only.
- 5-way knob `cad/revision/fiveway/knob`: 10.2 mm across and 6 mm tall instead of 13.6 and 8, hole 3.0 mm deep instead of 4.3. The shape comes from the Fulcrum keyboard (GPL-3.0).
- **"The knob" of the 5-way switch is this one. The encoder knob stays as it is,** 14.31 mm tall.
- **Open: the circuit board.** Its two thumb switches (D16 and D10) must also move 0.2 mm in +y before it is ordered: a switch's post has only 0.125 mm to spare in its hole. That needs KiCad.
- Not in here: the bezel tongues of 4.8 x 1.4 mm and the TrackPoint stem with a 2.4 mm hole and a 2.1 mm pin ("revision 9", sent to the owner as files). The owner wanted to print them first.

## Done

- Six holders for the 5-way switch, compared in `cad/revision/fiveway/README.md`. **The owner chose the sixth, `f_compact`** (one clip-on cap, no screws, smallest footprint). The owner printed its test piece and reported on 26 December 2026 that it works.
- Inspection of everything else: `cad/revision/inspection/FINDINGS.md`. No must-fix is open.
- Case revision 6, all three versions, both halves: `cad/revision/nipboard_{left,right}{,_pcb,_bezel}_rev6.FCStd`, STLs in `cad/revision/stl/`. Made by `cad/scripts/revise_case_rev6.py` from the rev 5 models. The rev 4 PCB is unchanged and fits it.
- Plate revision 7, all three versions, both halves: `cad/revision/nipboard_{left,right}{,_pcb,_bezel}_rev7.FCStd`, seven `*_rev7.stl` in `cad/revision/stl/`. Made by `cad/scripts/revise_plate_rev7.py` from the rev 6 models: `f_compact` in the plate, encoder hole 7.4 mm, TrackPoint hole 4.5 mm, TrackPoint shaft 3.0 mm. The cases are those of revision 6.
- Case revision 6 and the first five holders are in pull request 2 (`case-rev6`), which the owner merges. `f_compact` and plate revision 7 are on `plate-rev7`, which starts from `case-rev6`, with their own pull request. Pull request 2 goes first.
- **The main models and STLs in `cad/` and `stl/` are now revision 8, plate and case** (28 December 2026, with the owner's yes). Revision 8 is `cad/scripts/revise_rev8.py`, five changes after the owner tried printed parts: see `REVISION.md`, F16. The PCB version now has its own plate. Case revision 7 was revision 6 with the tenting leg cutouts back, made by `cad/scripts/restore_leg_cutouts.py`. Results: `REVISION.md`, F13 and F15. The models in `cad/revision/` still have the cutouts filled in. Pull requests 2, 3 and 4 are merged.
- Circuit board revision 5 (28 December 2026): only J1 and the signal tracks round it moved, to follow the middle-pin slot. See `REVISION.md`, F18. Revision 4 doesn't fit the plate any more.
- The owner has printed revision 7 parts and reported what didn't fit: `REVISION.md`, F16. Revision 8 hasn't been printed, and no board has been ordered.

## Left

1. Make `images/render_trackpoint_counterbores_underside.png` and `images/render_pcb_trackpoint_counterbores_underside.png` again: they show the underside without the tenting leg cutouts.
2. The owner prints a whole plate, the trackpoint extension and a case. The steps are in `PRINTING.md`.
3. Ask whether the four old 5-way STLs in `stl/` may go, and whether `step/nipboard_left_assembly.step` should be made again. It still shows the old parts.
4. Nice-to-haves are listed in `FINDINGS.md`. The owner wants them listed, not done.

## Decisions to keep

- The encoder's bushing cuts its thread into the plate (6.6 mm hole), except in the PCB version, where the encoder can't turn: keep 7.4 mm there.
- **The slot for the microcontroller's middle pins stays where the owner had it,** centre (113.80, 14.22), 6.25 x 1.7 mm, in all three versions. Never move it. If it is in the way of the board, move the board's J1.
- **The two cutouts under the case, 68 x 21 x 1 mm, are for the tenting legs. Never fill or shorten them.** The floor is 0.5 mm thick where they reach under the battery pocket, as in the owner's design.
- The owner's switch: body 10 x 10.5 x 2.35 mm, the 10.5 along the sides the legs come out of, boss 5.3 mm across, stalk 6.38 mm.
- The plate is a friction fit: 0 mm gap, no ridges or screws. Push holes in the floor get it out.
- 3000 mAh 755060 cell with nice!nano clones. 1.2 mm board, JST SH, solder jumpers. The PCB is for the original version, not the bezel one.
- S1 groove 1.0 mm deep, slot 4.2 mm, 0.59 mm wall. Don't move S1 or S2, turn the inner thumb switch in the CAD, or change the TrackPoint direction flags.
- Designs that have been checked stay frozen. One repair each, no second search, new ideas go on a list. Without that rule the holder agents kept restarting each other's tests.

## Rules the owner has set

- `C:\nipboard v2\nipboard` is the owner's: read only. Don't change the main CAD, STL, STEP, `README.md` or `PRINTING.md` without a yes. Ask before overwriting a saved FreeCAD file or deleting the owner's objects. New models go in `cad/revision/`.
- Ask before every commit and push, never to `main`. Commit as `noootboi` with the GitHub no-reply address in `git log`: the folder's own git settings hold another address. New work needs a new branch from `origin/main`.
- Two autorouter runs at most, and ask first.
- Never claim that something works on hardware, unless the owner has reported it.

## Tools

- KiCad's Python (`C:\Program Files\KiCad\9.0\bin\python.exe`): `make_board`, `route`, `connect`, `check_netlist`, `check_fit`, `check_sides`, `check_power`, `check_order`, and `reroute` for a part that moved into a crowded place. FreeCAD's Python (`C:\Program Files\FreeCAD 26.3\bin\python.exe`): the other scripts. The checks are listed in `pcb/PLAN.md`.
- In the left models `Body` is the plate and `Body001` the case. The right ones hold the same two, and `PlateRight` and `CaseRight` are live mirrors of them, so change `Body` and `Body001` there too.

## What failed

- `gh`, plain `python` and `execute_code_headless` don't work. Pull requests are made in the Browser pane.
- FreeCAD's Python hangs when it gets no script file: always give it one, and `< /dev/null`.
- Saving a model from FreeCAD's Python in the shell drops its colours. Save from the open FreeCAD.
- Whole-case booleans are slow: cut out a small box first. `Refine` on the case's cuts can make the shape invalid.
- The quick `BoundBox` of a mirrored shape is up to 0.02 mm off. Use `optimalBoundingBox(False, False)`.
- `make_board.py` without `--labels` deletes the tracks; `route.py` lays them again. Never print the KiCad or JSON data files.
