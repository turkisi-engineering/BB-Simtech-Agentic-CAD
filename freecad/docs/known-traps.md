# FreeCAD known traps (FreeCAD 1.1, headless)

Our own text. "Measured" = reproduced on this PC with FreeCAD 1.1.4 on 2026-12-01.

## Running scripts

1. **Exit code 0 on an exception, and a second run.** freecadcmd prints only
   `Exception while processing file: x.py [message]` (no traceback), returns 0, and runs the
   script again as `__main__` (measured: a log line written twice). Put the body in
   `try/except Exception: traceback.print_exc(); sys.exit(1)`. `sys.exit(n)` returns n and
   runs once.
2. **`__name__` is not `"__main__"`** under `freecadcmd script.py` (it is the module name).
   A `__main__` guard silently skips the build. Under the bundled `python.exe` it is `__main__`.
3. **Arguments.** `sys.argv` = `[freecadcmd.exe, script.py, args...]`; with `python.exe`
   `[script.py, args...]`. Unknown `--options` after the script make freecadcmd stop with
   `unrecognised option`; `--pass` forwards one argument only. Use plain words /
   `key=value`, or run with `python.exe`.
4. **Stdin.** `freecadcmd -c "..." file` waited for console input (killed after 120 s). Never
   mix `-c` with file arguments; always add `< /dev/null`.
5. **System Python cannot import FreeCAD** (`ModuleNotFoundError`). Use `freecadcmd.exe` or
   `C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/python.exe` (3.11, imports FreeCAD,
   Part, PartDesign, Sketcher, Import, Mesh, MeshPart, Spreadsheet: measured).
6. **Windows path with a space:** always quote `"C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecadcmd.exe"`.
   Forward slashes work in Python and Git Bash.
7. **No GUI in freecadcmd** (`App.GuiUp == 0`): no `FreeCADGui`, `Gui.*`, `ViewObject`,
   screenshots or `Gui.Selection`. Guard any GUI-only line with `if App.GuiUp:`. No visual
   check is possible headless: say so in reports.
8. **Banner and progress text on stdout** (`Recompute......`, STEP transfer statistics). Print
   results between markers (`===JSON===` / `===END===`) and parse only that block.
8a. **Output lost on `sys.exit()`** (measured): with stdout redirected to a file or pipe,
    `print("x"); sys.exit(0)` under freecadcmd wrote nothing; the same without `sys.exit`, or with
    `sys.stdout.flush()` before it, kept the text. Flush stdout and stderr before every
    `sys.exit()`, including in the `except` branch.

## Modelling

9. **Recompute before measuring.** Properties change nothing until `doc.recompute()`.
   Expressions also evaluate only on recompute.
10. **A failed feature keeps the old shape.** A Pocket that fails leaves the previous solid,
    so the volume may look sane. Check every `obj.State` (`Invalid`, `Touched`, `Error`) and
    `getStatusString()`.
11. **Tool bodies must overshoot** the faces they cut (1 mm each side); coplanar faces give a
    null or invalid result, or a boolean that removes nothing.
12. **1.1 booleans return a Compound** holding the solid: test `len(shape.Solids)`.
13. **Volume of a non-solid is meaningless** (an extruded open wire gave a negative volume).
14. **Patterns do not become the Tip** (measured): `PolarPattern`/`LinearPattern`/`Mirrored`
    made with `body.newObject` stay outside the feature chain; later features build on the
    feature before them. Set `body.Tip = pattern` right after creating it.
15. **Hole setters need a recomputed base**: setting `Depth` on a new `PartDesign::Hole`
    raised `ValueError: Base feature's TopoShape is invalid` until `doc.recompute()` ran first.
16. **Thread size names carry the pitch** (`M6x1.0`, not `M6`): list with
    `getEnumerationsOfProperty("ThreadSize")`.
17. **Toponaming** (measured): a Fillet on `Edge26` went `Invalid edge link` after the hub
    radius and height changed, and stayed invalid after the values were restored. Pick edges
    and faces by geometry when setting them, re-pick after changes, prefer datum planes with
    offsets over face attachment, put fillets/chamfers last, and sweep parameters before delivery.
18. **Origin features by Role**, not name: the second Body's planes are `XY_Plane001` etc.
    `Origin.OriginFeatures` has 7 entries (3 axes, 3 planes, an origin point).
19. **`AttachmentSupport`**, not `Support`, on 1.x sketches (the old property is gone).
20. **Sketch DoF after loading**: `sketch.DoF` read 0 after `App.openDocument` until
    `sketch.solve()` ran (measured: a free line showed 0, then 4). `solve()` returns a status
    code, not the DoF.
21. **Sketcher `Angle` takes radians** from Python; Placement/Rotation, `revolve` and
    `rotate` take degrees.
22. **Body inside an App::Part**: `body.Shape` is in the Part's local frame. Apply
    `obj.getGlobalPlacement()` for global positions and interference
    (`freecad/tools/fclib.py`, `global_shape`). A changed parent placement can also leave
    dependent features stale until recompute (summarised from FreeCAD's contributor guide
    `contrib/guidelines/documents-and-geometry.md`, LGPL: a full recompute can hide a missing
    invalidation, and an object's `Placement` is not necessarily its global transform).
23. **`Import.export([one_object])` dropped the Placement** (measured: box at x=9 written at
    x=0; two objects kept theirs). Export with `shape.exportStep()` and re-read the STEP
    (`freecad/tools/export.py` checks volume and bbox).
24. **`PartDesign.InvoluteGearFeature`**: use `makeInvoluteGear(name)` then
    `body.addObject(gear)`; a `PartDesign::FeaturePython` host fails on 1.1.

## Bigger documents and GUI sessions (from blwfish/freecad-mcp KNOWN_ISSUES.md, LGPL, summarised)

25. Creating documents or touching Qt objects from a non-GUI thread (as an RPC/MCP server
    thread) can deadlock or crash FreeCAD; such servers marshal calls to the GUI thread.
    Headless freecadcmd scripts are single-threaded and not affected.
26. Large DXF imports create thousands of objects; listing all their properties at once
    crashed FreeCAD in that project. Page through `doc.Objects` and filter by `TypeId`.
27. Spreadsheet-driven sketch constraints work through `sketch.setExpression("Constraints[i]", ...)`
    followed by a recompute; read `DoF` / `FullyConstrained`, not the `solve()` return value.

## Copied wiki pages

The pages in `wiki/` were exported on 2025-01-15 (FreeCAD 1.0 era). Some of their code imports
`FreeCADGui` or uses `Support`; check each call on 1.1 before use.
