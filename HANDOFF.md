# nipboard: handoff (2026-12-16, evening)

## Goal

Design and build nipboard, a wireless split keyboard with a trackpoint. The owner's requests this session, word for word:

> * Test-print the trackpoint sleeve, then the bezel and its plate, and the case last.
> * Check your real battery and JST connector against the model.
> * Round the F, G, V and B keycap corners to a 4.75 mm radius.
> * Model the power switch, reset button and right half.
> * Redo the outdated renders.

Then: "Do all these tasks but use sonnet or haiku sub agents simultaneously with a opus 5.5 high advisor", "Apply the fix" (the left trackpoint fix below), "use subagents as needed", and "pause and hand it off to a new session".

## Done

- Left fix, in both `cad/nipboard_left.FCStd` and `cad/nipboard_left_bezel.FCStd`, saved: `TPM_Angle` -49, pockets `BoardReliefBack` and `BoardReliefRight` in `Body001`, and `PowerSwitch` and `ResetButton` added. Measured: board to case 0.43 mm, power switch 0.97, JST 2.38, switches 2.50, no overlaps.
- Both left case STLs and `step/nipboard_left_assembly.step` exported again.
- Right half: `cad/nipboard_right.FCStd`, `cad/nipboard_right_bezel.FCStd` and `stl/nipboard_right_*.stl`, rebuilt from the fixed left files. The right case STLs are identical to the ones checked before, and the interference check passed: the only overlap is the known EC11 legs one (1.25 mm³, same on both halves).
- Cut keycaps in `stl/keycaps/`, scripts in `cad/scripts/`, `PRINTING.md`, and `README.md` and `cad/parts/README.md` updated for the fix.

## Left

The right files have their colours, every image is redone, all STLs pass `check_stl.py`, and the docs are up to date.

The owner has to do: print, measure the parts (table in `PRINTING.md`), and confirm the trackpoint module is a T460s. Also still open: switch-clip pockets under the plate, EC11 push travel, and the unpinned do52 `zmk-config`.

## Decisions

- **Left -49°:** at -37.5° the board overlapped the power switch. At -51° the right wall gets too thin (about 1 mm).
- **Right 104.5°:** the module can't be mirrored, so a plain mirror hits the case. The right bezel case has its own relief.
- **Right files are made by script.** It suppresses the two left reliefs. Don't edit the right files by hand.
- **USB-C notch:** already at z 2.4 in both cases. Settled.
- **Pointer direction:** the turned posts may make the pointer move diagonally. The firmware has no rotation yet. Test on hardware first.

## What failed

- The MCP tool `execute_code_headless` can't find FreeCAD here. Run `C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe` from the shell.
- Headless saves drop view data. The scripts copy it back.
- Booleans on the KLP keycaps give wrong volumes. Cut meshes in Blender 4.4 instead.
- A full self-check on `EC11` takes over 15 minutes.
- Don't edit the open document `nipboard_left1`. It's an old copy.
- `gh` and plain `python` don't work. `git push` does. Commit with the owner's GitHub no-reply address.

## Scratch files (may be cleared on reboot)

`%LOCALAPPDATA%\Temp\claude\s\870685468425\scratchpad`: cut caps for renders in `keycaps\world`, meshes in `renders\final_*`, interference check in `main\ver.py`, image compressor in `main\q.py` (currently set to two files only).
