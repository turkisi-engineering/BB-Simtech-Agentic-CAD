---
name: freecad-checking
description: Use after building or changing any FreeCAD model, and whenever asked to verify, review, QA, measure or compare a FreeCAD part, .FCStd or STEP. Measure-to-verify on FreeCAD 1.1 headless - isNull/isValid, solid count, volume, bounding box, feature State (Invalid/Touched after recompute), sketch DoF, hole positions from cylindrical faces, cut-removed-material and overlap checks with common(), interference between parts, a spec with tolerances and JSON evidence, a parameter sweep with recompute, lint of a saved file (lost support, broken references, sliver faces) and a recompute-regression check. Gives an expected vs measured vs pass/fail report with a 3-strikes rule.
---

# FreeCAD checking: verify by measuring

A script that ran without an error proves nothing. A model is done when measured numbers
match the numbers you worked out from the spec, within stated tolerances.

Adapted from yas1nsyed/CADomatic `freecad-verify` (Apache-2.0; rewritten from MCP
`execute_code`/`get_view` calls to freecadcmd scripts, its 3-strikes rule kept) and the
spec-with-tolerances / JSON-evidence idea of Milkdomeda/ai-mechanical-3dcad-design-agent
`freecad-model-validation` (Apache-2.0, adapted, its validator script not copied). Lint rule
ideas from blwfish/freecad-mcp `TOOLS.md` (LGPL-2.1, facts only). Tools are our own code.

## Tools (all run under FreeCAD 1.1, options written without dashes)

```bash
FC="C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin"; T=freecad/tools
"$FC/freecadcmd.exe" $T/measure.py   out/part.FCStd [recompute] [spec=spec.json] [object=Body] [all] < /dev/null
"$FC/freecadcmd.exe" $T/lint.py      out/part.FCStd [sliver_area=0.01] [short_edge=0.001] < /dev/null
"$FC/freecadcmd.exe" $T/interfere.py out/asm.FCStd [objects=A,B,C] [max_common=0.001] [min_clearance=0.5] < /dev/null
"$FC/freecadcmd.exe" $T/export.py    out/part.FCStd out [step] [stl] [deflection=0.05] < /dev/null
```

Each prints one JSON block between `===JSON===` and `===END===` and exits 0 (ok), 2 (a check
failed) or 1 (script error). `measure.py` also takes STEP files.

What `measure.py` reports per result object (Bodies, and shape objects nothing else consumes):
`null`, `valid`, `type`, `solids`, `volume`, `area`, `bbox` (min/max/size, global coordinates,
Body-in-Part placements applied), `center_of_mass`, and `cylinders`: each cylindrical
feature with `kind` (`hole` = concave, `boss` = convex), `diameter`, `axis`, `position` (axis
point at its lowest end), `length`. Plus `state_problems` (any object with `Invalid`, `Error`,
`Touched`), `sketches` (DoF, conflicting/redundant/malformed), and with `recompute` a
`regression` list per object (volume, face count, solids or bbox changed between the stored
shape and a fresh recompute).

## Checklist

1. **Recompute, then states.** `doc.recompute()`; no object may hold `Invalid`, `Error` or
   `Touched`. A failed feature often leaves the previous shape in place, so the volume can
   look plausible while a feature is missing.
2. **Every sketch DoF 0**, no conflicting/redundant/malformed constraints.
3. **Shape health:** not null, `isValid()`, the expected number of solids (a Body: exactly 1;
   a fused part: 1). Check `len(shape.Solids)`, not `ShapeType` (1.1 booleans return a Compound).
4. **Size:** volume against the hand calculation; bbox size **and** min/max (position).
5. **Features one by one:** a bbox does not prove internal features. For each hole/boss:
   diameter, axis, position (`cylinders`), depth (`length`). Count patterns.
6. **Cuts removed material / joins touched:** volume before vs after each feature must change
   by the expected amount. A cut that leaves the volume unchanged missed; a join that adds a
   second solid did not touch.
