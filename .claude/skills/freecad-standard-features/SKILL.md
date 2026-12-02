---
name: freecad-standard-features
description: Use when a FreeCAD part needs standard mechanical features - bolt clearance holes (ISO 273 close/normal/loose fit), counterbores for socket head cap screws (ISO 4762), countersinks for flat/countersunk screws (ISO 10642, ISO 2009), tapped holes with the right tap-drill size (M3, M4, M5, M6, M8 ...), heat-set threaded insert pockets for 3D-printed parts, and involute spur gears (module, teeth, pressure angle). Covers PartDesign::Hole with ISO metric thread sizes, the shared size tables in data/, and how to measure each feature. FreeCAD 1.1 headless; load freecad-partdesign for the Body/Sketch basics.
---

# FreeCAD standard features (holes, inserts, gears)

Our own text, informed by the `fastener-hole`, `thread-insert` and `gear` skills of
ghbalf/freecad-ai (LGPL-2.1; read for facts, nothing copied; their addon tool calls are
replaced by freecadcmd code). Size tables in `data/` are bd_warehouse's CSVs (Apache-2.0,
see `data/SOURCE.md`). Working example (runs, PASS): `examples/standard_features.py`.

## Pick the feature

| Need | Use | Size source |
|---|---|---|
| bolt passes through | `PartDesign::Hole`, `ThreadType="None"`, `Diameter` = clearance, `DepthType="ThroughAll"` | `data/clearance_hole_sizes.csv` (Close / Normal / Loose) |
| socket head cap screw sits below the surface | `PartDesign::Hole`, `ThreadType="ISOMetricProfile"`, `ThreadSize="M6x1.0"`, `Threaded=False`, `HoleCutType="ISO 4762"` | FreeCAD's own screw tables (cut diameter/depth filled in) |
| countersunk screw | same with `HoleCutType="ISO 10642"` (socket countersunk) or `"ISO 2009"` (slotted) | FreeCAD's tables |
| tapped hole | `Threaded=True`, `ModelThread=False` (cosmetic: bore = tap drill), `DepthType="Dimension"`, `Depth`, `DrillPoint` | FreeCAD's tables; compare with `data/tap_hole_sizes.csv` |
| heat-set insert | blind `PartDesign::Hole` (`ThreadType="None"`, `Diameter`, `Depth`, `DrillPoint="Flat"`) or a Pocket | the insert maker's datasheet (sizes vary by brand: do not guess) |
| spur gear | `PartDesign.InvoluteGearFeature.makeInvoluteGear(name)` then move it into the Body and Pad it | module, teeth, pressure angle from the spec |

Thread sizes carry the pitch in their name (`M5x0.8`, `M6x1.0`, `M8x1.25`): list them with
`hole.getEnumerationsOfProperty("ThreadSize")` after setting `ThreadType`. `ThreadFit` is
`Medium`, `Fine` or `Coarse` for clearance holes. Set `ThreadType` and `ThreadSize` **before** `HoleCutType`:
on a fresh Hole the cut-type list holds only `None`, `Counterbore`, `Countersink`, `Counterdrill`
(checked on 1.1.4); the screw types (`ISO 4762`, `ISO 10642`, `ISO 2009`, `DIN 7984`, ...) appear
once a thread size is set.

## Measured on FreeCAD 1.1.4 (from the example)

| Feature | Result |
|---|---|
| `ISO 4762` M6 counterbore, through 12 mm plate | 6.6 mm hole + 11.0 mm counterbore 6.4 mm deep |
| M4 clearance from the CSV (Normal) | 4.5 mm through |
| `ISO 10642` M5 countersink | 90 degree cone 11.2 mm wide over a 5.5 mm hole |
| threaded `M5x0.8`, `ModelThread=False` | 4.2 mm bore (tap drill) |
| insert pocket 4.0 x 6.0 mm (placeholder values) | 4.0 mm cylinder from z=6 to z=12 |
| gear m=2, z=20, 20 deg, 10 mm wide, 8 mm bore | tip diameter 44.00 (= m(z+2)), one valid solid, volume between root and tip discs |

## Recipe (holes from a sketch of centres)

1. Body with the base solid; `doc.recompute()`.
2. Sketch on `XY_Plane` with `AttachmentOffset` z = top face height (no face pick), one small
   fixed circle per hole centre (DistanceX/DistanceY from the root, Diameter): DoF 0.
3. `doc.recompute()` **before** creating/setting the Hole (its setters need the base shape).
4. `PartDesign::Hole`: `Profile = sketch`, then type, size, cut type, depth.
5. Patterns: `PolarPattern` / `LinearPattern` / `Mirrored` of the Hole, then `body.Tip = pattern`.
6. Measure every hole: coaxial cylinders give diameters and z-ranges (depths); cones give the
   countersink angle and width; positions from `Surface.Center`. `freecad/tools/measure.py`
   lists them as `cylinders`.

## Gears

`makeInvoluteGear` makes a document-level `Part::Part2DObjectPython` (a closed wire). In a
Body: `body.addObject(gear)`, set `NumberOfTeeth`, `Modules` (`"2 mm"`), `PressureAngle`
(`"20 deg"`), `HighPrecision`, recompute, then `Pad` it. Creating it with
`body.newObject("PartDesign::FeaturePython", ...)` fails on 1.1
(`'FeaturePython' object has no attribute 'positionBySupport'`). Check: tip diameter
`m(z+2)` from the largest vertex radius, one valid solid, height. The tooth form itself is
not checked by these measurements; say so in the report.

## Notes

- Check the hole tables against the spec or drawing: clearance fit, counterbore depth for
  the head height plus any washer, thread engagement length.
- `data/` is a local copy; the orchestrator plans to move it to `shared/standards/` for all tools.
