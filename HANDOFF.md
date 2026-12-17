# nipboard: handoff (2026-12-16)

DIY wireless split keyboard with a trackpoint, modelled in FreeCAD 26.3. Repo: `C:\nipboard v2\nipboard` (GitHub `noootboi/nipboard`, branch `main`).

**Last request:** "start a new session". No new task was given, so ask the owner what's next.

**State:** The switch-clip pockets (`2b6d51d`) and the components-up nice!nano (`d8c8b7d`) are pushed. The clip-together 5-way mount is saved in all four models, the plate and 5-way STLs, the STEP and the docs, checked from disk, and on `main`. Its script is `cad/scripts/add_fiveway_clips.py`. Nothing has been printed. Details are in `README.md`, `PRINTING.md`, `FIRMWARE.md` and `cad/parts/README.md`.

## Waiting on the owner

1. Measure the T430 trackpoint module before printing a case (table in `PRINTING.md`). Most important: depth below the bracket (under 3 mm, assumed 1) and height of the stick's 2.2 mm square part (at least 2.2 mm). No source had full dimensions.
2. Measure the battery, JST, EC11, power switch and reset button (same table).
3. Print one plate and try one switch in it (the one-switch clip test in `PRINTING.md`) before filling a plate. Print and clip the 5-way mount with it.
4. Print in the order in `PRINTING.md`.

## Possible next work, only if the owner picks it

- Pin the do52 `zmk-config` dependency.
- Re-render `images/`: the pictures still show the old plates, the components-down nice!nano and the glued 5-way mount.
- Delete the merged branch `right-half-and-trackpoint-fix` (local and GitHub).

## Decisions to keep

- Trackpoint: Lenovo T430, `TPM_Spacing` 19, `TPM_Angle` 0 on both halves, `TPM_PostH` 3. Square to the case, so no pointer rotation should be needed in the firmware. Tightest gap: 1.3 mm to the encoder (right half, original version).
- USB-C notch at z 2.4.
- nice!nano components-up, 2 mm above the plate (the owner measured it). That lifted the nice!view (`View_Z` 8.4) and the top of the display bezel by 1.1 mm. Made by `cad/scripts/flip_nano.py`, which runs once per left file. The bezel is a fixed shape, so it doesn't follow `View_Z`.
- Switch-clip pockets: `Clip_Web` 1.5 (clips hook 1.65 mm below the flange in Kailh's drawing), 5 mm wide, 1 mm past the cutout, on all four sides because the switch model and the drawing disagree on the clip sides. Made by `cad/scripts/add_clip_pockets.py`. Saved in all four models, the plate STLs and the STEP. The pictures in `images/` still show the old plates.
- 5-way mount clips together without glue: a toe and two snap legs hold the base in the plate, and a hooked bottom post and one wide snap clip over the top hold the bezel on the base. Keep the bezel's sides open: the switch's pads come out there, so the owner rejected side arms. The hooks have 0.1 mm of play. Made by `cad/scripts/add_fiveway_clips.py`, which runs once per left file and also exports the two 5-way STLs, lying on their sloping faces. The parts are fixed shapes.

## Working rules

- Ask before committing, pushing, deleting objects or overwriting saved files. Commit with the GitHub no-reply address in `git log`.
- Don't edit the right-half files by hand. Run `cad/scripts/make_right_half.py`, then `set_right_view(doc)` in FreeCAD, and save.
- Don't rerun `set_trackpoint_t430.py`: it converts the old T460s files only.
- Don't edit the open document `nipboard_left1`, an old copy.
- Close a `.FCStd` in FreeCAD before git or a script replaces it.

## Traps

- `nipboard_left` has no display bezel; it is in `nipboard_left_bezel`. Leave the file the owner is using in front.
- Remove `cad/scripts/__pycache__` after importing the scripts. The docs mix LF and CRLF line endings, so keep each file's own.
- Full 3D booleans on the 5-way parts are slow in sweeps. Test motion on a thin slice.
- `execute_code_headless`, `gh` and plain `python` don't work. Use `C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe` and `python.exe` from the shell. `git push` works.
- Headless saves drop view data. The scripts copy it back.
- Point-by-point `isInside` scans of the case, and a full self-check on `EC11`, lock FreeCAD for minutes. Use `distToShape` on a copy with `freecadcmd`.
- Booleans on the KLP keycaps give wrong volumes. Cut meshes in Blender 4.4.
