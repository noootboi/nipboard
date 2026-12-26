# d_dovetail: 5-way holder held by long 45 degree joints and one wedge key

The base hooks under a rail on the plate, the bezel slides down the base in a dovetail groove with the switch inside it, and one tapered key pushed in at the front clamps plate, base and bezel together. There are no clips and no screws. Once the plate is in the case, the case wall stands behind the key and the base. The stick's axis is unchanged.

**Parts per half:** plate, base, bezel, key. **Hardware:** none.

- **Bezel:** `bezel` fits the owner's switch, 2.35 mm thick. `bezel_for_2.5mm_switch` is a spare. Print it if the body measures over 2.45 mm, or if `bezel` is too tight to slide down.
- **Key:** `key`, plus `key_thin` and `key_thick`, 0.3 mm either side. Print all three.
- **Plate:** `plate` for the original and PCB versions, `plate_for_bezel` for the display bezel version.

**Print** (PETG, 0.12 mm layers, 4 walls, 100 % infill; plate 0.16 mm; no supports)

- **Plate:** underside down, rails up. The rails' undercuts are 45 degrees.
- **Base:** foot down, so sideways and pressing loads run along the layers and the groove is drawn by the outline.
- **Bezel:** standing on its top, because its toe stands proud of the front. **5 mm brim:** it is 14.4 mm tall on 46 mm2.
- **Key:** flat side down, 5 mm brim. It stands on only 11 to 19 mm2.
- **Test piece first:** `left_test_plate`, `left_base`, `left_bezel` and the three left keys.

**Assemble** (plate out of the case; keycaps may stay on). The base goes on the plate first. With the bezel already on it, it no longer passes the front rail.

1. Solder six wires to the switch. Put it in the bezel, stick through the hole.
2. Lead three wires down each side of the base, out under its foot and through the plate's hole. Tilt the front up about 16 degrees, hook the foot under the rear rail and lower the front over the small lug.
3. Slide bezel and switch down until the bezel stands on the foot, drawing the wires through.
4. Slide the key in from the plate's edge, small end first, and push it firmly by thumb. It should end 0.5 to 3.5 mm inside the edge (2 mm as drawn). If not, use another key.
5. Solder the wires to J5, then fit the plate in the case. To take it apart, push the key's raised end outwards.

**Play before a part stops the switch** (model, mm)

| Body | Sideways | Up, down | Front, back |
| --- | --- | --- | --- |
| 10.0 x 10.5 x 2.35 (measured) | 0.02 | 0.09 | 0.02 or less |
| 9.9 x 10.4 x 2.25 | 0.07 | 0.14 | 0.09 or less |
| 10.1 x 10.6 x 2.45 | 0 | 0.05 | see below |

A 2.45 mm body pushes the bezel 0.1 mm forward. The groove has room for that, only small crush ridges are in the way, and the key then ends about 1.3 mm further out. The key takes up print error between plate, base and bezel.

**Changes:** the plate gets two rails, two cheeks and a lug, up to 2.95 mm above its top. The old recess and three clip slots are closed, and the wire hole stays. The underside stays flat. **The board does not change.** Its three slot openings are left unused.

**Strength:** computer model only (`strength3.py`, 1 mm elements), 20 N at the stick tip, PETG 45 MPa along the layers and 25 across. Its error is about 20 %. The safety factor is the limit over the stress, at the worst place.

| 20 N | Safety factor, gaps closed | Gaps as drawn | Tip moves, gaps closed / as drawn (mm) | Weakest place |
| --- | --- | --- | --- | --- |
| Pushed up the wall | **1.48** | 1.58 | 0.44 / 0.86 | bezel beside its hole, 16.9 across |
| Sideways, the worse side | 1.56 | **1.28** | 0.22 / 0.54 | base at the wall's foot, 16.1 across; as drawn the plate's lug, 19.5 across |
| Down | 3.88 | 1.53 | 0.15 / 0.64 | base |
| Pulled | 2.66 | 1.93 | 0.14 / 0.63 | plate |
| Pressed | 7.33 | 3.68 | 0.06 / 0.16 | plate |

- **Highest along the layers:** 19.0 MPa, base beside the lug, sideways. As drawn 32.6, same place.
- **Key, pushed up the wall:** 42 N presses on each of its two faces and 3 N pushes it out, so it stays if friction is above about 0.04.
- **40 N knock:** lowest 1.05 with gaps closed. As drawn 0.93, knocked forward, at the front rail's inner corner (27.0 across), so a hard knock can crack that rail.
- **Present holder, same model:** 0.31 sideways, and its tip moves 1.9 mm.

**Repair on 24 December:** the bezel's toe used to be short and was over the limit (43.0 along, 33.7 across). It now reaches down in front of the foot, so its face and the front rail's face lie opposite each other and squeeze the key instead of rocking it. The foot's front edge is cut back for it, the key is 0.3 mm narrower, and the rail's undercut starts 0.3 mm lower with a rounded corner. The rail's top and outer face, and the clearance to the thumb, are as before.

**check_holder.py:** 1 FAIL as delivered, bezel / switch. Its switch is the 2.5 mm CAD block, 0.15 mm thicker than the measured one. With `bezel_for_2.5mm_switch` in its place it passes. check_measured.py: the small and measured bodies go in, and the largest is "TIGHT" for the reason under the play table.

**Weak points**

- The key holds by friction. If it works loose, the case wall stops it after 2 mm. That leaves about 0.2 mm of slack, and the holder still can't come off.
- Fitting or removing the holder means taking the plate out of the case. A broken rail means a new plate.
- The bezel's layers lie across the pull beside its hole. The side guides are 0.85 mm thick, but are only squeezed. The toe's middle is 0.8 mm at its thinnest, over the lug; its sides are 1.6 mm.
- The front rail is 0.96 mm from the outer thumb keycap when that key is pressed.
- The switch sits with its 10.5 mm up the wall and its legs at the sides, which the owner has confirmed fits their switch. There are grooves for two pegs on the back. If the stalk's 6.38 mm starts at the body's face, 4.3 mm of it stands out of the bezel.

**A test print must show:** the base hooks in and drops flat, the bezel slides down by thumb and its toe passes the front rail (0.15 mm clear in the model), one of the keys ends in its range and stays there when the stick is pushed hard, the switch does not rattle, the stick moves freely, and the plate still goes into the case.
