# build123d known traps (0.13.0)

Our own list. Items marked **[checked]** were reproduced on this PC with build123d
0.13.0 (Python 3.13) on 2026-12-01; the rest are taken, rewritten, from:
gumyr/build123d v0.13.0 `docs/tips.rst` and `docs/OpenSCAD.rst` (Apache-2.0);
text-to-cad `build123d-modeling.md` "Placement and frame pitfalls" and "Kernel
pitfalls" (MIT; copy in `.claude/skills/build123d-modeling/references/`);
jefftan969/dycraft `build123d_authoring` placement traps and silent failures
(Apache-2.0, rewritten: dycraft works in metres, we work in mm); heibench/partspec
`docs/FAILURE-MODES.md` (Apache-2.0, rewritten). Links: `upstream-links.md`.

## Version and environment

- **[checked]** Installed: build123d 0.13.0. The dev branch and the "latest" docs
  (and `llms.txt`, `llms-full.txt`) are newer. **The sheet-metal builder
  (`BuildSheet`, `SheetMetalParameters`) is dev-only, not in 0.13.0**: the upstream
  `din_rail.py` examples fail here with `NameError: name 'BuildSheet' is not defined`.
- **[checked]** `Shape` is not exported by `from build123d import *` in 0.13.0. Use
  `import build123d as bd; bd.topology.Shape` for isinstance checks.
- Community code is written against the build123d of its day (partspec found a
  library that fails on 0.11.1 because `ShapePredicate` was removed). Run any copied
  script once before trusting it; most upstream examples are module-level scripts
  ending in `show(...)`, not `main(params)` functions - wrap them in a small adapter
  instead of rewriting them.
- OCP providers: `cadquery-ocp` and `cadquery-ocp-novtk` both install the top-level
  `OCP` package; installing both breaks imports at a later, unrelated moment
  (partspec). Do not add CadQuery or other OCP-based packages to this Python without
  asking; use a separate venv (`uv venv`) for experiments.
- `ocp_vscode` (the viewer) is not installed: `show()` in an upstream example raises
  `ModuleNotFoundError`. Run such files with `build123d/tools/run_examples.py`,
  which stubs the viewer. Never put `show()` in `main()`.

## Placement and frames

- **[checked]** Primitives are centred by default: `Box(10, 10, 10)` spans -5..5 on
  every axis. Use `align=(Align.CENTER, Align.CENTER, Align.MIN)` to sit on Z = 0.
  `align=None` keeps the raw datum (box corner / cylinder base at the origin).
- **[checked]** `Plane.XZ` normal is **-Y**: `extrude(Plane.XZ * Rectangle(10, 10), 5)`
  spans Y -5..0. `Plane.YZ` normal is +X, `Plane.XY` +Z. Pass `dir=` when the direction
  matters and check the bbox.
- **[checked]** `Pos(0, -110, 43.5) * Plane.XZ * sketch` groups as
  `(Pos * Plane.XZ) * sketch`: the offset is applied in the plane's own axes and the
  sketch lands at (0, -43.5, -110). Write `Pos(...) * (Plane.XZ * sketch)` to orient
  first and translate in world (centre (0, -110, 43.5)).
- **[checked]** `shape.located(loc)` REPLACES the location (a 45-degree rotation is
  lost); `shape.moved(loc)` and `loc * shape` compose. `locate()`/`move()` are the
  in-place versions. "Move vs locate" mistakes produce parts in the right place with
  the wrong orientation.
- **[checked]** `extrude(..., both=True)` extrudes the full amount each way: amount 5
  gives 10 total.
- `GridLocations`/`PolarLocations` are in the XY of the current workplane. A pattern
  on a side face needs `Locations(face)` / `BuildSketch(face)` or `Plane.XZ * loc`;
  otherwise the cutters sit outside a thin wall and remove nothing.
- Nested builders do not inherit placement: each builds on its own local XY and is
  placed when it exits. `BuildLine(Plane.XZ)` inside a `BuildSketch` gets placed on
  XZ and then flattened back to the sketch's XY - use the default plane inside sketches.
- Inside `BuildSketch` everything has Z = 0: `sort_by(Axis.Z)` returns an arbitrary
  element. Select in local X/Y.
- A polygon's winding sets its face normal and so the extrude direction; mirrored
  point lists flip it. Give `dir=` or list points anticlockwise.
- Euler angles hide the rotation frame; prefer one rotation at a time
  (`Rot(X=90)`) or an axis-angle, and check where a known point ends up.

## Booleans and topology (silent failures)

- **[checked]** A cut that removes everything does not raise: `Box(10,10,10) - Box(20,20,20)`
  is a `Compound` with 0 solids and volume 0. Test `result.solids()` after every cut.
- **[checked]** `a.intersect(b)` of two solids that do not meet returns `None`.
- **[checked]** `BoundBox.overlaps(other)` is False when one box CONTAINS the other
  (its docstring: "overlap without either one containing the other"), so a pin inside a
  housing or two identical parts look disjoint. Never use it as a clash pre-filter;
  compare min/max per axis instead (as `build123d/tools/interfere.py` does).
