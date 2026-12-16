"""Turn the nice!nano components-up in a left-half file that has it components-down.

In the FreeCAD GUI:
  import flip_nano as m; m.flip_nano(App.getDocument("nipboard_left"))
Then save, and build the right half with make_right_half.py. Run it once per file: it refuses to run twice.

What changes:
  * The nano turns over about its long axis, so USB-C still points at the back wall. The board's
    underside sits 2 mm above the plate, on the plastic of its pin headers (Nano_Z = Plate_T + 2).
  * The nice!view goes up to View_Z 8.4, clear of the USB-C connector and the chips now under it.
  * Bezel version: everything above the bezel's seat on the case goes up by the same amount, and the
    skirt over the pins is cut back. The seat and the tongues do not change.
"""
import FreeCAD as App
import Part

V = App.Vector
PCB_T = 1.6
GAP = 2.0          # plate top to the underside of the board
VIEW_Z = 8.4       # 0.37 mm over the USB-C connector, 0.3 over the tallest chip
SKIRT = 7.0        # underside of the bezel's skirt: 1.1 mm over the board, for solder and pin ends
SPLIT = 8.2        # the bezel has the same outline from z 8.0 (its seat on the case) to 8.6


def _param(sheet, alias, value, note):
    c = sheet.getCellFromAlias(alias)
    sheet.set(c, str(value))
    sheet.set("C" + c[1:], "'" + note)


def _raise_bezel(shape, lift, frame):
    """Stretch the bezel by lift at z = SPLIT and cut back the skirt over the nano's pins."""
    big = 400
    low = shape.common(Part.makeBox(big, big, big, V(-big / 2, -big / 2, SPLIT - big)))
    high = shape.common(Part.makeBox(big, big, big, V(-big / 2, -big / 2, SPLIT)))
    cut = [f for f in low.Faces if f.BoundBox.ZLength < 1e-6 and abs(f.BoundBox.ZMax - SPLIT) < 1e-6]
    high.translate(V(0, 0, lift))
    out = low.fuse([f.extrude(V(0, 0, lift)) for f in cut] + [high])
    # the skirt: left of the board's window, along the pin row
    box = Part.makeBox(2.2, 34.0, SKIRT - 5.95, V(-9.0, -17.0, 5.95))
    box.transformShape(frame.toMatrix())
    out = out.cut(box).removeSplitter()
    if len(out.Solids) != 1 or not out.isValid():
        raise RuntimeError("bezel: %d solids, valid %s" % (len(out.Solids), out.isValid()))
    return out.Solids[0]


def flip_nano(doc):
    nano = doc.NiceNano
    if doc.getObject("NanoSpacerL") is not None:
        raise RuntimeError("%s: the nano is already components-up" % doc.Name)
    sheet = doc.Params
    frame = App.Placement(V(nano.Placement.Base.x, nano.Placement.Base.y, 0), nano.Placement.Rotation)
    lift = VIEW_Z - sheet.View_Z

    _param(sheet, "Nano_Z", "=Plate_T + %g" % GAP,
           "nice!nano PCB underside (mm, Z=0 is the plate underside). 2 mm above the plate top: the plastic of its pin headers. Components face up")
    _param(sheet, "View_Z", VIEW_Z,
           "nice!view PCB underside (mm). 8.4 clears the nice!nano's USB-C connector (top at Nano_Z + 3.2) and chips. The display bezel does not follow this cell")

    nano.setExpression(".Placement.Base.z", None)
    nano.Placement = App.Placement(V(frame.Base.x, frame.Base.y, 0), frame.Rotation.multiply(App.Rotation(V(0, 1, 0), 180)))
    nano.setExpression(".Placement.Base.z", "Params.Nano_Z + %g" % PCB_T)
    nano.Label = "nice!nano v2 (components facing up, USB-C to the back wall)"

    group = next(o for o in nano.InList if o.isDerivedFrom("App::DocumentObjectGroup"))
    for name, x in (("NanoSpacerL", -7.62), ("NanoSpacerR", 7.62)):
        b = doc.addObject("Part::Box", name)
        b.Label = "Pin header plastic under the nice!nano (2 mm, basic)"
        b.Length, b.Width, b.Height = 2.5, 30.48, GAP
        b.Placement = App.Placement(frame.multVec(V(x - 1.25, -16.5, 0)), frame.Rotation)
        b.setExpression(".Placement.Base.z", "Params.Nano_Z - %g" % GAP)
        group.addObject(b)
        if b.ViewObject is not None:
            for p in ("ShapeColor", "Transparency"):
                setattr(b.ViewObject, p, getattr(doc.NanoSocketL.ViewObject, p))

    # the display's 5 mm socket stays put: its header sits higher in it
    doc.ViewSocket.setExpression("LengthFwd", None)
    doc.ViewSocket.LengthFwd = 5

    bezel = doc.getObject("DisplayBezel")
    if bezel is not None:
        s = _raise_bezel(bezel.Shape.copy(), lift, frame)
        bezel.Shape = s  # in world coordinates, so the placement is now zero
        bezel.Placement = App.Placement()
    doc.recompute()
    return lift
