---
name: freecad-scripting
description: Use for any FreeCAD task run from a script - headless freecadcmd or FreeCAD's bundled python on FreeCAD 1.1, a .FCMacro or .py that builds a part, Part workbench primitives (Part::Box, Part::Cylinder, Part::Cut/Fuse/Common), the shape-level Part API (makePolygon, Face, extrude, revolve, makeFillet, makeChamfer, loft, sweep), Placement/Rotation, saving .FCStd and exporting STEP/STL. Also for "freecadcmd exits 0 but nothing happened", "No module named FreeCAD", "Shape is null", booleans that remove nothing, and the bounded write-run-fix loop. Load freecad-partdesign for Body/Sketch/Pad features and freecad-checking to verify.
---

# FreeCAD scripting (headless, FreeCAD 1.1)

Facts here were checked on this PC with FreeCAD 1.1.4 (`freecadcmd.exe`, Python 3.11.14) on
2026-12-01. The copied wiki pages in `freecad/docs/wiki/` predate 1.1: trust this file and a
run on 1.1 over them.

## Run a script

```bash
FC="C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin"
"$FC/freecadcmd.exe" model.py out_dir < /dev/null          # FreeCAD's console app
"$FC/python.exe"     model.py out_dir                      # bundled Python: import FreeCAD works
"$FC/freecadcmd.exe" -c "import FreeCAD; print(FreeCAD.Version())" < /dev/null
```

The system Python (`python` = Python 3.13) cannot `import FreeCAD`: use one of the two above.
Quote the path: it contains a space (`FreeCAD 1.1`).

freecadcmd behaviours that bite (all measured on 1.1.4):

| Behaviour | What to do |
|---|---|
| An uncaught exception prints only `Exception while processing file: x.py [message]` (no traceback), the exit code is **0**, and the script is **run a second time** as `__main__` | Wrap the script body in `try/except Exception: traceback.print_exc(); sys.exit(1)`. `sys.exit(n)` gives exit code n and runs once. |
| `print(...)` then `sys.exit(n)` with stdout redirected to a file or pipe: the printed text is **lost** (measured: `print("x"); sys.exit(0)` > log gave an empty log; without `sys.exit` it was kept) | Call `sys.stdout.flush(); sys.stderr.flush()` before every `sys.exit()` (the template and tools do). |
| `__name__` is the module name (`model`), not `"__main__"` | No `if __name__ == "__main__":` guard, or the build never runs. |
| `sys.argv` is `[freecadcmd.exe, model.py, args...]` (python.exe: `[model.py, args...]`) | Find your own script name in `sys.argv` and take what follows (see `examples/run_macro.py`, `script_args()`). |
| Unknown `--options` after the script stop freecadcmd with `unrecognised option` | Pass plain words or `key=value` (`recompute spec=s.json`), or use `python.exe`. `--pass` forwards only one argument. |
| `-c "..."` followed by a file argument waited for console input | Do not combine `-c` with files; always redirect `< /dev/null` so nothing can wait for input. |
| `App.GuiUp` is 0 | Never `import FreeCADGui` / `Gui.*` / `ViewObject` in a build script. |

The template `freecad/templates/model.py` already handles all of these.

## Document basics

```python
import os, FreeCAD as App, Part, MeshPart
OUT = os.path.abspath("out")             # in a task: projects/<NN>_<name>/out
os.makedirs(OUT, exist_ok=True)
doc = App.newDocument("part")           # headless: create it yourself (App.ActiveDocument is None)
box = doc.addObject("Part::Box", "Base"); box.Length, box.Width, box.Height = 40, 20, 10
box.Placement.Base = App.Vector(5, 0, 0)
doc.recompute()                          # nothing is computed until recompute
doc.saveAs(os.path.join(OUT, "part.FCStd"))
box.Shape.exportStep(os.path.join(OUT, "part.step"))   # shape-level STEP keeps the position
MeshPart.meshFromShape(Shape=box.Shape, LinearDeflection=0.05, AngularDeflection=0.1745,
                       Relative=False).write(os.path.join(OUT, "part.stl"))
back = Part.read(os.path.join(OUT, "part.step"))
print(round(back.Volume, 6), back.BoundBox.XMin)   # 8000.0 5.0: re-read and compare, do not assume
```

- Save and export only into `projects/<NN>_<name>/` (cad/ for scripts, out/ for files).
- `Import.export([obj], path)` with **one** object dropped that object's Placement on 1.1.4
  (a box at x=9 came back at x=0). Use `shape.exportStep(path)` (a compound for several
  objects) or `freecad/tools/export.py`, which re-reads the STEP and compares volume and bbox.
- `Part.show(shape, "Name")` adds a `Part::Feature`; with no document it creates `Unnamed`.