7. **Overlaps between parts:** `a.common(b).Volume` must be ~0 unless the spec allows it
   (`interfere.py`). Report clearance with `distToShape`.
8. **Parameter sweep:** change each driving parameter to the ends of its range, recompute,
   repeat 1-6 with the hand values for that case, set it back, check again. Toponaming
   failures show up here (see freecad-partdesign).
9. **Saved file:** `measure.py file.FCStd recompute` (stored vs recomputed shape) and
   `lint.py file.FCStd`. Re-read exported STEP and compare volume and bbox (`export.py` does).
10. **Visual check** when a GUI is available (not headless): the agent cannot take screenshots
    from freecadcmd; say that no visual check was done.

## Spec with tolerances (for `measure.py spec=...`)

Write it from the design spec before measuring. Every numeric check carries its own
tolerance; do not invent manufacturing tolerances, use the spec's or state the one you chose.

```json
{"object": "Body",
 "checks": [
  {"metric": "valid", "expected": true},
  {"metric": "solids", "expected": 1},
  {"metric": "volume", "expected": 23528.76, "tol": 0.5},
  {"metric": "bbox_x", "expected": 80, "tol": 0.01},
  {"metric": "bbox_min", "expected": [-40, -25, 0], "tol": 0.01},
  {"metric": "hole_count", "expected": 1, "diameter": 10, "tol": 0.01},
  {"metric": "hole", "diameter": 10, "at": [0, 0, 3], "axis": [0, 0, 1], "tol": 0.01}
 ]}
```

`examples/plate_spec.json` is this spec for the template's plate. Tested: all pass on the
template output; a deliberate wrong hole position (`at: [5,0,3]`) fails with measured axis
distance 5.0 and exit 2.

## Lint rules (`lint.py`, our own list)

| Rule | Severity | Meaning |
|---|---|---|
| `state` | error | an object holds Invalid / Error / Touched |
| `broken_reference` | error | status mentions an invalid edge/face link (toponaming) |
| `lost_support` | error | sketch has an attachment MapMode but no AttachmentSupport |
| `dof` | warning / error | sketch DoF > 0 (warning); conflicting/redundant/malformed constraints (error) |
| `null_shape`, `invalid_shape` | error | result shape null / fails isValid |
| `not_one_solid` | error | a Body that is not exactly one solid |
| `sliver_face`, `short_edge` | warning | face area / edge length below the threshold |

Further ideas not implemented (from blwfish/freecad-mcp's rule names): internal voids, junk
shells, micro steps between near-coplanar faces, inflated tolerances, legacy Midplane vs
SideType conflicts, repeated-recompute instability.

## Report and the 3-strikes rule

Give a table: check, expected, measured, tolerance, pass/fail; link the JSON evidence
(`out/<name>_measure.json` via `out=`). Say what could not be checked (visual review,
threads, tolerances not given). During a verification-only request do not change the model.
After a build, fix failures and verify again; if the **same check fails 3 times**, stop and
explain instead of trying a fourth time. Never call a failing model done.

## Inline snippet (when a tool does not fit)

```python
import FreeCAD as App, Part
doc = App.newDocument("chk")
a = doc.addObject("Part::Box", "A"); b = doc.addObject("Part::Box", "B")
b.Placement.Base = App.Vector(9, 0, 0)
doc.recompute()
for o in (a, b):
    s = o.Shape
    print(o.Name, s.isNull(), s.isValid(), len(s.Solids), round(s.Volume, 3), s.BoundBox, o.State)
print("overlap mm3", a.Shape.common(b.Shape).Volume)   # 100.0 = 1 x 10 x 10: a clash
holes = [(2 * f.Surface.Radius, f.Surface.Center, f.Surface.Axis)
         for f in a.Shape.Faces if isinstance(f.Surface, Part.Cylinder)]
print("cylinders", holes)
```
