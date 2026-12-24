# a_dropin: 5-way holder, no change to plate or board

**Not ready.** With the gaps as drawn it is over its strength limit at 20 N, even after its one repair (see Strength).

The switch sits in a sleeve (bezel) that slides up the wall from below, trapped between a head on the wall and the plate. The base snaps in as before; a key then fills the gap beside the legs and clicks into place.

**Parts** (per half): base, bezel, key. No hardware, no glue. Stick axis unchanged; bezel 15.2 wide (was 12.2); height z -1.2 to 16.0.

**Checks**: `check_measured.py` (owner's switch, below). `check_holder.py`: **1 FAIL, on purpose**: the pads that take up the real 2.35 thickness overlap the 2.5 thick CAD block by 0.53 mm3. All else passes.

**Print** PETG, 0.12 layers, 100 % infill, no supports, in the STL poses.
- base: wall face down (legs flat along the layers), bed edges chamfered (less under foot and legs).
- bezel: standing as in use, so the rail lips are not pulled off their layers. Add a brim.
- key: flat on its blades, brim (5.7 mm2 on the bed).

**Assembly**
1. Push the bare switch into the bezel from behind (slots pass the terminals), then solder the 6 wires through the side windows.
2. Slide the bezel up the base from the leg end until it stops under the head.
3. Wires go through the gusset holes and down the plate's wire hole.
4. Toe into the rear slot tilted, slide back 0.8, swing down until the legs click.
5. From above, behind the wall: key blades into the slits 3 mm high, push the key along the wall's slope until it clicks.

**Fit with the measured switch** (10 x 10.5 x 2.35, each +/-0.1; model only). The 10.5 runs up the wall, with the legs at the sides, as the owner confirmed. Assumed, not measured: the 10.5 includes any tabs; boss 0.6 high; stalk length from the body's face; no pegs.

| play in the bezel, mm | 9.9x10.4x2.25 | nominal | 10.1x10.6x2.45 |
|---|---|---|---|
| sideways | 0.07 | 0.02 | 0.01, crush 0.03 |
| up / down the wall | 0.14 / 0.02 | 0.09 / 0 | 0.05, crush 0.08 |
| along the stick | 0.05 | 0 | 0, crush 0.15 |

The bezel itself can move on the base: 0.1 in depth and down, 0.05 up and sideways. CAD boss, stalk tilt of 6 deg and terminals are clear.

**Strength**: `strength3.py --size 1`, 24 Dec 20:13 parts (model only, about +/-20 %). Limits: 45 MPa along layers, 25 across. Safety factor (SF), 20 N at the stick tip, gaps closed:

| side | other side | up | down | press | pull |
|---|---|---|---|---|---|
| 1.32 | **1.12** | **1.03** | 2.44 | 5.14 | 2.17 |

- Highest: 43.8 along (base legs, up), 22.0 across (base foot, other side); plate 38.8 / 19.4. Tip moves 0.62 sideways, 0.89 up.
- **Below 1.0** with the real gaps: side 0.97, other side 0.60 (bezel), up 0.77, pull 0.98. With the plate rim held: up 0.96. 40 N knocks: down to 0.51 (sideways).

The repair: the foot's front face is upright where it meets the recess edge, the foot is narrower there, and the legs' outer sides are joined to the wall from 3.2 above the floor.

**Weak points**: up passes by only 3 %; the stiffer legs strain about 2.5 % when snapping in (was 0.8; hand estimate), so PETG only, one careful fit; leg hooks overlap only 0.4; end ribs only under the switch (the pocket top is a printed bridge, which may sag into the 0.1 spare); key blades 0.5 wide; toe still has 0.1 play up; a 1.5 mm wire bundle passes on each side in the model, not tried with real wires.

**Test print must show**: the bridge does not squeeze the switch; bezel slides on and does not rattle; legs click without whitening or cracking; key clicks and stays upside down; the plate's recess edge does not whiten after a hard sideways push.
