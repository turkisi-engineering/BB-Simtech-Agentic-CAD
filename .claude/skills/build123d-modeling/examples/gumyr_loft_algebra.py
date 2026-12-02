# Source: gumyr/build123d@088a0ef3:examples/loft_algebra.py (https://github.com/gumyr/build123d/blob/088a0ef3987e18e80c4692bf9e8ed154d249af28/examples/loft_algebra.py). License: Apache-2.0, see build123d/LICENSES/LICENSE-Apache-2.0. Copied verbatim below this header. Imports `ocp_viewer` for display: run it through build123d/tools/run_examples.py, which stubs the viewer.
# [Code]

from math import pi, sin
from build123d import *
from ocp_viewer import show

slice_count = 10

art = Sketch()
for i in range(slice_count + 1):
    plane = Plane(origin=(0, 0, i * 3), z_dir=(0, 0, 1))
    art += plane * Circle(10 * sin(i * pi / slice_count) + 5)

art = loft(art)
top_bottom = art.faces().filter_by(GeomType.PLANE)
art = offset(art, openings=top_bottom, amount=0.5)

show(art, names=["art"])
# [End]
