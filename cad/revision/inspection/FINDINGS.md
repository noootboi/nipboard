# Inspection of the 3D model, revision 5

24 December 2026. This covers everything except the 5-way holder and the plate around it. Eight inspectors looked for problems. Five others then measured the "should fix" findings again with their own scripts, and tried to prove them wrong.

**Everything here was measured in the model. Nothing has been printed or tried on real parts.** The inspection changed no model, STL or document.

**Status, 25 December 2026:** F1 to F4 are in case revision 6. F5 and F6 are in the revision 7 models, together with a 4.5 mm TrackPoint hole in the plate, the way out that F6 names. F7 to F10 are in the docs.

## Result

- No "must fix" is left. The one there was (the print guide named cases without room for the encoder's legs) is already corrected in the docs.
- **Six model changes hold up:** four to the case, one to the plate and one to the TrackPoint extension.
- **Four build steps hold up.** They change only the docs.
- Three findings needed no model change, and two proposed fixes were wrong. The corrected ones are below.

| ID | What | Kind | Versions |
| --- | --- | --- | --- |
| [F1](#f1-fill-the-two-recesses-under-the-case) | Fill the two recesses under the case | Case | All |
| [F2](#f2-two-push-holes-for-the-plate) | Two push holes for the plate | Case | All |
| [F3](#f3-channel-for-the-battery-leads) | Channel for the battery leads | Case | All |
| [F4](#f4-post-under-the-inner-thumb-key) | Post under the inner thumb key | Case | Hand-wired only |
| [F5](#f5-encoder-hole-74-mm) | Encoder hole 7.0 to 7.4 mm | Plate | All |
| [F6](#f6-thicker-trackpoint-shaft) | TrackPoint shaft 2.4 to 3.0 mm | Other part | All |
| [F7](#build-steps-that-hold-up) | Film ribbon under the battery | Build step | All |
| [F8](#build-steps-that-hold-up) | Longer wires between case and plate | Build step | All |
| [F9](#build-steps-that-hold-up) | Insulate the top of the battery | Build step | Hand-wired and bezel |
| [F10](#build-steps-that-hold-up) | Try one thumb keycap on a real switch | Build step | All |

Coordinates are the left half's, in model axes and mm. Every fix applies to both halves.

**In the right-half files too, change `Body001` (for F5, `Body`) with the numbers exactly as they stand here.** `CaseRight` and `PlateRight` are live mirrors of them and follow. On a loose right-half shape, make the whole tool with these numbers and then mirror it in x. Changing only the sign of a corner turns the box the wrong way.

## Case fixes

Apply them in this order: F1, F4, F3, F2. F1 has to come before F2: otherwise its second box closes the bottom 1.1 mm of hole C again.

### F1. Fill the two recesses under the case

**Undone on 28 December 2026: they are the cutouts for the tenting legs. Don't fill them.** Case revision 7 has them back.

From CASE-3. True on all six cases.

- **Measured:** two recesses of 62 x 21 mm, 1 mm deep (z -12.5 to -11.5), turned 5°. Each also has a slit 0.004 mm wide at one end.
- **Fix:** add two boxes of 68.21 x 21.20 x 1.10, z -12.5 to -11.4, turned +5° about z at that corner (in FreeCAD, the Placement's position is the corner), not about the origin or the middle of the box. They overlap the walls and ceiling by 0.1 and close the slits.
  - Box 1: corner (54.913, -17.252, -12.5)
  - Box 2: corner (51.711, 19.351, -12.5)
- **Afterwards:** +2604.1 mm³. The floor under the battery stays 1.5 mm at its thinnest. Under the encoder's wells it goes from 1 to 2 mm. Nothing goes below z -12.5.
- **Supports:** the only flat overhangs left on the underside are the 1 mm rings in the two TrackPoint screw counterbores. They should print without supports, but this hasn't been sliced.
- **Also update:** both places in `PRINTING.md` that mention supports: the starting settings for the case, and the support plastic in the power switch's slot.

### F2. Two push holes for the plate

From ASSEMBLY-2, CASE-1 and CONTROLLER-3. True for the hand-wired and PCB versions. The bezel version has a pry notch, but the same holes fit it too.

**The first proposal was wrong.** On the PCB version, a rod at (106.5, -30) hits a switch leg on the right half, and one at (128, 30) hits the controller's solder tails on both halves. The controller report's place, (118.5, 23.6), is clear in all six cases, but it is 60 mm from the middle of the friction, and the cable from J3 probably runs there.

- **Fix:** two holes straight through the floor, z -13.5 to -9.0.

| Hole | Centre | Diameter | Nearest part, PCB version | Nearest part, hand-wired and bezel |
| --- | --- | --- | --- | --- |
| B | (70, 16.5) | 5 mm | 1.36 left, 1.45 right | 0.32 |
| C | (91.5, 30.5) | 6 mm | 1.43 | 0.20 |

- **Room:** the distances are from a rod as wide as the hole. The small ones are to the bottom of a switch in the plate, beside the rod and not above it. A 4 mm rod has 0.5 (B) or 1 mm (C) more.
- **What the rod presses on:** in the hand-wired and bezel versions, solid plate. In the PCB version, bare board with solid plate straight above it. There are no solder pads there, only tracks and vias under the solder mask.
- **The plate won't come up level.** The battery takes up the outer side, so no hole can go there. The inner end rises first. A 6 mm lift there is a tilt of about 2.3°, which squeezes the plate by about 0.09 mm. Whether it jams depends on the print.
- **Force:** very roughly 20 to 30 N, and anywhere from 0 to 60, because the tightness of the fit is a guess.
- **Build step:** pull the TrackPoint cap off first, because the plate meets it after 3.5 mm. Push a few mm at B, then at C, in turns, with a blunt plastic or wooden rod 4 mm thick and at least 30 mm long. When the inner end stands above the rim, grip it and lift. Hold the rod upright: in the hand-wired and bezel versions its tip reaches a switch from about 3° (B) or 5° (C) of lean, and in the PCB version it reaches a socket at about 12° or 20°. In the bezel version, take the bezel off first. The encoder's nut must be on, and F8's longer wires are needed.
- **All versions:** keep wires and cables away from both spots, and look into the hole before you push. In the PCB version the loose battery lead can lie over B.

### F3. Channel for the battery leads

From BATTERY-2. True in part, on all six cases.

- **Measured:** the gap between the battery's end and the rib is 1.0 mm, or 0 to 2.0 as the cell slides. Leads are about 1.0 to 1.7 mm thick, so they fit only if they leave right at the notch.
- **The first proposal was wrong.** Cutting back the whole end would let some cells slide 3 mm towards their leads instead of 1.
- **Fix:** cut one box out of the end rib, 2.708 x 38.5 x 5.0, corner (54.551, 7.297, -8.5), turned +5.5359° about z at that corner, as in F1. It starts inside the pocket so that no thin skin is left.
- **What it makes:** a channel 2 mm deep and 4.5 mm high, running to the existing notch. A 2.0 mm wall stays behind it. A ledge below and the full rib at the front corner still stop the cell in the same place. One exception: a cell with a protection board only about 30 mm wide at the top could still slide 3 mm. Turning the cell over cures that.
- **Limits:** leads up to 1.7 mm thick fit. Leads that leave within 7 mm of the front corner don't reach the channel: turn that cell over.
- **Removed:** 345.0 mm³. No part is in the cut.
- **Build step:** push the battery away from the leads, then press the leads into the channel. A cell can't be mirrored, so in one of the two halves it usually has to be turned over.
- **Also update:** the "Lead exit side" row in `PRINTING.md`. It describes only half of the notch.

### F4. Post under the inner thumb key

From PLATE-1 and CASE-2, which disagreed about the PCB version.

| Version | Sag at the inner thumb key, 2 N / 10 N, if friction doesn't hold the edge | Post |
| --- | --- | --- |
| Hand-wired | 0.59 / 2.95 mm | **Needed** |
| PCB | 0.26 / 0.56 mm | Not needed: the board stiffens it, and nothing is close below |
| Bezel | 0.006 / 0.028 mm | Not needed: its ledge already carries the corner |

If friction does hold the edge, the inner thumb key sags 0.03 mm or less in all three versions. These figures come from a simple plate calculation, and the PCB ones are approximate.

- **Fix, hand-wired cases only:** one post joined to the floor and the wall, z -9.6 to -0.2. Outline (x, y), in order:
  (110, -32.02) (107.43, -34.44) (107.06, -34.73) (106.76, -34.88) (106.31, -35) (105.71, -35) (105.45, -34.95) (105.02, -34.76) (102, -33.01) (102, -31) (103.86, -31) (104.16, -31.46) (104.6, -31.84) (105.09, -32.06) (105.67, -32.15) (106.25, -32.06) (106.74, -31.84) (107.18, -31.46) (107.48, -31) (110, -31)
- **Why z -0.2:** the post ends one print layer under the plate, so the plate still seats on its other pads and can't rock on this one.
- **Room:** the notch in the outline is for the switch's plastic leg, which is 1.18 mm away on the right half. No other part is closer at that height. The switch's body is 0.3 mm above the post.
- **Result:** 0.20 / 0.31 mm instead of 0.59 / 2.95. It adds 149.2 mm³ and should print without supports (not sliced).
- **Hand-wired version:** wires and diodes aren't in the model, so keep them away from the post.

### All case fixes together

Each fix was tried alone, and then all of them together on a scratch copy of each case:

| Cases | Volume before | Volume after |
| --- | --- | --- |
| Hand-wired, left and right (F1 to F4) | 47110.7 | 49375.3 |
| PCB, left and right (F1 to F3) | 47341.1 | 49456.4 |
| Bezel, left and right (F1 to F3) | 48336.3 | 50451.7 |

Volume change of each step, to spot a slip at once: F1 +2604.1, F4 +149.2, F3 -345.0, hole B -58.9, hole C -84.8.

All six are valid, one solid, watertight as a mesh, and the same size outside. The battery, plug pair, encoder and TrackPoint module overlap none of them.

**Still to do on the new files:** for the PCB pair, remake `space_below.json` first, then run `check_fit.py`, `check_case.py` and `check_3d.py`. Run `check_stl.py` on all six STLs. The plate and the board don't change.

**Also update for all case fixes:** the case STLs, `REVISION.md`, the file names in `README.md` and `PRINTING.md`, and the pictures.

## Fixes to other parts

### F5. Encoder hole, 7.4 mm

From BEZEL-1 and PLATE-2. True for all plates. **Plate, so it waits for the choice of holder.**

- **Measured:** 7.00 mm. An EC11's M7 thread measures 6.84 to 6.98, and printed holes come out 0.1 to 0.3 mm small.
- **7.3 or 7.4:** with 0.3 mm of shrink, 7.3 leaves 0.02 mm and 7.4 leaves 0.12. So 7.4.
- **Fix:** hole radius 3.5 to 3.7, z 0 to 2.3, at (111.885, -5.618), or (113.99, -7.197) in the bezel version's plate.
- **Bezel:** its own opening doesn't change.
- **Washer and nut:** a 12 mm washer still rests on solid plate all the way round. Nothing is closer to it than 2.85 mm, apart from the bezel version's knob at 0.44.
- **Bezel version:** the encoder can now sit up to 0.23 mm off centre, so the gap between knob and bezel can drop from 0.60 to 0.37.
- **Check on your part:** an EC11 with a 5 mm bushing leaves only 2.7 mm of thread above the plate, and a washer with a thick nut needs all of it. A 7 mm bushing leaves 4.7.
- **Also update:** the plate STLs, and "7 mm hole" in two places in the README.

### F6. Thicker TrackPoint shaft

From TRACKPOINT-1. True. **Other part:** one printed part, the same for all versions and both halves.

- **Measured:** the shaft is 2.4 mm thick with a sharp corner at its root. By hand calculation, a sideways push of about 2 to 3.5 N on the cap could snap it along a print layer.
- **Fix:** shaft radius 1.2 to 1.5 (`TPExt_Shaft`), z -0.6 to 5.8, and a 0.6 mm fillet at the root (z -0.6). Axis (87.481, 12.793). The sleeve, bore, pin and length stay.
- **Gain:** about twice as strong. The square pin at the top is then just as weak as the shaft's root, so a thicker shaft wouldn't help.
- **Room in the plate's 4 mm hole:** 0.50 mm at rest, 0.28 when it tilts straight, and 0.18 when it tilts towards a corner of the square sleeve. With every kind of play added up it is 0.03 to 0.05, so a hole that prints small could touch the shaft. A 3.2 mm shaft would touch in the model.
- **Other parts, tilted:** board 0.82 mm, sockets 1.39, switches 1.22. Pressed keycaps have slightly more room than now.
- **Right half against its board,** which the first pass had missed: the module is 0.95 mm from the modelled sockets. With the thickest board and the largest parts, at least 0.73 is left. No problem.
- **When:** it isn't a case change, so it isn't in the next batch. If the shaft touches the plate, the way out is a 4.5 mm hole in the plate, so decide that together with F5.
- **Also update:** the extension's STL, the README ("2.4 mm shaft", "0.8 mm clearance") and `PRINTING.md`: print it with 100 % infill instead of 30 %, and push the cap in all eight directions to see that the shaft doesn't touch the plate.

## Build steps that hold up

**F7. Film ribbon under the battery** (BATTERY-1, all versions). A finger can't get under the cell, but nothing holds it in, so the case needs no scoop. Lay a strip of plastic film under it, lengthwise: about 10 x 100 mm and at most 0.1 mm thick. Bring an end up at each end of the battery and fold it flat on the rib there, never on top of the battery. At the lead end, press the leads into the channel first, then fold the film over them. To take the battery out, unplug it and pull both ends. Don't pry. For the PCB version, battery, film and tape together may measure 7.7 mm at most.

**F8. Longer wires between case and plate** (BATTERY-3, all versions). About 80 mm.
- PCB version: the lead to J6. Solder it with the battery unplugged, and hold it beside J6 with a dab of hot glue, at most 2 mm high. Fold the slack on the floor at x 57 to 90, y 43 to 50.
- Hand-wired and bezel versions: the wires to the battery, power switch and reset button.
- All versions: the TrackPoint cable (J4 on the board). The module is screwed to the case, so this cable ties the plate down too.

**F9. Insulate the battery in the hand-wired and bezel versions** (BATTERY-4). The switch pins end 1.4 mm above the cell, before any solder or wire. Clip and smooth the solder tails, and cover the cell with one layer of polyimide tape. The PCB version's build steps already say this.

**F10. Try one thumb keycap on a real switch** (KEYS-1). The model can't settle this: the cap's corners are 2.2 to 3.2 mm above the switch, depending on the shape of the real switch's top edge, and the key moves 3.2 mm. Before printing all four thumb caps:

1. Print one thumb cap the way you will print the final ones, and clean its underside.
2. Fix a switch so that it can't move. Without a cap, measure how far the stem goes down. Call it A.
3. Push the cap fully on, and measure how far its centre goes down. Call it B.
4. Hold it down, and slide a strip of printer paper between cap and switch at each corner.
5. Press near each corner and each edge. The switch must work every time without sticking.

- **Pass:** B is no more than 0.2 mm less than A, the paper goes in at all four corners, and step 5 is fine.
- **Fail at the corners:** file the inside of all four corners (more than 5.5 mm from the centre both ways) by A - B + 0.2 mm, at most 1.0 mm, and test again. Then make the same cut in the thumb cap files.
- **B is short, but the paper goes in:** the corners aren't the cause. Check that the cap is fully on and clean inside.

## Not true, or not needed

- **Thumb columns in the PCB version** (CASE-2): not needed, see F4. The same post with its top at z -1.4 would fit, as an extra.
- **Controller tied down by its encoder wires** (CONTROLLER-1): true, but `pcb/PLAN.md` and `WIRING.md` now describe the wire loop. No model change.
- **Display held at one end** (CONTROLLER-2): no model change. `PLAN.md` now lists the 1.1 mm spacer. `WIRING.md` doesn't mention it for the hand-wired version, and tape over the controller's USB shell isn't in either.
- **Display gap of 0.30 mm:** both numbers are right, but 0.30 is only a difference in height between two parts that aren't above each other (z 7.4 and 7.1). The nearest distance between the nice!view and the nice!nano is 0.505 mm in all six models. The README's 0.5 is right.
- **"The encoder model has no bushing"** (PLATE-2): it has one, 6.8 mm thick, up to z 7.
- **ASSEMBLY-1 and BEZEL-2** (docs name old cases): already corrected.

## Nice to have

These come from the first pass and were **not verified**, except BATTERY-6.

| ID | What | Kind |
| --- | --- | --- |
| ASSEMBLY-3 | The encoder's washer and nut are in `PLAN.md` now, but not in `WIRING.md`. Its cable slack is part of F8 | Docs |
| BATTERY-5 | Notch in the plug holder's walls, to grip the plug pair | Case |
| BATTERY-6 | `PRINTING.md` gives the battery notch as 2.0 x 5.2. It is 4.0 x 5.0 (verified) | Docs |
| BEZEL-3 | Open the bezel's cavities from 0.2 to 0.4 mm around the controller and display | Other part |
| BEZEL-4 | The lip round the display window is 0.35 mm thin at its edge | Other part |
| BEZEL-5, KEYS-4 | The printed knob also fits the other versions. A bought knob can be 17 mm at most | Docs |
| BEZEL-6 | Add the encoder's shaft length (15 mm) and flat to the measuring table | Docs |
| CASE-4 | Four hidden slits up to 0.06 mm wide inside the back wall | Case |
| CASE-5 | 0.3 mm chamfer on the plate's lower edge, to help it in. Only if the plate won't start: a plain friction fit is decided | Plate |
| CONTROLLER-2 | Name the 1.1 mm display spacer in `WIRING.md`, and put tape over the controller's USB shell | Docs |
| CONTROLLER-4 | Hand-wired: a drop of glue at the ends of the controller's sockets | Build step |
| CONTROLLER-5 | Clear cover over the display | Other part |
| KEYS-2 | The E and I caps are 0.30 mm from the case wall, others 0.44 or more | Case |
| KEYS-3 | A list of which keycaps to print | Docs |
| PLATE-3 | Display socket recess 2.75 x 12.9 instead of 2.60 x 12.65 | Plate |
| PLATE-4 | Print the plate in 0.10 mm layers, so that its levels come out exact | Docs |
| PLATE-5 | Small test piece for the switch clips and the encoder hole | Other part |
| TRACKPOINT-2 | Take the play out of the extension's sleeve with a drop of glue | Build step |
| TRACKPOINT-3 | The TrackPoint cap's radius is 4.0, not 4.25, in `stl/keycaps/README.md` | Docs |

## Noticed, not checked

- Bezel version: with a washer and the thickest nut, pushing the knob 1.0 mm would make it touch the nut.
- The sleeve of the TrackPoint extension, pushed fully home, sits 0.1 mm above the module's model and touches it when tilted. It does the same today.
- `PLAN.md` gives 0.35 mm as the smallest gap over the battery. With a board of 1.32 mm it is 0.23.
- The cables from J3, J4 and J6 aren't in the model.
- While the plate comes up at a tilt, the power switch's handle moves in its groove. `check_case.py` covers only straight up and down.
- The foot of the extension's square pin (z 5.8) has the same sharp corner that F6 rounds off at the shaft's root.

## Checked and found good

From the first pass, in the model only:

- All STLs are watertight and match their models. The right halves are exact mirrors of the left.
- The plate, board and parts go straight down into the case, and the nice!nano and nice!view come straight up.
- The USB-C opening clears a 12.35 x 6.5 mm plug, and the power switch and reset button have 0.45 mm or more.
- The battery and plug pair drop straight into their pockets.
- The switch cutouts, clip pockets and thin webs of the plate are sound. The keycaps clear each other, the plate, the display and the encoder over their whole travel.
- The eight cut TrackPoint keycaps match the TrackPoint's position.

## Only real parts can settle

- How tight the plate sits, whether the push holes lift it without jamming, and whether friction holds the thumb corner.
- The size of the printed holes for the encoder and the TrackPoint shaft.
- The thumb caps on a real switch (F10).
- The real battery: its size, the shape of its protection board, and which corner its leads leave from.
- The strength of the printed TrackPoint extension.

## Overseer's verdict

**Go with corrections, which are included above.** From this text alone, the overseer rebuilt F1 to F4 and got exactly the combined trial in all six cases. Holes B and C keep at least 4.2 and 13.4 mm of solid floor around them, the wall behind the battery channel is 2.0 mm, and the closed floor is nowhere thinner than 1.5 mm. The fixes don't get in each other's way, as long as F1 comes before F2. F5 waits for the choice of holder, and F6 isn't part of the case batch.

All of this was measured in the model. The grip of the plate, the push holes and the printed sizes can only be judged on real parts.
