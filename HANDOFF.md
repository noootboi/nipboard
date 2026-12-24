# nipboard: handoff (2026-12-24, after case revision 6)

DIY wireless split keyboard: FreeCAD 26.3 models, one reversible KiCad 9 PCB, ZMK firmware. Work folder: `C:\nipboard v2\nipboard-pcb`. History, findings and decisions: `REVISION.md`, section F for this round.

**Goal, in the owner's words:** "start a new sesion, fix all issues that you can, then use 10 subagents. 5 to create new possible versions of the 5 way switch holder, ensure that it is a solid fit and sturdy, you can change any and all aspects as long as it retains it's angle. then use 5 to inspect every other component of the 3d model for any improvements or issues. These models will be overseen by another 2 models"

## Done

- Five holders for the 5-way switch, compared in `cad/revision/fiveway/README.md`. Four pass in the model, `a_dropin` doesn't.
- Inspection of everything else: `cad/revision/inspection/FINDINGS.md`. No must-fix is open.
- Case revision 6, all three versions, both halves: `cad/revision/nipboard_{left,right}{,_pcb,_bezel}_rev6.FCStd`, STLs in `cad/revision/stl/`. Made by `cad/scripts/revise_case_rev6.py` from the rev 5 models. The rev 4 PCB is unchanged and fits it.
- Nothing has been printed, ordered or tried on real parts.

## Left

1. **The owner picks a holder.** Recommended: `b_onepiece` if its test piece works, otherwise `e_integral`. Don't build one into the main models before that.
2. **Then one plate batch** (ask the advisor agent first): the chosen holder in the plate of all three versions, the encoder hole at 7.4 mm (F5) and the TrackPoint extension's 3.0 mm shaft (F6, with a 4.5 mm hole in the plate if it rubs). Recheck only what changes.
3. Still the owner's decision: whether the new PCB models replace `cad/nipboard_left_pcb.FCStd` and `nipboard_right_pcb.FCStd`. They said: only once the holder is chosen.
4. Nice-to-haves are listed in `FINDINGS.md`. The owner wants them listed, not done.

## Decisions to keep

- The owner's switch: body 10 x 10.5 x 2.35 mm, the 10.5 along the sides the legs come out of, boss 5.3 mm across, stalk 6.38 mm.
- The plate is a friction fit: 0 mm gap, no ridges or screws. Push holes in the floor get it out.
- 3000 mAh 755060 cell with nice!nano clones. 1.2 mm board, JST SH, solder jumpers. The PCB is for the original version, not the bezel one.
- S1 groove 1.0 mm deep, slot 4.2 mm, 0.59 mm wall. Don't move S1 or S2, turn the inner thumb switch in the CAD, or change the TrackPoint direction flags.
- Designs that have been checked stay frozen. One repair each, no second search, new ideas go on a list. Without that rule the holder agents kept restarting each other's tests.

## Rules the owner has set

- `C:\nipboard v2\nipboard` is the owner's: read only. Don't change the main CAD, STL, STEP, `README.md` or `PRINTING.md` without a yes. Ask before overwriting a saved FreeCAD file or deleting the owner's objects. New models go in `cad/revision/`.
- Ask before every commit and push, never to `main`. Commit as `noootboi` with the GitHub no-reply address in `git log`: the folder's own git settings hold another address. New work needs a new branch from `origin/main`.
- Two autorouter runs at most, and ask first.
- Never claim that something works on hardware.

## Tools

- KiCad's Python (`C:\Program Files\KiCad\9.0\bin\python.exe`): `make_board`, `route`, `connect`, `check_netlist`, `check_fit`, `check_sides`, `check_power`, `check_order`. FreeCAD's Python (`C:\Program Files\FreeCAD 26.3\bin\python.exe`): the other scripts. The checks are listed in `pcb/PLAN.md`.
- In the left models `Body` is the plate and `Body001` the case. The right ones hold the same two, and `PlateRight` and `CaseRight` are live mirrors of them, so change `Body` and `Body001` there too.

## What failed

- `gh`, plain `python` and `execute_code_headless` don't work. Pull requests are made in the Browser pane.
- FreeCAD's Python hangs when it gets no script file: always give it one, and `< /dev/null`.
- Saving a model from FreeCAD's Python in the shell drops its colours. Save from the open FreeCAD.
- Whole-case booleans are slow: cut out a small box first. `Refine` on the case's cuts can make the shape invalid.
- The quick `BoundBox` of a mirrored shape is up to 0.02 mm off. Use `optimalBoundingBox(False, False)`.
- `make_board.py` without `--labels` deletes the tracks; `route.py` lays them again. Never print the KiCad or JSON data files.
