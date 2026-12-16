# nipboard: handoff

## Goal

nipboard is a wireless split keyboard. Only the left half is modelled so far. The owner's hardware:

- Kailh Choc V2 switches on a 19 mm pitch: 18 keys plus 2 thumb keys per half.
- KLP Lamé keycaps, MX-stem version.
- nice!nano (clone) and nice!view, plugged into hot-swap pins on top of the plate.
- 755060 3000 mAh battery on a 2-pin JST PH connector.
- Power switch and reset button.
- EC11 rotary encoder under the controller, through a 7 mm plate hole.
- Tented 5-way switch next to the thumb keys. It is printed from the owner's STLs.
- Trackpoint whose stick comes up between four keys.
- ZMK firmware that follows the layout and macros of the owner's do52 pro config (`noootboi/zmk-config`, `yk_do52pro`).

## Where things are

The repo is `noootboi/nipboard` and is public. Everything is in `main`, which is the only branch. The earlier `trackpoint-mount`, `zmk-firmware` and `component-models` branches are all in its history. On the owner's PC the repo is at `C:\nipboard v2\nipboard`.

Key files:

- `cad/nipboard_left.FCStd`: the original version (plate `Body`, case `Body001`, and the `Params` spreadsheet). It needs FreeCAD 26.3 or newer.
- `cad/nipboard_left_bezel.FCStd`: the display bezel version, made from a copy of the original. It has its own plate, case, bezel and encoder knob. The two versions' plates and cases are not interchangeable.
- `cad/parts/README.md`: where each component model comes from and its licence.
- `README.md`: the hardware, the Params cells, the trackpoint mount, the components, the fit-check table and open checks.
- `FIRMWARE.md`: versions, flashing, the pin map, wiring and the keymap.
- `stl/`, `step/`, `images/`.

## Done

### CAD

- Moved the prototype from FreeCAD 1.0.2 to 26.3. Face-hosted sketches were re-attached to the base planes and the chamfer edges re-mapped. Every body is identical to the 1.0.2 shapes.
- Added these features, all driven by `Params`:
  - A 4 mm trackpoint hole at `TP_X`/`TP_Y` (87.481, 12.793).
  - A 0.4 mm locating recess and a wire hole for the tented 5-way.
  - Trackpoint posts in the case (`TPM_*`).
- Fixed the front ledge (`Pad011`), which pushed 1.2 mm into the plate.
- Lowered the encoder support block (`Pad012`, length 4.3 → 2.9) in both versions. Its top is now at z −6.6.
- Widened the trackpoint stem extension's sleeve (`TPExt_Sleeve`) from 3.6 to 5 mm and thickened its top from 0.5 to 1 mm, in both versions. The old sleeve had only 0.17 mm of wall at the corners of its square hole. The print file is `stl/nipboard_left_trackpoint_extension.stl`. It hasn't been test-printed, and the renders still show the old sleeve.

### Display bezel version

All of this is in `cad/nipboard_left_bezel.FCStd`. README "Display bezel version" has the dimensions and the Params cells.

- `DisplayBezelRelieved` is the bezel to print. `DisplayBezel` is the shape before the knob cutout, and is fixed geometry with no sketches.
- The bezel presses into slots in the plate (`BezelPlateSlots`) and the case wall (`BezelWallSlots`), with 0.05 mm clearance per side.
- The plate screw holes are suppressed, not deleted: `Pocket002`, `Pocket003`, `Pocket013` and `Pocket014` in the plate, and `Pocket015` and `Pocket016` in the case. `PlateLedge` supports the plate instead.
- `PryNotch` and `PryClearance` give a screwdriver room to lift the plate.
- `EncoderKnob` is the knob. The encoder axis moved to `Enc_X`/`Enc_Y` (113.99, −7.197).
- Nothing has been test-printed.

### Components

The models sit in the group "Components (reference models, not printed)".

- Choc V2 switches: an unofficial model by seigi-kbd (MIT), placed with the flange on the plate top (z = `Plate_T` − 2.5).
- KLP Lamé caps (CC BY-SA 4.0):
  - Top row: Saddle Tilted.
  - Bottom row: Saddle Tilted, turned 180°.
  - Home row: Saddle, with Saddle Homing on F.
  - Thumbs: Choc-size Saddle.
- nice!nano and nice!view, the T460s trackpoint and its cap (infused-kim, CC BY-NC-SA 4.0), and an EC11 (ScottoKeebs, CC BY-NC-SA 4.0).
- Basic models made here: battery, JST PH pair, 5-way switch, sockets, pins and header, the trackpoint stem extension, and the trackpoint keep-out cylinder.
- New Params cells:
  - `Nano_Z` 4.18
  - `View_Z` 7.3
  - `TPM_CapTop` 12
  - `TPM_NotchR` 4.75
