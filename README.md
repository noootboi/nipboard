# nipboard

A wireless split keyboard with a trackpoint. Only the left half is modeled so far.

![Top view of the left half](images/layout_top_view.png)

![Assembly with all components](images/render_components_iso.png)

## Hardware

- Kailh Choc V2 switches (MX-style cross stem) on a 19 mm pitch: 18 keys plus 2 thumb keys per half
- KLP Lamé keycaps, MX-stem version
- nice!nano (clone) controller and nice!view display, mounted on top of the plate on hot-swap (quick-disconnect) pins
- 755060 3000 mAh Li-ion battery with a 2-pin JST connector
- Power switch and reset button on the edge with the USB-C port
- EC11 rotary encoder under the controller, through a 7 mm hole in the plate
- Tented 5-way switch next to the thumb keys
- Lenovo T460s trackpoint module, with its stick extended up between four keys

## Two versions

There are two versions of the left half. Their plates and cases are **not interchangeable**, so print a matching set:

| | Original | Display bezel |
| --- | --- | --- |
| Model | `cad/nipboard_left.FCStd` | `cad/nipboard_left_bezel.FCStd` |
| Plate | `stl/nipboard_left_plate.stl` | `stl/nipboard_left_plate_for_bezel.stl` |
| Case | `stl/nipboard_left_case.stl` | `stl/nipboard_left_case_for_bezel.stl` |
| Extra parts | None | `stl/nipboard_left_display_bezel.stl`, `stl/nipboard_left_encoder_knob.stl` |
| Plate held by | Screws | The press-fit bezel, with a support ledge under the plate (no plate screws) |
| Encoder axis | 111.885, -5.619 | 113.99, -7.197 (2.6 mm further from the controller) |

