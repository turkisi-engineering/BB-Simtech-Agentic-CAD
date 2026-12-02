---
name: freecad-partdesign
description: Use when a FreeCAD part should be parametric - PartDesign Body, Sketcher sketches attached to XY_Plane/XZ_Plane/YZ_Plane, Pad, Pocket, Revolution, Groove, Hole, Fillet, Chamfer, Mirrored, PolarPattern, LinearPattern, AdditiveBox/primitive features, Sketcher.Constraint signatures (Coincident, Horizontal, DistanceX, Diameter, Symmetric, PointOnObject), getting every sketch to DoF 0, named constraints driven by a Spreadsheet with setExpression, parameter sweeps, and the toponaming problem in FreeCAD 1.x (fillet edges lost after a size change). Headless freecadcmd on FreeCAD 1.1; load freecad-scripting first for how to run scripts.
---

# FreeCAD PartDesign and Sketcher (scripted, FreeCAD 1.1)

Workflow rules adapted from the PartDesign and sketching prompts of
spkane/freecad-addon-robust-mcp-server (Apache-2.0); API facts checked on FreeCAD 1.1.4 on
this PC. The wiki copy `freecad/docs/wiki/Sketcher_scripting.md` predates 1.1:
**verify on 1.1** anything taken from it.

Working example (runs, PASS): `examples/flange_partdesign.py`. It has a Spreadsheet, a
Revolution, a Pocket, a PolarPattern, a threaded Hole, Mirrored, Fillet, Chamfer and a
parameter sweep. Copy from it.

## Rules

1. **A Body first.** Create every PartDesign feature with `body.newObject(type, name)`, not
   `doc.addObject`, so it goes into the Body.
2. **Sketch on a datum, not a face**, when you can: the body's origin planes, with
   `AttachmentOffset` to lift or turn it. A face reference (`(pad, ["Face6"])`) is a
   toponaming risk. 1.x uses `sketch.AttachmentSupport = [(plane, "")]`; the old `Support`
   property is gone.
3. Get origin features **by Role**, not by name: the second Body's plane is `XY_Plane001`.
   ```python
   def origin(body, role):            # roles: X_Axis Y_Axis Z_Axis XY_Plane XZ_Plane YZ_Plane Origin
       return next(f for f in body.Origin.OriginFeatures if f.Role == role)
   ```
   `OriginFeatures` has 7 entries on 1.1: 3 axes, 3 planes, then an origin point.
4. **Every sketch at DoF 0**, closed profiles for Pad/Pocket/Revolution. After
   `doc.recompute()` check `sketch.DoF == 0` and empty `ConflictingConstraints`,
   `RedundantConstraints`, `MalformedConstraints`. `sketch.solve()` returns a solver status
   (0 = solved), **not** the DoF. After `App.openDocument`, `DoF` reads 0 until `solve()` runs.
5. **Recompute and check after each feature** (`obj.State` must not hold `Invalid`/`Error`/
   `Touched`; the body volume must change the way you expected).
6. **Patterns and Mirrored do not become the Tip.** On 1.1 a `PolarPattern`/`LinearPattern`/
   `Mirrored` made with `body.newObject` stays out of the chain: the next feature is built on
   the feature *before* the pattern, and the pattern ends up last. Set `body.Tip = pattern`
   right after creating it (measured: without it the 6-hole pattern had 1 hole).
7. **Hole properties read the base shape**: `doc.recompute()` before setting `Depth` etc. on a
   new `PartDesign::Hole`, else `ValueError: Base feature's TopoShape is invalid`.
8. **Parameters in a Spreadsheet** (or `App::VarSet`), sizes as named constraints driven by
   expressions. A plain number never follows a parameter.

## Sketcher in Python

GeoIds: your geometry 0, 1, 2 ...; `-1` = H_Axis (and the root point as `(-1, 1)`), `-2` = V_Axis.
PosIds: `1` start, `2` end, `3` centre, `0` the edge itself.

```python
import FreeCAD as App, Part, Sketcher
V = App.Vector
doc = App.newDocument("sk")
sheet = doc.addObject("Spreadsheet::Sheet", "Params")
sheet.set("A1", "length"); sheet.set("B1", "80 mm"); sheet.setAlias("B1", "length")
body = doc.addObject("PartDesign::Body", "Body")
origin = lambda role: next(f for f in body.Origin.OriginFeatures if f.Role == role)
sk = body.newObject("Sketcher::SketchObject", "BaseSketch")
sk.AttachmentSupport = [(origin("XY_Plane"), "")]
sk.MapMode = "FlatFace"
p = [V(-40, -25, 0), V(40, -25, 0), V(40, 25, 0), V(-40, 25, 0)]
g = [sk.addGeometry(Part.LineSegment(p[k], p[(k + 1) % 4]), False) for k in range(4)]  # False = not construction
for k in range(4):
    sk.addConstraint(Sketcher.Constraint("Coincident", g[k], 2, g[(k + 1) % 4], 1))  # end of k on start of k+1
sk.addConstraint(Sketcher.Constraint("Horizontal", g[0])); sk.addConstraint(Sketcher.Constraint("Horizontal", g[2]))
sk.addConstraint(Sketcher.Constraint("Vertical", g[1])); sk.addConstraint(Sketcher.Constraint("Vertical", g[3]))
sk.addConstraint(Sketcher.Constraint("Symmetric", g[0], 1, g[1], 2, -1, 1))   # corners 0 and 2 about the root
i = sk.addConstraint(Sketcher.Constraint("DistanceX", g[0], 1, g[0], 2, 80.0))
sk.renameConstraint(i, "length")
sk.setExpression("Constraints.length", "Params.length")          # by name; "Constraints[%d]" % i also works
sk.addConstraint(Sketcher.Constraint("DistanceY", g[1], 1, g[1], 2, 50.0))
c = sk.addGeometry(Part.Circle(V(20, 0, 0), V(0, 0, 1), 5), False)
sk.addConstraint(Sketcher.Constraint("PointOnObject", c, 3, -1))   # centre (pos 3) on H_Axis (GeoId -1)
sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, c, 3, 20.0))  # root point -> centre, along X
sk.addConstraint(Sketcher.Constraint("Diameter", c, 10.0))
pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 6
doc.recompute()
assert sk.DoF == 0 and not sk.ConflictingConstraints, sk.DoF
assert abs(body.Shape.Volume - (80 * 50 - 3.141592653589793 * 25) * 6) < 1e-6   # the circle is a hole
sheet.set("B1", "100 mm"); doc.recompute()
assert abs(body.Shape.BoundBox.XLength - 100) < 1e-9                             # follows the parameter
print("sketch example OK", sk.DoF, round(body.Shape.Volume, 3))
```

