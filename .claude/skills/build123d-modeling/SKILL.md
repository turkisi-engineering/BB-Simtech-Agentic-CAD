---
name: build123d-modeling
description: Core skill for writing build123d (Python, OpenCascade) CAD models on build123d 0.13.0. Use whenever a task builds or edits a part in build123d - a projects/<task>/model.py, a Params dataclass + main(params) factory, BuildPart/BuildSketch/BuildLine builder mode or algebra mode (Pos * Box - Cylinder), Locations/GridLocations/PolarLocations, Plane and Location arithmetic, extrude/revolve/loft/sweep, holes, mirror, split, fillet/chamfer order, joints and assemblies (RigidJoint, RevoluteJoint), and when porting CadQuery or OpenSCAD habits. Load build123d-selection for picking faces/edges, build123d-checking to verify, build123d-standard-parts for screws/gears/bearings.
---

# build123d modeling (0.13.0)

Our own guide, written from taucad/tau `cad-build123d` (the Params/main contract,
0.13 native joints) and gumyr/build123d v0.13.0 `docs/key_concepts*.rst`,
`docs/location_arithmetic.rst` and `docs/tips.rst`. Sources and licenses:
`build123d/LICENSES/SOURCE.md`.

Python here: `C:/Users/marya/AppData/Local/Programs/Python/Python313/python.exe`
(build123d 0.13.0). Check: `python -c "import build123d; print(build123d.__version__)"`.
Units are mm and degrees. Task work goes in `projects/<NN>_<name>/`.

## 1. The model contract

Start every part from `build123d/templates/main.py`:

```python
from dataclasses import dataclass
from build123d import *

@dataclass(frozen=True)
class Params:
    length: float = 40.0
    hole_d: float = 4.5
    def __post_init__(self):            # reject values that cannot build
        if not 0 < self.hole_d < self.length / 2:
            raise ValueError("hole_d out of range")

def main(p: Params = Params()) -> Part:  # builds and RETURNS the shape
    ...
```

- Every dimension is a `Params` field (scalar or `Literal`, with a default). Derived
  numbers are computed inside `main` from those fields, never typed twice.
- `main(p)` has no side effects: no export, no `show()`, no prints. The `__main__`
  block of the file builds, measures, compares with the hand-worked DESIGN_SPEC
  numbers and exports to `projects/<task>/out/`.
- Write the DESIGN_SPEC block (expected volume, bbox, solid count, feature
  positions) by hand **before** the geometry. `build123d/tools/measure.py model.py`
  can call `main(Params(**overrides))` for parameter sweeps.
- Reusable sub-assemblies are ordinary functions or `Compound` subclasses returning
  native shapes (taucad pattern); no framework.

## 2. Builder mode vs algebra mode

Both build the same B-rep; pick one per function and keep it consistent.

| | Builder mode | Algebra mode |
|---|---|---|
| Looks like | `with BuildPart() as p: Box(...); Hole(...)` | `part = Box(...) - Pos(x, y) * Cylinder(...)` |
| Placement | `Locations`, `GridLocations`, `PolarLocations`, `BuildSketch(plane)` | `Pos`, `Rot`, `Location`, `Plane * shape` |
| Combine | `mode=Mode.ADD/SUBTRACT/INTERSECT/PRIVATE` on each object | `+`, `-`, `&` |
| Result | `p.part` (`p.sketch`, `p.line`) | the expression value |
| Selectors | `p.faces()`, `p.edges(Select.LAST)` | `part.faces()`, `part.edges(Select.LAST)` |

Builder objects created inside a `with` are combined into the builder
automatically (default `Mode.ADD`). Operations (`extrude`, `fillet`, `mirror`...)
with no object argument act on the builder's pending sketch / current part.

Nested builders do **not** inherit placement: each builds in its own local
`Plane.XY` and is placed when it exits (`docs/tips.rst`). Inside `BuildSketch`
everything is 2D on local XY, so `sort_by(Axis.Z)` inside a sketch sorts
nothing (all Z = 0) - select in local X/Y, or select on the 3D part.

## 3. Placement (the #1 source of wrong geometry)

