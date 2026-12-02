---
name: build123d-selection
description: Picking faces, edges and vertices in build123d 0.13.0 so fillets, chamfers, holes and sketches land on the right feature. Use whenever code selects topology - faces()/edges()/vertices(), sort_by, group_by, filter_by (Axis, Plane, GeomType, lambda), filter_by_position, SortBy.RADIUS/LENGTH/AREA, Select.LAST / Select.NEW history, choosing the top face or hole rims, sketching on a face with Locations(face), and when a fillet or chamfer hits the wrong edges, silently skips edges, or fails after a boolean. Use with build123d-modeling.
---

# build123d selection (0.13.0)

Our own summary of gumyr/build123d v0.13.0 `docs/topology_selection.rst`,
`docs/selectors.rst` and `docs/tutorial_selectors.rst`, plus the "Selecting edges
and faces" section of text-to-cad's build123d notes
(`../build123d-modeling/references/text-to-cad-build123d-modeling.md`).
Every pattern below is exercised, with asserts, in `examples/selectors_demo.py`.

## Rules

1. **Select by what the feature is**, not by its index in a list: its normal or
   axis, its plane, its position, its curve type, its radius. Indices
   (`edges()[3]`) change when topology changes.
2. **Re-select after every topology change.** A boolean, fillet or chamfer returns
   new topology. An edge held from before may not belong to the new solid:
   - `solid.fillet(radius, edges)` silently skips edges that are not the solid's own
     (and fails if none are left);
   - `fillet(edges, r)` (the operation) rounds the solid the edges came from - with
     edges held from before a cut, it can return the solid **without** the cut.
3. **Fillet/chamfer last**, with edges taken from the final solid
   (`part.edges()...`, inside the builder `p.edges()...`).
4. **Prove the selection.** Before you fillet, assert the count and, if it matters,
   the centres (`len(edges) == 4`). Count features by centre or axis, not by edge:
   a circular rim can be two half-circle edges, and a seam line is an edge too.
5. **Narrow in steps:** face first, then its edges
   (`part.faces().sort_by(Axis.Z)[-1].edges().filter_by(GeomType.CIRCLE)`).

## The toolbox

| Call | Returns |
|---|---|
| `part.faces()`, `.edges()`, `.vertices()`, `.solids()`, `.wires()` | `ShapeList` (all, = `Select.ALL`) |
| `.sort_by(Axis.Z)` | sorted by position along the axis; `[0]` lowest, `[-1]` highest |
| `.sort_by(SortBy.RADIUS / LENGTH / AREA / VOLUME / DISTANCE)` | sorted by a property |
| `.group_by(Axis.Z)` | list of groups at equal position; `[-1]` = everything at the top level |
| `.group_by(SortBy.LENGTH)` / `.group_by(lambda e: ...)` | groups by property |
| `.filter_by(Axis.Z)` | edges **parallel** to Z / faces whose **normal** is along Z |
| `.filter_by(Plane.XY)` | faces parallel to that plane, edges parallel to it (all 8 horizontal edges of a box, at any Z) |
| `.filter_by(GeomType.CIRCLE / LINE / PLANE / CYLINDER / ...)` | by geometry type |
| `.filter_by(lambda s: ...)` | any predicate (`abs(e.radius - 3) < 1e-6`) |
| `.filter_by_position(Axis.Z, zmin, zmax)` | centres inside a band |
| `.first`, `.last`, `[i]`, `.edge()`, `.face()` | one element (`.face()` raises unless exactly one) |
| `part.edges(Select.LAST)` | what the last operation brought in or created |
| `part.edges(Select.NEW)` | only what existed in no input (intersection edges, fillet faces) |

Short operator forms exist on a `ShapeList` (cheat sheet, 0.13.0): `>` / `<` = `sort_by`,
`>>` = `group_by(...)[-1]`, `<<` = `group_by(...)[0]`, `|` = `filter_by`
(`part.faces() >> Axis.Z` is the top group of faces). The method names read better in
reviewed code; use them.

`Select.LAST` / `Select.NEW` (0.13): a fused cylinder's faces are LAST; the circle
where it **passes through** a box is NEW; a cylinder merely standing on the box makes
no NEW edges (its bottom circle was brought in). After a fillet, the fillet faces
are LAST and NEW. They work in builder mode (`p.edges(Select.LAST)`) and on
algebra results (`(box - pocket).faces(Select.LAST)` = the pocket faces). A fresh
primitive has no history and raises if asked for LAST/NEW.

## Patterns that hold up

```python
top    = part.faces().sort_by(Axis.Z)[-1]                     # top face
bottom = part.faces().sort_by(Axis.Z)[0]
rims   = top.edges().filter_by(GeomType.CIRCLE)                # hole rims on the top
rims   = rims.filter_by(lambda e: abs(e.radius - 3) < 1e-6)    # only the R3 holes
vert   = part.edges().filter_by(Axis.Z)                        # vertical edges
outer  = vert.filter_by(lambda e: abs(e.center().X) > L/2 - 1e-3)
ring   = part.edges().group_by(Axis.Z)[-1]                     # all edges at max Z
biggest_hole = part.faces().filter_by(GeomType.CYLINDER).sort_by(SortBy.RADIUS)[-1]

with BuildPart() as p:
    Box(80, 60, 10)
    with Locations(p.faces().sort_by(Axis.Z)[-1]):  # work on a face
        with GridLocations(60, 40, 2, 2):
            Hole(radius=3)
    chamfer(p.edges(Select.LAST).filter_by(GeomType.CIRCLE), length=0.5)
```

## Traps

- Inside `BuildSketch`, geometry is on local `Plane.XY`: `sort_by(Axis.Z)` sorts
  equal values and returns an arbitrary item. Select in local X/Y, or on the 3D part.
- `filter_by(Axis.Z)` on **faces** means "normal along Z" (horizontal faces), on
  **edges** means "edge parallel to Z" (vertical edges). Easy to swap.
- `GeomType.CIRCLE` also matches fillet arcs; add a radius filter.
- A cylinder face has a seam edge parallel to its axis; `filter_by(Axis.Z)` on edges
  picks it up.
- `sort_by(Axis.Z)[-1]` on faces of a part with a domed or tilted top returns the face
  whose **centre** is highest - check `face.geom_type` and `face.normal_at()`.
- Float positions: compare with a tolerance (`abs(x - v) < 1e-6`), never `==`.
- Selecting by `face.center()` on a face with holes: the centre is the area centroid,
  which moves when holes are added.

## References

- `references/brep-mindset.md` (jmwright/cadquery-llm-skill, Apache-2.0): thinking in
  faces/edges/wires instead of triangles. Written for CadQuery; the ideas carry over,
  the API names do not.
- Upstream pages (links in `build123d/docs/upstream-links.md`): topology_selection,
  selectors, tutorial_selectors.
