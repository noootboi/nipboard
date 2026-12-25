# Printing the first test set

Everything here is a starting point. Nothing has been printed yet. The numbers come from the model or the README, and the model numbers were read from the FreeCAD files.

The settings are for a **Bambu Lab A1 with a 0.4 mm nozzle**. Every part fits the A1 bed (256 x 256 mm, from the A1 spec). The largest part is the case, at 153.1 x 104.3 x 20.5 mm. The plate is 149.1 x 100.3 x 2.3 mm.

**Measure your parts before printing a case.** The trackpoint posts fit a Lenovo T430 module. Its outline in the model comes from photos, so check yours against the table below. The sleeve, bezel, plate and knob can be printed now.

## Which parts go together

| Version | Plate | Case | Extra parts |
| --- | --- | --- | --- |
| Original | `stl/nipboard_left_plate.stl` | `cad/revision/stl/nipboard_left_case_rev6.stl` | None |
| PCB (revision 4 board) | `stl/nipboard_left_plate.stl` | `cad/revision/stl/nipboard_left_case_for_pcb_rev6.stl` | The circuit board: see [pcb/PLAN.md](pcb/PLAN.md) |
| Display bezel | `stl/nipboard_left_plate_for_bezel.stl` | `cad/revision/stl/nipboard_left_case_for_bezel_rev6.stl` | `stl/nipboard_left_display_bezel.stl`, `stl/nipboard_left_encoder_knob.stl` |

All three versions use `stl/nipboard_left_trackpoint_extension.stl` and the 5-way parts `stl/5-way_top_2.stl` and `stl/5-way-bottom_2.stl`.

The right half uses the same names with `right` in place of `left`, plus `stl/nipboard_right_5way_base.stl` and `stl/nipboard_right_5way_bezel.stl`. Print the encoder knob and trackpoint extension a second time from the left files, because they are symmetric.

**Plate revision 7** is new, and nothing of it has been printed yet. It has its own 5-way cap and trackpoint extension, and the old ones don't belong with it. See [5-way mount, plate revision 7](#5-way-mount-plate-revision-7) before you print it. The cases stay the same.

**Don't mix the cases.** The original and PCB versions share a plate, but each needs its own case. The bezel version's plate and case fit only each other. Print the cases with `rev6` in their names. The PCB version's revision 6 case is the one for a board with "nipboard rev 4" printed on it.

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

- **File:** `cad/revision/stl/nipboard_left_case_rev6.stl` (original), `cad/revision/stl/nipboard_left_case_for_pcb_rev6.stl` (PCB) or `cad/revision/stl/nipboard_left_case_for_bezel_rev6.stl` (bezel)
- **Orientation:** as exported, floor on the bed, opening up.
- **Starting settings for the A1 with 0.4 mm nozzle:** 0.20 mm layers, 3 walls, 15% infill. **No supports:** the underside is flat, apart from two rings 1 mm wide in the screw counterbores. The roofs of the openings in the walls are bridges of up to about 11 mm. If you leave automatic supports on, the slicer puts a little in those openings, where it is hard to get out. This was checked in the slicer, not in print.
- **Clean up:** clear any sagging or stringing from the openings in the walls, and check that the two push holes in the floor (5 and 6 mm) are open.
- **Check:** the plate sits on the case, the trackpoint posts take the module screws, and the battery, JST holder and switch pockets take their parts. Measure the items in the table below before you print the case.
- **Friction fit (original and PCB versions):** the plate is held by friction, with no screws. The model has no gap between the plate and the case walls on purpose: the print's tolerance and layer lines make the grip. Try the bare plate in the case before you fit any parts to it.

**PCB version's case:**

- **Before printing it:** do the paper fit test in [pcb/fit_test](pcb/fit_test/README.md).
- **Ledges:** clear any stringing from the three small ledges on the outer wall. The board sits just above them, with 0.1 to 0.2 mm to spare.
- **Thin wall:** the wall behind the recess for the power switch, on the inner side, is only about 0.6 mm thick. Check in the slicer's preview that it's there and has no gaps, and don't press hard on it.
- **Power switch slot:** clear any stringing from the slot, the recess outside it and the groove above it. The switch's handle comes down the groove when the board goes in.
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

### 5-way mount, plate revision 7

The smaller holder. Its leaning wall is part of the plate, so try it on a small piece before you print a whole plate. No glue and no screws.

**First the test piece**
- **Files:** `cad/revision/fiveway/f_compact/stl/left_test_piece.stl` and `cad/revision/stl/nipboard_left_5way_cap_rev7.stl`. Right half: the same with `right`.
- **Orientation:** as exported. The test piece lies flat, the cap on its front face.
- **Starting settings for the A1 with 0.4 mm nozzle:** PETG, 0.16 mm layers, 4 walls, 100% infill, no supports. About 22 minutes for both, plus start-up.
- **Fit the switch:** solder the 6 wires to its legs, then push it into the cap from behind. The legs come out of the open sides.
- **Fit the cap:** lead three wires past each side of the wall and down through the hole. Tilt the cap about 10 degrees, top toward you, put its hook into the slot at the bottom of the wall, and swing the top back until both clips click over the wall.
- **Check:** both clips click without turning white, the switch doesn't rattle, the wires aren't pinched, and nothing moves when you push the stick hard in every direction.
- **To take it off:** lift both clips from behind and swing the cap forward. Do this slowly and not often, because the clips bend across the print layers.
- **If it fails:** the sizes are at the top of `cad/revision/fiveway/f_compact/build.py`. Don't print the plate yet.

