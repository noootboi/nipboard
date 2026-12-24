# b_onepiece: one solid block for the 5-way switch

One block with the pocket inside it; the switch slides in from the top and a plug, screwed from the front, closes it.
Four screws hold the block flat on the plate. Nothing flexes.

**Made for the owner's measured switch** (body 10 wide x 10.5 tall x 2.35 thick, legs 1.5 out each side, 5.3 boss, 6.38 stalk, +/-0.1), not the CAD block. The 10.5 runs up the wall with the legs at the sides, as the owner confirmed. Boss height, stalk datum and back pegs are unknown.
**Parts, per half:** block; ONE plug (`plug` for a 10.5 tall switch, `plug_104` 10.4, `plug_106` 10.6: print all three, use the lowest-reaching one that still lets the screw through). No shim.
**Screws:** 2 x M2x6 (back of the plate), 3 x M2x5 (2 front feet, 1 plug), pan heads up to 4.0 x 1.6, cutting their own thread. **Measure every screw, and file any that is over 5.0 or 6.0 mm:** M2 screws can be 0.24 mm too long, and only about 0.1 mm is left under the tips. The front one at (74.39, -6.82) sits above two bare J4 pads. Tape under the plate there is cheap insurance.
**Plate:** four 1.6 mm BLIND holes, 2.0 deep from the block side, leaving a 0.3 floor (the front screws are over bare J4 pads). Left half, model x, y: (59.36, -2.24), (55.94, -14.58), (74.39, -6.82), (71.18, -18.39); right half mirrored in x. **Board:** no change.

**Printing** (PETG, 0.12 to 0.16 mm layers, 4 walls, 100 % infill, no supports, elephant-foot compensation on)
- Block: standing, flat underside down. The only long bridge is the roof of the wire space (about 8 mm, held at both ends).
- Plug: upside down, on its top face; use a brim. Plate: as before.

**Assembly**
1. Solder thin wires to the six terminal tips (each side has room for 1.0 mm, so lay its three wires flat side by side, not in a bundle), leaving about 20 mm spare (it loops in the wire space), so the block can be held up to thread J5 and the switch lifted out later. Lead them down the side grooves and out under the block.
2. Slide the switch down to the floor (back pegs, if any, run in the two back grooves).
3. Slide the plug down, put the M2x5 through it, and press the plug onto the switch while tightening.
4. Wires through the plate's wire hole, block on the plate, four screws from above. Solder J5 under the board.

**Fit** (model, measured switch). Front to back: 0.03 free at nominal, 0.13 at -0.1, ribs pressed up to 0.09 at +0.1 (needs a firm push). Sides: 0 at nominal, 0.05 free at -0.1, pressed 0.05 at +0.1. The plug can move 0.1 in its screw hole. The front window (6.4) overlaps the switch face 1.8 each side. The CAD block (2.5 thick) no longer fits, so check_holder.py fails on the block/switch overlap.

**Strength, 20 N at the stick tip.** Finite elements on the frozen files of 24 December, with the same method for all five designs and the present holder. Computer model only: stress +/-20 %, movement less exact. PETG limits: 45 MPa along the layers, 25 across.

| | This holder | Present holder |
| --- | --- | --- |
| Lowest safety factor | 2.61, pushed up | 0.31, sideways |
| Highest stress along / across the layers | 11.0 / 9.6 MPa, at the plug and its screw | 96 / 80 MPa |
| Plate round the mounting, along / across | 7.4 / 6.0 MPa | 35 / 15 MPa |
| Tip moves sideways / up | 0.13 / 0.14 mm | 1.91 / 1.35 mm |
| Safety factor at a 40 N knock | 1.40 | 0.08 |

If the small gaps stay open as drawn, the safety factor is 1.25.

**Weak points**
- Each plate thread is only 1.8 mm of plastic: snug, not tight; it wears if removed often. The tips end 0.2 above the hole floor.
- Gap to the case rim 0.40 at the back corners; 0.63 to the nearest keycap.
- The block is 17.6 wide and reaches 2.1 mm higher than the present top; the stick shows 4.8 mm in front of it (more if the 6.38 is from the top of the boss).
- The plate's old 5-way slots are no longer used.
- Still open: the boss height, and whether there are pegs on the back.

**A test print must show:** screws bite without splitting the plate; the switch slides in with its wires; the wire-space roof prints cleanly; the stick clears the window in all five moves; the block sits flat.