- **Primitives are centred by default.** `Box(10, 20, 30)` spans -5..5, -10..10,
  -15..15. `Cylinder(r, h)` is centred on Z too. Use
  `align=(Align.CENTER, Align.CENTER, Align.MIN)` to stand a part on Z = 0.
  `align=None` keeps the raw datum (box corner / cylinder base at 0).
- `Pos(x, y, z) * shape` translates; `Rot(X=90) * shape` rotates (degrees,
  about the world origin); `Location((x, y, z), (rx, ry, rz))` does both.
- Products apply right to left in the frame of what is on the left:
  `Plane.XZ * Pos(1, 2) * Box(...)` moves 1, 2 **in the plane's own X/Y**.
  `Pos(...) * Plane.XZ * sketch` is NOT `Pos(...) * (Plane.XZ * sketch)` -
  parenthesise when you mean "orient, then translate in world".
- `Plane.XY` normal +Z, `Plane.XZ` normal **-Y**, `Plane.YZ` normal +X. An
  extrude on `Plane.XZ` with a positive amount goes toward -Y. Pass `dir=` or
  check the bbox.
- `shape.moved(loc)` / `loc * shape` compose; `shape.located(loc)` REPLACES
  the location (it throws away an earlier rotation). `move()`/`locate()` are
  the in-place versions.
- Location patterns (`GridLocations`, `PolarLocations`, `HexLocations`) are in
  XY of the current workplane. For a pattern on a side face, sketch on that
  face (`with Locations(face):` / `BuildSketch(face)`) or map with
  `Plane.XZ * loc`.
- A hole/cut tool must overshoot both faces (1-2 mm). Coincident faces in a
  boolean are the classic silent failure.

Full worked examples: `references/text-to-cad-positioning.md`,
`references/vibecad-advanced-patterns.md`, `examples/04_positioning.py`,
`examples/22_plane_offsets_positions.py`, `examples/25_face_local_coordinates.py`.

## 4. Order of construction

1. **2D first.** Profile in `BuildSketch` (2D fillets/chamfers there are cheap and
   rarely fail), then `extrude` / `revolve` / `loft` / `sweep`.
2. **Bulk** additive features (bosses, ribs, walls). Features that must merge
   overlap by 1-2 mm; touching faces only can leave two solids.
3. **Subtractive** features: holes (`Hole`, `CounterBoreHole`,
   `CounterSinkHole`), pockets (`extrude(..., mode=Mode.SUBTRACT)`), slots.
4. **Shell / draft** if needed (fillet outside edges before shelling).
5. **Fillets and chamfers LAST**, with edges selected from the final solid
   (`build123d-selection`). A boolean after a fillet invalidates edge picks and
   can cut the fillet away.
6. Mirror / pattern whole features while the topology is simple.

After every boolean, check that the volume moved in the right direction and the
solid count is what you intend (`build123d-checking`).

## 5. Operations quick map (0.13.0 names; verify with `help()` when unsure)

| Need | Call |
|---|---|
| Prism | `extrude(amount=, dir=, both=, taper=, until=Until.NEXT)` |
| Turned part | `revolve(axis=Axis.Z, revolution_arc=360)` - profile on a plane containing the axis |
| Blend between sections | `loft(sections, ruled=False)` - same orientation and order |
| Along a path | `sweep(path=..., transition=Transition.RIGHT)` |
| Thin wall | `offset(amount=-t, openings=face)` (shells a part); 2D `offset` for outlines |
| Cut by plane | `split(bisect_by=Plane.XZ, keep=Keep.TOP)` |
| Symmetric | `mirror(about=Plane.YZ)` |
| Holes | `Hole(radius, depth=None)`, `CounterBoreHole(...)`, `CounterSinkHole(...)` (drill along -Z of the current workplane) |
| Text | `Text("ABC", font_size=)` in a sketch, then extrude |
| Draft faces | `draft(faces, neutral_plane, angle)` |
| Thicken a face | `thicken(face, amount)` |

There is **no** `BuildSheet` / sheet-metal builder in 0.13.0 (it exists only on
the dev branch after 0.13.0); model sheet parts as extrude + bends by hand or
use another tool. `Shape` is not exported by `from build123d import *` in
0.13.0 - use `build123d.topology.Shape` for type checks.

## 6. Assemblies and joints (0.13 native)

