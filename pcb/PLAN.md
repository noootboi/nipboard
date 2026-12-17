# PCB plan

Two circuit boards, one per half, that replace the hand wiring. The pins and connections are exactly those in [`WIRING.md`](../WIRING.md), so the firmware doesn't change.

**Status:** plan and schematics done. The boards themselves are not laid out yet. Nothing has been ordered or tested.

## What it replaces

- **On the board:** all row, column and thumb wiring, the 23 diodes, and the sockets for the nice!nano and nice!view.
- **Still on short wires to pads on the board:** encoder, 5-way switch, TrackPoint and reset button. They are fixed to the plate or case at other heights.
- **Not on the board:** battery and power switch. They keep their own wiring to the nice!nano.
- **Not changed:** the case, plate and keycaps.

## Where it goes

The board lies flat against the underside of the plate. All heights are in the CAD model's axes, where 0 is the underside of the plate.

| Height (mm) | What is there |
| --- | --- |
| 0.1 | Bottom of the switch housings |
| 0 to −1.6 | **The board**, 1.6 mm thick |
| −2.1 | Ends of the switch pins and of the socket tails |
| −2.9 | Ends of the switches' centre posts |
| −2.95 | Bottom of a SOD-123 diode (1.35 mm at most) |
| −3.5 | Top of the battery, under columns 0 to 3 |

That leaves about 0.55 mm between the battery and the diodes. **Nothing under columns 0 to 3 may be taller than 1.35 mm**, and the board needs a layer of insulating tape over the battery.

- **Outline:** the case opening less 0.4 mm all round, about 147.5 × 98.0 mm.
- **Cutouts:** the encoder body plus 0.6 mm, a 7 mm hole for the TrackPoint stem at (87.48, 12.79), and three notches for the 5-way base clips.
- **Holding it:** the 20 soldered switches hold the board to the plate. Four of the plate's five screw holes are repeated in the board, and the fifth, at the back, becomes a notch.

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

**Right half:** the key positions are the mirror image (x and the angle change sign), but the parts themselves are not mirrored. Switches, nice!nano and nice!view keep their normal pin order, so the right board is its own layout and not a flipped left one.

The model counts rows from the bottom and the wiring counts from the top. The position files use the wiring's numbers (`net_row`).

## Parts

| Part | Choice |
| --- | --- |
| Switches | Kailh Choc V2, soldered. 5.05 mm post hole, two 1.2 mm pin holes, one 1.6 mm hole with a 2.0 mm pad for the extra leg. Hole positions from [kiswitch](https://github.com/kiswitch/kiswitch) and [siderakb](https://github.com/siderakb/key-switches.pretty), which agree with each other and with the CAD switch. |
| Diodes | 23 × 1N4148W, SOD-123, underneath. Band towards the row. |
| nice!nano | Two 12-pin [Mill-Max 315-43-112-41-003000](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/315-43-112-41-003000/4455232) sockets in the plate's slots, with 2.41 mm tails. DigiKey lists this part as discontinued, so find a supplier or substitute first. |
| Middle pads 101, 102, 107 | Three pads under the plate's existing slot, reached with short wires |
| nice!view | 5-pin socket in the plate's slot |
| Encoder, 5-way, TrackPoint, reset | Rows of 2.54 mm solder pads, labelled with the signal names |
| TrackPoint pull-ups | Two empty 0805 places for 4.7 kΩ, fitted only if the module has none |

## Checks each stage must pass

1. **Schematic:** `kicad-cli` ERC is clean, and a script confirms that every connection matches the shield files and `WIRING.md` (26 keys and 21 pins per half).
2. **Placement:** `scripts/check_fit.py` passes, and a 3D export of the board doesn't touch anything in a copy of the CAD model.
3. **Routing:** `kicad-cli` DRC is clean with nothing unconnected, and no copper lies under the nice!nano's antenna.
4. **Before ordering:** print the board at 1:1 on paper and try it in a real plate and case.

## Questions for the owner

Work continues with the default until you answer.

| Question | Default |
| --- | --- |
| Solder the switches, or make them hot-swap? Hot-swap sockets are about 1.8 mm tall, which leaves almost nothing above the battery. | Soldered |
| Which version: original, or display bezel? The bezel version's encoder is 2.6 mm away from this position. | Original |
| Move the plate's middle-pad slot to (114.68, 17.46) so a 3-pin header fits straight through? On the right half it would go to (−119.62, 16.31). | Keep the slot, use wires |
| What plug does your TrackPoint have, if any? | Solder pads |
| What do the plate's five screws go into? The model has no posts under them. | The board doesn't rely on them |

## Files

- `positions_left.json` and `positions_right.json`: every measured position, the case opening, and the plate's openings. They come from the owner's CAD files of 17 December 2026, which include 5-way mount changes not yet on GitHub.
- `left/` and `right/`: one KiCad 9 project per half. `lib/` holds their symbols and footprints.
- `scripts/make_schematic.py`: writes the schematics and `lib/`. Change the script, not those files.
- `scripts/check_netlist.py`: runs KiCad's rule check, then compares every connection with the firmware.
- `scripts/extract_positions.py`: makes those files from a copy of the CAD model.
- `scripts/check_fit.py`: checks that every hole is inside the board and clear of the cutouts. The tightest spot is the outer pinky column on the right half, at 0.02 mm more than the limits set in the script.
