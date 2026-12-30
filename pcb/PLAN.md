# PCB plan

One circuit board that replaces the hand wiring in both halves. Use it one way up for the left half, and turn it over for the right. The pins and connections are those in [`WIRING.md`](../WIRING.md), so the firmware doesn't change.

**Status:** revision 5, drawn, routed and checked on the computer. It differs from revision 4 only in J1, the three holes for the middle pads' wires, and the tracks round it. Nothing has been ordered, and nothing has been tried on real parts. Read [Not checked on real parts](#not-checked-on-real-parts) before ordering.

Order **two boards, 1.2 mm thick**, two layers. The thickness matters: with 1.6 mm the hot-swap sockets would touch the battery.

## How one board makes both halves

- **Left half:** the face marked "LEFT HALF underside" (B.Cu) points down. **Right half:** the face marked "RIGHT HALF underside" (F.Cu) points down.
- **All soldered parts go underneath**, so every socket, diode, resistor and connector has pads on both faces. The unused pads on top stay empty.
- **Switches, diodes and the two connectors need no jumpers.** Each face has its own pads, already in the right order.
- **The nice!nano and nice!view plug in from above and are not mirrored**, so turning the board over swaps their pins. Solder jumpers put that right.

### Which jumpers to close

| Half | Close | Leave open |
| --- | --- | --- |
| Left | All 26 marked JL: every jumper on the underside | Every jumper on top |
| Right | All 26 marked JR: every jumper on the underside | Every jumper on top |

The rule is the same for both: **close every jumper on the side with the sockets, and none on the other side.** They are beside the nice!nano's pins (22) and the display's pins (4). The reference numbers aren't printed on the board.

- **Never close both faces.** That joins VCC to GND.
- **Only the wrong face closed:** VCC, RAW and RST don't reach GND, but RAW (the battery's voltage, or on some clones perhaps USB's 5 V) reaches the display's SDA pin and could damage the display. Check the jumpers before plugging anything in.
- Ground comes from one nice!nano pin, the third from the USB end. The other two GND pins are left unconnected, which is what keeps the wrong face from shorting the supply.

## Building a half

