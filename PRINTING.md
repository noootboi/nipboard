# Printing the first test set

Everything here is a starting point. Nothing has been printed yet. The numbers come from the model or the README, and the model numbers were read from the FreeCAD files.

The settings are for a **Bambu Lab A1 with a 0.4 mm nozzle**. Every part fits the A1 bed (256 x 256 mm, from the A1 spec). The largest part is the case, at 153.1 x 104.3 x 20.5 mm. The plate is 149.1 x 100.3 x 2.3 mm.

**Measure your parts before printing a case.** The trackpoint posts fit a Lenovo T430 module. Its outline in the model comes from photos, so check yours against the table below. The sleeve, bezel, plate and knob can be printed now.

## Which parts go together

| Version | Plate | Case | Extra parts |
| --- | --- | --- | --- |
| Original | `stl/nipboard_left_plate.stl` | `cad/revision/stl/nipboard_left_case_rev3.stl` | None |
| PCB (revision 4) | `stl/nipboard_left_plate.stl` | `cad/revision/stl/nipboard_left_case_for_pcb_rev4.stl` | The circuit board: see [pcb/PLAN.md](pcb/PLAN.md) |
| Display bezel | `stl/nipboard_left_plate_for_bezel.stl` | `stl/nipboard_left_case_for_bezel.stl` | `stl/nipboard_left_display_bezel.stl`, `stl/nipboard_left_encoder_knob.stl` |

All three versions use `stl/nipboard_left_trackpoint_extension.stl` and the 5-way parts `stl/5-way_top_2.stl` and `stl/5-way-bottom_2.stl`.

The right half uses the same names with `right` in place of `left`, plus `stl/nipboard_right_5way_base.stl` and `stl/nipboard_right_5way_bezel.stl`. Print the encoder knob and trackpoint extension a second time from the left files, because they are symmetric.

**Don't mix the cases.** The original and PCB versions share a plate, but each needs its own case. The bezel version's plate and case fit only each other. For the PCB version, the case must match the board: a board with "nipboard rev 4" printed on it needs the case with `rev4` in its name.

## Print order

### 1. Trackpoint extension (all versions)

- **File:** `stl/nipboard_left_trackpoint_extension.stl`
- **Orientation:** as exported, sleeve on the bed. It is 14.7 mm tall.
- **Material:** resin is best, because the 2.3 mm square hole has to be accurate.
- **Starting settings:** resin, 0.05 mm layers. FDM on the A1 with 0.4 mm nozzle: 0.12 mm layers, 3 walls, 30% infill, no supports.
- **Marginal on FDM:** the 5 mm sleeve has a 2.3 mm square bore and only 0.87 mm of wall at the corners. Two 0.4 mm walls fill that, so the bore can close up. Resin is the safer choice.
- **Check:** the 2.2 mm square pin slides in and out by hand, with no wobble.
- **If it fails:** a length problem changes `TPM_CapTop` or `TPM_PostH`. The sleeve bore (2.3 mm) has no Params cell, so change `TrackpointExtension` in the model.
- **Fit order:** push the extension onto the stick before you fit the plate. Then add the cap from above.

### 2. Display bezel and plate (bezel version only)

Print these before the case. They are the press-fit test. The bezel's four tongues press into the plate, and two press into the right case wall. Clearance is 0.05 mm per side, which is tight for FDM.

- **Bezel:** `stl/nipboard_left_display_bezel.stl`, as exported, face down. Starting settings for the A1 with 0.4 mm nozzle: 0.16 mm layers, 3 walls, 20% infill.
- **Plate:** `stl/nipboard_left_plate_for_bezel.stl`, flat as exported. Starting settings for the A1 with 0.4 mm nozzle: 0.16 mm layers, 3 walls, 30% infill.
- **Encoder knob:** `stl/nipboard_left_encoder_knob.stl`, open side down.
- **Check:** the tongues press in with a light push and don't crack. Trim any nice!nano pins that poke into the bezel.
- **If the tongues are too tight or loose:** they have no Params cell. Change them in the model or sand them.
- **If the knob binds on the D-shaft:** raise `Knob_Fit`. If it rubs the bezel: keep `Knob_Relief` under 1.0. If the EC11 travels more than 1.0 mm before it clicks: raise `Knob_Base` to `Plate_T` + 2.

