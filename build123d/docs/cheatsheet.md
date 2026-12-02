<!-- Source: gumyr/build123d@38effd34 (tag v0.13.0):docs/cheat_sheet.rst
(https://github.com/gumyr/build123d/blob/38effd343e1508964673faf59300a5cc68fbedc1/docs/cheat_sheet.rst).
License: Apache-2.0, see build123d/LICENSES/LICENSE-Apache-2.0. Converted from RST to Markdown
by a one-off script (cards -> headings, Sphinx roles -> code names, grid tables -> pipe tables);
content otherwise unchanged. The dev-branch cheat sheet is newer and lists features that are
NOT in 0.13.0 - use this one. -->

# build123d 0.13.0 cheat sheet

All names below exist in the installed build123d 0.13.0 (checked with hasattr).
API reference for any name: `python -c "import build123d as bd; help(bd.<Name>)"`.

## Stateful Contexts

- `BuildLine`, `BuildPart`, `BuildSketch`
- `GridLocations`, `HexLocations`, `Locations`, `PolarLocations`

## Objects

### 1D - BuildLine

- `Airfoil`
- `Bezier`
- `BlendCurve`
- `BSpline`
- `CenterArc`
- `ConstrainedArcs`
- `ConstrainedLines`
- `DoubleTangentArc`
- `EllipticalCenterArc`
- `EllipticalStartArc`
- `ParabolicCenterArc`
- `HyperbolicCenterArc`
- `FilletPolyline`
- `Helix`
- `IntersectingLine`
- `JernArc`
- `Line`
- `PolarLine`
- `Polyline`
- `RadiusArc`
- `SagittaArc`
- `Spline`
- `TangentArc`
- `ThreePointArc`

### 2D - BuildSketch

- `Arrow`
- `ArrowHead`
- `Circle`
- `DimensionLine`
- `Ellipse`
- `ExtensionLine`
- `Polygon`
- `Rectangle`
- `RectangleRounded`
- `RegularPolygon`
- `SlotArc`
- `SlotCenterPoint`
- `SlotCenterToCenter`
- `SlotOverall`
- `Superellipse`
- `Text`
- `TechnicalDrawing`
- `Trapezoid`
- `Triangle`

### 3D - BuildPart

- `Box`
- `Cone`
- `ConvexPolyhedron`
- `CounterBoreHole`
- `CounterSinkHole`
- `Cylinder`
- `Hole`
- `Sphere`
- `Torus`
- `Wedge`

## Operations

### 1D - BuildLine

- `insert`
- `bounding_box`
- `chamfer`
- `fillet`
- `mirror`
- `offset`
- `project`
- `scale`
- `split`

### 2D - BuildSketch

- `insert`
- `bounding_box`
- `chamfer`
- `fillet`
- `full_round`
- `make_face`
- `make_hull`
- `mirror`
- `offset`
- `project`
- `scale`
- `split`
- `sweep`
- `trace`

### 3D - BuildPart

- `insert`
- `bounding_box`
- `chamfer`
- `draft`
- `extrude`
- `fillet`
- `loft`
- `make_brake_formed`
- `mirror`
- `offset`
- `project`
- `project_workplane`
- `revolve`
- `scale`
- `section`
- `split`
- `sweep`
- `thicken`

## Selectors

### 1D - BuildLine

- `vertices`
- `edges`
- `wires`

### 2D - BuildSketch

- `vertices`
- `edges`
- `wires`
- `faces`

### 3D - BuildPart

- `vertices`
- `edges`
- `wires`
- `faces`
- `solids`

## Selector Operators

| Operator | Operand | Method |
|---|---|---|
| > | `Axis`, `Edge`, `Wire`, `SortBy` | `sort_by` |
| < | `Axis`, `Edge`, `Wire`, `SortBy` | `sort_by` |
| >> | `Axis`, `Edge`, `Wire`, `SortBy` | `group_by`[-1] |
| << | `Axis`, `Edge`, `Wire`, `SortBy` | `group_by`[0] |
| &#124; | `Axis`, `Plane`, `GeomType`, `Convexity` | `filter_by` |
| [] |  | python indexing / slicing |
|  | `Axis` | `filter_by_position` |

## Edge and Wire Operators

| Operator | Operand | Method | Description |
|---|---|---|---|
| @ | float | `position_at` | Position as Vector along object |
| % | float | `tangent_at` | Tangent as Vector along object |
| ^ | float | `location_at` | Location along object |

These operators normally use values from 0.0 to 1.0. Outside that range,
an `Edge` evaluates its underlying curve where supported, while a `Wire`
clamps to its first or last point.

## Shape Operators

| Operator | Operand | Method | Description |
|---|---|---|---|
| == | Any | `is_same` | Compare CAD objects not including meta data |
| + | Shape &#124; Iterable[Shape] |  | Add CAD objects |
| - | Shape &#124; Iterable[Shape] |  | Subtract CAD objects |
| & | Shape &#124; Iterable[Shape] |  | Intersect CAD objects |

## Plane Operators

| Operator | Operand | Description |
|---|---|---|
| == | `Plane` | Check for equality |
| != | `Plane` | Check for inequality |
| - | `Plane` | Reverse direction of normal |
| * | `Location` &#124; Shape | Relocate |

## Location Operators

| Operator | Operand | Description |
|---|---|---|
| == | `Location` | Check for equality |
| != | `Location` | Check for inequality |
| - | `Location` | Reverse direction of normal |
| & | `Axis`  &#124; `Location` &#124; `Plane` &#124; `VectorLike` &#124; `Shape` | Intersect |
| * | `Shape` &#124; `Location` &#124; Iterable[`Location`] | Relocate |

## Vector Operators

| Operator | Operand | Method | Description |
|---|---|---|---|
| + | `Vector` | `add` | add |
| - | `Vector` | `sub` | subtract |
| * | `float` | `multiply` | multiply by scalar |
| / | `float` | `multiply` | divide by scalar |

## Vertex Operators

| Operator | Operand | Method |
|---|---|---|
| + | `Vertex` | `add` |
| - | `Vertex` | `sub` |

## Enums

|  |  |
|---|---|
| `Align` | MIN, CENTER, MAX |
| `ApproxOption` | ARC, NONE, SPLINE |
| `AngularDirection` | CLOCKWISE, COUNTER_CLOCKWISE |
| `CenterOf` | GEOMETRY, MASS, BOUNDING_BOX |
| `Convexity` | CONVEX, CONCAVE, SMOOTH, SADDLE |
| `Extrinsic` | XYZ, XZY, YZX, YXZ, ZXY, ZYX, XYX, XZX, YZY, YXY, ZXZ, ZYZ |
| `FontStyle` | REGULAR, BOLD, BOLDITALIC, ITALIC |
| `FrameMethod` | CORRECTED, FRENET |
| `GeomType` | BEZIER, BSPLINE, CIRCLE, CONE, CYLINDER, ELLIPSE, EXTRUSION, HYPERBOLA, LINE, OFFSET, OTHER, PARABOLA, PLANE, REVOLUTION, SPHERE, TORUS |
| `Intrinsic` | XYZ, XZY, YZX, YXZ, ZXY, ZYX, XYX, XZX, YZY, YXY, ZXZ, ZYZ |
| `HeadType` | CURVED, FILLETED, STRAIGHT |
| `Keep` | ALL, TOP, BOTTOM, BOTH, INSIDE, OUTSIDE |
| `Kind` | ARC, INTERSECTION, TANGENT |
| `LengthMode` | DIAGONAL, HORIZONTAL, VERTICAL |
| `MeshType` | OTHER, MODEL, SUPPORT, SOLIDSUPPORT |
| `Mode` | ADD, SUBTRACT, INTERSECT, REPLACE, PRIVATE |
| `NumberDisplay` | DECIMAL, FRACTION |
| `PageSize` | A0, A1, A2, A3, A4, A5, A6, A7, A8, A9, A10, LEDGER, LEGAL, LETTER |
| `PositionMode` | LENGTH, PARAMETER |
| `PrecisionMode` | LEAST, AVERAGE, GREATEST, SESSION |
| `Select` | ALL, LAST, NEW |
| `Side` | BOTH, LEFT, RIGHT |
| `SortBy` | LENGTH, RADIUS, AREA, VOLUME, DISTANCE |
| `TextAlign` | BOTTOM, CENTER, LEFT, RIGHT, TOP, TOPFIRSTLINE |
| `Transition` | RIGHT, ROUND, TRANSFORMED |
| `Unit` | MC, MM, CM, M, IN, FT |
| `Until` | FIRST, LAST, NEXT, PREVIOUS |