**Then the plate and the trackpoint extension**
- **Plate:** `cad/revision/stl/nipboard_left_plate_rev7.stl` for the original and PCB versions, `cad/revision/stl/nipboard_left_plate_for_bezel_rev7.stl` for the bezel version. Flat as exported, with the same settings as the test piece. About an hour.
- **Trackpoint extension:** `cad/revision/stl/nipboard_left_trackpoint_extension_rev7.stl`, the same file for both halves. Print it as in [step 1](#1-trackpoint-extension-all-versions), but with 100% infill. Its shaft is 3.0 mm thick.
- **Check:** with everything fitted, push the trackpoint cap in all eight directions. The shaft must not touch the plate.

### 4. Trackpoint keycaps

- **Files:** `stl/keycaps/`: F, G, V and B for the left half, H, J, N and M for the right.
- **Orientation:** as exported, top face down, with supports under the dish. Resin gives a better surface and stem fit.
- **Check:** the cap presses onto a switch, and the red trackpoint cap moves without touching it.

### 5. Thumb keycaps: test one first

In the model, the thumb keycaps' corners come very close to the switch when the key is pressed all the way. Only a real switch can show whether they touch, so print one before you print all four.

1. Print one thumb keycap the way you will print the rest, and clean its underside.
2. Fix a switch so that it can't move. Without the cap, measure how far its stem goes down.
3. Push the cap fully on, and measure how far its centre goes down.
4. Hold it down, and slide a strip of printer paper between the cap and the switch at each corner.
5. Press near each corner and each edge. The switch must work every time, without sticking.

- **Pass:** the second distance is at most 0.2 mm less than the first, the paper goes in at all four corners, and step 5 works.
- **If the corners touch:** file the inside of all four corners by the difference plus 0.2 mm, but at most 1.0 mm. Then test again.

## Measure before printing the case

"Model" is from the FreeCAD file, and "README" is from the README. Fill in "Yours" from your own parts.

| Part | What to measure | Model | Limit | Yours | If over |
| --- | --- | --- | --- | --- | --- |
| Battery | Length, cell and protection board | 60 mm (55 cell + 5 board) | 62.0 mm pocket | | Use a shorter cell. The pocket is in `Body001`, no Params cell |
| Battery | Width | 50 mm | 50.5 mm pocket | | Same |
| Battery | Thickness | 7.5 mm, top at z -3.5 | Top at or below z -3.5 (0.6 mm below the switches' centre posts at z -2.9, or about 0.45 mm below the PCB version's sockets) | | Use a thinner cell. The model has no swelling allowance |
| Battery | Leads: thickness, and where they leave the cell | A channel 2 mm deep and 4.5 mm high runs along the pocket's end to a 4.0 x 5.0 mm notch at the back corner | Up to 1.7 mm thick, and more than 7 mm from the pocket's front corner | | Turn the cell over |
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

## Fitting the battery

1. **Wrap it if there is no circuit board.** In the original and bezel versions, the switch pins end about 1.4 mm above the battery, before any solder. Clip and smooth the solder tails, and cover the battery with one layer of polyimide tape. The PCB version needs the tape too: see [pcb/PLAN.md](pcb/PLAN.md#building-a-half).
2. **Lay a strip of plastic film under it,** lengthwise, so that you can lift it out later: about 10 x 100 mm and at most 0.1 mm thick. Bring one end up at each end of the battery, and fold it flat on the case there, never on top of the battery.
3. **Push the battery away from its leads,** then press the leads into the channel at the pocket's end and lead them out through the notch. If they leave the cell at the front corner, turn the cell over. In one of the two halves you will probably have to.
4. **PCB version:** battery, film and tape together may be at most 7.7 mm thick.

To take the battery out, unplug it and pull both ends of the film. Never pry it out: a dented lithium battery can catch fire.

**Leave about 80 mm of slack** in every wire between the case and the plate, or you can't lift the plate out: the battery's lead and the TrackPoint's cable and, in the original and bezel versions, the wires to the power switch and reset button. In the PCB version, fold the slack flat on the floor beside the battery. Hold the battery lead down next to J6 with a dab of hot glue, at most 2 mm high.

## Taking the plate out

The case has two holes in its floor to push the plate out through. The plate won't come up level, because the battery is in the way on the outer side. Whether it comes up easily depends on the print, and nobody has tried it yet.

1. Pull the TrackPoint's red cap off. In the bezel version, take the bezel off too.
2. Look into both holes, and move any wire out of the way.
3. Take a blunt plastic or wooden rod, 4 mm thick and at least 30 mm long. Hold it upright, because a leaning rod can press on a switch.
4. Push a few millimetres through the 5 mm hole, then through the 6 mm hole, in turns.
5. When the inner end of the plate stands above the case's edge, grip it there and lift.

The encoder's nut must be on, or the encoder stays behind.
