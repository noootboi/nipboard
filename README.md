# nipboard

A wireless split keyboard with a trackpoint. Only the left half is modeled so far.

![Top view of the left half](images/layout_top_view.png)

![Assembly](images/render_assembly_iso.png)

## Hardware

- Kailh Choc switches on a 19 mm pitch: 18 keys plus 2 thumb keys per half
- nice!nano (clone) controller and nice!view display, mounted on top of the plate on hot-swap (quick-disconnect) pins
- 755060 3000 mAh Li-ion battery with a 2-pin JST connector
- Power switch and reset button on the edge with the USB-C port
- Rotary switch under the controller, through a 7 mm hole in the plate
- Tented 5-way switch next to the thumb keys
- Trackpoint module, with its stick coming up between four keys

## Files

| Path | What it is |
| --- | --- |
| `cad/nipboard_left.FCStd` | Current design: top plate, case, and 5-way parts in place for reference. Needs FreeCAD 26.3 or newer. |
| `cad/prototype/top_plate.FCStd` | Original prototype (FreeCAD 1.0), unchanged |
| `stl/nipboard_left_plate.stl` | Top plate, ready to print |
| `stl/nipboard_left_case.stl` | Case, ready to print |
| `stl/5-way_top_2.stl`, `stl/5-way-bottom_2.stl` | 5-way switch bezel and tented base |
| `step/nipboard_left_assembly.step` | Plate, case and 5-way parts as one STEP assembly |
| `images/` | Renders and the annotated top view |
| `config/`, `boards/shields/nipboard/`, `build.yaml` | ZMK firmware for both halves. See [FIRMWARE.md](FIRMWARE.md) for flashing, the pin map and wiring. |

## Adjusting the design

The file has a **Params** spreadsheet. Change a value and the model updates.

| Cell | Default | Controls |
| --- | --- | --- |
| `Plate_T` | 2.3 | Top plate thickness (mm). Everything cut from the plate's top face follows it. |
| `TP_X`, `TP_Y` | 87.481, 12.793 | Trackpoint hole centre: where the plate strips cross at the bottom-left corner of the middle-row, rightmost-column key |
| `TP_Dia` | 4 | Trackpoint hole diameter (mm). Up to about 6.5 still clears the switch cutouts. |
| `FW_X`, `FW_Y` | 67, -11 | 5-way position: centre of the bottom-front edge of the switch face, on the plate |
| `FW_Aim` | -15.5 | Direction the 5-way stick points, in degrees (0 = +X). The default aims at the main thumb key. |
| `FW_RecessDepth` | 0.4 | Depth of the pocket that locates the 5-way base (mm) |
| `TPM_Spacing` | 19 | Distance between the trackpoint module's two mounting holes (mm) |
| `TPM_Angle` | -13 | Angle of the line through those holes (deg). The default runs parallel to the key rows. |
| `TPM_OffAlong`, `TPM_OffAcross` | 0, 0 | Shift of the hole pair from the stick axis, along and across that line (mm) |
| `TPM_PostH` | 4 | Post height above the case floor (mm). The module's underside sits on the posts. |
| `TPM_PostOD` | 5 | Post outer diameter (mm) |
| `TPM_HoleDia` | 2.2 | Screw hole through post and floor (mm). 2.2 is M2 clearance. |
| `TPM_CboreDia`, `TPM_CboreDepth` | 4.2, 2 | Counterbore for the screw heads on the case underside (mm) |

The 5-way recess, its wire hole and the reference 5-way parts all follow `FW_X`, `FW_Y` and `FW_Aim`. The trackpoint posts and the reference stem follow `TP_X` and `TP_Y`, so they stay lined up with the plate hole.

## Trackpoint module mount

![Section through the trackpoint posts](images/render_trackpoint_section.png)

The trackpoint module screws to two posts on the case floor, directly under the plate's trackpoint hole. Its stem is extended so it reaches up through that hole and above the keycaps.

- The screws go in from under the case. An M2 × 6 mm pan- or socket-head screw passes through 1 mm of floor and the 4 mm post, then threads into the module bracket. Its head sits in a 4.2 mm counterbore, flush with the underside. If your module's holes aren't threaded, put a nut on top.
- The default hole pattern is two holes 19 mm apart, either side of the stick, which suits the common ThinkPad modules. Set the `TPM_*` cells in Params to match your module.
- There's room for a module up to 16 mm wide and 54 mm long (along the hole line) without touching any other case feature. At 20 mm wide, the length drops to 21 mm.
- The red cylinder in the CAD file shows where the stem extension runs. It's for reference only and isn't part of any printed file.

## Changes since the prototype

- Moved the model to FreeCAD 26.3. Sketches that hung off faces now attach to their body's base planes at the same positions. Every body recomputes identical to the prototype.
- Added a trackpoint hole. A 4 mm hole leaves 1.5 mm of plate to the nearest switch cutout, and the case has nothing under it.
- Placed the tented 5-way switch on the plate next to the thumb keys. Its base sits in a 0.4 mm locating recess, and the wires pass through a 5.6 × 4.2 mm hole under the opening in the base. It keeps at least 1.5 mm from 18 × 18 mm keycaps and stands about 15 mm above the plate surface.
- The ledge under the plate's front edge stood 1.2 mm too tall and pushed into the plate. It now stops at the plate's underside.

## Still to check

- The plate is 2.3 mm thick, but Choc switches clip into about 1.2 mm. They'll be held by friction or glue.
- The plate meets the case walls with no gap, which can be too tight on an FDM printer.
- The block under the rotary switch leaves 5.2 mm for the switch body. Compare that with your encoder's datasheet.
- The four keycaps around the trackpoint will probably need their corners notched.
- With 4 mm posts, the module bracket sits about 5.5 mm below the plate's underside. Check that the module and its sensor stay clear of the switch pins and wiring above it. If they don't, lower `TPM_PostH`.
- In the CAD preview, the 5-way bezel is shown with its sloped edge at the top. This only affects how the preview looks, not the printed parts.
