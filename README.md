# nipboard

A wireless split keyboard with a trackpoint. Both halves are modeled. Only the test piece of the 5-way switch's holder has been printed and tried so far, and it works. The rest hasn't been printed yet.

![Both halves](images/render_both_halves.png)

![Top view of the left half](images/layout_top_view.png)

## Hardware

- Kailh Choc V2 switches (MX-style cross stem) on a 19 mm pitch: 18 keys plus 2 thumb keys per half
- KLP Lamé keycaps, MX-stem version
- nice!nano (clone) controller and nice!view display, mounted on top of the plate on hot-swap (quick-disconnect) pins
- 755060 3000 mAh Li-ion battery with a 2-pin JST connector
- Power switch and reset button on the edge with the USB-C port
- EC11 rotary encoder under the controller, in a 6.6 mm hole in the plate that its thread cuts into (7.4 mm in the PCB version)
- Tented 5-way switch next to the thumb keys
- Lenovo T430 trackpoint module, with its stick extended up between four keys

## Three versions

There are three versions of each half: the original, wired by hand; the PCB version, where [one circuit board](pcb/PLAN.md) replaces that wiring; and the display bezel version, also wired by hand. The original and PCB versions use the same plate, but each has its own case. The bezel version's plate and case fit only each other. This table is for the left half. The right half's files have the same names with `right` in place of `left`.

| | Original | PCB (revision 5 board) | Display bezel |
| --- | --- | --- | --- |
| Model | `cad/nipboard_left.FCStd` | `cad/nipboard_left_pcb.FCStd` | `cad/nipboard_left_bezel.FCStd` |
| Plate | `stl/nipboard_left_plate.stl` | `stl/nipboard_left_plate_for_pcb.stl` | `stl/nipboard_left_plate_for_bezel.stl` |
| Case | `stl/nipboard_left_case.stl` | `stl/nipboard_left_case_for_pcb.stl` | `stl/nipboard_left_case_for_bezel.stl` |
| 5-way cap | `stl/nipboard_left_5way_cap.stl` | The same | The same |
| Trackpoint extension | `stl/nipboard_left_trackpoint_extension.stl`, for both halves | The same | The same |
| Extra parts | None | The circuit board: see [pcb/PLAN.md](pcb/PLAN.md) | `stl/nipboard_left_display_bezel.stl`, `stl/nipboard_left_encoder_knob.stl` |
| Plate held by | Friction fit: see the note below | Friction fit: see the note below | The press-fit bezel, with an extra support ledge under the plate (no plate screws) |
| Encoder axis | 111.885, -5.619 | 111.885, -5.619 | 113.99, -7.197 (2.6 mm further from the controller) |

**Friction fit (original and PCB versions):** the plate has no screws. It's held in the case by friction, from the print's tolerance and layer lines, so the model has no gap between the plate and the case walls on purpose. The plate rests on a strip along the back edge and on four smaller pads. In the PCB version's case there are two pads, and three ledges on the outer side support the circuit board instead. The plate's five old screw holes were taken out on 21 December 2026.

**The files in `cad/` and `stl/` are the current ones:** revision 8, from 28 December 2026. It answers what the owner found in printed parts, and hasn't been printed itself yet. The models in `cad/revision/` with `rev6` or `rev7` in their names have those cutouts filled in, so don't print their cases.

**The plate (revision 8):**

- The 5-way holder's leaning wall is part of the plate, and one clip-on cap holds the switch. It takes 11.8 × 12.8 mm of the plate instead of 18.2 × 15.7.
- The encoder hole is 6.6 mm, with a wider start at the bottom, so that the encoder's M7 × 0.75 bushing cuts its own thread. In the PCB version it stays 7.4 mm, because the encoder can't turn in the board's opening. So that version has its own plate.
- The slot for the microcontroller's middle pins is back in its original place, in all three versions. Plates printed from files of 21 to 28 December 2026 have it in the wrong one. The PCB version needs the revision 5 board, whose holes for those wires are under the slot.
- The trackpoint extension has a 3.0 mm shaft instead of 2.4, with a rounded foot, and its hole in the plate is 6 mm. The hole is midway between the four switches, with 0.53 mm of plate left at their corners.
- The 5-way cap's two top clips are 1.2 mm thick instead of 0.8 and reach 0.1 to 0.25 mm further behind the wall. The cap also fits a revision 7 plate.
- The display bezel's two tongues nearest the encoder have 0.2 mm of room per side instead of 0.05. The bezel also fits a revision 7 plate, with 0.15 mm.
- The outline is the same as before, so it also fits the older revision 6 prints, the bezel and the circuit board.

