# Printing the first test set

Everything here is a starting point. Only the test piece of the 5-way holder has been printed and tried so far, and it works. The numbers come from the model or the README, and the model numbers were read from the FreeCAD files.

The settings are for a **Bambu Lab A1 with a 0.4 mm nozzle**. Every part fits the A1 bed (256 x 256 mm, from the A1 spec). The largest part is the case, at 153.1 x 104.3 x 20.5 mm. The plate is 149.1 x 100.3 mm and 2.3 mm thick, or 16.3 mm tall with the wall of the 5-way holder.

**Measure your parts before printing a case.** The trackpoint posts fit a Lenovo T430 module. Its outline in the model comes from photos, so check yours against the table below. The sleeve, bezel, plate and knob can be printed now.

## Which parts go together

| Version | Plate | Case | Extra parts |
| --- | --- | --- | --- |
| Original | `stl/nipboard_left_plate.stl` | `stl/nipboard_left_case.stl` | None |
| PCB (revision 4 board) | `stl/nipboard_left_plate_for_pcb.stl` | `stl/nipboard_left_case_for_pcb.stl` | The circuit board: see [pcb/PLAN.md](pcb/PLAN.md) |
| Display bezel | `stl/nipboard_left_plate_for_bezel.stl` | `stl/nipboard_left_case_for_bezel.stl` | `stl/nipboard_left_display_bezel.stl`, `stl/nipboard_left_encoder_knob.stl` |

All three versions use `stl/nipboard_left_trackpoint_extension.stl` and the 5-way cap `stl/nipboard_left_5way_cap.stl`.

The right half uses the same names with `right` in place of `left`. Print the encoder knob and trackpoint extension a second time from the left files, because they are symmetric.

**Don't mix old and new prints.** Since 28 December 2026 the plates in `stl/` are revision 8. The 5-way cap and the display bezel of revision 8 also fit a revision 7 plate. Both go with the 5-way cap and the thicker trackpoint extension. The old 5-way parts (`stl/5-way_top_2.stl`, `stl/5-way-bottom_2.stl`, `stl/nipboard_right_5way_base.stl`, `stl/nipboard_right_5way_bezel.stl`) don't fit them.

**Don't mix the cases.** Each version has its own plate and its own case. The original and PCB versions' plates differ in the encoder hole and the slot for the microcontroller's middle pins. The bezel version's plate and case fit only each other. Print the cases from `stl/`, not from `cad/revision/stl/`, where older ones are kept. The PCB version's case in `stl/` is the one for a board with "nipboard rev 4" printed on it.

## Print order

### 1. Trackpoint extension (all versions)

- **File:** `stl/nipboard_left_trackpoint_extension.stl`
- **Orientation:** as exported, sleeve on the bed. It is 14.7 mm tall.
- **Material:** resin is best, because the 2.3 mm square hole has to be accurate.
- **Starting settings:** resin, 0.05 mm layers. FDM on the A1 with 0.4 mm nozzle: 0.12 mm layers, 3 walls, 100% infill, no supports.
- **Marginal on FDM:** the 5 mm sleeve has a 2.3 mm square bore and only 0.87 mm of wall at the corners. Two 0.4 mm walls fill that, so the bore can close up. Resin is the safer choice.
- **Check:** the 2.2 mm square pin slides in and out by hand, with no wobble.
- **If it fails:** a length problem changes `TPM_CapTop` or `TPM_PostH`. The sleeve bore (2.3 mm) has no Params cell, so change `TrackpointExtension` in the model.
- **Fit order:** push the extension onto the stick before you fit the plate. Then add the cap from above. With everything fitted, push the cap in all eight directions: the 3.0 mm shaft must not touch the plate.

### 2. Display bezel and plate (bezel version only)

Print these before the case. They are the press-fit test. The bezel's four tongues press into the plate, and two press into the right case wall. Clearance is 0.05 mm per side, which is tight for FDM. The two tongues nearest the encoder didn't fit, so since revision 8 they have 0.2 mm.

