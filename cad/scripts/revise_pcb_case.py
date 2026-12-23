"""Revision 3 of the PCB version's case. Run it inside FreeCAD, on a COPY of a PCB model.

    exec(open(r"cad/scripts/revise_pcb_case.py").read())
    revise(FreeCAD.getDocument("nipboard_left_pcb_rev3"))

The copies live in cad/revision/. The same call works on the left and the right
model: the right half's printed parts are live mirrors of the left bodies inside
that file. Each step is one or two features at the end of the case body, and a
step that is already there is skipped, so running it twice changes nothing.

On a copy of a hand-wired model, run only the two floor steps (done on 22 December
2026 for cad/revision/nipboard_left_rev3.FCStd and nipboard_right_rev3.FCStd):
    revise(FreeCAD.getDocument("nipboard_left_rev3"), steps=("plugs", "floor"))

The plate's opening is NOT changed: the plate is a friction fit, held by the
print's tolerance and layer lines, so it has no gap in the model on purpose.

Steps (the finding each one answers is in REVISION.md):
  groove   a way down for the power switch's handle, inside the wall   G0-1
  recess   a wider recess outside, with a bevel, for a fingertip       A5-1
  button   room behind the reset button, so the wall can't press it    A7
  plugs    the three leftover screw holes in the floor closed          A5-2
  floor    the underside recesses no longer reach under the battery    A6-1
  parts    the old switch and button hidden, a note on the thumb switch A4-1, A4-2

The inner thumb switch is NOT turned here: make_board.py, check_fit.py and
check_sides.py each add its 180 degrees, so turning it twice would undo it.
"""
import FreeCAD
import Part

V = FreeCAD.Vector
WALL_YAW = 76.78                     # the inner wall's direction, as in the existing slot
CASE_BOTTOM, RIM = -12.5, 8.0
RIM_CHAMFER = 1.2                    # as in the original case
SLOT_LENGTH = 4.2                    # was 3.5: the handle moves 2.8 mm, and a print is never exact
SLOT_TOP = -1.2                      # top of the power switch's slot
GROOVE_DEPTH = 1.0                   # into the 2 mm wall; the handle reaches 0.57 mm into it
WEB = 0.6                            # wall left behind the fingertip recess
FINGER = (12.0, -7.4)                # width along the wall and lowest point of the recess, outside
RECESS_ENDS = [(55.01, -17.14), (51.81, 19.46)]   # battery-side corner of each underside recess
RECESS_WIDTH, RECESS_YAW, PULL_BACK = 21.0, 5.0, 6.0


def box(doc, name, label, kind, size, base, yaw):
    body = doc.getObject("Body001")
    if doc.getObject(name):
        return doc.getObject(name)
    f = body.newObject("PartDesign::%sBox" % kind, name)
    f.Label = label
    f.Length, f.Width, f.Height = size
    f.Placement = FreeCAD.Placement(V(*base), FreeCAD.Rotation(yaw, 0, 0))
    return f


def wall_axes():
    """Unit vectors along the inner wall and outwards through it."""
    r = FreeCAD.Rotation(WALL_YAW, 0, 0)
    return r.multVec(V(1, 0, 0)), r.multVec(V(0, -1, 0))


def groove(doc):
    """Slot a little longer, and the way down to it. The rim's chamfer is filled there first."""
    if doc.getObject("PowerSwitchGroove"):
        return
    slot = doc.getObject("PowerSwitchSlot")
    along, out = wall_axes()
    inner = inner_wall(doc)
    shift = (SLOT_LENGTH - slot.Length.Value) / 2
    base = slot.Placement.Base - along * shift
    slot.Length = SLOT_LENGTH
    slot.Placement = FreeCAD.Placement(base, slot.Placement.Rotation)
    start, outer = base.dot(along), inner + 2.0
    at = along * (start - 2.0) + out * outer
    fill = box(doc, "GrooveRim", "Rim left square beside the power switch's groove", "Additive",
               (SLOT_LENGTH + 4.0, 1.4, RIM_CHAMFER + 0.2), (at.x, at.y, RIM - RIM_CHAMFER - 0.2), WALL_YAW)
    fill.Refine = False
    at = along * start + out * (inner + GROOVE_DEPTH)
    cut = box(doc, "PowerSwitchGroove", "Way down for the power switch's handle, from the rim to its slot", "Subtractive",
              (SLOT_LENGTH, GROOVE_DEPTH + 1.0, RIM + 0.5 - SLOT_TOP), (at.x, at.y, SLOT_TOP), WALL_YAW)
    cut.Refine = False


