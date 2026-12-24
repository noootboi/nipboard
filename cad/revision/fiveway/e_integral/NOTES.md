# 5-way holder "e_integral"

The 17 degree wall is part of the plate (no joint, two gussets, 45 degree chamfer behind the root except over the wire hole). A cap holds the switch against it, hooked at the bottom and screwed at the top; the stick's angle and aim are unchanged.

**Switch:** made for the owner's: body 10 x 10.5 x 2.35, legs 1.5 out each side, 5.3 boss, 6.38 stalk. The 10.5 runs up the wall with the legs at the sides, as the owner confirmed.

**Parts per half:** plate (changed), **`cap_235` (the main cap, `parts/cap.brep`)**, 2 x M2 x 8 countersunk screws, 2 x M2 nuts (3.85 to 4.0 across flats).
`cap_250` is **only for the 10 x 10 x 2.5 CAD block**. Do not print it for the real switch.

**Print (PETG, 0.4 nozzle, 4 walls, no supports)**
- First print `stl/*_test_piece.stl` (the plate cut round the holder) and one cap.
- Plate and test piece: 0.16 layers, underside on the bed. Small bridges only (mortise, windows, nut pockets).
- Cap: 0.1 layers, first layer 0.2, front face on the bed, hook up.

**Assembly**
1. Solder 6 wires to the leg tips, about 20 mm longer than the straight run, so the switch can be lifted out later. Feed 3 through each wall window, then down the plate's wire hole.
2. Push the switch into the cap (past the crush ribs). Legs go out of the open sides.
3. Press the nuts into the pockets on the back of the wall (they open downwards, so check they stay).
4. Hold the cap 0.5 to 0.7 mm high up the slope (0.3 is too little for the hook), lay it on the wall (hook into the slot, keys into the grooves), slide it down **while pressing its bottom edge hard against the wall**. Then pull at the bottom edge to check the hook caught; you cannot see it.
5. Fit the 2 screws, snug. Thread the wire ends into J5 as the board is laid on the plate. (A wire can still be replaced later: the front holes are reached leaning back 33 to 60 degrees.) Solder, fit the plate as before.

**Changes**
- Plate: three clip slots and the recess filled (not past the plate's edge); wall 4.0 x 17.4, 17.5 up the slope; gussets 1.7; hook slot, 2 wire windows, 2 nut pockets, 2.4 screw holes, 2 keys, 4 slots for back pegs (in case the switch has them). Wire hole kept (wall root covers its front 1 mm).
- Board, case: no change.

**Fit (model)**
- Measured switch at -0.1 / nominal / +0.1 (`check_measured.py`): goes in; play sideways 0.12 / 0.07 / 0.01, up-down 0.09 / 0.05 / 0.01, front 0, back 0.05. Legs, boss, stalk (6 degrees and pressed) clear.
- "TIGHT" at nominal and +0.1 is the four 0.2 crush nibs under the lips (0.11 and 0.21 of squeeze). They are meant to crush. If they do not, the cap stands that much off the wall.
- `check_holder.py` reports one FAIL with the main cap: it overlaps the thicker CAD block. With `cap_250` it passes (up/down play there is 0.50, the pocket being sized for 10.5).
- Plate and case share no volume. Keycap (col 4 bottom) to wall and gusset 1.06, 0.90 pressed.

**Strength, 20 N at the stick tip.** Finite elements on the frozen files of 24 December, with the same method for all five designs and the present holder. Computer model only: stress +/-20 %, movement less exact. PETG limits: 45 MPa along the layers, 25 across.

| | This holder | Present holder |
| --- | --- | --- |
| Lowest safety factor | 1.65, pushed up | 0.31, sideways |
| Highest stress along / across the layers | 13.9 / 15.1 MPa, at the cap's hook | 96 / 80 MPa |
| Wall root and plate, along / across | 12.2 / 13.8 MPa | 35 / 15 MPa |
| Tip moves sideways / up | 0.18 / 0.25 mm | 1.91 / 1.35 mm |
| Safety factor at a 40 N knock | 0.89: a hard knock sideways could break it | 0.08 |

If the small gaps stay open as drawn, the safety factor is 1.39. The hook's notch has no radius, so its true corner stress is higher. A broken hook costs a 0.5 cm3 cap, not the plate.

**Weak points**
- A broken wall or stripped pocket means reprinting the whole plate.
- The 2.3 plate round the root flexes more than the wall.
- Holder top is about 2.2 mm higher than the present bezel's.
- The hook may have 0.2 free travel before it holds against pull-off.
- Not printed or tried on the real switch.

**Test print must show:** nuts stay in; M2 screws drop through the wall holes (clear strings in the nut pockets); switch goes into the cap by hand; hook catches; wires pass the windows; stick tilts and clicks.