**Plate for the original and PCB versions:** `stl/nipboard_left_plate.stl`, flat as exported, with the same settings as the bezel version's plate.

**One-switch clip test (all versions):** before filling the plate, press one switch into one cutout. Print the plate without supports: the roofs of the clip pockets are only 5 mm wide and bridge on their own. Pass: the switch clicks in, sits flat, and stays put when you push it from below. If it doesn't click, check the pockets for sagging plastic, then lower `Clip_Web` from 1.5 to 1.4. If it clicks but rattles, raise `Clip_Web` to 1.6. To take a switch out, push its two clips inwards through the pockets under the plate.

### 3. Case (last)

- **File:** `cad/revision/stl/nipboard_left_case_rev3.stl` (original), `cad/revision/stl/nipboard_left_case_for_pcb_rev4.stl` (PCB) or `stl/nipboard_left_case_for_bezel.stl` (bezel)
- **Orientation:** as exported, floor on the bed, opening up.
- **Starting settings for the A1 with 0.4 mm nozzle:** 0.20 mm layers, 3 walls, 15% infill. Supports are needed under the case. The underside has two recesses, each about 70 × 20 mm and 1 mm above the bed, and the screw counterbores are 2 mm deep. Turn supports on for those.
- **Check:** the plate sits on the case, the trackpoint posts take the module screws, and the battery, JST holder and switch pockets take their parts. Measure the items in the table below before you print the case.
- **Friction fit (original and PCB versions):** the plate is held by friction, with no screws. The model has no gap between the plate and the case walls on purpose: the print's tolerance and layer lines make the grip. Try the bare plate in the case before you fit any parts to it.

**PCB version's case:**

- **Before printing it:** do the paper fit test in [pcb/fit_test](pcb/fit_test/README.md).
- **Ledges:** clear any stringing from the three small ledges on the outer wall. The board sits just above them, with 0.1 to 0.2 mm to spare.
- **Thin wall:** the wall behind the recess for the power switch, on the inner side, is only about 0.6 mm thick. Check in the slicer's preview that it's there and has no gaps, and don't press hard on it.
- **Power switch slot:** clear any stringing or support plastic from the slot, the recess outside it and the groove above it. The switch's handle comes down the groove when the board goes in.
- **Reset hole:** check that a pin goes through the 1.6 mm hole in the back wall.
- **Check:** with the board fitted to the plate, it goes straight down into the case without force on the power switch, and the handle moves freely both ways. The handle ends about level with the bottom of the recess, so use a fingernail or a pen tip.

### 5-way mount

Print these with the plate, so you can test the clips before filling it. They need no glue.

- **Files:** `stl/5-way-bottom_2.stl` (base) and `stl/5-way_top_2.stl` (bezel). Right half: `stl/nipboard_right_5way_base.stl` and `stl/nipboard_right_5way_bezel.stl`.
- **Orientation:** as exported. Both lie on their sloping front face. Don't stand the base on its foot: the legs would snap along the layers.
- **Starting settings for the A1 with 0.4 mm nozzle:** PETG, 0.12 mm layers, 3 walls, 100% infill, no supports. PETG bends better than PLA. The bezel's top clip prints standing up, so it is the part most likely to crack.
- **Clean up:** clear any plastic from the gaps beside the base's two legs. They must bend freely.
- **Fit the base:** with the plate out of the case, hook the toe at the narrow end into its slot, then press the front down until both legs click under the plate.
- **Fit the switch and bezel:** run the wires through the base's opening and the plate. Put the switch in the bezel with its pads facing the open sides. Tilt the top of the bezel away from the base, push the post on its bottom edge through the hole in the base, then swing the top in until the clip snaps over the top of the base.
- **Check:** nothing lifts when you pull on it, and the stick moves freely.
- **To take it apart:** lift the back edge of the top clip to free the bezel, then tilt it forward and pull the post out. Squeeze the two legs toward each other under the plate to free the base.
- **If it fails:** the hook sizes are `LEG_CATCH` and `CLIP_CATCH` at the top of `cad/scripts/add_fiveway_clips.py`.

### 4. Trackpoint keycaps

