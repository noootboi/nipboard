# nipboard: handoff (2026-12-23)

DIY wireless split keyboard: FreeCAD 26.3 models, one reversible KiCad 9 PCB, ZMK firmware. Work folder: `C:\nipboard v2\nipboard-pcb`, branch `pcb-rebuild` on GitHub `noootboi/nipboard`. Every step, finding and decision is in `REVISION.md`; read that first.

**Goal, in the owner's words:** "Revise the entirety of the 3d model, firmware and pcb. split each of these steps into smaller actions first and have an advisor agent overseeing everything to prevent heavy looping and mistakes. allow for frequent context resets."

## Done

- **Revision 3 (22 December 2026):** audits of the CAD, PCB and firmware; case for the PCB version; hand-wired case fixed in copies; docs. On GitHub at `b281320`.
- **Board redo, revision 4 (23 December 2026)**, asked as "remove the jagged edges on the pcb and make sure it can fit the case with tolerances, then redo the entire pcb in kicad". Steps E1 to E11 in `REVISION.md`:
  - Edge drawn new: 19 straight lines and 19 true arcs (`pcb/scripts/outline.py`), 0.53 mm from the plate's wall and 0.7 mm from the ledges. The owner chose one straight left edge.
  - Case revision 4, in new copies: the three left ledges and the supports under the board end at z -1.4. **The rev 4 board needs the rev 4 case.**
  - Every part stays where it was. The router stalled, so the tracks are revision 3's: 28 of 1275 pieces broke a rule and were laid again, the power tracks are wider, and 121 vias join the ground pours (were 9). The advisor's last changes (battery via, aerial, ground via) are made and every check passes.
  - New checks: `check_outline.py`, `check_case.py`, `check_power.py`, `check_order.py`.
- Nothing has been tried on real parts.

## Left

1. Done: revision 4 is committed and pushed to `pcb-rebuild`, and `README.md` and `PRINTING.md` name its PCB case, with the owner's OK (23 December 2026). No pull request yet.
2. Ask the owner whether the revised PCB case should replace `cad/nipboard_left_pcb.FCStd` and `nipboard_right_pcb.FCStd`, and whether to merge into `main`.
3. For the owner, with real parts: measure the battery, T430 module, JST, EC11 (table in `PRINTING.md`); one-switch clip test; paper fit test (`pcb/fit_test`); trial print of the case; both RAW tests on the clone (`pcb/PLAN.md`, build step 4). Then order the board.
4. Older ideas, only if the owner picks them: pin the do52 `zmk-config` dependency, re-render `images/`.

## Decisions to keep

- The plate is a **friction fit**: 0 mm gap on purpose. No gap, ridges or screws.
- Keep the 3000 mAh pouch cell (755060) with nice!nano **clones**. The maker's 2000 mAh limit is for genuine boards.
- 1.2 mm board, JST SH for the TrackPoint and encoder, solder jumpers, original CAD version (not bezel).
- S1 groove 1.0 mm deep, slot 4.2 mm, 0.59 mm wall behind the recess. Don't turn the inner thumb switch in the CAD: the PCB scripts add its 180°. Don't change the TrackPoint direction flags.

## Files

- Models: `cad/revision/nipboard_left_pcb_rev4.FCStd` and `nipboard_right_pcb_rev4.FCStd` (FreeCAD documents of the same names, open and saved). `Body` is the plate, `Body001` the case; in the right file, `PlateRight` and `CaseRight` mirror them, so export the right case from `CaseRight`. Made from the rev 3 models by `cad/scripts/revise_pcb_case_rev4.py`. STLs: `cad/revision/stl/nipboard_*_case_for_pcb_rev4.stl`.
- PCB: `pcb/board/nipboard.kicad_pcb`, `pcb/routes.json` (its tracks), `pcb/PLAN.md`, `pcb/order/`. To rebuild: `make_schematic.py`, `make_board.py`, `route.py`; the result is the same board. Firmware: `boards/shields/nipboard/`, `config/nipboard.conf`, `scripts/test_keymap.py`.

## Rules

- `C:\nipboard v2\nipboard` is the owner's: read only. Don't change the main CAD, STL, STEP, `README.md` or `PRINTING.md` without a yes. Ask before every commit and push, never to `main`. Commit as `noootboi` with the GitHub no-reply address in `git log`.
- `make_board`, `route`, `connect`, `check_netlist`, `check_fit`, `check_sides`, `check_power` and `check_order` need `C:\Program Files\KiCad\9.0\bin\python.exe`; other scripts need `C:\Program Files\FreeCAD 26.3\bin\python.exe`. Never print the KiCad or JSON data files.

## What failed

- A 0.2 mm plate gap: undone, it would have loosened the friction fit.
- `Refine` on the case's new cuts can make the shape invalid; the script turns it off.
- `make_board.py` without `--labels` deletes all tracks; `route.py` lays them again.
- Freerouting with 0.5 mm power tracks and no tracks under the aerial: it stalls at 14 missing connections. It was started three times, one more than the limit in `REVISION.md`, so don't start it again without the owner's yes.
- KiCad's Python: `GetStart()` and `GetEnd()` change with the track, so copy them; keep a removed track in a variable, or KiCad can crash. Net classes set from a script aren't saved: `make_board.py` writes them into the project file.
- `check_sides.py --self-test` takes about 4 minutes. Run it in the background.
- `gh`, plain `python` and `execute_code_headless` don't work. Saving a model from FreeCAD's Python in the shell drops its colours; edit in the open FreeCAD instead.
- Whole-case booleans and distance sweeps are slow: cut out a small box of the case first.
