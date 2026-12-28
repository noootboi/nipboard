# Component models

`cad/nipboard_left.FCStd` contains models of the parts that go into the board, so fit and clearance can be checked in CAD. This page lists where each model comes from, who made it, its licence, and how it is placed.

## Parts

| Part | Source file | Source (repo @ commit) | Author and licence | Objects in the FreeCAD file |
|---|---|---|---|---|
| Key switch, Kailh Choc V2 (PG1353) | `switch-model/out/choc-v2-switch.step` | [seigi-kbd/choc-v2-lp-keycap @ 8d989d1](https://github.com/seigi-kbd/choc-v2-lp-keycap/tree/8d989d1bd40d7d508783dd4be414f7b9e91aa49b) | seigi-kbd, MIT | `Src_ChocV2`, plus 20 links `SW_*` in group "Key switches" |
| Keycaps, KLP Lamé | `STEP/MX Stem + MX Size/MX_Stem_MX_Size_Saddle.step`, `MX_Stem_MX_Size_Saddle_Tilted.step` and `MX_Stem_MX_Size_Saddle_Homing.step`; `STEP/MX Stem + Choc Size/MX_Stem_Choc_Size_Saddle.step` | [braindefender/KLP-Lame-Keycaps @ 3caf62e](https://github.com/braindefender/KLP-Lame-Keycaps/tree/3caf62e1c61e7dacdc04fd7d99e9c9c829dc0945) | braindefender, CC BY-SA 4.0 | `Src_KLP_saddle`, `Src_KLP_tilted`, `Src_KLP_homing` and `Src_KLP_chocsize`, plus 20 links `KC_*` in group "Keycaps" |
| nice!nano v2 | `3d_models/Nice_Nano_V2.step` | [infused-kim/kb_ergogen_fp @ bb80a20](https://github.com/infused-kim/kb_ergogen_fp/tree/bb80a207d8a6fa7b9245caad2c2d97e2adc2f612) | infused-kim, CC BY-NC-SA 4.0 | `NiceNano` in group "Controller", with `NanoSpacerL`, `NanoSpacerR`, `NanoSocketL`, `NanoSocketR` and `NanoPins` |
| nice!view | `3d_models/Nice_View.step` | [infused-kim/kb_ergogen_fp @ bb80a20](https://github.com/infused-kim/kb_ergogen_fp/tree/bb80a207d8a6fa7b9245caad2c2d97e2adc2f612) | infused-kim, CC BY-NC-SA 4.0 | `NiceView` in group "Display", with `ViewSocket`, `ViewHeader` and `ViewPins` |
| T430 trackpoint cap | `3d_models/trackpoint/TP_Cap_Green_T430.step` | [infused-kim/kb_ergogen_fp @ bb80a20](https://github.com/infused-kim/kb_ergogen_fp/tree/bb80a207d8a6fa7b9245caad2c2d97e2adc2f612) | infused-kim, CC BY-NC-SA 4.0 | `TrackpointCap` |
| EC11 rotary encoder, push switch, 15 mm shaft | `Extras/ScottoKicad/3dmodels/ScottoKeebs_Scotto.3dshapes/EC11.step` | [joe-scotto/scottokeebs @ 49c7102](https://github.com/joe-scotto/scottokeebs/tree/49c7102752b062a94b3378fcd132633b5dd2605d) | Joe Scotto (ScottoKeebs), CC BY-NC-SA 4.0 | `EC11` in group "Rotary encoder" |

The right-half files (`cad/nipboard_right.FCStd` and `cad/nipboard_right_bezel.FCStd`) hold the same shapes. Their right-hand copies end in `_R` and are links to the left ones, moved and rotated but not mirrored. The keycap meshes in `stl/keycaps/` are modified copies. See the README there.

### Notes on the models

**Choc V2 switch.** This is an unofficial mockup drawn from Kailh's datasheet CPG135301D01. Its stem cross (1.30 mm) is wider than the keycap's socket slot (1.17 mm). CAD therefore shows a small overlap at the stem. It is not a real problem.

Its clips are simplified too. They sit 0.25 mm below the flange, but the datasheet puts them 1.65 mm below. They are also on the two sides in line with the main pin, while the datasheet shows them on the other two. So the model's clips overlap the plate in CAD. The pockets under the plate follow the datasheet.

**KLP Lamé keycaps.** The caps are laid out like this:

- Top row: Saddle Tilted, with the high edge away from the home row.
- Bottom row: Saddle Tilted, turned 180°.
- Home row: Saddle, except F (column 4, home row), which is Saddle Homing.
- Both thumbs: Saddle in Choc size (17.5 × 16.5 mm), because 18 mm caps overlap at this thumb spacing.

These STEP files contain self-intersecting surfaces (the OpenCascade BOP check reports SelfIntersect and InvalidCurveOnSurface). Boolean cuts on them are unreliable. The trackpoint notch is therefore shown as a keep-out cylinder (`TrackpointKeepOut`) rather than cut into the caps.

### Basic models made for nipboard

These have no third-party source:

- `Battery`: a 755060 cell, 7.5 × 50 × 60 mm (a 55 mm cell plus a 5 mm protection board). Its leads go through the wall notch.
- `JST_PH`: a JST PH 2-pin pair, drawn as boxes sized to the holder's 5.85 mm and 4.85 mm gaps.
- `FiveWaySwitchMeasured`: the owner's switch as measured, with a 10 × 10.5 × 2.35 mm body and a 6.4 mm stick, held by `FiveWayCap`. The first model, `FiveWaySwitch`, and its old holder are still in the files, hidden.
- The sockets, spacers, pins and header (`NanoSpacerL`, `NanoSpacerR`, `NanoSocketL`, `NanoSocketR`, `NanoPins`, `ViewSocket`, `ViewHeader`, `ViewPins`).
- `TrackpointExtension`: a 5 mm sleeve over the 2.2 mm square stick, a 3.0 mm shaft through the plate, and a 2.2 mm square pin for the cap.
- `TrackpointModule`: a Lenovo T430 module, made by `cad/scripts/set_trackpoint_t430.py`. See the next section.
- `PowerSwitch` (SS12D00 slide switch) and `ResetButton` (6 × 6 mm tactile): nominal models, made by `cad/scripts/add_switches.py`.
- `TrackpointKeepOut`.

### Trackpoint module (Lenovo T430)

No exact drawing or 3D model of this module was found, so the model is put together from these sources:

| Dimension | Value (mm) | Source |
|---|---|---|
| Mounting holes, either side of the stick | 19 apart, M2 thread | Measured by [hbar on deskthority](https://deskthority.net/viewtopic.php?t=11353), on a module listed as "apparently" for the W530, T530, T430, T430s and X230 |
| Four more threaded holes | 20.9 apart, about 3.5 and 9.5 from the line of the first two | Same |
| Underside of the bracket to the top of the stem | 5.0, of which 2.5 is bracket and platform | [infused-kim/kb_trackpoint_extension](https://github.com/infused-kim/kb_trackpoint_extension), `green_t430` |
| Stem | 2.2 square | Same |
| Bracket width | 25.5 | [infused-kim/kb_ergogen_fp](https://github.com/infused-kim/kb_ergogen_fp), T430 footprint. Both photos agree |
| Bracket length, board outline (29.0 × 15.7) and its position | | Scaled from two photos, using the 19 mm holes: the [T430 pinout photo](https://deskthority.net/wiki/TrackPoint_Hardware) and hbar's. They agree to about 0.4 mm |
| Thickness of the bracket (0.6), the board (1.0) and the chips (1.2) | | **Assumed.** Not found anywhere |

The T430 footprint's own outline puts the bracket about 2 mm further from the board than both photos show. The model follows the photos.

## How they're placed

z = 0 is the underside of the plate. Placements are driven by these cells of the `Params` spreadsheet:

| Cell | Value | What it drives |
|---|---|---|
| `Plate_T` | 2.3 | Plate thickness. Sets the height of the switches and keycaps. |
| `Clip_Web` | 1.5 | Plate left above the switch-clip pockets. Pocket depth is `Plate_T` − `Clip_Web`. |
| `Nano_Z` | `Plate_T` + 2 | Underside of the nice!nano PCB: 2 mm above the plate, on the plastic of its pin headers. Components face up. |
| `View_Z` | 8.4 | Underside of the nice!view PCB. It clears the USB-C connector below it by 0.37 mm at the flex cable. |
| `TP_X`, `TP_Y` | | Trackpoint stick axis. Sets the position of the module, extension, cap and keep-out. |
| `TPM_Spacing` | 19 | Distance between the module's mounting holes (the T430 hole spacing). |
| `TPM_Angle`, `TPM_PostH` | 0, 3 | Module rotation and post height. At 0 the module sits square to the case on both halves, with its board toward the thumb keys. |
| `TPM_CapTop` | 12 | Top of the trackpoint cap. The extension length follows from it. |
| `TPM_NotchR` | 4.75 | Radius of the trackpoint keep-out cylinder. |
| `FW_X`, `FW_Y`, `FW_Aim`, `FW_RecessDepth` | | Position, stick direction and base depth of the 5-way switch and its holder. The holder's shape is fixed, for `Plate_T` 2.3 and `FW_RecessDepth` 0.4. |

- Switches sit at z = `Plate_T` − 2.5, so the flange rests on the plate top.
- Flat keycaps sit at `Plate_T` + 3.1 and tilted ones at `Plate_T` + 3.6. The cap's stem bottom rests on the floor of the switch's stem well.
- Components that use these values follow the cells when they change. These parts are fixed and do not follow any cell: the nice!nano and nice!view x/y position, the EC11, the battery and the JST.

## Licences

The `.FCStd` file embeds copies of these shapes, so their licences apply to it:

- The nice!nano, nice!view, trackpoint cap and EC11 models are [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). They may only be shared non-commercially and under the same licence.
- The KLP Lamé keycap shapes are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- The Choc V2 switch model is [MIT](https://opensource.org/license/mit).

The third-party shapes were only moved and rotated, never changed.

MIT notice for the switch model:

```
MIT License

Copyright (c) 2026 seigi-kbd

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
