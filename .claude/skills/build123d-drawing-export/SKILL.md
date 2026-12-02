---
name: build123d-drawing-export
description: Getting build123d 0.13.0 geometry in and out - export STEP (exact B-rep), STL and 3MF (tessellation tolerance), BREP, GLB/glTF, OBJ; import STEP, BREP, STL (as a mesh face), SVG and DXF; 2D technical drawings with project_to_viewport, ExportSVG and ExportDXF (visible/hidden layers, ExtensionLine dimensions, TechnicalDrawing title block); DXF profiles for laser/waterjet; STEP round-trip checks. Use whenever a task delivers files from a build123d model, makes a drawing or DXF, or reads an existing CAD file into build123d. For STL-scan-to-STEP reverse engineering use the user-level stl2step-build123d skill instead.
---

# build123d drawing and export (0.13.0)

Our own text from gumyr/build123d v0.13.0 `docs/import_export.rst` and
`docs/tech_drawing_tutorial.rst`, checked against the installed 0.13.0 signatures.
Longer notes copied verbatim (MIT): `references/text-to-cad-exports.md`,
`references/text-to-cad-2d-profiles-and-dxf.md` (they mention text-to-cad's own
`cad` CLI and viewer, which are not installed here). Licenses:
`build123d/LICENSES/SOURCE.md`.

Outputs go to `projects/<task>/out/`. `build123d/tools/export.py` writes
STEP/STL/3MF/BREP/GLB with the tolerances below and re-imports the STEP to check it.

## 1. 3D export

| Format | Call (0.13.0) | Notes |
|---|---|---|
| STEP | `export_step(shape, path, unit=Unit.MM)` | exact B-rep: the deliverable for CAD/CAM. Keeps labels and colours of a `Compound` assembly. |
| STL | `export_stl(shape, path, tolerance=0.001, angular_tolerance=0.1, ascii_format=False)` | mesh; `tolerance` is chordal deviation in mm. 0.01 mm is plenty for printing; finer only grows the file. |
| 3MF | `m = Mesher(); m.add_shape(shape, linear_deflection=0.001, angular_deflection=0.1); m.write(path)` | mesh with units and colours; several shapes/parts in one file. |
| BREP | `export_brep(shape, path)` | OCCT native, exact, no assembly metadata |
| GLB | `export_gltf(shape, path, binary=True, linear_deflection=, angular_deflection=)` | for web viewers / renders |
| OBJ | `export_obj(...)` | mesh |

Exporters live in the top-level namespace (`from build123d import export_step`);
`build123d.exporters.export_gltf` does not exist. Angular tolerances are radians.

Always, after writing a STEP: `back = import_step(path)` and compare `back.volume`
and `back.bounding_box()` with the in-memory shape. A STEP that does not round-trip
is not a deliverable.

## 2. Import

| Source | Call | Gives |
|---|---|---|
| STEP | `import_step(path)` | `Compound` (assemblies keep children, labels, colours) |
| BREP | `import_brep(path)` | shape |
| STL | `import_stl(path)` | a **Face** made of triangles, not a solid: no volume, no feature faces, booleans are fragile. |
| SVG | `import_svg(path)` | edges/faces in XY; check the scale (SVG px vs mm) |
| DXF | `import_dxf(path)` | 2D edges/faces; then `make_face` + `extrude` |

Measure every import before using it: `build123d/tools/measure.py file.step`
(validity, solids, volume, bbox). Imported STEPs can be invalid - repair ladder in
`build123d-checking`.

STL/scan to clean parametric STEP is reverse engineering, not import: use the
user-level `stl2step-build123d` skill (and the `stl-re-*` skills) rather than
re-doing it here.

## 3. 2D drawings (SVG / DXF)

1. `visible, hidden = part.project_to_viewport(viewport_origin, viewport_up=(0, 0, 1), look_at=(0, 0, 0))`
   returns two `ShapeList[Edge]` in the view's 2D frame; the frame origin is the
   projection of `look_at`. Front view: origin `(0, -d, 0)`, up `(0, 0, 1)`; top view:
   origin `(0, 0, d)`, up `(0, 1, 0)`; right view: origin `(d, 0, 0)`, up `(0, 0, 1)`;
   isometric: `(d, -d, d)`. `d` a few times the part size.
2. Place each view on the sheet with `Pos(x, y) * edge`.
3. `ExportSVG(unit=Unit.MM, scale=1, margin=5)` or `ExportDXF(unit=Unit.MM)`;
   `add_layer(name, line_weight=, line_type=LineType.ISO_DASH, fill_color=)`;
   `add_shape(shapes, layer=name)`; `write(path)`. Put hidden lines on a dashed layer.
4. Dimensions: `ExtensionLine(border=[p0, p1], offset=8, draft=Draft(font_size=3.5, decimal_precision=1))`
   (points left to right + positive offset = below; checked in the example). Title
   block and border: `TechnicalDrawing(title=, sub_title=, drawing_number=, page_size=PageSize.A4, drawing_scale=1.0)`.
   Text and arrowheads are faces: give their SVG layer a `fill_color`.
5. Read the SVG/DXF back (or render it) before you call it done: count edges per
   layer, check the dimension text says what the model measures.

Runnable example: `examples/drawing_views.py` (L-bracket -> STEP + STL with
round-trip assert, front/top/right/iso views, hidden lines dashed, one dimension,
A4 title block, SVG and DXF). Run it from an output folder:
`cd projects/<task>/out && python -I ../../../.claude/skills/build123d-drawing-export/examples/drawing_views.py`.

## 4. DXF for cutting (laser, waterjet, router)

A flat part's cutting profile is a section or the top face's outline, not a
projection with hidden lines: take `part.faces().sort_by(Axis.Z)[-1]` (or
`section()`), export its outer and inner wires on one layer, at 1:1, in mm. Closed
loops only; check with `import_dxf` + `make_face` that it rebuilds the face with the
right area. More: `references/text-to-cad-2d-profiles-and-dxf.md`.

## 5. Traps

- STL/3MF tolerance defaults in 0.13.0 are 0.001 mm (fine and big); state the value
  you use.
- `export_step` of a `ShapeList` or a Python list: wrap it in `Compound(children=[...])`
  first so labels survive.
- Units: STEP carries mm; STL carries no units at all (receivers often assume mm).
  3MF carries units.
- The sheet-metal flat pattern builder is dev-only (after 0.13.0): no automatic
  unfold here.