**The case (revision 8):**

- five shallow wells in the floor for the encoder's legs, which cut into the floor of every case before revision 5
- the support block under the encoder is 0.3 mm higher, because the printed one stopped short of it
- two cutouts under the case for the tenting legs, 68 × 21 mm and 1 mm deep. They need supports, see [PRINTING.md](PRINTING.md#3-case-last)
- two holes in the floor, to [push the plate out](PRINTING.md#taking-the-plate-out)
- a channel for the battery's leads
- in the original version, a post under the inner thumb key

**Don't mix old and new prints.** The old 5-way base and bezel (`stl/5-way-bottom_2.stl`, `stl/5-way_top_2.stl`, `stl/nipboard_right_5way_base.stl`, `stl/nipboard_right_5way_bezel.stl`) don't fit this plate, and the new cap doesn't fit an older plate. The new trackpoint extension could rub in an older plate's hole.

**PCB version:** the revision 5 board needs this plate and this case. `cad/revision/stl/nipboard_left_case_for_pcb.stl` has the same file name but is the revision 3 case, and its ledges would block the board. Print the one in `stl/`.

The 5-way parts and the trackpoint stem extension are the same in all three. See [Display bezel version](#display-bezel-version) for details.

> **Before you print a case,** measure your battery, connectors and trackpoint module. The table is in [PRINTING.md](PRINTING.md#measure-before-printing-the-case).

## Files

| Path | What it is |
| --- | --- |
| `cad/nipboard_left.FCStd` | Original version: top plate, case, 5-way cap, and reference models of every component (switches, keycaps, nice!nano, nice!view, EC11, trackpoint, battery, JST, 5-way switch). The old 5-way parts are still in there, hidden. Needs FreeCAD 26.3 or newer. |
| `cad/nipboard_left_pcb.FCStd`, `cad/nipboard_right_pcb.FCStd` | PCB version, with the revision 5 board in it |
| `cad/nipboard_left_bezel.FCStd` | Display bezel version: the same model with the bezel, encoder knob, and matching plate and case |
| `cad/nipboard_right.FCStd`, `cad/nipboard_right_bezel.FCStd` | The right half, in the original and display bezel versions. See [Right half](#right-half). |
| `cad/revision/nipboard_left_rev7.FCStd` and the other five with `rev7` | The step before, with plate revision 7 and the tenting leg cutouts filled in. `cad/scripts/revise_plate_rev7.py` made them from revision 6. `cad/scripts/restore_leg_cutouts.py` and then `cad/scripts/revise_rev8.py` made the models in `cad/` from these. |
| `cad/revision/nipboard_left_rev6.FCStd` and the other five with `rev6` | The step before: the same case with the old plate. `cad/scripts/revise_case_rev6.py` made them from revision 5. |
| `cad/revision/stl/` | The STLs of each revision. Print the ones in `stl/`: the `rev6` cases here have no cutouts for the tenting legs. |
| `cad/revision/nipboard_left_rev5.FCStd` and the other five with `rev5` | The step before, with only the wells for the encoder's legs. `cad/scripts/revise_encoder_wells.py` made them. |
| `cad/revision/fiveway/` | Six new holders for the 5-way switch, compared. The compact one, `f_compact`, is in the plates. |
| `cad/revision/inspection/FINDINGS.md` | What the inspection of the whole model found, and what is still open |
| `cad/revision/nipboard_left_rev3.FCStd`, `cad/revision/nipboard_right_rev3.FCStd` | Original version with the revision 3 case, before the encoder wells |
| `cad/revision/stl/nipboard_left_case_rev3.stl`, `cad/revision/stl/nipboard_right_case_rev3.stl` | Revision 3 cases for the original version. Print the ones in `stl/` instead. |
| `cad/revision/nipboard_left_pcb_rev4.FCStd`, `cad/revision/nipboard_right_pcb_rev4.FCStd` | PCB version, revision 4, both halves. `cad/scripts/revise_pcb_case_rev4.py` made the changes to the case. |
| `cad/revision/stl/nipboard_left_case_for_pcb_rev4.stl`, `cad/revision/stl/nipboard_right_case_for_pcb_rev4.stl` | Revision 4 cases for the PCB version. Print the ones in `stl/` instead. |
| `cad/revision/nipboard_left_pcb_rev3.FCStd`, `cad/revision/nipboard_right_pcb_rev3.FCStd`, `cad/revision/stl/nipboard_left_case_for_pcb.stl`, `cad/revision/stl/nipboard_right_case_for_pcb.stl` | Revision 3 of the PCB version. Its case is only for the revision 3 board. |
| `pcb/` | The circuit board, its order files and its paper fit test. Start with [pcb/PLAN.md](pcb/PLAN.md). |
| `cad/scripts/` | Scripts that make the right half, the switch-clip pockets, the 5-way clips, the switch models, the cut keycaps and the pictures |
| `cad/parts/README.md` | Where each component model comes from, its licence, and how it's placed |
| `cad/prototype/top_plate.FCStd` | Original prototype (FreeCAD 1.0), unchanged |
| `stl/nipboard_left_plate.stl` | Top plate for the original version |
| `stl/nipboard_left_plate_for_pcb.stl` | Top plate for the PCB version, with a plain encoder hole |
| `stl/nipboard_left_case.stl` | Case for the original version |
| `stl/nipboard_left_case_for_pcb.stl` | Case for the PCB version, for the revision 5 board |
| `stl/nipboard_left_plate_for_bezel.stl` | Top plate for the bezel version |
| `stl/nipboard_left_case_for_bezel.stl` | Case for the bezel version |
| `stl/nipboard_left_5way_cap.stl` | 5-way cap, on its front face (all versions) |
| `stl/nipboard_left_display_bezel.stl` | Display bezel, turned face down for printing |
| `stl/nipboard_left_encoder_knob.stl` | Encoder knob, open side down |
| `stl/nipboard_left_trackpoint_extension.stl` | Trackpoint stem extension, standing on its sleeve (all versions). Resin is best, because the square hole has to be accurate. |
| `stl/nipboard_right_*.stl` | Plates, cases, bezel and 5-way cap for the right half |
| `stl/keycaps/` | F, G, V, B and H, J, N, M keycaps with the corner cut for the trackpoint |
| `PRINTING.md` | Print order, starting settings, what to measure first, and how to fit the battery and take the plate out |
| `stl/5-way_top_2.stl`, `stl/5-way-bottom_2.stl`, `stl/nipboard_right_5way_bezel.stl`, `stl/nipboard_right_5way_base.stl` | The old 5-way holder. It only fits plates printed before revision 7. |
| `step/nipboard_left_assembly.step` | Out of date: the original version with the plate, case and 5-way holder from before revision 6, as one STEP assembly. The other files in `step/` are current. |
| `step/nipboard_*_case*.step`, `step/nipboard_*_plate*.step`, `step/nipboard_*_5way_cap.step`, `step/nipboard_*_display_bezel.step` | One STEP file for each current case, plate, 5-way cap and display bezel, in the same position as its STL |
| `images/` | Renders and the annotated top view. `cad/scripts/render_images.py` makes them again. |
| `concepts/` | Views from designing the display bezel. They predate the encoder knob. |
| `config/`, `boards/shields/nipboard/`, `build.yaml` | ZMK firmware for both halves. See [FIRMWARE.md](FIRMWARE.md) for flashing and the pin map. |
| `WIRING.md`, `images/wiring/` | A wiring diagram for each component |

## Adjusting the design

Each model file has a **Params** spreadsheet. Change a value and the model updates. The bezel version has these cells plus [a few of its own](#display-bezel-version).

| Cell | Default | Controls |
| --- | --- | --- |
| `Plate_T` | 2.3 | Top plate thickness (mm). Everything cut from the plate's top face follows it. |
| `Clip_Web` | 1.5 | Plate left above the switch-clip pockets (mm). The clips hook 1.65 mm below the switch flange, so keep this at 1.6 or less. |
| `TP_X`, `TP_Y` | 87.481, 12.793 | Trackpoint hole centre: where the plate strips cross at the bottom-left corner of the middle-row, rightmost-column key |
| `TP_Dia` | 4.5 | Trackpoint hole diameter (mm). Up to about 6.5 still clears the switch cutouts. |
| `FW_X`, `FW_Y` | 67, -11 | 5-way position: centre of the bottom-front edge of the switch face, on the plate |
| `FW_Aim` | -15.5 | Direction the 5-way stick points, in degrees (0 = +X). The default aims at the main thumb key. |
| `FW_RecessDepth` | 0.4 | How far below the plate's top face the 5-way holder is placed from (mm). Leave it at 0.4. |
| `TPM_Spacing` | 19 | Distance between the trackpoint module's two mounting holes (mm). 19 suits the Lenovo T430 module. |
| `TPM_Angle` | 0 | Angle of the line through those holes (deg). At 0 the T430 module sits square to the case on both halves, with its board toward the thumb keys. |
| `TPM_OffAlong`, `TPM_OffAcross` | 0, 0 | Shift of the hole pair from the stick axis, along and across that line (mm) |
| `TPM_PostH` | 3 | Post height above the case floor (mm). The module's underside sits on the posts. |
| `TPM_PostOD` | 5 | Post outer diameter (mm) |
| `TPM_HoleDia` | 2.2 | Screw hole through post and floor (mm). 2.2 is M2 clearance. |
| `TPM_CboreDia`, `TPM_CboreDepth` | 4.2, 2 | Counterbore for the screw heads on the case underside (mm) |
| `TPM_CapTop` | 12 | Height of the top of the trackpoint cap (mm, 0 = plate underside). The stem extension is sized from this. |
| `TPM_NotchR` | 4.75 | Radius of the trackpoint keep-out: the four surrounding keycaps must be cut back to this (mm) |
| `Nano_Z` | `Plate_T` + 2 | Height of the nice!nano PCB underside (mm). It sits 2 mm above the plate, on the plastic of its pin headers. |
| `View_Z` | 8.4 | Height of the nice!view PCB underside (mm), to clear the nice!nano's USB-C connector and chips. The display bezel does not follow this cell. |

The 5-way holder, its wire hole, its cap and the reference switch all follow `FW_X`, `FW_Y` and `FW_Aim`. To change the holder's shape, edit `cad/revision/fiveway/f_compact/build.py`. The trackpoint posts, module, stem extension, cap and keep-out follow `TP_X`, `TP_Y` and the `TPM_*` cells, so they stay lined up with the plate hole. Switches and keycaps follow `Plate_T`.

## Display bezel version

![Display bezel and encoder knob](images/render_bezel_version.png)

A bezel covers the nice!view and sits flush with the right and back sides of the case.

- **Fit:** four tongues press into the plate and two into the right case wall, with 0.05 mm clearance per side. The two tongues nearest the encoder have 0.2 mm, because they didn't fit in print. Print the bezel and plate first to test the fit before printing the case.
- **Plate:** the five plate screw holes are gone. A 1.2 mm ledge in the case supports the plate along the thumb and right side. The two trackpoint module screws stay.
- **Opening the case:** pull the bezel off, then put a flat screwdriver (up to about 6 mm wide and 1.2 mm thick) in the pry notch at the plate's right edge. Go gently, because the case wall is only 1 mm thick at the slot beside the notch.
- **Encoder knob:** 17.2 mm across and 14.3 mm tall, with a bore for a 6 mm D-shaft. At rest it clears the plate by 1.0 mm, the case by 1.0 mm and the bezel by 0.6 mm.
- **Encoder travel:** the 1 mm gap under the knob suits an EC11 with about 0.5 mm of push travel. Some have about 1.5 mm, and the knob would then hit the plate before it clicks. For those, raise `Knob_Base` to `Plate_T` + 2.

These cells are only in `cad/nipboard_left_bezel.FCStd`:

| Cell | Default | Controls |
| --- | --- | --- |
| `Knob_Dia` | 17.2 | Encoder knob diameter (mm) |
| `Knob_Top` | 17.61 | Height of the top of the knob (mm, 0 = plate underside). About 1 mm above the top of the 5-way holder. |
| `Knob_Base` | `Plate_T` + 1 | Height of the bottom of the knob (mm, 0 = plate underside) |
| `Knob_Fit` | 0.1 | Clearance between the knob bore and the D-shaft, per side (mm). Raise it if the print is too tight. |
| `Knob_Relief` | 0.6 | Gap between the knob and the bezel (mm). Keep it under 1.0 or it cuts the thin wall in front of the display. |
| `Enc_X`, `Enc_Y` | 113.99, -7.197 | Encoder axis. Moves the plate hole, case support block, EC11, knob and bezel cutout together. |

The bezel's basic shape is fixed. Only its cutout for the knob follows the cells.

## Trackpoint module mount

![Section through the trackpoint posts](images/render_trackpoint_section.png)

The trackpoint module (a Lenovo T430) screws to two posts on the case floor, directly under the plate's trackpoint hole. A stem extension carries the stick up through the plate and between the keycaps to the red cap.

- The screws go in from under the case through a 1 mm floor and the 3 mm post. Use M2 × 5 mm, because the T430's bracket holes are threaded. The heads sit in 4.2 mm counterbores, flush with the underside.
- The holes are 19 mm apart, either side of the stick. The T430's board is fixed to the bracket, so the module is one rigid piece, about 29 × 31 mm. It sits square to the case with the board toward the thumb keys. In the model it clears the case floor by 2 mm, the switches above by 2.3 mm and the encoder by 3.9 mm (1.3 mm on the right half). The battery's JST leads pass its back corner, so keep them flat.
- The stem extension (`TrackpointExtension`) has three parts: a 5 mm sleeve over the 2.2 mm square stick, a 3.0 mm shaft with a 0.6 mm fillet at its foot, through the 6 mm plate hole (1.5 mm clearance all round), and a 2.2 mm square pin for the T430 cap. It runs from z -3.7 to 11 and follows `TPM_PostH` and `TPM_CapTop`. A 3 mm steel rod with printed or brass end pieces will be stiffer than a printed shaft.
- The sleeve's 2.3 mm square hole leaves 0.87 mm of wall at the corners, and the top of the sleeve is 0.7 mm thick. It clears the plate by 0.6 mm and the switches by 1.5 mm.
- In a plate before revision 8 the sleeve is too wide for the hole. Push the extension onto the stick before you fit the plate, then add the cap from above.
- The cap top is at z 12, about 1 mm above the highest point of the home-row keycaps. The four keycaps around it (F, G, V, B) need their corners cut back to the red keep-out cylinder (radius 4.75 mm). Print them from `stl/keycaps/`. In the FreeCAD files they're still shown uncut, so the cap overlaps them there.

![Trackpoint cap between the four keycaps](images/render_trackpoint_closeup.png)

## Components in the model

![Inside the case with the plate and keys hidden](images/render_components_inside.png)

Everything sits in the **Components** group. Each part is placed where it goes in the build:

- **Switches and keycaps**: Choc V2 switches with the flange on the plate, and KLP Lamé caps on them.
  - Top row: Saddle Tilted, high edge away from the home row.
  - Bottom row: Saddle Tilted, turned 180°.
  - Home row: Saddle, with Saddle Homing on F.
  - Thumbs: Saddle in KLP's Choc size (17.5 × 16.5 mm). Two 18 mm caps would overlap by up to 1.5 mm at the thumb keys. The Choc-size ones clear each other by 0.2 mm.
- **nice!nano**: components facing up and USB-C toward the back wall. Its underside is 2 mm above the plate, on the plastic of its pin headers, which plug into low-profile sockets in the plate recesses.
- **nice!view**: header in the plate slot, with the display over the nano. It clears the nano by 0.5 mm, and its top is at z 10.3, 2.3 mm above the case walls. Its header sits 1.1 mm proud of a 5 mm socket, so support it there with a 1.1 mm spacer or use a taller socket.
- **EC11 encoder**: screwed up into the 6.6 mm hole from below, before it is wired and before the plate goes into the case, then held with its nut. Its frame ends against the plate's underside. In the PCB version the bushing goes straight up through a 7.4 mm hole. The model has a 15 mm shaft.
- **Battery**: a 755060 cell in the floor pocket, with its leads through the wall notch.
- **JST connector**: a basic JST PH 2-pin pair in the holder, sized to its 5.85 mm and 4.85 mm slots.
- **5-way switch**: modelled on the measured one, with a 10 × 10.5 × 2.35 mm body and a 6.4 mm stick, in the clip-on cap.
- **Power switch and reset button**: see [below](#power-switch-and-reset-button).

Sources and licences are in [cad/parts/README.md](cad/parts/README.md). Some models are CC BY-NC-SA, so the file is for non-commercial use.

![Controller, display and encoder](images/render_controller_closeup.png)

## Power switch and reset button

![Back edge with the USB-C notch, power switch and reset button](images/render_back_edge.png)

This section is for the two hand-wired versions. In the PCB version both parts are on the circuit board, and are different ones: the power switch is worked through a slot in the inner side wall, with a fingernail or pen tip, and the reset button with a pin through a 1.6 mm hole in the back wall. See [pcb/PLAN.md](pcb/PLAN.md#parts-for-one-half).

The case already had a pocket for each, next to the USB-C port. The models are nominal parts, so check yours against them.

- **Power switch:** an SS12D00 slide switch with a 3 mm lever. The body is 8.6 × 3.6 × 3.5 mm in an 8.7 × 3.7 mm pocket. The lever sticks out 1.9 mm and clears the window by 0.6 mm at both ends of its travel.
- **Reset button:** a 6 × 6 mm tactile button, 5 mm tall. It sits in a 6.5 × 6.5 mm pocket, and the plunger sticks out 0.46 mm.

`cad/scripts/add_switches.py` makes both models.

## Right half

The right half is the left one mirrored across x = 0. The left parts stay in each right-half file, hidden, and the printed parts are live mirrors of them. To change a right half, make the same change to `Body` (the plate) or `Body001` (the case) in its file, as in the left one.

**Don't run `cad/scripts/make_right_half.py` on these models.** It built the first right halves and overwrites the right-half files, but it only knows the old 5-way holder.

- **Trackpoint module:** the real part can't be mirrored, so its board sits 2.6 mm closer to the encoder than on the left. It still fits with `TPM_Angle` at 0.
- **Shared parts:** the encoder knob and the trackpoint extension are symmetric, so print the left files again. The 5-way cap is not, so use the right-hand file.
- **Keycaps:** J is the homing key.

## Fit check

Every part was checked against the plate, the case and the other parts. These need a decision from you:

| Where | What the model shows | Suggested fix |
| --- | --- | --- |
| Encoder legs and pins | They reach z -10.2, 0.7 mm below the case floor. The cases have had wells 1 mm deep for them since revision 5. Older cases don't. | Print a case from `stl/`. For one printed earlier, trim the legs and pins by 1 mm. |
| Battery under the keys | The battery top is at z -3.5. The switches' centre posts come down to z -2.9, only 0.6 mm above it (their pins stop 1.4 mm above). | Keep the hand-wiring over the battery flat, or use a thinner cell. In the PCB version the hot-swap sockets come closer, about 0.45 mm above the battery, so keep any tape on it thin. |
| Battery pocket | 62 × 50.5 mm fits a nominal 60 × 50 cell. Some sellers list 755060 cells at up to 62 × 50.5 mm, which would leave no room. | Measure your cell. |

Two overlaps in the model aren't real:

- The switch model's stem cross is 0.13 mm wider than the keycap socket, so each cap and switch overlap by 2 to 4 mm³ at the stem.
- The KLP STEP files contain self-intersecting surfaces. Keycap clashes were therefore measured by slicing, not with 3D booleans.

## Changes since the prototype

- Moved the model to FreeCAD 26.3. Sketches that hung off faces now attach to their body's base planes at the same positions. Every body recomputes identical to the prototype.
- Added a trackpoint hole. It was 4 mm and is now 4.5, which leaves 1.28 mm of plate to the nearest switch cutout. The case has nothing under it.
- Placed the tented 5-way switch on the plate next to the thumb keys, with a 5.6 × 4.2 mm hole for its wires. The present holder keeps 3.1 mm from the nearest keycap and stands 14.3 mm above the plate surface.
- The ledge under the plate's front edge stood 1.2 mm too tall and pushed into the plate. It now stops at the plate's underside.
- Added reference models of every component (see [Components in the model](#components-in-the-model)). To fit the T460s trackpoint, the post spacing went from 19 to 19.5 mm, the post angle from -13° to -37.5°, and the post height from 4 to 3.5 mm. The case STL and STEP are updated to match.
- Lowered the encoder support block by 1.4 mm so the EC11 can sit against the plate. The case STLs and the STEP are updated to match.
- Turned the left trackpoint posts from -37.5° to -49° and added two reliefs for the board, so it no longer overlaps the power switch. The left case STLs and the STEP are updated to match.
- Changed the trackpoint module from the Lenovo T460s to the T430: 19 mm post spacing, 0° on both halves and 3 mm posts. The stem extension is now 14.7 mm long and takes the T430 cap. The T460s board reliefs are switched off in the case.
- Lowered the USB-C notch floor from z 3.0 to 2.4, so a plug centred in the port clears it.
- Added the [right half](#right-half), models of the [power switch and reset button](#power-switch-and-reset-button), and cut keycaps for the trackpoint.
- Added the [display bezel version](#display-bezel-version), with its own plate, case, bezel and encoder knob.

- Added switch-clip pockets under every switch cutout, in all four plates. The plate is 2.3 mm thick, but Choc V2 clips hook 1.65 mm below the switch's flange ([Kailh drawing CPG135301D01](https://github.com/keyboardio/keyswitch_documentation/blob/master/datasheets/Kailh/CPG135301D01.pdf)). Each pocket is 5 mm wide, reaches 1 mm past the cutout and leaves 1.5 mm of plate. All four sides have one, so a switch latches whichever way round it goes in. `cad/scripts/add_clip_pockets.py` makes them.

- Turned the nice!nano components-up, 2 mm above the plate. Its USB-C port is now 1.7 mm higher, and the nice!view went up 1.1 mm to clear it. The display bezel is 1.1 mm taller to match (top at z 12.1), with a higher USB-C opening and its skirt cut back over the pins. The plates and cases did not change. `cad/scripts/flip_nano.py` made the change.

- Made the first 5-way mount clip together, so it needed no glue. Plate revision 7 has replaced it. The base hooks under the plate at its tail and snaps in with two legs. The bezel has a post on its bottom edge that hooks through the base, and one wide clip on its top edge that snaps over the top of the base. That holds the switch between them and leaves both sides open for its pads. `cad/scripts/add_fiveway_clips.py` made it.

- Gave the plates a smaller 5-way holder, and widened the encoder and trackpoint holes (revision 7, see [Three versions](#three-versions)). Gave the cases encoder wells, push holes and a channel for the battery's leads (revision 6).

- Brought back the two cutouts for the tenting legs under the cases (case revision 7). Revision 3 had shortened them and revision 6 had filled them in by mistake. `cad/scripts/restore_leg_cutouts.py` made the change.

- After the owner tried printed parts: a 6 mm trackpoint hole, an encoder hole that the bushing cuts its thread into, thicker and longer clips on the 5-way cap, more room for the two bezel tongues near the encoder, and a support block under the encoder that is 0.3 mm higher (revision 8). `cad/scripts/revise_rev8.py` made the changes.

- Put the slot for the microcontroller's middle pins back where the owner had it, in all the plates. It had been moved by mistake on 21 December. `cad/scripts/restore_middle_pin_slot.py` made the change, and circuit board revision 5 follows it.

## Still to check

- The switch clips haven't been tried in a printed plate. Do the [one-switch clip test](PRINTING.md#2-display-bezel-and-plate-bezel-version-only) first.
- The 5-way holder's test piece works. The whole plate with its holder hasn't been printed yet, and neither has the thicker trackpoint extension.
- The T430 module's outline in the model is scaled from photos, and its thickness below the bracket is assumed. Measure yours before printing a case (see [PRINTING.md](PRINTING.md#measure-before-printing-the-case)).
- Each cut keycap has a small opening (about 3.7 × 2 mm) into its hollow underside, on the side facing the trackpoint. The wall next to it is about 0.8 mm.
- The bezel and knob haven't been test-printed. The bezel clears the nice!nano's board by 1.1 mm along the pins on the key side, so trim pins or solder that stick up more than 1 mm.
- The plate's friction fit hasn't been tried. The model has no gap between the plate and the case walls on purpose, so how tight it is depends on your printer.
- The PCB version's case hasn't been printed, and no board has been made. See [what isn't checked on real parts](pcb/PLAN.md#not-checked-on-real-parts).
- The JST pair is a basic model sized to the holder. Check it against your actual connector.
- The gap under the nice!nano is about 2 mm, measured on the real parts. The gap between its chips and the nice!view is only 0.5 mm in the model, so check that nothing touches.
- The 1×5 socket recess for the nice!view is 12.65 mm long, while a 5-pin strip is 12.7 mm. It will be a light press fit.