The 5-way parts and the trackpoint stem extension are the same in both. See [Display bezel version](#display-bezel-version) for details.

## Files

| Path | What it is |
| --- | --- |
| `cad/nipboard_left.FCStd` | Original version: top plate, case, 5-way parts, and reference models of every component (switches, keycaps, nice!nano, nice!view, EC11, trackpoint, battery, JST, 5-way switch). Needs FreeCAD 26.3 or newer. |
| `cad/nipboard_left_bezel.FCStd` | Display bezel version: the same model with the bezel, encoder knob, and matching plate and case |
| `cad/parts/README.md` | Where each component model comes from, its licence, and how it's placed |
| `cad/prototype/top_plate.FCStd` | Original prototype (FreeCAD 1.0), unchanged |
| `stl/nipboard_left_plate.stl` | Original top plate |
| `stl/nipboard_left_case.stl` | Original case |
| `stl/nipboard_left_plate_for_bezel.stl` | Top plate for the bezel version |
| `stl/nipboard_left_case_for_bezel.stl` | Case for the bezel version |
| `stl/nipboard_left_display_bezel.stl` | Display bezel, turned face down for printing |
| `stl/nipboard_left_encoder_knob.stl` | Encoder knob, open side down |
| `stl/nipboard_left_trackpoint_extension.stl` | Trackpoint stem extension, standing on its sleeve (both versions). Resin is best, because the square hole has to be accurate. |
| `stl/5-way_top_2.stl`, `stl/5-way-bottom_2.stl` | 5-way switch bezel and tented base (both versions) |
| `step/nipboard_left_assembly.step` | Original plate, case and 5-way parts as one STEP assembly. There is no STEP of the bezel version. |
| `images/` | Renders and the annotated top view, all of the original version |
| `concepts/` | Views from designing the display bezel. They predate the encoder knob. |
| `config/`, `boards/shields/nipboard/`, `build.yaml` | ZMK firmware for both halves. See [FIRMWARE.md](FIRMWARE.md) for flashing, the pin map and wiring. |

## Adjusting the design

Each model file has a **Params** spreadsheet. Change a value and the model updates. The bezel version has these cells plus [a few of its own](#display-bezel-version).

| Cell | Default | Controls |
| --- | --- | --- |
| `Plate_T` | 2.3 | Top plate thickness (mm). Everything cut from the plate's top face follows it. |
| `TP_X`, `TP_Y` | 87.481, 12.793 | Trackpoint hole centre: where the plate strips cross at the bottom-left corner of the middle-row, rightmost-column key |
| `TP_Dia` | 4 | Trackpoint hole diameter (mm). Up to about 6.5 still clears the switch cutouts. |
| `FW_X`, `FW_Y` | 67, -11 | 5-way position: centre of the bottom-front edge of the switch face, on the plate |
| `FW_Aim` | -15.5 | Direction the 5-way stick points, in degrees (0 = +X). The default aims at the main thumb key. |
| `FW_RecessDepth` | 0.4 | Depth of the pocket that locates the 5-way base (mm) |
| `TPM_Spacing` | 19.5 | Distance between the trackpoint module's two mounting holes (mm). 19.5 suits the Lenovo T460s module. |
| `TPM_Angle` | -37.5 | Angle of the line through those holes (deg). At -37.5 the T460s flex and controller board lie flat under the nice!nano without hitting anything. |
| `TPM_OffAlong`, `TPM_OffAcross` | 0, 0 | Shift of the hole pair from the stick axis, along and across that line (mm) |
| `TPM_PostH` | 3.5 | Post height above the case floor (mm). The module's underside sits on the posts. |
| `TPM_PostOD` | 5 | Post outer diameter (mm) |
| `TPM_HoleDia` | 2.2 | Screw hole through post and floor (mm). 2.2 is M2 clearance. |
| `TPM_CboreDia`, `TPM_CboreDepth` | 4.2, 2 | Counterbore for the screw heads on the case underside (mm) |
| `TPM_CapTop` | 12 | Height of the top of the trackpoint cap (mm, 0 = plate underside). The stem extension is sized from this. |
| `TPM_NotchR` | 4.75 | Radius of the trackpoint keep-out: the four surrounding keycaps must be cut back to this (mm) |
| `Nano_Z` | 4.18 | Height of the nice!nano PCB underside (mm). 4.18 = Mill-Max 315 low-profile sockets and 3320 pins in the 2 mm recess. |
| `View_Z` | 7.3 | Height of the nice!view PCB underside (mm): a 5 mm socket plus a 2 mm header |

The 5-way recess, its wire hole and the reference 5-way parts all follow `FW_X`, `FW_Y` and `FW_Aim`. The trackpoint posts, module, stem extension, cap and keep-out follow `TP_X`, `TP_Y` and the `TPM_*` cells, so they stay lined up with the plate hole. Switches and keycaps follow `Plate_T`.

## Display bezel version

![Display bezel, before the encoder knob was added](concepts/flush_bezel.png)

A bezel covers the nice!view and sits flush with the right and back sides of the case. The picture was taken before the encoder moved and the knob was added.

- **Fit:** four tongues press into the plate and two into the right case wall, with 0.05 mm clearance per side. Print the bezel and plate first to test the fit before printing the case.
- **Plate:** the five plate screw holes are gone. A 1.2 mm ledge in the case supports the plate along the thumb and right side. The two trackpoint module screws stay.
- **Opening the case:** pull the bezel off, then put a flat screwdriver (up to about 6 mm wide and 1.2 mm thick) in the pry notch at the plate's right edge. Go gently, because the case wall is only 1 mm thick at the slot beside the notch.
- **Encoder knob:** 17.2 mm across and 14.3 mm tall, with a bore for a 6 mm D-shaft. At rest it clears the plate by 1.0 mm, the case by 1.0 mm and the bezel by 0.6 mm.
- **Encoder travel:** the 1 mm gap under the knob suits an EC11 with about 0.5 mm of push travel. Some have about 1.5 mm, and the knob would then hit the plate before it clicks. For those, raise `Knob_Base` to `Plate_T` + 2.

These cells are only in `cad/nipboard_left_bezel.FCStd`:

| Cell | Default | Controls |
| --- | --- | --- |
| `Knob_Dia` | 17.2 | Encoder knob diameter (mm) |
| `Knob_Top` | 17.61 | Height of the top of the knob (mm, 0 = plate underside). Level with the top of the 5-way switch. |
| `Knob_Base` | `Plate_T` + 1 | Height of the bottom of the knob (mm, 0 = plate underside) |
| `Knob_Fit` | 0.1 | Clearance between the knob bore and the D-shaft, per side (mm). Raise it if the print is too tight. |
| `Knob_Relief` | 0.6 | Gap between the knob and the bezel (mm). Keep it under 1.0 or it cuts the thin wall in front of the display. |
| `Enc_X`, `Enc_Y` | 113.99, -7.197 | Encoder axis. Moves the plate hole, case support block, EC11, knob and bezel cutout together. |

The bezel's basic shape is fixed. Only its cutout for the knob follows the cells.

## Trackpoint module mount

![Section through the trackpoint posts](images/render_trackpoint_section.png)

The trackpoint module (a Lenovo T460s in the model) screws to two posts on the case floor, directly under the plate's trackpoint hole. A stem extension carries the stick up through the plate and between the keycaps to the red cap.

- The screws go in from under the case through a 1 mm floor and the 3.5 mm post. Use M2 × 6 mm if the bracket holes are threaded, otherwise M2 × 8 mm with a nut on top of the bracket. The heads sit in 4.2 mm counterbores, flush with the underside.
- The holes are 19.5 mm apart, either side of the stick, to suit the T460s. The posts are turned to -37.5° so the module's flex and controller board lie flat under the nice!nano. The nearest parts are the JST connector (2.2 mm away) and the switches above (2.4 mm). For a different module, set the `TPM_*` cells to match it.
- The stem extension (`TrackpointExtension`) has three parts: a 5 mm sleeve over the 2.2 mm square stick, a 2.4 mm shaft through the 4 mm plate hole (0.8 mm clearance all round), and a 2.2 mm square pin for the cap. It runs from z -4.5 to 11 and follows `TPM_PostH` and `TPM_CapTop`. A 2.4 mm steel rod with printed or brass end pieces will be stiffer than a printed shaft.
- The sleeve's 2.3 mm square hole leaves 0.87 mm of wall at the corners, and the top of the sleeve is 1 mm thick. It clears the plate by 1 mm and the switches by 1.7 mm. The pictures still show the earlier 3.6 mm sleeve, which had only 0.17 mm of wall at the corners.
- The sleeve is too wide for the plate hole. Push the extension onto the stick before you fit the plate, then add the cap from above.
- The cap top is at z 12, about 1 mm above the highest point of the home-row keycaps. The four keycaps around it (F, G, V, B) need their corners cut back to the red keep-out cylinder (radius 4.75 mm). In the model they're shown uncut, so the cap overlaps them.

![Trackpoint cap between the four keycaps](images/render_trackpoint_closeup.png)

## Components in the model

![Inside the case with the plate and keys hidden](images/render_components_inside.png)

Everything sits in the **Components** group. Each part is placed where it goes in the build:

- **Switches and keycaps**: Choc V2 switches with the flange on the plate, and KLP Lamé caps on them.
  - Top row: Saddle Tilted, high edge away from the home row.
  - Bottom row: Saddle Tilted, turned 180°.
  - Home row: Saddle, with Saddle Homing on F.
  - Thumbs: Saddle in KLP's Choc size (17.5 × 16.5 mm). Two 18 mm caps would overlap by up to 1.5 mm at the thumb keys. The Choc-size ones clear each other by 0.2 mm.
- **nice!nano**: components facing down and USB-C toward the back wall, on Mill-Max low-profile sockets in the plate recesses.
- **nice!view**: header in the plate slot, with the display over the nano. It clears the nano by 0.5 mm, and its top is at z 9.2, 1.2 mm above the case walls.
- **EC11 encoder**: bushing up through the 7 mm hole, with its frame against the plate underside. The model has a 15 mm shaft.
- **Battery**: a 755060 cell in the floor pocket, with its leads through the wall notch.
- **JST connector**: a basic JST PH 2-pin pair in the holder, sized to its 5.85 mm and 4.85 mm slots.
- **5-way switch**: a basic 10 × 10 mm switch in the bezel pocket.

Sources and licences are in [cad/parts/README.md](cad/parts/README.md). Some models are CC BY-NC-SA, so the file is for non-commercial use.

![Controller, display and encoder](images/render_controller_closeup.png)

## Fit check

Every part was checked against the plate, the case and the other parts. These need a decision from you:

| Where | What the model shows | Suggested fix |
| --- | --- | --- |
| Switches in the plate | Choc V2 clips are made for a ~1.2 mm plate. In the 2.3 mm plate they can't latch, so each switch is held only by friction. | Pocket the plate underside around each cutout, about 15.5 mm square and 1.1 mm deep, to leave a 1.2 mm web. Or glue the switches. |
| Encoder legs and pins | They reach z -10.2, 0.7 mm into the case floor. (The support block, `Pad012`, was also too tall. Its top is now at z -6.6 in both versions, so the encoder body fits.) | Trim the legs and pins by 1 mm. |
| USB-C notch | With the usual socket stack, the nano's USB-C receptacle spans z 2.6 to 5.8. A plug centred in it bottoms out about 0.1 mm below the notch floor at z 3.0. | Lower the notch floor to about z 2.4, or raise the nano with taller sockets (`Nano_Z` about 4.6). |
| Battery under the keys | The battery top is at z -3.5. The switches' centre posts come down to z -2.9, only 0.6 mm above it (their pins stop 1.4 mm above). | Keep the hand-wiring over the battery flat, or use a thinner cell. |
| Battery pocket | 62 × 50.5 mm fits a nominal 60 × 50 cell. Some sellers list 755060 cells at up to 62 × 50.5 mm, which would leave no room. | Measure your cell. |
| Trackpoint keycaps | The cap overlaps the corners of the F, G, V and B caps. | Cut those corners back to a 4.75 mm radius around the stick (the red keep-out). |

Two overlaps in the model aren't real:

- The switch model's stem cross is 0.13 mm wider than the keycap socket, so each cap and switch overlap by 2 to 4 mm³ at the stem.
- The KLP STEP files contain self-intersecting surfaces. Keycap clashes were therefore measured by slicing, not with 3D booleans.

## Changes since the prototype

- Moved the model to FreeCAD 26.3. Sketches that hung off faces now attach to their body's base planes at the same positions. Every body recomputes identical to the prototype.
- Added a trackpoint hole. A 4 mm hole leaves 1.5 mm of plate to the nearest switch cutout, and the case has nothing under it.
- Placed the tented 5-way switch on the plate next to the thumb keys. Its base sits in a 0.4 mm locating recess, and the wires pass through a 5.6 × 4.2 mm hole under the opening in the base. It keeps at least 1.5 mm from 18 × 18 mm keycaps and stands about 15 mm above the plate surface.
- The ledge under the plate's front edge stood 1.2 mm too tall and pushed into the plate. It now stops at the plate's underside.
- Added reference models of every component (see [Components in the model](#components-in-the-model)). To fit the T460s trackpoint, the post spacing went from 19 to 19.5 mm, the post angle from -13° to -37.5°, and the post height from 4 to 3.5 mm. The case STL and STEP are updated to match.
- Lowered the encoder support block by 1.4 mm so the EC11 can sit against the plate. The case STLs and the STEP are updated to match.
- Added the [display bezel version](#display-bezel-version), with its own plate, case, bezel and encoder knob.

## Still to check

- The bezel and knob haven't been test-printed. In the model, the bezel comes within 0.07 mm of the ends of the nice!nano's pins, so trim any that stick up.
- The plate meets the case walls with no gap, which can be too tight on an FDM printer.
- The JST pair is a basic model sized to the holder. Check it against your actual connector.
- The nice!nano is assumed to face components-down (the usual way under a nice!view). If you flip it, its USB-C moves up 1.6 mm, and the nice!view has to go about 1 mm higher.
- The 1×5 socket recess for the nice!view is 12.65 mm long, while a 5-pin strip is 12.7 mm. It will be a light press fit.
- One trackpoint screw counterbore overlaps the edge of the shallow recess on the case underside. Check that it prints cleanly.
- In the CAD preview, the 5-way bezel is shown with its sloped edge at the top. This only affects how the preview looks, not the printed parts.
