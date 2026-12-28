# nipboard revision: progress

Request (22 December 2026): "Revise the entirety of the 3d model, firmware and pcb. split each of these steps into smaller actions first and have an advisor agent overseeing everything to prevent heavy looping and mistakes. allow for frequent context resets."

Read as: check every part of the CAD, PCB and firmware, and fix what is wrong or missing. Start point: branch `pcb-rebuild` at `de23c11`.

## Starting again after a context reset

1. Read this file only. Then do the first step below without a tick.
2. Read just the files that step names.
3. When a step is done, tick it and add its result under **Results** in one to three lines, before starting the next.
4. At each gate (G), send the advisor the results since the last gate, and wait for the answer. In a new session, start a new advisor and give it this file.

## Rules

- **Two tries.** If a fix fails twice, stop and ask the advisor. If its answer fails too, move the step to **Parked** and go on.
- **One change at a time**, and run that part's checks after each.
- An audit step changes nothing. It only adds findings.
- Never print `.kicad_pcb`, `.kicad_sch` or the JSON data files.
- CAD work happens on new files in `cad/revision/`. Never save over an existing `.FCStd`, `.stl` or `.step`: ask the owner first.
- `C:\nipboard v2\nipboard` is read only. Don't touch `main`. Commit and push only when the owner asks.
- PCB files come from the scripts: change `make_schematic.py`, `make_board.py` or `route.py`, not their output.
- Decided, don't reopen: 1.2 mm board, JST SH, solder jumpers, original version (not bezel).
- Nothing has been tried on real parts, so never write that it works, only what was checked.
- Each CAD fix is a script that edits a copy, as `cad/scripts/fix_plate_holes.py` does. For the right half, run it on a copy of the right PCB model: its printed parts mirror the left bodies inside that file. Don't run `make_right_half.py`: it overwrites `cad/` and `stl/`.
- Router: `C:\nipboard v2\tools\freerouting\freerouting-cli.exe`. Two routing runs at most.
- S1 is at (121.14, -7.50) and S2 at (95.40, 47.24). If either has to move more than 0.1 mm, ask the advisor first: no script makes their case openings.
- Don't change a TrackPoint direction flag: that can't be settled without the hardware.
- Any command over a minute: split it into parallel parts. Opening a model is slow, so extract its shapes once (`.brep`) and work on those.
- `make_board`, `route`, `check_fit` and `check_sides` use KiCad's Python (`C:\Program Files\KiCad\9.0\bin\python.exe`). Everything else uses FreeCAD's (`C:\Program Files\FreeCAD 26.3\bin\python.exe`).

## Steps

### 0. Set up
- [x] 0.1 Read the docs, firmware and scripts list
- [x] 0.2 Run every existing check for a baseline
- [x] G0 Advisor checks this plan: go, with changes (made below)
- [x] 0.3 Ask the owner. Answered: friction fit, commits and push, and the floor fixes in a copy of the hand-wired case