- Group parts with `Compound(children=[a, b], label="asm")`; give each part a
  `label`. A Compound does not fuse overlaps.
- Joints: `RigidJoint`, `RevoluteJoint`, `LinearJoint`, `CylindricalJoint`,
  `BallJoint`. `a.joints["j"].connect_to(b.joints["k"], angle=30)` moves `b`
  once; it is placement, not a solver. Connect children before building the
  parent Compound. See taucad's pattern summarised in
  `references/vibecad-advanced-patterns.md` and the joints tutorial
  (link in `build123d/docs/upstream-links.md`).
- Repeated parts (screws) as shallow copies keep files small (`docs/tips.rst`).

## 7. Habits LLMs bring from other kernels (wrong here)

- CadQuery: there is no `Workplane(...).box().faces(">Z")` chain; string
  selectors like `">Z"` do not exist. Use `faces().sort_by(Axis.Z)[-1]`.
- OpenSCAD: `translate([x,y,z]) cube(...)` thinking leads to corner-anchored
  boxes; build123d centres primitives. Prefer sketch + extrude over unions of
  cubes (CSG of many primitives gives fragile topology).
- `Cylinder(radius=4, height=10, base=(0, 0, 5))` is invented: write
  `Pos(0, 0, 5) * Cylinder(4, 10)`.
- `from build123d.exporters import export_gltf` fails: exporters are in the
  top-level `build123d` namespace.
- Methods that exist on CadQuery objects (`.val()`, `.workplane()`) are not
  build123d. Check `dir(obj)` before using a method you have not seen here.

More traps: `build123d/docs/known-traps.md`. Cheat sheet: `build123d/docs/cheatsheet.md`.

## 8. Examples in this skill (all run on build123d 0.13.0)

Run with `python -I build123d/tools/run_examples.py .claude/skills/build123d-modeling/examples`
(stubs the viewer, writes outputs to a temp folder).

| File | Shows |
|---|---|
| `01_simple_shapes.py` .. `08_hole_pattern.py` | primitives, booleans, export, Pos/Rot, sketch+extrude, fillet/chamfer, CSG, GridLocations holes (VibeCAD, MIT) |
| `21_split_and_mirror.py` .. `27_profile_vs_primitives.py` | split/mirror, plane offsets, SlotOverall, intersections, face-local coordinates, construction order, profile vs primitive (VibeCAD, MIT) |
| `gumyr_tea_cup*.py` | revolve + sweep + shell, builder and algebra versions (Apache-2.0) |
| `gumyr_cast_bearing_unit*.py` | cast housing with fillets and holes |
| `gumyr_fast_grid_holes*.py` | many holes efficiently |
| `gumyr_loft*.py` | loft between sections |

References: `references/text-to-cad-build123d-modeling.md` (kernel and placement
pitfalls), `references/text-to-cad-positioning.md`,
`references/vibecad-quick-reference.md`, `references/vibecad-advanced-patterns.md`.
Those files mention their own tooling (`cad.build123d`, `uvx`); it is not
installed here.

Errata for the verbatim references on 0.13.0 (each reproduced here; the copied
files are left unchanged):

| Reference snippet | What happens on 0.13.0 | Use instead |
|---|---|---|
| `vibecad-advanced-patterns.md` 3MF: `from build123d import ... export_3mf` | `ImportError`: there is no `export_3mf` | `m = Mesher(); m.add_shape(part); m.write("x.3mf")` |
| `vibecad-advanced-patterns.md` fillet: `box.edges().filter_by_position(Axis.Z, 25, 30)` on `Box(30, 30, 30)` | the box is centred (Z -15..15), nothing is selected, `fillet` raises "Nothing to fillet" | `box.edges().group_by(Axis.Z)[-1]` |
| `vibecad-advanced-patterns.md` revolve: `revolve(Rectangle(10, 30), axis=Axis.Y)` | the centred profile crosses the axis: `StdFail_NotDone` | `Rectangle(10, 30, align=(Align.MIN, Align.CENTER))` (profile on one side of the axis) |
| `text-to-cad-*.md` `from cad...` imports | `ModuleNotFoundError`: text-to-cad's own package | plain build123d plus `build123d/tools/` |
