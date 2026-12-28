"""Revision 8: five changes the owner asked for on 28 December 2026, after trying printed parts.
Run it in FreeCAD's window, on a copy of a revision 7 model from cad/:

    exec(open("cad/scripts/revise_rev8.py").read()); revise8(FreeCAD.ActiveDocument, build)
    raise_support(FreeCAD.ActiveDocument)

build is cad/revision/fiveway/f_compact/build.py as a module. It doesn't save.
  trackpoint  hole in the plate 4.5 to 6.0 mm, still midway between the four switches (0.53 mm of plate left at their corners)
  encoder     hole 7.4 to 6.6 mm, wider at the bottom, so that the M7 x 0.75 bushing cuts its own thread.
              NOT in the PCB version: there the encoder can't turn, because it sits in the board's square opening
  bezel       the two tongues nearest the encoder 4.6 x 1.3 instead of 4.9 x 1.5, their slots 5.1 x 1.7 instead of 5.0 x 1.6
  5-way cap   clips 1.2 mm thick instead of 0.8, reaching 0.1 to 0.25 mm further behind the wall. The wall itself is unchanged
  case        the support block under the encoder 0.3 mm higher (raise_support, its own step)
No other part changes.
"""
import math
import FreeCAD
import Part

V = FreeCAD.Vector
TP_DIA = 6.0
ENC_R, ENC_IN_R, ENC_IN = 3.3, 3.6, 0.5
YAW8 = -13.16
TONGUES = ((119.056, 0.878), (108.345, 3.383))       # middle of the slots nearest the encoder
SLOT8, TONGUE8 = (5.1, 1.7), (4.6, 1.3)
FOOT = 2.3                                          # the plate's top, where the tongues start


def _show(o, yes):
    if getattr(o, "ViewObject", None) is not None:
        o.ViewObject.Visibility = yes


def _bar(size, z0, z1):
    return Part.makeBox(size[0], size[1], z1 - z0, V(-size[0] / 2, -size[1] / 2, z0))


def _place(s, c):
    s.Placement = FreeCAD.Placement(V(c[0], c[1], 0), FreeCAD.Rotation(YAW8, 0, 0)).multiply(s.Placement)
    return s


def _wire(size, z, less=0.0):
    x, y = size[0] / 2 - less, size[1] / 2 - less
    return Part.makePolygon([V(-x, -y, z), V(x, -y, z), V(x, y, z), V(-x, y, z), V(-x, -y, z)])


def tongue_trim():
    """What comes off the two tongues: a frame round each new one."""
    out = []
    for c in TONGUES:
        keep = Part.makeLoft([_wire(TONGUE8, 0.0, 0.38), _wire(TONGUE8, 0.7)], True)
        keep = keep.fuse(_bar(TONGUE8, 0.7, FOOT)).removeSplitter()
        out.append(_place(_bar((6.4, 2.6), -0.5, FOOT).cut(keep), c))
    return Part.makeCompound(out)


def revise8(doc, build):
    body, name = doc.Body, doc.Name
    bezel = doc.getObject("DisplayBezelRelieved")
    pcb = "_pcb" in name
    if doc.getObject("EncoderThreadHole") or doc.Params.TP_Dia != 4.5:
        raise RuntimeError("this doesn't start as revision 7")
    before = {o.Name: o.Shape.Volume for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull() and o.Shape.Solids}
    tip = body.Tip
    look = tip.ViewObject
    doc.Params.set("TP_Dia", str(TP_DIA))
    enc = None
    if not pcb:
        x, y = (doc.Params.Enc_X, doc.Params.Enc_Y) if bezel else (111.885, -5.618)
        def cyl(kind, n, label, z, **size):
            f = body.newObject("PartDesign::" + kind, n)
            f.Label = label
            for k, v in size.items():
                setattr(f, k, v)
            f.Placement = FreeCAD.Placement(V(x, y, z), FreeCAD.Rotation())
            if bezel:
                f.setExpression("Placement", "placement(vector(Params.Enc_X; Params.Enc_Y; %s); rotation(vector(0; 0; 1); 0))" % z)
            return f
        fill = cyl("AdditiveCylinder", "EncoderHoleFilled", "Old encoder hole filled", 0, Radius=4.5)
        fill.setExpression("Height", "Params.Plate_T")
        cyl("SubtractiveCylinder", "EncoderThreadHole", "Encoder hole, 6.6 mm: the M7 bushing cuts its own thread", -1, Radius=ENC_R, Height=5)
        cyl("SubtractiveCone", "EncoderThreadStart", "Wider start for the encoder's thread, at the underside", 0,
            Radius1=ENC_IN_R, Radius2=ENC_R, Height=ENC_IN)
    if bezel:
        for i, c in enumerate(TONGUES, 1):
            f = body.newObject("PartDesign::SubtractiveBox", "BezelSlotWider%d" % i)
            f.Label = "Slot for a bezel tongue near the encoder, wider (%d of 2)" % i
            f.Length, f.Width, f.Height = SLOT8[0], SLOT8[1], 5
            r = FreeCAD.Rotation(YAW8, 0, 0)
            f.Placement = FreeCAD.Placement(V(c[0], c[1], 0) + r.multVec(V(-SLOT8[0] / 2, -SLOT8[1] / 2, -1)), r)
        t = doc.addObject("Part::Feature", "TongueTrim")
        t.Label = "Taken off the two bezel tongues near the encoder"
        t.Shape = tongue_trim()
        _show(t, False)
        tool = doc.KnobReliefTool
        tool.Shapes = tool.Shapes + [t]
    cap = doc.FiveWayCap
    cap.Shape = build.cap_part()
    doc.recompute()
    if look is not None:
        for f in body.Group:
            _show(f, f == body.Tip)
        body.Tip.ViewObject.ShapeColor = look.ShapeColor
        body.Tip.ViewObject.Transparency = look.Transparency
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    if bad:
        raise RuntimeError("errors: %s" % bad)
    inside = {f.Name for f in body.Group}
    return {n: (v, doc.getObject(n).Shape.Volume) for n, v in before.items()
            if n not in inside and abs(doc.getObject(n).Shape.Volume - v) > 1e-3}


SUPPORT = 3.2            # height of the encoder's support block above the case floor, 2.9 before


def raise_support(doc):
    """Case revision 8: the block under the encoder 0.3 mm higher, z -6.6 to -6.3. Asked for by the owner, 28 December 2026.
    In the model that is 0.2 mm into the encoder (z -6.5): printed blocks stopped short of it."""
    pad = doc.Pad012
    before = doc.Body001.Shape.Volume
    if abs(pad.Length.Value - 2.9) > 1e-6:
        raise RuntimeError("the support block isn't 2.9 mm high")
    pad.Length = SUPPORT
    pad.Label = "Support block under the encoder"
    doc.recompute()
    s = doc.Body001.Shape
    if not s.isValid() or len(s.Solids) != 1 or [o.Name for o in doc.Objects if "Invalid" in o.State]:
        raise RuntimeError("bad case")
    return s.Volume - before
