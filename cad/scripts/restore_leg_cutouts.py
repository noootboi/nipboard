"""Case revision 7: bring back the two cutouts for the tenting legs under the case.

The owner's design has two cutouts under the case, 68 x 21 mm and 1 mm deep, for the tenting legs.
Revision 3 shortened them by 6 mm (RecessEnd1, RecessEnd2) and revision 6 filled them
(RecessFill1, RecessFill2), because the notes wrongly said that they had no purpose. This
suppresses those four features and names the two cutouts. DON'T FILL OR SHORTEN THEM AGAIN.

Run inside FreeCAD:   restore(FreeCAD.openDocument("copy of a revision 6 or 7 model"))
Nothing above z -11.4 changes, so the plate, board, battery and other parts fit as before.
It doesn't save. A model saved without FreeCAD's window loses its colours: save it from the window.
"""
import FreeCAD

FILLS = ("RecessEnd1", "RecessEnd2", "RecessFill1", "RecessFill2")
SIZE = (68.0, 21.0)
CHANGE = -2827.7      # two times 68 x 21 x 1, less the 6 mm push hole that opens into one of them


def cutouts(body):
    """The pockets that made the cutouts, found by the size of their outline."""
    found = []
    for o in body.Group:
        if o.TypeId == "PartDesign::Pocket" and not o.Suppressed and o.Profile:
            for w in o.Profile[0].Shape.Wires:
                sides = sorted({round(e.Length, 1) for e in w.Edges})
                if len(w.Edges) == 4 and sides == sorted(SIZE) and o not in found:
                    found.append(o)
    return found


def restore(doc):
    body = doc.getObject("Body001")
    before = body.Shape.copy()
    pockets = cutouts(body)
    if not pockets:
        raise RuntimeError("the cutouts' own pockets weren't found")
    for p in pockets:
        p.Label = "Cutouts for the tenting legs: keep " + p.Name
    for n in FILLS:
        o = doc.getObject(n)
        if o is None:
            raise RuntimeError("no " + n)
        o.Suppressed = True
        o.Label2 = "Switched off: it closed a cutout for the tenting legs"
    doc.recompute()
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    after = body.Shape
    if bad or not after.isValid() or len(after.Solids) != 1:
        raise RuntimeError("bad case shape %s" % bad)
    if abs(after.Volume - before.Volume - CHANGE) > 0.5:
        raise RuntimeError("wrong change in volume: %.1f" % (after.Volume - before.Volume))
    return before, after
