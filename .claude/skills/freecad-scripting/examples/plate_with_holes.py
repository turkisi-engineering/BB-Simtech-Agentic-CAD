# plate_with_holes.py - Part workbench example (our own code, BB SimTech).
# A rectangular plate with rounded vertical corners and four corner through-holes, built two
# ways: (1) parametric document objects (Part::Box / Part::Cylinder / Part::MultiFuse / Part::Cut),
# editable after the run; (2) the shape-level API with a fillet. Both are measured and compared
# with the hand calculation. Stand-alone run (exit 0 = all checks pass):
#   "C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecadcmd.exe" plate_with_holes.py < /dev/null
# or through run_macro.py to export STEP/STL.
# Written as a macro (no try/except): standalone, an exception still gives exit 0 under
# freecadcmd (known-traps 1); run_macro.py turns it into exit 1.
import math
import sys

import FreeCAD as App
import Part

V = App.Vector
L, W, T = 100.0, 60.0, 8.0         # plate, mm
D, INSET = 6.6, 10.0               # M6 normal-fit clearance hole, hole centre inset from edges
R_CORNER = 5.0                     # vertical corner fillet (shape-level variant only)
OVERSHOOT = 1.0                    # cutting tools stick out 1 mm past both faces

doc = App.ActiveDocument or App.newDocument("plate_with_holes")
centres = [(INSET, INSET), (L - INSET, INSET), (L - INSET, W - INSET), (INSET, W - INSET)]

# (1) parametric objects: change Plate.Length etc. later and recompute
plate = doc.addObject("Part::Box", "Plate")
plate.Length, plate.Width, plate.Height = L, W, T          # corner at the origin, extends +X +Y +Z
tools = []
for i, (x, y) in enumerate(centres):
    c = doc.addObject("Part::Cylinder", "HoleTool%d" % i)
    c.Radius, c.Height = D / 2, T + 2 * OVERSHOOT          # base centre at Placement, extends +Z
    c.Placement = App.Placement(V(x, y, -OVERSHOOT), App.Rotation())
    tools.append(c)
holes = doc.addObject("Part::MultiFuse", "HoleTools")
holes.Shapes = tools
cut = doc.addObject("Part::Cut", "PlateParametric")
cut.Base, cut.Tool = plate, holes
doc.recompute()

# (2) shape-level: fillet the 4 vertical edges, then cut the holes
blank = Part.makeBox(L, W, T)
vertical = [e for e in blank.Edges
            if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1e-6]   # edges along Z
blank = blank.makeFillet(R_CORNER, vertical)
for x, y in centres:
    blank = blank.cut(Part.makeCylinder(D / 2, T + 2 * OVERSHOOT, V(x, y, -OVERSHOOT), V(0, 0, 1)))
shaped = doc.addObject("Part::Feature", "PlateFilleted")
shaped.Shape = blank
doc.recompute()

# measure against the hand calculation
hole_vol = 4 * math.pi * (D / 2) ** 2 * T
exp_param = L * W * T - hole_vol
exp_fillet = exp_param - 4 * (R_CORNER ** 2 - math.pi * R_CORNER ** 2 / 4) * T
fails = []
for obj, exp in ((cut, exp_param), (shaped, exp_fillet)):
    s = obj.Shape
    bb = s.BoundBox
    holes_found = sorted((round(f.Surface.Center.x, 3), round(f.Surface.Center.y, 3))
                         for f in s.Faces if isinstance(f.Surface, Part.Cylinder)
                         and abs(f.Surface.Radius - D / 2) < 1e-6)
    line = "%s valid=%s solids=%d volume=%.3f expected=%.3f bbox=(%.3f %.3f %.3f) holes=%s" % (
        obj.Name, s.isValid(), len(s.Solids), s.Volume, exp, bb.XLength, bb.YLength, bb.ZLength, holes_found)
    print(line)
    if not (s.isValid() and len(s.Solids) == 1 and abs(s.Volume - exp) < 1e-3 * exp
            and abs(bb.XLength - L) < 1e-6 and abs(bb.YLength - W) < 1e-6 and abs(bb.ZLength - T) < 1e-6
            and holes_found == sorted((float(x), float(y)) for x, y in centres)):
        fails.append(obj.Name)

# keep only the parametric part as the exported result when run via run_macro.py
doc.removeObject(shaped.Name)
doc.recompute()
print("RESULT", "FAIL " + ",".join(fails) if fails else "PASS")
sys.stdout.flush()   # freecadcmd loses unflushed output on sys.exit() when stdout is redirected
if fails:
    sys.exit(2)   # SystemExit also ends run_macro.py with exit code 2