- **Files:** `stl/keycaps/`: F, G, V and B for the left half, H, J, N and M for the right.
- **Orientation:** as exported, top face down, with supports under the dish. Resin gives a better surface and stem fit.
- **Check:** the cap presses onto a switch, and the red trackpoint cap moves without touching it.

## Measure before printing the case

"Model" is from the FreeCAD file, and "README" is from the README. Fill in "Yours" from your own parts.

| Part | What to measure | Model | Limit | Yours | If over |
| --- | --- | --- | --- | --- | --- |
| Battery | Length, cell and protection board | 60 mm (55 cell + 5 board) | 62.0 mm pocket | | Use a shorter cell. The pocket is in `Body001`, no Params cell |
| Battery | Width | 50 mm | 50.5 mm pocket | | Same |
| Battery | Thickness | 7.5 mm, top at z -3.5 | Top at or below z -3.5 (0.6 mm below the switches' centre posts at z -2.9, or about 0.45 mm below the PCB version's sockets) | | Use a thinner cell. The model has no swelling allowance |
| Battery | Lead exit side | Leads exit through a 2.0 x 5.2 mm slot in the wall, case x 53.5 to 55.5, y 45.7 to 50.9 | Slot at the pocket's end | | Flip the cell, or move the slot in `Sketch022` |
| JST, narrow half (4.8 mm) | Body width | 4.85 mm slot, 6.7 mm long | Under 4.85 mm | | Widen the slot in the case sketch |
| JST, wide half (5.8 mm) | Body width | 5.85 mm slot, 6.0 mm long | Under 5.85 mm | | Same |
| JST pair | Height | 4.5 mm (z -9.5 to -5.0) | 6.5 mm, to stay under the switches' centre posts at z -2.9. PCB version: 4.5 mm, as modelled, because the board's parts hang lower | | Use a lower housing |
| JST pair | Mated length | 12.7 mm | None: the holder is open at both ends. The step between the two slots sets the position | | Nothing to change |
| JST polarity | Which lead is +, with a multimeter | Not in the model | Battery + to nice!nano B+ | | Clone packs are often reversed. Swap the plug before you connect |
| EC11 | Push travel | 1.0 mm gap under the knob (`Knob_Base` = `Plate_T` + 1) | Under 1.0 mm | | Raise `Knob_Base` to `Plate_T` + 2 (bezel only) |
| Trackpoint module | Spacing of the two holes level with the stick | 19 mm (`TPM_Spacing`) | 19 mm for T430 | | Change `TPM_Spacing` |
| Trackpoint module | Board, from the stick's centre to each side edge | 15.8 mm and 13.2 mm | Under 16.5 mm | | Turn the posts a few degrees with `TPM_Angle` |
| Trackpoint module | Depth below the bracket's underside, with the cable | 1.0 mm (assumed) | Under 3.0 mm, the post height | | Raise `TPM_PostH`. The stick rises with it, so the extension's sleeve has to get shorter |
| Trackpoint module | Bracket's underside to the top of the stick | 5.0 mm | 4.8 to 5.2 mm | | Change `TPM_PostH` by the difference |
| Trackpoint stick | Height of the 2.2 mm square part | 2.5 mm | At least 2.2 mm. Photos show a wider collar at its base | | Shorten the sleeve in `TrackpointExtension` |
| Trackpoint stick | Square size | 2.2 mm (sleeve bore 2.3 mm) | Under 2.3 mm | | The bore has no Params cell. Edit `TrackpointExtension` |
| Power switch (hand-wired versions) | Body | 8.7 x 3.7 mm pocket (model) | 8.7 x 3.7 mm | | The pocket has no Params cell. Edit the case sketch |
| Reset button (hand-wired versions) | Body | 6.5 x 6.5 mm pocket (model) | 6.5 x 6.5 mm | | Same as above |

The PCB version's power switch and reset button are soldered to the board, so they have no pockets to measure. Buy the exact parts listed in [pcb/PLAN.md](pcb/PLAN.md#parts-for-one-half).

The USB-C notch floor is at z 2.4 in all the cases. The port's centre is at z 5.9. In the model, a plug body up to 12.35 x 6.5 mm clears the cases and the bezel.
