# nipboard: handoff (2026-12-22)

DIY wireless split keyboard: FreeCAD 26.3 models, one reversible KiCad 9 PCB, ZMK firmware. Work folder: `C:\nipboard v2\nipboard-pcb`, branch `pcb-rebuild`, commit `dc14316`, pushed to GitHub `noootboi/nipboard`. Every step, finding and decision is in `REVISION.md`; read that first.

**Goal, in the owner's words:** "Revise the entirety of the 3d model, firmware and pcb. split each of these steps into smaller actions first and have an advisor agent overseeing everything to prevent heavy looping and mistakes. allow for frequent context resets." Latest message: "start a new session and summarise everything you did then everything left to do".

## Done

- **Audits** of the CAD, PCB and firmware, reviewed by an advisor agent.
- **PCB version's case, both halves** (new copies): groove so the S1 handle clears the wall on the way in, wider S1 slot and a larger recess outside, room behind the reset button, three leftover floor holes closed, two 0.5 mm floor strips thickened. Fit checks pass; STLs are watertight.
- **PCB:** "rev 3" and larger 5-way labels, routing unchanged, `make_board.py --labels`, new `space_below.json`, order files. ERC, DRC, fit, sides, self-test and 3D checks pass.
- **Firmware:** Shift instead of the bootloader key on the Function layer, with a test case. Sleep after 30 idle minutes on battery.
- **Docs:** `PLAN.md`, `WIRING.md` and `FIRMWARE.md` corrected.
- **GitHub, at `dc14316`:** all four checks passed: firmware build, firmware errors, wiring and the keymap test. Nothing has been tried on real parts.

## Left

1. Done: `README.md` and `PRINTING.md` corrected with the owner's OK (22 December 2026).
2. Done: the hand-wired case's floor holes and thin strips are fixed in copies, `cad/revision/nipboard_left_rev3.FCStd` and `nipboard_right_rev3.FCStd`, with STLs in `cad/revision/stl/`. `README.md` and `PRINTING.md` name them as the case to print.
3. Ask the owner whether the revised PCB case should replace `cad/nipboard_left_pcb.FCStd` and `nipboard_right_pcb.FCStd`, and whether to merge into `main`.
4. For the owner, with real parts: measure the battery, T430 module, JST, EC11 (table in `PRINTING.md`); one-switch clip test; paper fit test (`pcb/fit_test`); trial print of the case; both RAW tests on the clone (`pcb/PLAN.md`, build step 4). Then order the board.
5. Older ideas, only if the owner picks them: pin the do52 `zmk-config` dependency, re-render `images/`.


## Decisions to keep

- The plate is a **friction fit**: 0 mm gap on purpose. No gap, ridges or screws.
- Keep the 3000 mAh pouch cell (755060) with nice!nano **clones**. The maker's 2000 mAh limit is for genuine boards.
- 1.2 mm board, JST SH for the TrackPoint and encoder, solder jumpers, original CAD version (not bezel).
- S1 groove 1.0 mm deep, slot 4.2 mm, 0.59 mm wall behind the recess. Don't turn the inner thumb switch in the CAD: the PCB scripts add its 180°. Don't change the TrackPoint direction flags.

## Files

- Models: `cad/revision/nipboard_left_pcb_rev3.FCStd` and `nipboard_right_pcb_rev3.FCStd` (FreeCAD documents of the same names, open and saved). `Body` is the plate, `Body001` the case; in the right file, `PlateRight` and `CaseRight` mirror them. Made by `cad/scripts/revise_pcb_case.py`. STLs: `cad/revision/stl/`.
- PCB: `pcb/board/nipboard.kicad_pcb`, `pcb/PLAN.md`, `pcb/order/`. Firmware: `boards/shields/nipboard/`, `config/nipboard.conf`, `scripts/test_keymap.py`.

## Rules

- `C:\nipboard v2\nipboard` is the owner's: read only. Don't change the main CAD, STL, STEP, `README.md` or `PRINTING.md` without a yes. Ask before every commit and push, never to `main`. Commit as `noootboi` with the GitHub no-reply address in `git log`.
- `make_board`, `route`, `check_fit` and `check_sides` need `C:\Program Files\KiCad\9.0\bin\python.exe`; other scripts need `C:\Program Files\FreeCAD 26.3\bin\python.exe`. Never print the KiCad or JSON data files.

## What failed

- A 0.2 mm plate gap: undone, it would have loosened the friction fit.
- `Refine` on the case's new cuts can make the shape invalid; the script turns it off.
- `make_board.py` without `--labels` deletes all tracks.
- The self-test's "deleted track" fault only runs inside the full `check_sides.py --self-test` (9 minutes; run it in the background).
- `gh`, plain `python` and `execute_code_headless` don't work. Saving a model from FreeCAD's Python in the shell drops its colours; edit in the open FreeCAD instead.
- Whole-case booleans and distance sweeps are slow: cut out a small box of the case first.
