# nipboard: handoff (2026-12-16)

## Goal

Design and build nipboard, a wireless split keyboard with a trackpoint. Only the left half is modelled.

Owner's last message: "hand off for the next session". It named no new task, so ask what to do next.

## Where things are

All CAD, print files and firmware are in `main`, the only branch of the public repo `noootboi/nipboard`. Local copy: `C:\nipboard v2\nipboard`.

- `cad/nipboard_left.FCStd`: original version (document `nipboard_left`)
- `cad/nipboard_left_bezel.FCStd`: display bezel version (document `nipboard_left_bezel`)
- `stl/`: print files. The two versions' plates and cases are **not interchangeable**.
- `README.md`: dimensions, Params cells, fit check. `FIRMWARE.md`: pins and wiring.

Don't edit the open document `nipboard_left1`. It's an old copy from Downloads.

Objects: `Body` (plate), `Body001` (case), `Params`, `EC11`, `TrackpointExtension`. Bezel version only: `DisplayBezelRelieved` (print this one, not `DisplayBezel`), `EncoderKnob`.

## Done

- CAD for both versions, and ZMK firmware for both halves (CI passes).
- Latest: encoder block lowered 1.4 mm, and trackpoint sleeve widened to 5 mm with a new STL.
- Nothing has been test-printed.

## Left

Ask the owner:

1. Lower the USB-C notch floor from z 3.0 to about 2.4?
2. Pocket the plate underside (15.5 mm square, 1.1 mm deep) so the switch clips latch? Test one real switch first.
3. How far does their EC11 move when pressed? Over 0.5 mm, raise `Knob_Base`.
4. Which trackpoint module do they have? The posts and sleeve fit a T460s.
5. Fix their do52 `zmk-config`? It tracks unpinned ZMK `main`.

To do:

- Test-print the bezel and its plate before the case.
- Cut the F, G, V and B keycap corners to a 4.75 mm radius, in a mesh tool.
- Check the real battery and JST connector against the model.
- Model the power switch, reset button and right half.
- Redo the outdated renders in `images/`.

## Decisions

- **T460s trackpoint** (holes 19.5 mm apart, posts at -37.5°): best documented for ZMK. The T430 would need a new mount. Use VCC (3.3 V), never RAW.
- **5 mm sleeve:** the old 3.6 mm one had 0.17 mm walls at the corners. Fit it before the plate.
- **Bezel:** flush, pressed in (0.05 mm clearance), no plate screws, hidden pry notch.
- **Encoder at 113.99, -7.197** in the bezel version, to fit the 17.2 mm knob.
- **ZMK v0.3:** `main` renamed the board.

## What failed

- Booleans on the KLP keycaps give wrong volumes.
- FreeCAD's "modified" flag stays on after a scripted save. Check by reopening a copy.
- Showing `Binder002` in the bezel file draws a yellow copy of the plate.
- A full self-check on `EC11` takes over 15 minutes.
- `gh` and Python don't work in this PC's shell. `git push` does.
- Commit with the owner's GitHub no-reply address, to keep their email private.