- Changed Params cells:
  - `TPM_Spacing` 19 → 19.5
  - `TPM_Angle` −13 → −37.5
  - `TPM_PostH` 4 → 3.5
- Re-exported the case STL and the STEP, and made 10 new or updated renders.
- Ran an interference and clearance check on every part. The findings are in README "Fit check".

### Firmware

- Pinned versions:
  - ZMK v0.3 (Zephyr 3.5).
  - The badjeff PS/2 trackpoint driver at `5ff0b24`.
  - urob zmk-helpers v0.3.
- Features:
  - The left half is central.
  - The right half's trackpoint is forwarded with `zmk,input-split`.
  - The nice!view runs on SPI0.
  - An EC11 on each half.
  - ZMK Studio on the left half.
  - 11 layers ported from `yk_do52pro`.
- Local builds and GitHub Actions run 49507831150 both pass.

## Decisions made

- **FreeCAD 26.3, not 1.0.2.** The owner asked for the latest version.
- **5-way on the plate by the thumb keys.** The owner chose this.
- **Trackpoint module mounted on the case floor**, with the stick extended up through the plate. The owner's words were "extend out from the bottom of the case", which I read this way.
- **T460s as the reference trackpoint.** It is the common DIY part. To make it fit flat, the post angle and height were changed (see "Components" above).
- **nice!nano components facing down.** This is the usual way to mount it under a nice!view. With the Mill-Max low-profile socket stack (3.88 mm, measured from a real build), that puts the nano underside at `Nano_Z` 4.18.
- **EC11 clamped with its frame against the plate underside.** This is how it actually mounts, and it is what showed that the support block was 1.3 mm too tall. The block has since been lowered.
- **Bezel flush with the case, pressed in, no plate screws.** This is the design the owner went with. The pry notch was added at the owner's request.
- **Keycap notches are not cut in CAD.** The KLP STEP files have self-intersecting surfaces, so OCCT booleans on them give wrong volumes. A keep-out cylinder marks the area instead.
- **Choc-size caps on the thumbs.** Two 18 mm caps overlap by up to 1.5 mm at the thumb spacing; the Choc-size caps leave a 0.2 mm gap.
- **Firmware pinned to ZMK v0.3.** ZMK `main` moved to Zephyr 4.1 and renamed the board.

## Next

### Waiting on the owner

1. Should these fit-check fixes go into the CAD?
   - Lower the USB-C notch floor from z 3.0 to about 2.4. Raising `Nano_Z` with taller sockets is the alternative.
   - Pocket the plate underside around each switch cutout: about 15.5 mm square and 1.1 mm deep, leaving a 1.2 mm web so the Choc V2 clips latch. This needs checking with one real switch first, because I found no source for the pocket method.
2. Fix the owner's do52 `zmk-config`? This was offered but not answered.
   - It tracks unpinned ZMK `main`, which breaks `nice_nano_v2`.
   - Its `yk_do52pro.conf` is in the shield folder, where it never loads.
3. How far does the owner's EC11 move when pressed? The knob has a 1 mm gap to the plate, which suits about 0.5 mm of travel. With 1.5 mm of travel, `Knob_Base` needs to be about `Plate_T` + 2.

### Remaining work

- Test-print the bezel and plate to check the press fit before printing the case.
- Trim the EC11 legs and pins by about 1 mm when building. They reach 0.7 mm into the case floor.
- Cut the corners of the four keycaps around the trackpoint (F, G, V, B) back to a 4.75 mm radius. This has to be done in a mesh tool or a slicer, or from KLP's own source files.
- Model the power switch and reset button. Their case cutouts exist, but no part models are placed.
- Check the JST pair against the owner's real connector.
- Measure the owner's battery. The pocket is 62 × 50.5 mm, and the battery top is only 0.6 mm below the switch posts.
- Model the right half.

### Tooling notes for the next session

- The owner connected a FreeCAD MCP to Claude Desktop on their PC. A cloud session cannot reach it. To drive their FreeCAD, work in Claude Desktop or in a Claude Code session on their PC.
- How the cloud runs worked:
  - FreeCAD 26.3 was installed from conda-forge with micromamba.
  - Headless scripts ran with `freecadcmd -c "exec(open(...).read())"`.
  - GUI scripts ran under `xvfb-run`.
  - Release downloads from github.com were blocked, but `git clone` worked.
- The build, check and render scripts (`build_parts.py`, `check_parts.py`, `render_parts.py`, `export_case.py`) lived in the cloud scratchpad. They were not committed and are probably gone.
- FreeCAD quirks met along the way:
  - `Part::Cut` fails on the KLP keycap shapes.
  - A full BOP self-check on the threaded EC11 takes more than 15 minutes.
  - In 26.3, a two-sided Pad swaps `Length` and `Length2`.
  - In the bezel file, `Binder002` is hidden on purpose. With the screw holes suppressed it copies the whole plate, which draws a yellow overlay. If the holes are switched back on, its three edges need picking again.