A centred rectangle at DoF 0 = 4 lines + 4 Coincident + 2 Horizontal + 2 Vertical +
1 Symmetric (corner 0 and corner 2 about the root) + DistanceX + DistanceY
(`freecad/templates/model.py`, `centered_rectangle`). Expressions evaluate on recompute only.

## Features (property names checked on 1.1)

| Feature | Key properties |
|---|---|
| `PartDesign::Pad` | `Profile`, `Length`, `Type` (`Length`, `UpToLast`, `UpToFirst`, `UpToFace`, `UpToShape`), `SideType` (`One side`, `Two sides`, `Symmetric`), `Length2`, `Reversed`. On 1.1 two lengths are `SideType="Two sides"` + `Length2`; the old `Type` value is listed as `?TwoLengths` (hidden, legacy) |
| `PartDesign::Pocket` | same; `Type` also `ThroughAll`. A sketch at z=0 with `Type="ThroughAll"`, `SideType="Symmetric"` cuts through a part above and below it |
| `PartDesign::Revolution` / `Groove` | `Profile`, `ReferenceAxis = (sketch, ["V_Axis"])` or `(origin(body,"Z_Axis"), [""])`, `Angle` |
| `PartDesign::Hole` | `Profile` (sketch: circle centres), `ThreadType` (`None`, `ISOMetricProfile`, `ISOMetricFineProfile`, `UNC`, ...), `ThreadSize` (`"M6x1.0"`: the name carries the pitch), `Threaded`, `ModelThread`, `ThreadFit`, `HoleCutType` (`None`, `Counterbore`, `Countersink`, `Counterdrill`; the screw types `ISO 4762`, `ISO 10642`, `ISO 2009`, `DIN 7984`, ... appear only **after** `ThreadType`/`ThreadSize` are set), `DepthType` (`Dimension`, `ThroughAll`), `Depth`, `DrillPoint` (`Flat`, `Angled`). Drills from the sketch plane against its normal |
| `PartDesign::Fillet` / `Chamfer` | `Base = (feature, ["Edge12", ...])`, `Radius` / `Size` |
| `PartDesign::PolarPattern` | `Originals = [feature]`, `Axis = (origin(body,"Z_Axis"), [""])`, `Angle`, `Occurrences`; then `body.Tip = pattern` |
| `PartDesign::LinearPattern` | `Originals`, `Direction = (origin(body,"X_Axis"), [""])`, `Length`, `Occurrences`; then `body.Tip` |
| `PartDesign::Mirrored` | `Originals`, `MirrorPlane = (origin(body,"XZ_Plane"), [""])`; then `body.Tip` |
| `PartDesign::AdditiveBox` / `SubtractiveCylinder` ... | primitive features with `Length/Width/Height`, `Radius/Height`, `Placement` |

Measured on 1.1.4: threaded `M5x0.8` Hole with `ModelThread=False` gives a 4.2 mm bore
(tap drill); `ISO 4762` M6 counterbore is 11.0 x 6.4 mm over a 6.6 mm hole; `ISO 10642` M5 is a
90 degree countersink 11.2 mm wide over a 5.5 mm hole.

## Toponaming (FreeCAD 1.x)

Edge and face names (`Edge26`, `Face6`) belong to one shape. 1.x keeps an element map, but it
does not always survive a size change. Measured with the example: changing `r_hub` and
`h_total` left `HubFillet` **Invalid** with `Invalid edge link: ...Edge26`, and it stayed
invalid after the values were set back. Changing `pcd` and `n_bolt` was fine.

- Pick edges/faces by geometry at the moment you set them (circle radius and centre, face
  normal and position), as `circle_edge()` in the example does.
- After every parameter change: recompute, check every `State`, and re-pick the dress-up
  references if a feature is Invalid (`repick_edges()` in the example), or rebuild the model
  from the script, which is the normal route for a scripted part.
- Prefer datum planes + offsets over face attachment; prefer sketch features over fillets on
  edges that move; put fillets and chamfers last.

## Parameter sweep (must do before delivery)

Drive the Spreadsheet, recompute, measure, compare with the hand value for that case, set it
back, measure again. The example sweeps (`pcd=84, n_bolt=8`) and (`r_hub=24, h_total=36`):
volumes 91337.649 and 112061.690 mm3, both equal to the hand calculation; the second case
needed the edge re-pick.

## Body inside an App::Part

`body.Shape` is in the Part's local frame. The global shape is
`obj.getGlobalPlacement()` applied to the shape (`freecad/tools/fclib.py`, `global_shape`).
Measure assemblies with `freecad/tools/measure.py` / `interfere.py`, which do this.

More: `freecad/docs/cheatsheet.md`, `freecad/docs/known-traps.md`,
`freecad/docs/wiki/Sketcher_scripting.md` (verify on 1.1).
