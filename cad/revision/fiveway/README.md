# Six new holders for the 5-way switch

Six ways to hold the 5-way switch more firmly than now. Each keeps the stick's angle and position, and each fits the switch you measured: 10 x 10.5 x 2.35 mm, with the 10.5 along the sides the legs come out of.

**Only the test piece of `f_compact` has been printed and tried.** The owner reported on 26 December 2026 that it works. Every figure here comes from the computer models.

**The owner chose the sixth one, [`f_compact`](f_compact/NOTES.md), on 25 December 2026.** It is in the current plates in `cad/` and `stl/`. The rest of this page is the comparison as it was before that.

## My pick among the first five: the one-piece holder

[`b_onepiece`](b_onepiece/NOTES.md) is the strongest when its parts sit tight. It is also the only one that stays within the limits in a 40 N knock whether the small gaps are closed or open. You can change the switch without taking the plate out of the case or pulling a keycap, and if the block breaks you don't reprint the plate.

[`e_integral`](e_integral/NOTES.md) is the runner-up. The dovetail is about as strong, but the built-in holder has more room for the wires and your thumb, suffers less from loose printing, and lets you change the switch with the plate in place. Its drawback is that a broken wall means a new plate.

**Print the test piece of the one-piece holder first** (about 53 minutes). You need:

- from `b_onepiece/stl/`: `left_test_plate.stl` in 0.16 mm layers, and `left_block.stl` and the three `left_plug` files in 0.12 mm layers
- PETG, 4 walls, 100 % infill, no supports, and a brim on the plugs
- two M2x6 and three M2x5 pan-head screws. Measure them, and file any that is too long.

Choose the built-in holder instead if any of these happens:

- the three wires on each side don't fit past the switch
- the screws strip the plate, or come through its underside
- your thumb hits the block

## A sixth one, for the smallest footprint

[`f_compact`](f_compact/NOTES.md) came later, when the owner said that a small footprint matters most and strength less. It takes 11.8 x 12.8 mm of the plate instead of 18.2 x 15.7, has no screws, and clips together like the first holder. Its lowest safety factor at 20 N is 1.35 with the gaps closed and 1.16 with them open, and 0.75 and 0.65 in a 40 N knock: about as strong as the screwed one, and well above the present holder. It needs a new plate.

| Front | Back |
| --- | --- |
| ![Compact holder from the front](f_compact/front.png) | ![Compact holder from the back](f_compact/back.png) |

## Compared

| | One-piece | Built into the plate | Screwed | Dovetail | Stronger clips | Now |
| --- | --- | --- | --- | --- | --- | --- |
| Folder | `b_onepiece` | `e_integral` | `c_screwed` | `d_dovetail` | `a_dropin` | |
| Result | **Passes** | **Passes** | Passes, weakest in a hard knock | **Passes**, after one repair | **Not ready**, still too weak after one repair | |
| Lowest safety factor at 20 N, gaps closed | 2.61 | 1.65 | 1.30 | 1.48 | 1.03 | 0.31 |
| The same, with gaps left open | 1.25 | 1.39 | 1.23 | 1.28 | 0.60 | 0.35 |
| Lowest at a 40 N knock, gaps closed | 1.40 | 0.89 | 0.70 | 1.05 | 0.51 | 0.08 |
| The same, with gaps left open | 1.31 | 0.85 | 0.56 | 0.93 | 0.37 | 0.09 |
| Tip bends sideways / up at 20 N, gaps closed | 0.13 / 0.14 mm | 0.18 / 0.25 mm | 0.26 / 0.72 mm | 0.22 / 0.44 mm | 0.62 / 0.89 mm | 1.91 / 1.35 mm |
| The same, with gaps left open | 0.56 / 0.68 mm | 0.68 / 0.86 mm | 1.12 / 1.28 mm | 0.54 / 0.86 mm | 1.57 / 1.60 mm | 3.69 / 2.31 mm |
| Play at the tip, as drawn | 0.00 mm | 0.10 mm | 0.24 mm | 0.36 mm | 0.45 mm | 2.23 mm |
| Play if parts print 0.1 mm loose | 0.75 mm | 0.74 mm | 0.54 mm | 1.36 mm | 2.67 mm | 5.55 mm |
| Height compared with now | +2.1 mm | +2.2 mm | +2.2 mm | -0.1 mm | -1.2 mm | |
| Nearest point to your thumb | 3.2 mm | 6.5 mm | 6.1 mm | 2.2 mm | 6.2 mm | 6.6 mm |
| New plate needed | Yes, four small holes | Yes, the wall is part of it | Yes, three bosses | Yes, rails | No | |
| Screws per half | 2 M2x6, 3 M2x5 | 2 M2x8 countersunk, 2 nuts | 6 M2x6 | None | None | None |
| Room for the wires, each side | 1.0 mm, laid flat | 1.5 mm | 1.5 mm | 1.0 mm, laid flat | 1.5 mm | |
| Changing the switch later | One screw, nothing else comes off | Two screws, nothing else comes off | Three screws, outer thumb keycap off | Plate out of the case | Plate out of the case | |
| Print time per half | 94 min | 77 min | 80 min | 101 min | 31 min, without a plate | |
| If it breaks | Reprint the block, or the plate if a thread strips | Hook: a small cap. Wall: the whole plate | Reprint the base or bezel, or the plate if a boss goes | Reprint a small part, or the plate if a rail goes | Reprint a small part | |

