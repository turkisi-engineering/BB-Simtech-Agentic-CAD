"""Selector patterns that hold up, each with an assert that proves what it picked.

Our own example (BB SimTech), written from gumyr/build123d v0.13.0
docs/topology_selection.rst, docs/selectors.rst and docs/tutorial_selectors.rst.
Tested with build123d 0.13.0:
    python -I .claude/skills/build123d-selection/examples/selectors_demo.py
"""
from build123d import (Align, Axis, Box, BuildPart, BuildSketch, Circle,
                       Cylinder, GeomType, GridLocations, Hole, Locations,
                       Mode, Plane, Pos, Rectangle, Select, SortBy, chamfer,
                       extrude, fillet)

# 80 x 60 x 10 plate, 4 holes d6, a d20 boss 12 high on top, then finishing.
with BuildPart() as plate:
    Box(80, 60, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))   # Z 0..10

    # 1. A face by position: the highest face normal to Z = the top face.
    top = plate.faces().sort_by(Axis.Z)[-1]
    assert abs(top.center().Z - 10) < 1e-9

    # 2. Work on that face: Locations(face) puts the sketch/feature on it.
    with Locations(top):
        with GridLocations(60, 40, 2, 2):
            Hole(radius=3)

    # 3. Select.LAST = the edges made by the LAST operation (the 4 holes):
    #    8 circles (top and bottom rim of each hole).
    hole_edges = plate.edges(Select.LAST).filter_by(GeomType.CIRCLE)
    assert len(hole_edges) == 8, len(hole_edges)

    # 4. Boss standing ON the top face. Select.LAST = what the last operation
    #    brought in (the boss side and top face); Select.NEW = only what existed
    #    in no input. The boss's bottom circle was brought in, not made, so
    #    NEW is empty here (it would hold the intersection circles if the boss
    #    passed through the plate). See docs/topology_selection.rst, v0.13.0.
    with BuildSketch(Plane.XY.offset(10)):
        Circle(10)
    extrude(amount=12)
    assert len(plate.faces(Select.LAST)) == 2
    assert len(plate.edges(Select.NEW)) == 0
    boss_top = plate.faces().sort_by(Axis.Z)[-1]
    assert abs(boss_top.center().Z - 22) < 1e-9

    # 5. group_by + [-1]: all edges at the max Z level (the boss top circle).
    top_ring = plate.edges().group_by(Axis.Z)[-1]
    assert len(top_ring) == 1 and top_ring[0].geom_type == GeomType.CIRCLE

    # 6. filter_by(Axis.Z) = edges PARALLEL to Z (the 4 plate corners here;
    #    the boss is a cylinder, its seam line is also parallel to Z).
    vertical = plate.edges().filter_by(Axis.Z)
    corners = vertical.filter_by(lambda e: abs(e.center().X) > 39)
    assert len(corners) == 4, len(corners)

    # 7. Finishing LAST, with edges re-selected from the current solid.
    fillet(corners, radius=5)
    fillet(plate.edges().group_by(Axis.Z)[-1], radius=1)      # boss top edge
    # chamfer the hole rims on the bottom face (select face first, then its edges)
    bottom = plate.faces().sort_by(Axis.Z)[0]
    # GeomType.CIRCLE alone is not enough: the R5 corner fillets left arcs on
    # this face too. Narrow by radius (the holes are R3).
    rims = bottom.edges().filter_by(GeomType.CIRCLE).filter_by(lambda e: abs(e.radius - 3) < 1e-6)
    # An edge count is not a feature count either: a rim can come out as
    # 2 half-circle edges. Count features by their centres instead.
    centres = {(round(e.arc_center.X, 3), round(e.arc_center.Y, 3)) for e in rims}
    assert len(centres) == 4, centres
    chamfer(rims, length=0.5)

part = plate.part
assert part.is_valid and len(part.solids()) == 1

# 8. Sort by a property instead of a position: the biggest circle edges.
biggest = part.edges().filter_by(GeomType.CIRCLE).sort_by(SortBy.RADIUS)[-1]
print(f"largest circular edge radius = {biggest.radius:.3f}")

# 9. filter_by_position: faces whose position lies in a Z band. Here 8 =
#    4 hole walls + 4 corner fillet faces: narrow by radius when it matters.
walls = part.faces().filter_by(GeomType.CYLINDER).filter_by_position(Axis.Z, 0, 10)
print(f"cylinder faces between Z 0..10: {len(walls)}")

result = part
print(f"volume={part.volume:.3f}  faces={len(part.faces())}")
