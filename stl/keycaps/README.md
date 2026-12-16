# Trackpoint keycaps

Print-ready keycaps for the four keys around the trackpoint. Each cap has its inner corner cut back to a 4.75 mm radius around the stick axis, so it clears the trackpoint cap (radius 4.25).

## Files

| File | Key | Half | Cap model |
|---|---|---|---|
| `nipboard_F.stl` | F (column 4, home row, `KC_c4r1`) | left | Saddle Homing |
| `nipboard_G.stl` | G (column 5, home row, `KC_c5r1`) | left | Saddle |
| `nipboard_V.stl` | V (column 4, bottom row, `KC_c4r0`) | left | Saddle Tilted |
| `nipboard_B.stl` | B (column 5, bottom row, `KC_c5r0`) | left | Saddle Tilted |
| `nipboard_J.stl` | J (mirror of F, homing) | right | Saddle Homing |
| `nipboard_H.stl` | H (mirror of G) | right | Saddle |
| `nipboard_M.stl` | M (mirror of V) | right | Saddle Tilted |
| `nipboard_N.stl` | N (mirror of B) | right | Saddle Tilted |

The right half is the mirror of the left across x = 0. The source caps are laterally symmetric (mirror deviation 0.025 mm, the tessellation tolerance), so the mirrored cuts suit the right hand.

## Orientation and origin

The files are in print orientation: top face down, stem up. This is the cap rotated 180° about its local x axis, then moved so the lowest point is z = 0. The cap's top surface sits on the bed, so it needs supports under the saddle dish. Local origin: x and y at the key centre, z = 0 at the highest point of the cap top. The stem points up by 1.3 mm past the rim, so print height is 5.6 mm (F, G) or 9.3 mm (V, B). Units are mm.

## Change made to the original

These are modified copies of the KLP Lamé keycaps by braindefender, licensed CC BY-SA 4.0. Source: [braindefender/KLP-Lame-Keycaps @ 3caf62e](https://github.com/braindefender/KLP-Lame-Keycaps/tree/3caf62e1c61e7dacdc04fd7d99e9c9c829dc0945). The `STEP` files used are listed in `cad/parts/README.md`.

Changes: the STEP models were converted to meshes (0.02 mm tolerance), and a vertical cylinder of radius 4.75 mm, centred on the trackpoint stick axis, was subtracted from each cap. Nothing else was changed. The stem and stem socket are untouched. For the right half the cuts are mirrored. These files are shared under the same licence, CC BY-SA 4.0.

The cut opens the thin hollow underside of each cap through the side by about 3.6 mm of arc and 2 mm of height (6.6 mm²). The remaining wall next to the cut is at least 0.77 mm thick.

Made by `cad/scripts/export_keycap_meshes.py` (FreeCAD) and `cad/scripts/cut_trackpoint_keycaps.py` (Blender 4.4, exact boolean).