## Part workbench (summary; full table in `references/freecad_macros.md`)

- Primitives sit with their **corner** (box) or **base centre** (cylinder, cone) at the
  Placement origin and extend along +Z. `Part::Cylinder` along X: `App.Rotation(App.Vector(0,1,0), 90)`.
- Booleans: `Part::Cut` (Base, Tool), `Part::Fuse`, `Part::Common`, `Part::MultiFuse` (Shapes).
  Tool bodies must **overshoot** the faces they cut (1 mm each side); coplanar faces give
  empty or invalid results.
- 1.1 boolean objects return a `Compound` holding the solid: test `len(shape.Solids)`, not
  `shape.ShapeType == "Solid"`.
- Placement: `App.Placement(App.Vector(x,y,z), App.Rotation(App.Vector(ax,ay,az), deg))`.
  Rotation angles are degrees; `Shape.rotate(c, axis, deg)` and `face.revolve(c, axis, deg)` too.
  Sketcher `Angle` constraints take **radians** from Python (`math.radians(30)`), or set them
  with `sketch.setDatum(i, App.Units.Quantity("30 deg"))`.

Shape-level API (no document objects, good for patterns and profiles):

```python
import FreeCAD as App, Part
V = App.Vector
doc = App.ActiveDocument or App.newDocument("shapes")
face = Part.Face(Part.makePolygon([V(0,0,0), V(30,0,0), V(30,10,0), V(0,10,0), V(0,0,0)]))  # last == first
solid = face.extrude(V(0, 0, 5))                                   # 30 x 10 x 5
ring = Part.Face(Part.makePolygon([V(10,0,0), V(12,0,0), V(12,0,4), V(10,0,4), V(10,0,0)]
                                  )).revolve(V(0,0,0), V(0,0,1), 360)    # tube r 10..12, h 4
edges = [e for e in solid.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[-1].Point.z) > 1e-6]
solid = solid.makeFillet(2.0, edges)     # pick edges by geometry (here: the 4 vertical ones)
solid = solid.cut(Part.makeCylinder(3, 20, V(15, 5, -5), V(0, 0, 1)))   # tool overshoots both faces
feat = doc.addObject("Part::Feature", "Result"); feat.Shape = solid
doc.recompute()
print(len(solid.Solids), round(solid.Volume, 3), round(ring.Volume, 3))   # 1, 1341.46, 552.92
```

The volume of a shell (an open wire extruded, `examples/star_plate/v0.py`) is meaningless
(it came out negative): check `len(shape.Solids)` before trusting `Volume`.

## The bounded loop: write -> run -> fix (at most 3)

From Query2CAD (`query2cad-freecad` skill, BaratiLab, MIT):

1. Write the construction steps in plain words first: parts, mm values, how they are
   placed, and the expected volume and bounding box (hand calculation).
2. Write the script from `freecad/templates/model.py` (or the Part skeleton above) and run it.
3. On an error, read the traceback, fix only that error, run again. After **3** failed fixes
   of the same step, stop and report what fails, with the traceback.
4. When it runs, measure (freecad-checking): valid, solid count, volume, bbox, hole positions.
   Compare with step 1. A run with no error is not proof. A mismatch is a model fix (again at
   most 3 rounds), described as "what was built vs what was asked".

## Files in this skill

| File | What |
|---|---|
| `references/freecad_macros.md` | BaratiLab's headless macro guide (MIT, verbatim): primitives, booleans, placement, shape API, error -> fix table |
| `examples/run_macro.py` | Our runner: runs a macro in a fresh document, measures the results, writes STEP/STL; exit 2 when no valid solid came out |
| `examples/plate_with_holes.py` | Our example: parametric Part objects and a shape-level variant, measured against the hand calculation |
| `examples/star_plate/v0.py`, `v2.py` | BaratiLab's refinement example (MIT, verbatim): v0 extrudes an open polygon (a shell, no solid), v2 is the fixed star plate |

Tested on 1.1.4: `plate_with_holes.py` PASS (46905.218 mm3 and 46733.536 mm3, exactly the
hand values); `run_macro.py` on v2 -> one valid solid, 4232.054 mm3 (hand value 4232.05);
on v0 -> exit 2, a shell with no solid.

## Notes on the copied reference (`references/freecad_macros.md`)

- It assumes a runner that already created `App.ActiveDocument`; under plain freecadcmd
  create it (`App.newDocument`) or use `examples/run_macro.py`.
- Its skeleton is correct on 1.1. Add our rules: try/except + `sys.exit(1)`, no `__main__` guard,
  shape-level STEP export.

More: `freecad/docs/cheatsheet.md`, `freecad/docs/known-traps.md`,
`freecad/docs/wiki/Topological_data_scripting.md`, `Part_scripting.md`, `Placement.md`.
