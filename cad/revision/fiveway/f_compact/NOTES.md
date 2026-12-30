# f_compact: the smallest 5-way holder

Made on 25 December 2026, after the other five, because a small footprint matters most to the owner and full strength less. Close to the first holder: the front hooks in at the bottom and clicks over the top of the wall. No screws, no glue. The leaning wall is part of the plate, so the long tail is gone. Its supports sit under the wall's own overhang and take no extra room. The stick's angle and position are unchanged.

| | Compact | First holder |
| --- | --- | --- |
| On the plate | 11.8 x 12.8 mm | 18.2 x 15.7 mm |
| Highest point, above the plate's underside | 16.6 mm | 17.2 mm |
| Loose parts per half | 1 cap | 2 |

The switch with its legs is 13.0 wide, so it can hardly get narrower.

**Chosen by the owner on 25 December 2026.** It is in the plates of all three versions, in `cad/` and `stl/`.

**Changed on 28 December 2026:** the owner found that the top clips stopped just short of clicking over, and were too weak. They are now 1.2 mm thick instead of 0.8 and reach further behind the wall. Only the cap changed. The strength figures below are for the old clips.

**The test piece has been printed and tried, and works** (the owner, 26 December 2026). A whole plate hasn't been printed yet. The figures below come from the computer models.

**Parts per half:** plate (changed) and cap. Board and case don't change.

**Print (PETG, 4 walls, 100 %, no supports)**
- First `stl/*_test_piece.stl` (a small cut of the plate) and one `stl/*_cap.stl`: about 15 and 6 minutes, plus 6 minutes of start-up per print.
- Plate and test piece: underside on the bed. Cap: front face on the bed.

**Assembly**
1. Solder the 6 wires to the switch's legs. Push the switch into the cap from behind; the legs come out of the open sides.
2. Lead the wires past the sides of the wall, over the low supports and down through the plate's wire hole.
3. Tilt the cap about 10 degrees, top toward you, put the hook into the slot at the bottom of the wall, and swing the top back until both clips click over the wall.
4. To take it off: lift both clips from behind and swing the cap forward.

**Fit**
- `check_holder.py`: one FAIL, as in the other holders made for the real switch: the cap overlaps the thicker switch block in the CAD. Everything else passes, both halves. Nearest keycap 3.1 mm, case 2.6 mm.
- Measured switch, 0.1 smaller / as measured / 0.1 larger: goes in. Play sideways 0.12 / 0.07 / 0.01 mm, up and down 0.09 / 0.05 / 0.01 mm, none along the stick. Four small nibs are meant to crush.
- The cap has a free way in from outside, found by a step-by-step search in slices. Only the clips have to bend, about 0.3 mm.

**Strength** (`strength3.py --size 1`, same method as the others, about +/-20 %). Lowest safety factor:

| | Compact | First holder |
| --- | --- | --- |
| 20 N on the stick, gaps closed / open | 1.35 / 1.16 | 0.31 / 0.35 |
| 40 N knock, gaps closed / open | 0.75 / 0.65 | 0.08 / 0.09 |

20 N is about 2 kg on the tip of the stick. So there is a small reserve in normal use, about the same as in `c_screwed`, and a hard knock can still break it. Pulled up by its top edge with 20 N, with the gaps open, it is at 1.03.

**Made stronger on 25 December,** at the owner's request and without screws. The first version had 1.10 / 0.97 at 20 N and 0.39 / 0.31 in a 40 N knock, and took 11.5 x 12.8 mm. Changes: hook 6.8 wide instead of 5.7, with a thicker neck; the rib between the clips reaches forward into the cap's stiff roof; wall 3.6 thick instead of 3.2; a sloped foot in front of the wall; taller supports behind it; and a shorter slot, which leaves 0.8 mm of plate under the hook.

**Weak points**
- The cap's hook when the stick is pushed sideways, the clips and the rib between them in a knock from the side, and the foot of the wall in a knock from the front or back.
- The clips bend across the print layers: about 1 % strain (hand estimate), not far from what PETG takes there. Put the cap on slowly and don't take it off often.
- A broken wall means a new plate. A broken cap is a 6 minute print.
- The way for the wires has only had a quick check in the model: a bundle 1.5 mm thick passes on each side.
- `stl/*_plate.stl` here is the plate with only this holder changed. **To build a keyboard, print the plate from `stl/`:** it also has the wider encoder and TrackPoint holes.

**The test piece must show:** the hook goes in, both clips click without whitening, the switch doesn't rattle, and three wires fit past each side.
