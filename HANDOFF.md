# nipboard: handoff (2026-12-16, night)

## Goal

Design and build nipboard, a wireless split keyboard with a trackpoint. The owner's last request, word for word: "change the trackpoint module to the t430, use a subagent to find the exact dimensions", then "Replace them" for the saved files. Both are done.

## Done

The trackpoint module is now a Lenovo T430 (the owner asked for this, replacing the T460s). This is committed and pushed to `main`. The last T460s version is commit `f630368`.

- All four `cad/*.FCStd` files: `TPM_Spacing` 19, `TPM_Angle` 0, `TPM_PostH` 3. `BoardReliefBack` and `BoardReliefRight` are suppressed. Nothing overlaps. The tightest gap is 1.3 mm (board to encoder, right half, original version).
- New case and trackpoint extension STLs (watertight), STEP and renders. Plates, bezel, knob and cut keycaps are unchanged.
- Docs are current. `cad/scripts/set_trackpoint_t430.py` did the conversion. It only works on the T460s left files.

## Left

The owner has to:

1. Measure the T430 module (table in `PRINTING.md`), above all the depth below the bracket and the height of the stick's 2.2 mm square part. Some sizes come from photos or are assumed (see `cad/parts/README.md`).
2. Measure the battery, JST connector, EC11 push travel, power switch and reset button (table in `PRINTING.md`).
3. Print in the order in `PRINTING.md`. Nothing has been printed yet.
4. Decide how the switches are held: pockets under the plate, or glue. The clips can't latch in the 2.3 mm plate.

Possible next work, only if the owner asks:

- Model the switch-clip pockets.
- Pin the do52 `zmk-config` dependency.
- Delete the merged branch `right-half-and-trackpoint-fix` (local and GitHub).

## Decisions

- **Trackpoint at 0° on both halves:** the T430's board is fixed to its bracket and fits square to the case, pointing at the thumb keys. No pointer rotation should be needed in the firmware.
- **3 mm posts:** 2 mm under the board, and 0.6 mm between the extension's sleeve and the plate.
- **Right files are made by script** (`cad/scripts/make_right_half.py`). Don't edit them by hand. After a rebuild, run `set_right_view(doc)` in FreeCAD.
- **USB-C notch:** z 2.4 in both cases. Settled.

## What failed

- The MCP tool `execute_code_headless` can't find FreeCAD here. Run `C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe` from the shell.
- Headless saves drop view data. The scripts copy it back.
- Booleans on the KLP keycaps give wrong volumes. Cut meshes in Blender 4.4 instead.
- A full self-check on `EC11` takes over 15 minutes.
- Git can't replace a `.FCStd` file that FreeCAD has open. Close the document before switching branches.
- `gh` and plain `python` don't work. `git push` does. Commit with the owner's GitHub no-reply address (see `git log`).

## FreeCAD

Open documents: `nipboard_left`, `nipboard_left_bezel`, `nipboard_right`, `nipboard_right_bezel` (all reopened from the new files), and `nipboard_left1`, an old copy that must not be edited.