No design changes the circuit board or the case. The plate files are for the original and PCB versions. The bezel version's plate needs the same change, and only the dovetail has one ready.

**How to read the strength figures.** 20 N is about 2 kg on the tip of the stick. A safety factor of 1 means the plastic is right at its limit (PETG, 45 MPa along the layers and 25 across). All designs went through the same calculation. Expect it to be off by 20 % either way, so 1.25 and 1.39 are the same result. It leaves out friction, tightened screws, wear and flaws in a real print.

**Print times** leave out about 6 minutes of start-up per print.

**Leave some spare wire** if you want to change the switch without taking the plate out: about 14 mm for the one-piece holder, 20 mm for the built-in one, and some for the screwed one.

## Pictures

| One-piece | Built into the plate | Screwed |
| --- | --- | --- |
| ![One-piece holder from the front](b_onepiece/front.png) | ![Built-in holder from the front](e_integral/front.png) | ![Screwed holder from the front](c_screwed/front.png) |
| ![One-piece holder from the back](b_onepiece/back.png) | ![Built-in holder from the back](e_integral/back.png) | ![Screwed holder from the back](c_screwed/back.png) |

| Dovetail | Stronger clips |
| --- | --- |
| ![Dovetail holder from the front](d_dovetail/front.png) | ![Stronger clips from the front](a_dropin/front.png) |
| ![Dovetail holder from the back](d_dovetail/back.png) | ![Stronger clips from the back](a_dropin/back.png) |

## What to watch in each

- **One-piece:** measure the screws, and file any that is over 5.0 or 6.0 mm. One ends just above two bare TrackPoint pads on the board, with 0.3 mm of plate between. The thread in the plate is only 1.8 mm deep, so tighten gently. Lay the wires flat side by side.
- **Built into the plate:** the nuts can fall out before the screws catch them. At 20 N the hook at the bottom of the cap is the weakest part. In a 40 N knock it is the foot of the wall, which could break (0.89), and that means a new plate.
- **Screwed:** the plastic beside the two low screws thins to 0.23 mm and may split. The threads survive only a few times apart. A 40 N knock sideways could break the base (0.70, or 0.56 with the gaps open).
- **Dovetail:** only friction holds the key, though the case wall stops it from coming out. The front part slides past the plate's rail with 0.15 mm to spare. With the gaps open, a 40 N knock forward puts that rail just over its limit (0.93). The front part and the keys need a brim to stay on the bed.
- **Stronger clips:** the only one that needs no change to the plate, but I don't recommend it yet. With the small gaps left open, a 20 N push sideways or up takes it past its limit. The clip legs also bend a lot as they snap in, so they may crack. It would need another round of design work.

## Not known yet

- How high the round boss on the switch's front is, and whether there are pegs on its back. All five leave room for the common clone's figures.
- Whether the 6.38 mm stalk is measured from the switch's flat body or from the boss. The tip ends 0.4 mm shorter than the CAD model or about 0.2 mm longer.
- How well the parts print. The gaps are 0.05 to 0.15 mm, so an oversized print needs filing.

## Files in each folder

| File | What it is |
| --- | --- |
| `NOTES.md` | Parts, printing, assembly, strength and weak points |
| `<name>.FCStd` | Both halves with the switch, board, case and nearest keycaps, to look at in FreeCAD. The right half stands 40 mm further away. The case shown is revision 5: revision 6 is the same around the holder. |
| `build.py` | Makes the parts. To change a design, change this. |
| `stl/` | Parts to print, left and right |
| `parts/`, `hardware/` | The same parts, and the screws, as exact shapes |

`cad/scripts/make_holder_models.py` makes the FreeCAD files and pictures again from the parts. `switch_measured.brep` is a model of your switch.