def inner_wall(doc):
    """Distance of the wall's inner face, measured outwards, 9 mm along from the slot's
    start: clear of the slot and of both supports."""
    along, out = wall_axes()
    t = doc.getObject("PowerSwitchSlot").Placement.Base.dot(along) + 9.0
    a, b = along * t + out * 119.0, along * t + out * 127.0
    a.z = b.z = -2.0
    line = doc.getObject("ResetButtonSupport").Shape.common(Part.makeLine(a, b))
    return min(v.Point.dot(out) for v in line.Vertexes)


def recess(doc):
    """Fingertip recess outside the slot: 45 degree bevels at the bottom and the sides, flat on top."""
    if doc.getObject("PowerSwitchFinger"):
        return
    slot = doc.getObject("PowerSwitchSlot")
    along, out = wall_axes()
    inner = inner_wall(doc)
    doc.getObject("PowerSwitchRecess").Suppressed = True
    middle = slot.Placement.Base.dot(along) + SLOT_LENGTH / 2
    outer = inner + 2.3                          # 0.3 mm outside the wall
    deep = outer - (inner + WEB)
    w = doc.getObject("Body001").newObject("PartDesign::SubtractiveWedge", "PowerSwitchFinger")
    w.Label = "Recess outside the power switch's slot, for a fingertip"
    width, low = FINGER
    w.Xmin, w.Xmax, w.X2min, w.X2max = 0, width, deep, width - deep
    w.Ymin, w.Ymax = 0, deep
    w.Zmin, w.Zmax, w.Z2min, w.Z2max = low, SLOT_TOP, low + deep, SLOT_TOP
    at = along * (middle - width / 2) + out * outer
    w.Placement = FreeCAD.Placement(V(at.x, at.y, 0), FreeCAD.Rotation(WALL_YAW, 0, 0))
    w.Refine = False


def button(doc):
    """The button's face is 0.07 mm from the wall, less than a print's error: 0.45 mm of room instead."""
    hole = doc.getObject("ResetPinHole").Placement.Base        # on the button's centre line
    yaw = WALL_YAW - 90
    along = FreeCAD.Rotation(yaw, 0, 0).multVec(V(1, 0, 0))
    at = hole - along * 2.0
    box(doc, "ResetButtonRelief", "Room between the reset button and the wall", "Subtractive",
        (4.0, 0.95, 3.2), (at.x, at.y, -3.2), yaw).Refine = False


def plugs(doc):
    for n in ("Pocket015", "Pocket016"):
        doc.getObject(n).Suppressed = True


def floor(doc):
    for i, (x, y) in enumerate(RECESS_ENDS, 1):
        box(doc, "RecessEnd%d" % i, "End of an underside recess filled, so the floor under the battery pocket stays thick",
            "Additive", (PULL_BACK, RECESS_WIDTH, 1.0), (x, y, CASE_BOTTOM), RECESS_YAW).Refine = False


def parts(doc):
    for n in ("PowerSwitch", "ResetButton", "PowerSwitch_R", "ResetButton_R"):
        o = doc.getObject(n)
        if o:
            o.Visibility = False
            o.Label2 = "Replaced by S1 or S2 on the board. Kept for the hand-wired version."
    for n in ("SW_thumb2", "SW_thumb2_R"):
        o = doc.getObject(n)
        if o:
            o.Label2 = "On the PCB this switch goes in turned by 180 degrees. The PCB scripts add that, so don't turn it here."


def revise(doc, steps=("groove", "recess", "button", "plugs", "floor", "parts")):
    if "rev3" not in doc.Name:
        raise SystemExit("this is not a revision copy: " + doc.Name)
    body = doc.getObject("Body001")
    before = body.Shape.Volume
    for s in steps:
        globals()[s](doc)
        doc.recompute()
        bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
        shape = body.Shape
        print("%-7s volume %.1f, valid %s, solids %d%s" % (
            s, shape.Volume, shape.isValid(), len(shape.Solids), ", ERRORS " + str(bad) if bad else ""))
        if bad or not shape.isValid() or len(shape.Solids) != 1:
            raise SystemExit("stopped after " + s)
    print("case volume %.1f -> %.1f mm3" % (before, body.Shape.Volume))