- **[checked]** Two boxes 0.001 mm apart "fuse" into a `Compound` of 2 solids without
  an error; touching faces did fuse into 1 solid here, but coincident faces are
  unreliable in general. Overlap features that must merge by 1-2 mm and check
  `len(part.solids())`.
- A cut tool that is exactly flush with a face (coincident faces) can fail or leave
  a skin. Overshoot cut tools 1-2 mm past every face they pass.
- A cut that misses leaves the volume unchanged; a shallow cut can lower the volume
  and still leave a membrane. Check the volume change against the tool's expected
  intersection, and for a through hole check the cylinder face height.
- A cutter crossing the whole width can split the part into two solids.
- `Compound(children=[...])` groups without fusing; subtracting overlapping compounds
  has left residual material. Fuse first, or cut each member.
- A union that comes out smaller than one of its operands has failed, even if valid.
- A hole that grows into the boundary stops being a hole (partspec: a slot lengthened
  6 -> 8 mm opened onto the plate edge; envelope, solid count and watertightness all
  stayed the same). Assert feature topology (hole count from cylinder faces, genus),
  not only size, and sweep parameters to their limits.
- `is_valid == True` does not prove the shape is the one you meant, that it is
  oriented correctly, or that a later boolean will work.
- Self-intersecting shapes (a helix touching itself after one turn) are invalid even
  when `is_valid` says True; split them into segments.
- An edge held from before a boolean is not the new solid's edge: `solid.fillet`
  silently skips it, `fillet(edges, r)` may round the OLD solid (dropping the cut).
  Select fillet/chamfer edges from the final solid.
- OCCT fillets fail on tangent chains and complex outlines; fillet in 2D (sketch) when
  possible, or build the transition as its own feature. Repeatedly reducing the radius
  does not help when an edge is split by a two-sided extrude; inspect the topology.
- Lofts: sections must be in order, consistently oriented and with matching edge
  correspondence. A smooth loft is one spline through all sections and can overshoot
  far from where sections were added; use evenly spaced sections or `ruled=True`, and
  measure clearances on the solid, not the sections.
- `ShapeList` in 2D algebra behaves like a Python list: `+` concatenates instead of
  fusing, and an empty intersection used as a cut removes nothing.
- Many cutters: cut them in one batch (`body - [a, b, c]`) when they do not overlap.

## Import and export

- **[checked]** `import_stl(path)` returns a `Face` (a triangle mesh), not a solid:
  no volume, no feature faces. STL -> STEP is a reverse-engineering job
  (user-level `stl2step-build123d` skill).
- **[checked]** Exporters are top-level (`from build123d import export_step`);
  `from build123d.exporters import export_gltf` is an invented path from older posts.
- STL/3MF tolerance defaults are 0.001 mm (large files). State the tolerance you use;
  0.01 mm is plenty for printing.
- A STEP must be re-imported and re-measured before delivery; an in-memory fix can
  fail after the round trip.

## Habits from other tools

- OpenSCAD: `translate([x, y, z]) cube([a, b, c])` is corner-anchored and builds by
  unions of 3D primitives. In build123d start from 2D (`BuildLine` -> `make_face` /
  `make_hull` -> `BuildSketch`) and extrude/revolve/loft/sweep; CSG of many primitives
  gives slow, fragile topology (`docs/OpenSCAD.rst`). `hull()` is `make_hull`,
  `minkowski` has no direct equivalent (use `offset`).
- CadQuery: no `Workplane` chains, no string selectors (`">Z"`, `"|Z"`). build123d
  selectors are `sort_by(Axis.Z)[-1]`, `filter_by(Axis.Z)`, or the operators
  `>`, `<`, `>>`, `<<`, `|` on a ShapeList (`docs/cheatsheet.md`). CadQuery and
  build123d share OCP, so `.wrapped` objects can be exchanged (`docs/tips.rst`).
- Invented keyword arguments seen in LLM output: `Cylinder(..., base=(x, y, z))`
  (use `Pos(x, y, z) * Cylinder(...)`), `extrude(direction=...)` (it is `dir=`),
  `revolve(angle=...)` (it is `revolution_arc=`). When unsure:
  `python -c "import build123d as bd, inspect; print(inspect.signature(bd.extrude))"`.
- Parameters that do not reach the geometry: a value printed in a report but never
  used by the model (partspec saw OpenSCAD drop `-D` overrides silently). Our
  `Params` dataclass rejects unknown names, and a parameter sweep shows whether each
  field changes the shape.
- Clearance allowances baked into a constant named for the nominal size
  (`od_608 = 22.5` for a 22 mm bearing) poison every model that uses it. Name
  nominal and fitted sizes separately and take limits from the standard or the
  drawing, never from the model's own constants.
