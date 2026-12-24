# c_screwed: 5-way holder held by M2 screws

The bezel clamps the switch against a braced 2.4 mm wall with three screws round it (two low, one on top). The base sits on three bosses raised from the plate and is screwed down into them. Nothing clips; switch position and angle are unchanged; no board change.

**Parts:** base, bezel, plate. **Hardware (each half):** 6 x M2x6 pan head, self-tapping into 1.7 pilots. Use no longer screw: an M2x8 low in the bezel runs into the plate, and in the base goes through the board. Self-tapping because the case wall (y -9.2) leaves no room for nut pockets or inserts at the low screws. Do not overtighten; expect only a few re-assemblies.

**Plate (for the original and PCB versions, which share one; the bezel version's needs the same change):** the three clip slots and the 0.4 recess are filled (flat 2.3 top), three 4.4 bosses 2.6 tall with 1.7 pilots right through. Screw tips stop 0.3 above the board side. The board's three slot openings stay, unused.

**Print** (PETG, 0.12 mm, 4 walls, 100 %, Arachne wall generator for the thin bezel webs, no supports): plate underside down, bosses up. Bezel front face down. Base switch face down, so wall bending runs along the layers.

**Assemble** (bare plate, before board, key switches and caps): 1. base onto bosses, 3 x M2x6 from above. 2. Solder wires to the switch, lay switch in bezel. 3. Wires out of the open sides, up a little, back past the wall, down the plate hole. 4. Offer up bezel, start all 3 x M2x6, tighten in turn until the switch cannot move (bezel need not touch the wall). Later the low bezel screws need the thumb 1 keycap off.

**Switch:** fits the owner's measured one (body 10 x 10.5 x 2.35, legs 1.5 out each side, boss 5.3, stalk 6.38). Pocket 10.24 x 10.70 centred on the stick: 0.12 clear each side across and 0.10 up/down at nominal, 0.07 / 0.05 at +0.1, 0.17 / 0.15 at -0.1. Thickness 2.25 to 2.45 is clamped by the screws (bezel stops 0.35 short of the wall, so it never bottoms out first). The 10.5 runs up the wall with the legs on the two open sides, as the owner confirmed. Assumed: it includes any tabs. Boss height and back pegs are unknown: the 7.8 front hole and four peg holes cover the clone's figures. The 3.15 Alps does not fit.

**Strength, 20 N at the stick tip.** Finite elements on the frozen files of 24 December, with the same method for all five designs and the present holder. Computer model only: stress +/-20 %, movement less exact. PETG limits: 45 MPa along the layers, 25 across.

| | This holder | Present holder |
| --- | --- | --- |
| Lowest safety factor | 1.30, pushed up | 0.31, sideways |
| Highest stress along / across the layers | 17.9 / 19.2 MPa, in the base by a back screw | 96 / 80 MPa |
| Plate round the mounting, along / across | 16.5 / 18.8 MPa, at the foot of a boss | 35 / 15 MPa |
| Tip moves sideways / up | 0.26 / 0.72 mm | 1.91 / 1.35 mm |
| Safety factor at a 40 N knock | 0.70: a hard knock sideways could break it | 0.08 |

If the small gaps stay open as drawn, the safety factor is 1.23.

**Weak points:** bezel is 0.9 outside the low screws and about 0.55 between screw hole and pocket (under 1.2); low screw shanks show slightly into the terminal relief, keep solder off them; above the low pilots the base has 0.4 of wall at the terminal notch; holder top is now z 19.4 (was 17.2; above the encoder knob, 17.6). The pocket is sized to the measured switch, so the 10.0 CAD block is loose in it (0.35 up/down).

**Test print must show:** 1.7 pilots take M2 without splitting the boss or stripping; bosses enter the 4.6 bores; your switch fits (boss height, pegs, legs); wires fit; no rattle and free stick after clamping; case closes (0.40 to the case).
