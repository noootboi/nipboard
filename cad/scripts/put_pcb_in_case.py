"""Put the finished circuit board into the two PCB models, in place of the board that is there.

First make a 3D file of the board with its copper (about 20 s):

    kicad-cli pcb export step --force --no-components --include-tracks --include-pads --include-zones
              --user-origin 30x90mm -o BOARD.step pcb/board/nipboard.kicad_pcb

Then, in FreeCAD with both models open:

    exec(open("cad/scripts/put_pcb_in_case.py").read())
    board, copper = read_board("BOARD.step")
    put(FreeCAD.getDocument("nipboard_left_pcb_rev4"), board, copper, right=False)
    put(FreeCAD.getDocument("nipboard_right_pcb_rev4"), board, copper, right=True)

It changes the shapes of PCB_Board and PCB_Copper_Parts and nothing else, and doesn't save. The
sockets, the power switch and the reset button are objects of their own: `pcb/scripts/add_sockets.py`
checks the sockets, and the two switches only move together with their openings in the case.
"""
import FreeCAD
import Part


def read_board(step):
    """The bare board, and all its copper as one shape."""
    s = Part.Shape()
    s.read(step)
    solids = sorted(s.Solids, key=lambda x: -x.Volume)
    return solids[0], Part.Compound(solids[1:])


def put(doc, board, copper, right):
    """The board's top face goes against the plate, at z = 0. The right half has it turned over."""
    top = board.BoundBox.ZMax
    for name, shape in (("PCB_Board", board), ("PCB_Copper_Parts", copper)):
        shape = shape.copy()
        if right:
            shape.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), 180)
        else:
            shape.translate(FreeCAD.Vector(0, 0, -top))
        o = doc.getObject(name)
        o.Placement = FreeCAD.Placement()
        o.Shape = shape
        b = o.Shape.BoundBox
        print(f"{doc.Name} {name}: x {b.XMin:.2f} to {b.XMax:.2f}, y {b.YMin:.2f} to {b.YMax:.2f}, z {b.ZMin:.2f} to {b.ZMax:.2f}")