### A. 3D model (files: `cad/nipboard_left_pcb.FCStd`, `cad/nipboard_right_pcb.FCStd`)
- [x] A1 Audit: every printed body is valid, one closed solid, and recomputes without errors
- [x] A2 Audit: what differs between the PCB copies and the main models, and left against right
- [x] A3 Audit: plate against case: side gap, what the plate rests on, what holds it down
- [x] A4 Audit: every part against every other part, for overlaps and gaps under 0.3 mm
- [x] A5 Audit: power switch slot, reset hole, their supports, USB-C opening, battery pocket and lead path
- [x] A6 Audit: thin walls and printability of plate, case and 5-way parts
- [x] G1 Advisor picks which findings to fix, and in what order (see Advisor's decisions)
- [x] A7 Fix them in `cad/revision/*_rev3.FCStd` with `cad/scripts/revise_pcb_case.py`, run inside FreeCAD on the left copy, then the right
  - [x] A7a Gap between plate and wall: made, then taken out again. The owner wants a friction fit
  - [x] A7b Groove, wider slot and lower, deeper recess for S1
  - [x] A7c Plug the three floor holes
  - [x] A7d Shorten the underside recesses
  - [x] A7e Snap ridges: not needed, the plate is a friction fit
  - [x] A7f Hide the old switch and button; note on the thumb switch
- [x] A8 Run the same scripts on the right PCB model, and repeat A1, A3 and A4 on both, plus: does the plate with its board go straight down into the case
- [x] A9 Export the PCB version's STLs (there are none yet) and check them with `check_stl.py`
- [x] A10 Look at both halves from two angles

### B. PCB (files: `pcb/`)
- [x] B1 Audit: each footprint against its maker's drawing, one at a time. No drawing after two searches: record "unconfirmed" and go on
  - [x] S1, S2, J3 and J4, diode: same pads as KiCad's own footprints, correctly mirrored on the other face
  - [x] Choc socket: matches Kailh's drawing (3.0 mm holes, 2.6 mm pads, 1.85 mm body)
  - [x] nice!nano and nice!view pin order: right for genuine ones
- [x] B2 Audit: schematic against `WIRING.md` and the nice!nano's pinout, including the battery path: is RAW the same net as B+, and how to test that on a clone
- [x] B3 Audit: board against JLCPCB's limits (track, gap, hole, ring, hole to hole, edge, thin spots)
- [x] B4 Audit: printed labels, polarity marks, version name, both faces
- [x] G2 Advisor picks which findings to fix, and in what order (see Advisor's decisions)
- [x] B5 Fix them in the scripts, without routing
  - [x] B5a Split `labels()` from the aerial keep-out in `make_board.py`, rename "draft 2" to "rev 3", relabel the routed board, and confirm that only text changed
  - [x] B5b Try 1 mm labels on J5, except DOWN
- [x] B6 Take in any CAD change from A (positions, openings), then route once
- [x] B7 Remake `space_below.json` from the revised PCB models first: it doesn't know the S1 and S2 supports. Then run all the board checks, including the self-test and the 3D check against the revised CAD
- [x] B8 Make the order files (Gerbers, drill, parts list) and check them by looking at them
- [x] B9 Remake the paper fit test

### C. Firmware (files: `boards/`, `config/`, `scripts/`)
- [x] C1 Audit: settings and devices against the pinned ZMK and driver sources
- [x] C2 Audit: battery life: sleep, wake keys, TrackPoint and display power
- [x] C3 Audit: keymap layer by layer: dead keys, ways back, stuck layers
- [x] C4 Audit: TrackPoint direction and scaling, encoders, 5-way directions on both halves
- [x] G3 Advisor picks which findings to fix, and in what order (see Advisor's decisions)
- [x] C5 Fix them, with a case in `scripts/test_keymap.py` for each keymap change
  - [x] C5a C4-1: correct the "mounted mirrored" sentences. No flag changes
  - [x] C5b C3-1: Shift instead of the bootloader on the Function layer
  - [x] C5c C2-1: sleep after 30 minutes, in `config/nipboard.conf`
- [x] C6 Check pins with `scripts/check_wiring.py`. The builds run on GitHub, so they wait for the owner's go-ahead to push

### D. All three together
- [x] D1 Key positions agree between CAD, PCB and the firmware's ZMK Studio layout
- [x] D2 Pins agree between the board, the firmware and `WIRING.md`
- [x] D3 Update the docs that a change made wrong. `README.md` and `PRINTING.md` too, with the owner's OK (22 December 2026)
- [x] G4 Advisor reviews everything: go for handing it to the owner, no-go for printing the case or ordering yet
- [ ] D4 Ask the owner about saving over the PCB CAD files and merging into `main`. Committed and pushed as `dc14316`

### E. Board redo, rev 4 (asked 22 December 2026)

Request: "remove the jagged edges on the pcb and make sure it can fit the case with tolerances, then redo the entire pcb in kicad and opus 5.6 xhigh. use an advisor throughout and test every aspect extensively and exhaustively. Do not make mistakes."

Owner's choice: one straight left edge, with the case's three left ledges lowered in a new copy (case rev 4). Rev 3 files stay as they are.

- [x] E1 Find the cause: the edge copied every ledge of the case, in 317 tiny straight pieces, 0.39 mm from the wall
- [x] E2 Gate 1, advisor: go, with corrections (listed below)
- [x] E3 Case rev 4 with `cad/scripts/revise_pcb_case_rev4.py`: ledges, S1 posts (were -1.25) and S2 block to z -1.4, back strip trimmed 0.4 mm at board height, S2 block 0.1 mm thinner. 47493.1 -> 47362.8 mm³, valid, one solid, both halves the same
- [x] E4 Edge and openings in `pcb/scripts/outline.py` (corners with true arcs), `check_outline.py`
- [x] E5 New `positions_*.json` and `space_below.json` from the rev 4 case
- [x] E6 Gate 2, advisor: go, after changes to the net classes, keep-outs and checks (made)
- [x] E7 Schematic, footprints, placement, net classes, keep-outs, labels
- [x] E8 Route, pours, ground vias. The router stalled at 14 missing connections, so the board uses revision 3's tracks: 28 of 1275 pieces broke a rule and were laid again by `connect.py`, power tracks widened to 0.5 mm where there is room, 124 vias join the pours (were 9)
- [x] E9 All checks, old and new, on both halves: pass. The two self-tests notice all 9 + 9 planted faults
- [x] E10 Gate 3, advisor: no-go, then go after three changes, all made. A RAW via was 0.22 mm from the bare solder pads of GND, RESET and COL0: now 0.36 mm or more. No poured ground within 4 mm of the aerial (was 138 mm²). A second ground via at JL4, the left controller's only ground. `check_power.py` now tests all three and fails on the board from before. 121 vias join the pours now
- [x] E11 Order files (checked against the board, all nine layers and 451 holes), fit test, board in the CAD copies (nothing else in them changed), STLs, docs. Every check run again on the final board, one file, same hash before and after

Advisor's corrections to keep to:
- Ledges and supports at -1.4, not -1.2 or -1.3: a board can be 1.32 mm thick.
- S1, S2, J4, J6, R1, R2 and D19 to D23 keep their present places as fixed numbers. Don't move S2.
- S1's front pads 0.1 mm shorter. Column 0 keeps its trimmed pads. SW10 can take the full pad.
- Gap 0.5 mm or more to the plate's own wall, 0.65 or more beside ledges.
- Power class (wide): BAT_PLUS, RAW, VCC and the hole side of the jumpers, HOLE_A1, B1, A3, B3, A4, B4. Check it reaches the router.
- No vias or pads where the case touches the board, plus 0.5 mm. Tracks may cross there, under solder mask. Under the aerial no more than revision 3 had: 90 mm of track and 8 vias.
- Power tracks never below 0.25 mm, and no more than 0.25 ohm from the battery's lead to the controller (this replaces an earlier limit of 0.45 mm).
- 25 or more extra ground vias.
- `WIRING.md` needs a warning: S1 is rated 0.3 A, so no 500 mA charging through it.
- New checks: exact slices under the parts, a straight-down sweep of plate, board and parts, narrowest copper along the power path, outline faults in the self-test.

Routing, for the owner: the router was started **three** times on this layout, one more than the rule above allows: the real run (stopped after 23 minutes, 14 connections missing) and two short tests on a copy. The advisor's answer: no more starts without the owner's yes. The rest is done by scripts, two tries for each connection.

### F. Encoder wells, 5-way holders, inspection, rev 5 case (asked 23 December 2026)

Request: "fix all issues that you can, then use 10 subagents. 5 to create new possible versions of the 5 way switch holder, ensure that it is a solid fit and sturdy, you can change any and all aspects as long as it retains it's angle. then use 5 to inspect every other component of the 3d model for any improvements or issues. These models will be overseen by another 2 models". Later: faster, more subagents, and the second half in its own session.

- [x] F1 A4-3 fixed: `cad/scripts/revise_encoder_wells.py` cuts five wells, 1 mm deep, in the case floor under the encoder's legs. Copies: `cad/revision/nipboard_{left,right}{,_pcb,_bezel}_rev5.FCStd`, STLs `cad/revision/stl/*_rev5.stl`. All six cases valid, one solid, watertight, no overlap with the encoder. `check_case.py` and `check_3d.py` pass on the PCB pair. Only the case changed, so the rev 4 board still fits
- [x] F2 The bezel case still had the 0.5 mm floor strips (A6-1): filled in its rev 5 copies, now 1.5 mm
- [x] F3 The models had been grey since `42bcaec` (saved from the shell). `cad/scripts/restore_colours.py` put the colours of `737a5fa` back in the six rev 5 files
- [x] F4 All 21 pictures in `images/` rendered again from the rev 5 models and compared with the old ones
- [x] F5 Five holders in `cad/revision/fiveway/<name>/`, each with its own `NOTES.md`
  - Four pass on the computer: `b_onepiece`, `c_screwed`, `e_integral`, and `d_dovetail` after its one repair. `a_dropin` is "not ready": too weak even after its one repair. No design gets a second repair unless the owner picks it
- [x] F6 Comparison for the owner in `cad/revision/fiveway/README.md`, checked by the overseer and the advisor (24 December 2026). Recommended: `b_onepiece` if its test piece works, otherwise `e_integral`. **Waiting for the owner's choice.** Don't build a holder into the main models before that, and don't reopen a design unless the owner picks it
- [x] F7 Inspection of everything else, with its own overseer: `cad/revision/inspection/FINDINGS.md` (24 December 2026). Ten should-fixes hold up, no must-fix is open. Its own numbers F1 to F10 are not the steps of this list
- [x] F8 Asked the owner on 24 December 2026. Answers:
  - Docs: name the revision 5 cases, with the inspectors' small build-step corrections. Done in `README.md`, `PRINTING.md`, `pcb/PLAN.md` and `WIRING.md` (the encoder wires' loop)
  - The two recesses under the case have no purpose: fill them. **Withdrawn, see F15: they are for the tenting legs**
  - Holder: the strongest design, and the plate may change. The owner makes the final choice from the comparison
  - Findings: apply every should-fix that the inspection session has verified, as new revision files. Only list the nice-to-haves
  - Getting the plate out: 5 to 6 mm push holes in the case floor. The friction fit stays as it is
  - When holders and docs are done and checked: commit on a new branch from `origin/main`, push, open a pull request. The owner merges
  - The PCB models in `cad/` are replaced only once the holder is chosen
  - Their 5-way switch, measured ("about"): body 10 x 10.5 x 2.35 mm, legs 1.5 mm out from each side, round boss 5.3 mm across on the front, stalk 6.38 mm tall. The 10.5 runs along the sides the legs come out of (confirmed the same day), which is what all five holders assume. Every holder must fit this switch first
- [x] F9 Case revision 6, all six cases, with the four verified case fixes: `cad/scripts/revise_case_rev6.py`, made on copies of revision 5, which is unchanged
  - Both recesses filled, two push holes, a channel for the battery's leads, and in the hand-wired cases a post under the inner thumb key
  - Every step changed the volume by exactly what the inspection measured. All six: valid, one solid, same size outside, watertight STL
  - PCB pair: `space_below.json` made again (179 values changed, none to less room), then `check_fit.py`, `check_case.py` and `check_3d.py` pass
  - Sliced with OrcaSlicer: no supports needed. What is left are bridges of up to about 11 mm over the openings in the walls, and two rings 1 mm wide in the screw counterbores
  - Docs name revision 6 and have new steps for the battery, the wires' slack, getting the plate out and a thumb keycap test. Three pictures rendered again
  - Left for the plate batch, after the choice of holder: encoder hole 7.4 mm, TrackPoint shaft 3.0 mm
- [x] F10 On branch `case-rev6`, from `origin/main`, for a pull request that the owner merges. The six rev 5 models go in as well, because the scripts need them, but not their STLs, so that nobody prints the wrong case
- [x] F11 Sixth holder, `cad/revision/fiveway/f_compact`, for a small footprint (25 December 2026): made and checked in the model, then made stronger at the owner's request, still without screws: lowest safety factor 1.35 / 1.16 at 20 N. **The owner chose this one on 25 December 2026, provided its printed test piece works**
- [x] F12 Plate revision 7, all six models: `cad/scripts/revise_plate_rev7.py`, made on copies of revision 6, which is unchanged (25 December 2026)
  - This holder in the plates of all three versions, encoder hole 7.4 mm, TrackPoint shaft 3.0 mm with a 0.6 mm fillet. The case stays revision 6
  - On the advisor's advice also the plate's TrackPoint hole, 4.0 to 4.5 mm. That leaves 0.75 mm around the thicker shaft instead of 0.5, and 1.28 mm of plate beside the hole
  - Plate: holes -18.08 mm3, holder +613.96 mm3, equal to a separate trial. All six valid, one solid, same outline. No other part changed
  - Fit: cap to the nearest keycap 3.08 mm, case 2.59, board 1.08. The encoder and switch overlap nothing. Seven STLs, all watertight. The left plate and the extension sliced without supports
  - The old base, bezel and switch are hidden in the group `OldFiveWay2`. `check_3d.py` and `export_for_render.py` still look for them by name, so the pictures in `images/` show the old holder, and `space_below.json` was not made again (done since, see F13)
- [x] F13 The owner printed and tried the test piece: "Works, replace them" (26 December 2026). Plate revision 7 in case revision 6 is now the main model
  - Replaced: the six models in `cad/`, and the plates, cases and trackpoint extension in `stl/`. New there: the 5-way caps and the PCB version's cases. Only the document's name inside each model differs from its `rev7` file
  - The scripts that look for the old holder by name (`check_3d.py`, `survey_below.py`, `extract_positions.py`, `add_sockets.py`, `export_for_render.py`) now find the new one, and still work on older models
  - Checks on copies of the new main models: all six valid, one solid per printed part, the same after a forced recompute. `check_stl`, `check_case`, `check_3d` and `check_fit` pass. `space_below.json` came out identical
  - `positions_left.json` and `positions_right.json` still hold the old holder's clips, on purpose: the board was designed round them
  - All the pictures in `images/` are rendered again, and the README and PRINTING follow the new models
  - Left for the owner: the four old 5-way STLs in `stl/`, and `step/nipboard_left_assembly.step`, which is out of date. `make_right_half.py` doesn't know the new holder, so it must not be run
- [x] F14 F11 and F12 are on branch `plate-rev7`, which starts from `case-rev6`, with their own pull request (25 December 2026, at the owner's request). Merge pull request 2 first
- [x] F15 The owner, 28 December 2026: the cutouts under the case are for the tenting legs. A7d had shortened them and F9 had filled them in, so both were wrong. Case revision 7 has them back at 68 x 21 x 1 mm, in the six models in `cad/`, the case STLs in `stl/` and the STEPs in `step/`
  - `cad/scripts/restore_leg_cutouts.py` switches off the four features that closed them. All six: -2827.7 mm3, valid, one solid, same size outside, watertight STL, and no point of the mesh above the cutouts moved
  - The floor is 0.5 mm thick again over about 50 mm2 under the edge of the battery pocket (A6-1), as in the owner's design. The case needs supports in the cutouts again. Not sliced or printed
- [x] F16 The owner's findings from printed parts, 28 December 2026, and what revision 8 changes (`cad/scripts/revise_rev8.py`, all six models in `cad/`)
  - Bezel posts near the encoder don't fit: those two tongues 4.6 x 1.3 instead of 4.9 x 1.5, their slots 5.1 x 1.7 instead of 5.0 x 1.6. 0.2 mm of room per side, 0.15 in a revision 7 plate. The other tongues are unchanged
  - TrackPoint hole too small and not quite centred: 4.5 to 6.0 mm. In the model it was centred between the four switch cutouts to 0.002 mm, so it wasn't moved
  - Encoder hole smaller, so that it threads into the plastic: 7.4 to 6.6 mm, 7.2 at the underside. Not in the PCB version, where the encoder sits in the board's square opening and can't turn. That version has its own plate now, `plate_for_pcb`
  - The 5-way cap's top clips didn't click over and are too weak: 1.2 mm thick instead of 0.8, catch 0.35 instead of 0.3, 0.2 to 0.35 mm behind the wall instead of 0.1. Hand estimate: about 1.6 percent strain while clicking, against 1.0 before. The wall is unchanged. `fiveway/f_compact/build.py` makes the new cap; `f_compact.FCStd` there still shows the old one
  - Case support for the encoder a little higher: `Pad012` 2.9 to 3.2 mm, top at z -6.3. The modelled encoder ends at z -6.5, so they overlap by 0.2 mm on purpose. The old height was 29.5 layers of 0.2 mm, the new one is 31. Nothing else in the cases moved, and the tenting leg cutouts are open
  - Checks: all valid, one solid, STLs watertight, no overlaps between cap, bezel and plate, all other parts unchanged. The PCB scripts were not run again. **Not printed yet**
- [x] F17 The owner, 28 December 2026: the slot for the microcontroller's middle pins was wrong. `fix_plate_holes.py` had moved it on 21 December. Back at the owner's corners in the hand-wired and bezel plates, left and right (`cad/scripts/restore_middle_pin_slot.py`): the STLs' corner points are identical to the last ones before the move, and no other point of the plates changed
- [x] F18 The slot back in the PCB version too, and circuit board revision 5 to match (28 December 2026, at the owner's request)
  - J1's three holes are under the slot, 1.7 mm apart instead of 2.0 and towards one end, because solder jumpers lie under the other. No plate over any hole, on both halves
  - `pcb/scripts/reroute.py` (new, not Freerouting) laid the signal tracks round it again. No part but J1 moved. Tracks 3339 mm instead of 3360, 242 vias instead of 237, 68 mm of track under the aerial instead of 90
  - Made with KiCad 9.0.9. First the same scripts rebuilt revision 4 with the same track length and vias. `check_netlist`, `check_sides` and its self-test, `check_fit`, `check_outline` and its self-test, `check_power`, `check_order`, `check_3d` and `check_case` pass
  - Not built or tried. J1 is now at the nice!nano's aerial end, as the owner's slot is
- [x] F19 Every left part compared with the owner's first files, by subtracting the models and by slicing the STLs: only the changes that were asked for or agreed are there. No part overlaps another, except the switch clips and the encoder's support, both on purpose

## Results

- 0.2: netlist, fit and both-sides checks pass. GitHub's build, firmware-errors, wiring and keymap runs passed at `de23c11`. The self-test passes too (9 minutes), and so do the wiring and STL checks.
- A1: all bodies in both PCB models are one valid closed solid. A forced recompute of the left plate and case gives the same volumes and no errors.
- A2: plate and 5-way parts are identical to the main models. Only the case differs, by the S1 and S2 supports, the filled old pockets and two small cuts. The right half is an exact mirror of the left.
- A3: see A3-1 and A3-2.

- A7, on both `cad/revision/*_rev3.FCStd` files: the plate's opening is the original, with no gap. S1 groove 1.0 mm deep and slot 4.2 mm long, with 0.47 mm around the handle over its whole travel. Recess 12 mm wide down to z -7.4, 0.59 mm of wall left behind it. Case volume 47241.1 -> 47493.1 mm³, valid, one solid, both halves the same.
- A7, added after the audit: the reset button was 0.067 mm from the wall, which is less than a print's error, so the wall could have pressed it. A relief gives 0.45 mm.
- A8, both halves: nothing on the plate or board touches the case on the way straight down. The plate touches the wall without overlapping it. With the plate pushed 0.2 mm in 8 directions, as a stand-in for print error, S1 and S2 stay at least 0.2 mm clear, seated and all the way down (the advisor found 0.03 mm with a 0.8 mm groove, so it is now 1.0), and the board edge is 0.39 mm from the wall. The only overlap left is A4-3.
- A9: `cad/revision/stl/`, both watertight. The plate STLs in `stl/` fit this version unchanged.
- B5: only the 48 printed texts changed. 1155 tracks, 120 vias, 106 parts and the pours are the same. DRC, with every warning on, finds nothing.
- B6, B9: no position, hole or outline changed, so no routing and no new fit test.
- B7: the new `space_below.json` differs in 46 points: the S1 and S2 supports, and the plugged holes. Netlist, sides and fit checks pass with it.
- A10: both halves looked at from above and below, plus the S1 slot from inside and outside.
- B7: the self-test noticed all 9 planted faults. The 3D check finds nothing cutting into the board on either revised half.
- B8: `pcb/order/`. Holes in the drill files match the board: 210 plated, 124 unplated.
- C6, D2: `check_wiring.py` passes after the keymap change. The keymap test itself only runs on GitHub.
- C5c: read in the pinned ZMK source, not built yet: it sleeps only on battery, all three key inputs have `wakeup-source`, and TrackPoint movement restarts the timer, so a drifting stick would keep a half awake.
- GitHub at `dc14316`: firmware build, firmware errors, wiring and keymap test all passed.
- D1: key positions in CAD, PCB and firmware agree within 0.12 mm and 0.01° on both halves.
- D3: measured on the STLs, the hand-wired and PCB cases carry the plate on the same strip and four pads (507 and 505 mm²).
- H1: `cad/revision/nipboard_left_rev3.FCStd` and `nipboard_right_rev3.FCStd`, copies of the hand-wired models with only the `plugs` and `floor` steps of `revise_pcb_case.py`. Both halves: case volume 46802.1 -> 47132.5 mm³, valid, one solid, nothing removed, outside size unchanged. The three holes are solid (3.0 mm) and the 0.5 mm strips are gone. No part overlaps the added material. STLs `cad/revision/stl/nipboard_left_case_rev3.stl` and `nipboard_right_case_rev3.stl` are watertight. The originals are untouched.

## Findings

Number each one, with the step that found it: `A3-1`, `B2-1`.

- **A3-1** The plate touches the case wall all the way round (gap 0.000 mm). On purpose: it is a friction fit (owner, 22 December 2026).
- **A3-2** No feature in the case holds the plate down; the friction fit does (see A3-1). It rests on about 507 mm² of case: a strip along the back edge and four pads. The README says there is no ledge, which is wrong.
- **A4-1** The PCB models still contain the old slide switch and tactile reset button, which S1 and S2 replaced. The old reset button overlaps the filled pocket by 117 mm³.
- **A4-2** The inner thumb switch isn't turned 180° in the CAD, though the build needs it that way. Its leg cuts 0.5 mm³ into the board.
- **A4-3** (known) The encoder's legs reach 0.7 mm into the case floor, 1.2 mm³ of overlap.
- **A4-4** (known, expected) Switch pins inside the sockets, encoder flat against the plate, battery and TrackPoint module resting on the case.
- **A5-1** The power switch handle ends 0.41 mm short of the recess face and 1.4 mm short of the case's outside. A fingertip can't reach it. Its slot leaves 0.16 to 0.23 mm at each end of its travel. Moving S1 outwards on the board would help: there is 0.94 mm between its body and the wall.
- **A5-2** Three holes go through the case floor at (49.26, -4.99), (117.31, -17.67) and (53.45, 54.87): 4.2 mm counterbore, 2.8 mm hole. They match three of the five plate holes that were removed on 21 December, and now do nothing.
- **A6-1** The case floor is 0.5 mm thick along two strips (45 and 9 mm²) where the underside recesses reach under the edge of the battery pocket. No part of the cell is over them.
- **A6-2** The plate is 0.3 mm thick under the nice!nano's and nice!view's sockets. The board backs it from below, so this only matters while handling the bare plate.
- **G0-1** (advisor, confirmed) The plate and board can't go straight down into the case: S1's handle reaches 0.57 mm into the wall, and the wall above its slot is closed. S2 is clear.
- **G0-2** (advisor) `check_fit.py` can't see the case supports for S1 and S2, because `space_below.json` was made before they existed.
- **G0-3** (advisor) `PLAN.md` says 21 + 4 jumpers, but the board has 22 + 4 = 26.
- **G0-4** (advisor) `WIRING.md`'s "all GND pins are joined" describes the nice!nano itself, so it doesn't clash with the board using one.
- **B2-1** The planned battery is 3000 mAh. The genuine nice!nano's maker recommends 2000 mAh at most ([source](https://nicekeyboards.com/docs/nice-nano/)), because it advises charging at 0.25 to 0.5C. The build uses a clone, with another charger chip and no stated limit. Kept by the owner; the charging notes are in `WIRING.md`.
- **B2-2** The board feeds the battery into RAW. On a genuine nice!nano that is right: the maker says RAW and GND equal B+ and B- ([source](https://nicekeyboards.com/docs/nice-nano/getting-started/)). Its pages don't say what RAW carries with USB in. Clones need the two tests in `PLAN.md`'s build step 4.
- **B3** No problem: tracks 0.25 mm, vias 0.6/0.3 mm, holes at least 0.61 mm apart, copper 0.3 mm from the edge.
- **B4-1** 32 of the 48 printed labels are 0.8 mm tall, and JLCPCB asks for 1 mm. `make_board.py` does this on purpose: J3 and J4 have pins 1 mm apart. Only J5 might take 1 mm.
- **B4-2** "nipboard draft 2" is still printed on both faces.
- **C2-1** The keyboard never sleeps. A TrackPoint takes about 3 to 3.85 mA (driver's docs), so a 3000 mAh battery lasts a few weeks, used or not (32 to 41 days for the TrackPoint alone, less with the controller). ZMK's sleep also cuts VCC, which would turn the TrackPoint off. Not tested on hardware.
- **C3-1** On the Function layer, the left Shift key is `&bootloader`. Shift + an F-key would drop the left half off the computer. The same key is also on the Configuration layer.
- **C4-1** `FIRMWARE.md` and `nipboard_left.overlay` say the TrackPoints are mounted mirrored. In the CAD both sit the same way round (stick 15.80 mm from the module's left edge on both), so both should move the same way.

## Parked

## Owner's decisions

- 22 December 2026: the plate is a friction fit in the case, held by the print's tolerance and layer lines. Don't add a gap, ridges or screws. This overrules the advisor's decisions on the gap and the ridges below.
- 22 December 2026: keep the 3000 mAh Li-ion pouch cell (755060). The pocket stays as it is.
- 22 December 2026: each half sleeps after 30 idle minutes.

## Advisor's decisions

- G1 to G3, order: C5a, C5b, A7a, A7b, A7c, A7d, A7e, A7f, right half, straight-down check on both halves, A9, B7's `space_below.json`, B5, all checks, B8, docs.
- **Don't turn the inner thumb switch in the CAD** (A4-2): `make_board.py`, `check_fit.py` and `check_sides.py` already add the 180°. Only put a note on it.
- S1: groove 0.7 mm deep from the old wall face, with the rim's chamfer filled there. Slot and groove 4.2 mm wide, because the plate can now shift 0.2 mm. Recess top at z -1.2, and extended downwards with a bevel for a fingertip.
- Ridges: 0.6 mm proud, 10 mm from the groove, and only where the real keycaps, pressed 3.2 mm down, clear them. Export a small test piece.
- If S1 or S2 fails against its own support in `check_fit`, measure the real gap in the CAD. Move nothing.
- Skip A4-3 (the builder trims the encoder legs).
- G0: go, with changes. Likely loops: the plate hold-down (one design, chosen by the owner), CAD and PCB chasing each other (S1, S2), TrackPoint direction.

## Questions for the owner

1. Answered yes and done: `README.md` and `PRINTING.md` corrected for the PCB version's case and the friction fit.
2. Answered yes and done: the hand-wired case's floor holes and thin strips are fixed in copies (see H1 under Results).
3. Answered yes and done: `README.md` and `PRINTING.md` name the hand-wired copies as the case to print. The older files stay.