1. Pick the side, and mark the top face so you can't mix them up.
2. On the underside, solder the diodes (band on the side with the printed bar), the 20 sockets, J3, J4, the power switch S1 and the reset button S2 and, if the TrackPoint module has no pull-ups, R1 and R2. S1 and S2 go at the board's edges, with the handle and the plunger pointing out over the edge.
3. Close the 26 jumpers on the underside. One of them takes the battery, through the power switch, to RAW.
4. First test the controller by itself with a multimeter. RAW and B+ must be connected. With USB plugged in and no battery, RAW must not read 5 V. If either is wrong, stop: this board's battery wiring doesn't suit that controller. Then, before fitting it, test the board: VCC to GND, RAW to GND and RST to GND must all be open, and so must RAW to every display pin, RAW to RST and RAW to pin 008 (D0, column 0). The battery's copper runs close to the solder jumpers of those last two. The display's VCC pin must not reach GND either. Don't skip this: on the wrong face, nothing shorts the supply, but the nice!nano's ground lands on the wrong nets and RAW reaches the display.
5. Put the nice!nano and nice!view sockets through the plate, lay the board against the plate, and solder the socket tails from below. **Fit the encoder after that, from below:** its legs are wider than the opening in the board, so the board can't go on over it. Fasten it to the plate with its washer and nut, or it stays behind when you lift the plate. When you fit the nice!view, put the 1.1 mm spacer under its header.
6. Solder the wires for the middle pads (J1; leave a loop of 10 to 15 mm folded flat under the nice!nano, so that it can still be lifted out) and the 5-way switch (J5), and the battery lead to J6: red to +, black to −. Go by the names printed on the side you are working on. The battery lead keeps its JST PH plug pair, so the battery can still be unplugged; check the battery's polarity, which isn't the same from every seller.
7. Push in the switches while holding the sockets from behind. **The inner thumb switch goes in turned round by 180°.**
8. Cover the battery with insulating tape before closing the case. Then follow [Fitting the battery](../PRINTING.md#fitting-the-battery): the leads need slack, or the plate can't come out again.

## Connectors

Both are 5-pin JST SH, 1.0 mm pitch: **SM05B-SRSS-TB** on the board, SHR-05V-S on the cable. PH (2.0 mm) and GH (1.25 mm) were tried first, but leave no room between the sockets to push a plug in. The pins are tiny, so buy ready-made cables. The owner agreed to JST SH on 17 December 2026.

| Pin | J3, encoder (under the nice!nano) | J4, TrackPoint (beside the 5-way switch) |
| --- | --- | --- |
| 1 | A | DATA |
| 2 | C (ground) | VCC |
| 3 | B | CLK |
| 4 | PUSH | RESET |
| 5 | Push ground | GND |

The order is the same on both halves. Both plugs are the same, so the pins are arranged so that swapping them can't join VCC to GND. Label the cables anyway.

## Where it goes

The board lies flat against the underside of the plate. Heights are in the CAD model's axes, where 0 is the underside of the plate.

| Height (mm) | What is there |
| --- | --- |
| 0 to −1.2 | **The board** (down to −1.32 if it comes out 10 % thicker, which the maker allows) |
| −1.4 | Top of the case's three left ledges and of the supports by S1 and S2, which the board can rest on |
| −3.05 | Bottom of the hot-swap sockets (1.85 ± 0.1 mm, from Kailh's drawing) |
| −3.5 | Top of the battery, under columns 0 to 3 |
| −4.15 | Bottom of J3 and J4 |

That leaves about 0.45 mm between the sockets and the battery, or 0.35 mm at the limits of Kailh's tolerance. A swollen battery or thick tape would use it up.

- **Outline:** 146.4 × 96.0 mm, 19 straight lines joined by 19 true arcs. The corners are listed in `scripts/outline.py`.
- **Gap to the case:** 0.53 mm at the walls the plate slides in, and 0.7 mm or more at the ledges that hold the plate up. The usual errors add up to 0.525 and 0.625 mm: 0.2 for cutting the board, 0.2 for the print, 0.125 for the board in the plate, and 0.1 for a ledge's place. If every error is at its worst at once and the switches also sit loose in the plate, the board could just touch a ledge.
- **EC11 cutout:** a 13.2 mm square with round corners, 0.6 mm clear of the encoder's body.
- **Other openings:** a 7 mm hole for the TrackPoint stem and three for the 5-way base's clips, with room for the clips to bend. The plate has no screw holes, so neither does the board.

## Positions, left half

Centres in millimetres, seen from above, y towards the back. Angles are anticlockwise.

| Column | Row 0 (top) | Row 1 (home) | Row 2 (bottom) | Angle |
| --- | --- | --- | --- | --- |
| 0 (outer) | -3.31, 37.85 | -1.66, 18.93 | 0.00, 0.00 | 5° |
| 1 (Q A Z) | 15.62, 39.51 | 17.27, 20.58 | 18.93, 1.66 | 5° |
| 2 (W S X) | 41.14, 49.70 | 39.81, 30.75 | 38.49, 11.80 | -4° |
| 3 (E D C) | 64.67, 55.07 | 61.70, 36.30 | 58.73, 17.53 | -9° |
| 4 (R F V) | 84.64, 42.70 | 80.36, 24.19 | 76.09, 5.67 | -13° |
| 5 (T G B) | 103.15, 38.42 | 98.87, 19.91 | 94.60, 1.40 | -13° |

| Part | Position | Angle |
| --- | --- | --- |
| Outer thumb (D16) | 86.91, -16.54 | -14° |
| Inner thumb (D10) | 103.96, -23.18 | -30.35° |
| nice!nano, D9 and D10 (front end) | 108.57, 13.67 and 123.41, 10.20 | −13.2° |
| nice!nano, D1 and RAW (USB end) | 114.94, 40.88 and 129.78, 37.41 | |
| nice!view header, first and last pin | 109.51, 6.54 and 119.41, 4.23 | −13.2° |

**Right half:** the mirror image, so x and the angle change sign. The two CAD models agree within 0.01 mm.

The model counts rows from the bottom and the wiring counts from the top. The position files use the wiring's numbers (`net_row`).

## Parts for one half

| Part | Quantity | Choice |
| --- | --- | --- |
| Hot-swap sockets | 20 | Kailh CPG135001S30 (Choc), for Choc V2 switches |
| Diodes | 23 | 1N4148W, SOD-123 |
| Connectors | 2 | JST SM05B-SRSS-TB |
| Power switch | 1 | C&K PCM12SMTR, right-angle slide switch, 0.3 A. DigiKey lists it as obsolete (December 2026), so look for old stock, or for a copy with the same pads and handle, and check its drawing first |
| Reset button | 1 | Panasonic EVQ-P7C01P, side-push (LCSC C388883) |
| Pull-ups | 0 or 2 | 4.7 kΩ, 0805, only if the TrackPoint module has none |
| nice!nano sockets | 2 | 12-pin [Mill-Max 315-43-112-41-003000](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/315-43-112-41-003000/4455232), 2.41 mm tails. DigiKey lists it as discontinued, so find a supplier or substitute first. |
| nice!view socket | 1 | 5-pin, in the plate's slot, 5 mm tall |
| nice!view spacer | 1 | 1.1 mm thick, under the display's header, which sits that much proud of a 5 mm socket. A taller socket works too |

The power switch (S1) and reset button (S2) are on the board, on its underside at the edge, worked through the case wall. The power switch is on the inner side, where the wall is 2 mm thin: its handle sits in a slot with a recess outside it. The reset button is on the back wall, pressed with a pin through a 1.6 mm hole. The case has a support under the board beside each: two posts for the power switch, as the encoder comes up 2 mm behind it, and a block behind the reset button that takes the push of the pin. The battery's lead is soldered to J6; a JST PH socket on the board has no room underneath.

**The case for this board is `stl/nipboard_left_case_for_pcb.stl` (revision 8), and the same with `right`.** Revision 4 fits the board too, but its floor has no room for the encoder's legs. In older cases three small ledges on the left stand where the board now has its straight edge, so the board doesn't fit them. From revision 4 on, those ledges end under the board, so the board rests on them and backs the plate. The plate is a friction fit, held by the print's tolerance and layer lines. Measure the battery before printing: the pocket is for a 755060 cell, with no room for swelling. The models are `cad/nipboard_left_pcb.FCStd` and `cad/nipboard_right_pcb.FCStd`. `cad/scripts/revise_encoder_wells.py`, `revise_case_rev6.py`, `revise_plate_rev7.py`, `restore_leg_cutouts.py` and `revise_rev8.py` made them from revision 4. The plate for it is `stl/nipboard_left_plate_for_pcb.stl`: the others have a smaller encoder hole, and the encoder can't be screwed into that with the board on. The handle ends about level with the bottom of its recess, so move it with a fingernail or a pen tip.

## Checks

Run these after any change. All of them passed on 23 December 2026, on the revision 4 board with the revision 4 case. `check_fit.py`, `check_case.py` and `check_3d.py` passed again on 24 December with the revision 6 case, and on 26 December with plate revision 7 in it. All of them passed on 28 December, on the revision 5 board with plate and case revision 8. Two project rules are in `board/nipboard.kicad_dru`: the ground pads of J3 and J4 may join the ground pour with one spoke instead of two, and the pours stay 0.35 mm from the edge.

| Script in `scripts/` | What it proves |
| --- | --- |
| `check_netlist.py` | KiCad's ERC and DRC find nothing, nothing is unconnected, and the board matches the schematic. |
| `check_sides.py` | Built as a left half and as a right half, every pin of every part reaches the right nice!nano pin for the firmware. It follows the copper itself, not the net names, and tries the jumpers open, on the wrong face and on both faces. |
| `check_sides.py --self-test` | Breaks copies of the board on purpose and confirms that the check notices. |
| `check_fit.py` | Every hole, pad and part fits both cases: walls, encoder, stem, clips, battery and the parts below. |
| `check_outline.py` | The edge is the one in `outline.py`, smooth, has no thin strips, and clears the walls and ledges of both halves with the usual errors added up. `--self-test` plants nine faults in copies. |
| `check_case.py` | The board, at its thickest, and all its parts go straight down into both cases without touching. |
| `check_power.py` | The narrowest copper and the resistance from the battery to the controller, the vias that join the ground pours and carry each half's ground, the room round the aerial, and the gap from battery vias to other nets' solder pads. |
| `check_order.py` | The order files are the board: it draws all nine Gerber files again, labels and paste included, and compares every hole. |
| `check_3d.py` | A 3D model of the bare board doesn't cut into anything in either CAD half. |
| `add_sockets.py` | Puts a simple model of the 20 hot-swap sockets into a copy of a CAD half, and checks that none touches anything. The revision 4 models already hold the board, its copper and the sockets, and `cad/` has them with the revision 5 board. |

## Not checked on real parts

- **Any of it.** No board, socket or connector has been held in a hand.
- **Socket barrels:** they are 1.20 mm tall, the same as the board, so they end level with its top. Kailh's drawing recommends a 1.6 mm board. Check one socket and switch in a 1.2 mm board first.
- **Trimmed pads:** the pad for contact 1 loses a corner to the mirrored hole on all 20 keys, and one pad is 0.65 mm narrower on column 0. They should solder well, but the joints are smaller than Kailh recommends.
- **What holds the board up:** the sockets grip the switch pins, and the nice!nano's sockets are soldered through the plate. There are no screws: the plate's screw holes were removed on 21 December 2026.
- **J3 and J4:** their 2.95 mm height, the plug's length (there is 4 mm free in front of each) and which end is pin 1 weren't confirmed from JST's drawing. The pads follow KiCad's footprint. Check each cable wire against the printed names.
- **Antenna:** poured ground is kept 4 mm away from the nice!nano's aerial on every side, but 68 mm of thin track and 6 vias for the last pins run under it, and since revision 5 also J1 and its three wires, because the slot is there. Bluetooth range is untested.
- **Power tracks:** 0.5 mm wide where there is room, and 0.25 mm in the narrowest places. From the battery lead to the controller that is 0.20 ohm on the left half and 0.22 on the right, so about 65 mV is lost at 0.3 A, the power switch's limit.
- **nice!view and clone boards:** pin order is for genuine ones. Check yours.
- **The battery goes into RAW,** which is the same as B+ on a genuine nice!nano, [says its maker](https://nicekeyboards.com/docs/nice-nano/getting-started/). Clones can differ, so do both tests in step 4 of the build.
- **Charging a 3000 mAh battery:** the genuine nice!nano's maker [recommends 2000 mAh at most](https://nicekeyboards.com/docs/nice-nano/), but this build uses a clone with a different charger, for which no limit was found. The charge current and the full voltage haven't been measured. See the battery notes in [`WIRING.md`](../WIRING.md).

**Before ordering,** print the board at 1:1 on paper and try it in both plates and cases. Use `pcb/fit_test/left_from_above.pdf` and `pcb/fit_test/right_from_above.pdf` (the same board, mirrored for the right half). Print on A4 at 100 %, not "fit to page", and check that the outline is 146.4 mm wide before trusting it. They show the outline, every hole at its real size and the pad outlines on both faces. Remake them with `kicad-cli pcb export pdf` after any change to the board (see the command in `pcb/fit_test/README.md`).

## Questions for the owner

Work continues with the default until you answer.

| Question | Default |
| --- | --- |
| Which version: original, or display bezel? The bezel version's encoder is 2.6 mm away from this position. | Original |
| What do the plate's five screws go into? | Answered 21 December 2026: nothing. The holes are gone from the plate and the board. |

## Files

- `board/`: the KiCad 9 project. `lib/` holds its symbols and footprints.
- `positions_left.json`, `positions_right.json`: positions measured from the revision 4 CAD models, with the middle-pin slot put back on 28 December 2026. Made by `scripts/extract_positions.py`. The board was designed from them, so they still hold the old 5-way holder's clips, which `check_fit.py` and `check_outline.py` keep clear of. Plate revision 7 has nothing in the board's space there.
- `space_below.json`: the free height under the board, the worse of the two halves. Made by `scripts/survey_below.py`.
- `scripts/make_schematic.py`, then `make_board.py`, then `route.py`: write the schematic, place the parts and lay the tracks. `outline.py` holds the shape of the edge, and `routes.json` the tracks. `reroute.py` is for when a part moves into a place too crowded for `route.py`: it moves signal tracks out of the way and writes `routes.json`. If a part or the edge moves, `route.py` takes away the tracks that no longer fit and finds new ways for them with `connect.py`. Change the scripts, not the files they write. `make_board.py` deletes all tracks.
