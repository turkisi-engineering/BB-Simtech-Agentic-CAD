# Source: gumyr/build123d@088a0ef3:examples/cast_bearing_unit_algebra.py (https://github.com/gumyr/build123d/blob/088a0ef3987e18e80c4692bf9e8ed154d249af28/examples/cast_bearing_unit_algebra.py). License: Apache-2.0, see build123d/LICENSES/LICENSE-Apache-2.0. Copied verbatim below this header. Imports `ocp_viewer` for display: run it through build123d/tools/run_examples.py, which stubs the viewer.
# [Code]
from build123d import *
from ocp_viewer import show

A, A1, Db2, H, J = 26, 11, 57, 98.5, 76.5

housing = Circle(Db2 / 2)
bolt_centers = GridLocations(J, 0, 2, 1)
plan = make_hull((housing + bolt_centers * Circle((H - J) / 2)).edges())

oval_flanged_bearing_unit = extrude(plan, A1) + extrude(housing, A)
drafted_faces = oval_flanged_bearing_unit.faces().filter_by(Axis.Z, reverse=True)
oval_flanged_bearing_unit = draft(drafted_faces, Plane.XY, 4)
oval_flanged_bearing_unit = fillet(oval_flanged_bearing_unit.edges(), 1)

top = oval_flanged_bearing_unit.faces().sort_by(Axis.Z)[-1]
oval_flanged_bearing_unit -= Plane(top) * CounterBoreHole(14 / 2, 47 / 2, 14, depth=A)
oval_flanged_bearing_unit -= bolt_centers * Hole(5, depth=A1)

oval_flanged_bearing_unit.color = Color(0x4C6377)

show(oval_flanged_bearing_unit)
# [End]