- **Bezel:** `stl/nipboard_left_display_bezel.stl`, as exported, face down. Starting settings for the A1 with 0.4 mm nozzle: 0.16 mm layers, 3 walls, 20% infill.
- **Plate:** `stl/nipboard_left_plate_for_bezel.stl`, flat as exported. Starting settings for the A1 with 0.4 mm nozzle: PETG, 0.16 mm layers, 4 walls, 100% infill, no supports, because the wall of the 5-way holder is part of it. About an hour.
- **Encoder knob:** `stl/nipboard_left_encoder_knob.stl`, open side down.
- **Check:** the tongues press in with a light push and don't crack. Trim any nice!nano pins that poke into the bezel.
- **If the tongues are too tight or loose:** they have no Params cell. Change them in the model or sand them.
- **If the knob binds on the D-shaft:** raise `Knob_Fit`. If it rubs the bezel: keep `Knob_Relief` under 1.0. If the EC11 travels more than 1.0 mm before it clicks: raise `Knob_Base` to `Plate_T` + 2.

**Plate for the original version:** `stl/nipboard_left_plate.stl`, and for the PCB version `stl/nipboard_left_plate_for_pcb.stl`. Both flat as exported, with the same settings as the bezel version's plate.

**Encoder (original and bezel versions):** screw it gently and straight into the bare plate from below, before you wire it. The 6.6 mm hole is meant to be tight, so that the thread cuts into the plastic. Then put its nut on. Not tried in print yet. The case's support block for it is 0.3 mm higher since revision 8, which in the model is 0.2 mm too high. If it lifts the plate, file a little off the block.

**One-switch clip test (all versions):** before filling the plate, press one switch into one cutout. Print the plate without supports: the roofs of the clip pockets are only 5 mm wide and bridge on their own. Pass: the switch clicks in, sits flat, and stays put when you push it from below. If it doesn't click, check the pockets for sagging plastic, then lower `Clip_Web` from 1.5 to 1.4. If it clicks but rattles, raise `Clip_Web` to 1.6. To take a switch out, push its two clips inwards through the pockets under the plate.

### 3. Case (last)

- **File:** `stl/nipboard_left_case.stl` (original), `stl/nipboard_left_case_for_pcb.stl` (PCB) or `stl/nipboard_left_case_for_bezel.stl` (bezel)
- **Orientation:** as exported, floor on the bed, opening up.
- **Starting settings for the A1 with 0.4 mm nozzle:** 0.20 mm layers, 3 walls, 15% infill. **Supports from the build plate only:** the two cutouts for the tenting legs under the case are 68 × 21 mm, 1 mm above the bed. The openings in the walls need no supports: their roofs are bridges of up to about 11 mm, and supports there are hard to get out, so check in the preview that there are none. This case hasn't been sliced or printed yet.
- **Clean up:** take the supports out of the two cutouts gently. The floor is only 0.5 mm thick where they reach under the edge of the battery pocket. Then clear any sagging or stringing from the openings in the walls, and check that the two push holes in the floor (5 and 6 mm) are open.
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

One cap holds the switch. It clips onto the leaning wall that is part of the plate. No glue and no screws. The test piece has been printed and tried, and it works. If you change the printer, the plastic or the settings, print it again before a whole plate.

- **Files:** the test piece is `cad/revision/fiveway/f_compact/stl/left_test_piece.stl`, and the cap is `stl/nipboard_left_5way_cap.stl`. Right half: the same with `right`.
- **Orientation:** as exported. The test piece lies flat, the cap on its front face.
- **Starting settings for the A1 with 0.4 mm nozzle:** PETG, 0.16 mm layers, 4 walls, 100% infill, no supports. About 22 minutes for both, plus start-up.
- **Fit the switch:** solder the 6 wires to its legs, then push it into the cap from behind. The legs come out of the open sides.
- **Fit the cap:** lead three wires past each side of the wall and down through the hole. Tilt the cap about 10 degrees, top toward you, put its hook into the slot at the bottom of the wall, and swing the top back until both clips click over the wall.
- **Check:** both clips click without turning white, the switch doesn't rattle, the wires aren't pinched, and nothing moves when you push the stick hard in every direction.
- **To take it off:** lift both clips from behind and swing the cap forward. Do this slowly and not often, because the clips bend across the print layers.
- **If it fails:** the sizes are at the top of `cad/revision/fiveway/f_compact/build.py`. Don't print the plate yet.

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
2. If a tenting leg covers the 6 mm hole, take it off. Look into both holes, and move any wire out of the way.
3. Take a blunt plastic or wooden rod, 4 mm thick and at least 30 mm long. Hold it upright, because a leaning rod can press on a switch.
4. Push a few millimetres through the 5 mm hole, then through the 6 mm hole, in turns.
5. When the inner end of the plate stands above the case's edge, grip it there and lift.

The encoder's nut must be on, or the encoder stays behind.
