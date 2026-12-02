# Source: rawwerks/VibeCAD@609e8885:plugins/build123d/skills/build123d/references/examples/08_hole_pattern.py (https://github.com/rawwerks/VibeCAD/blob/609e8885270cfdaeb73d96dda2e29362194d544d/plugins/build123d/skills/build123d/references/examples/08_hole_pattern.py). License: MIT, see build123d/LICENSES/LICENSE-MIT-VibeCAD. Copied verbatim below this header. Upstream says to run with `uvx`; here run with the local python (see build123d/setup/README.md).
#!/usr/bin/env python3
"""
Hole patterns using GridLocations

Run with: uvx --from build123d python 08_hole_pattern.py
"""
from build123d import (
    Box, Cylinder, extrude, Circle,
    GridLocations, Pos, export_gltf
)

# Create a base plate
plate = Box(100, 80, 10)

# Create a pattern of holes using GridLocations
# GridLocations(x_spacing, y_spacing, x_count, y_count)
holes = [
    Pos(loc.position.X, loc.position.Y, 0) * Cylinder(radius=5, height=20)
    for loc in GridLocations(20, 20, 4, 3)
]

# Subtract all holes from the plate
result = plate
for hole in holes:
    result = result - hole

export_gltf(result, "./hole_pattern.glb", binary=True)
print("Exported hole_pattern.glb")

# result already defined above - harness compatible
