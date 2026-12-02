"""Three-view + isometric SVG/DXF drawing of a part, plus a STEP round trip.

Our own example (BB SimTech), written from gumyr/build123d v0.13.0
docs/import_export.rst and docs/tech_drawing_tutorial.rst. Tested with
build123d 0.13.0. Writes into the current working directory (run it from
projects/<task>/out/ or a temp folder):

    python -I .claude/skills/build123d-drawing-export/examples/drawing_views.py
"""
from build123d import (Align, Axis, Box, BuildPart, BuildSketch, Draft, ExportDXF,
                       ExportSVG, ExtensionLine, GridLocations, Hole, LineType,
                       Locations, PageSize, Pos, Rectangle, TechnicalDrawing,
                       Unit, export_step, export_stl,
                       extrude, fillet, import_step)

# --- the part (any Part works): an L-bracket ------------------------------
with BuildPart() as bracket:
    with BuildSketch():
        Rectangle(60, 40)
    extrude(amount=8)                                         # base, Z 0..8
    with Locations(Pos(0, 16, 8)):
        Box(60, 8, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))  # wall, Z 8..30
    with Locations(bracket.faces().sort_by(Axis.Z)[0]):      # bottom face
        with GridLocations(44, 16, 2, 1):
            Hole(radius=2.25)                                 # 2 x d4.5 through the base
part = bracket.part
# round the 4 vertical outer corner edges, picked from the FINAL solid
corners = part.edges().filter_by(Axis.Z).filter_by(
    lambda e: abs(abs(e.center().X) - 30) < 1e-6 and abs(abs(e.center().Y) - 20) < 1e-6)
assert len(corners) == 4, len(corners)
part = fillet(corners, radius=4)
# hand check: 60*40*8 + 60*8*22 - 2*pi*2.25^2*8 - (4-pi)*4^2*(2*8 + 2*30) = 29244.6
assert len(part.solids()) == 1 and part.is_valid
assert abs(part.volume - 29244.6) < 0.5, part.volume

# --- 3D exports + read-back check -----------------------------------------
export_step(part, "bracket.step", unit=Unit.MM)
export_stl(part, "bracket.stl", tolerance=0.01, angular_tolerance=0.1)
back = import_step("bracket.step")
assert abs(back.volume - part.volume) < 1e-6 * part.volume, "STEP did not round-trip"

# --- 2D views ---------------------------------------------------------------
# project_to_viewport(origin, up, look_at) returns (visible, hidden) edges in
# the viewport's own 2D frame, whose origin is the projection of look_at.
# Place each view on the sheet with Pos.
bb = part.bounding_box()
d = 3 * max(bb.size.X, bb.size.Y, bb.size.Z)       # camera distance
views = {
    "front": ((0, -d, 0), (0, 0, 1)),   # looking along +Y
    "top":   ((0, 0, d), (0, 1, 0)),    # looking down -Z
    "right": ((d, 0, 0), (0, 0, 1)),    # looking along -X
    "iso":   ((d, -d, d), (0, 0, 1)),
}
gap = 15
offsets = {"front": (0, 0), "top": (0, bb.size.Z / 2 + bb.size.Y / 2 + gap),
           "right": (bb.size.X / 2 + bb.size.Y / 2 + gap, 0),
           "iso": (bb.size.X + gap * 2, bb.size.Y + gap)}
visible_all, hidden_all = [], []
for name, (origin, up) in views.items():
    vis, hid = part.project_to_viewport(origin, viewport_up=up, look_at=(0, 0, 0))
    ox, oy = offsets[name]
    visible_all += [Pos(ox, oy) * e for e in vis]
    hidden_all += [Pos(ox, oy) * e for e in hid]

# A dimension under the front view (overall length) and an A4 border + title
# block. ExtensionLine measures between two points of the 2D sheet.
draft = Draft(font_size=3.5, decimal_precision=1)
x0, x1 = -bb.size.X / 2, bb.size.X / 2
y_bottom = bb.min.Z  # the 2D origin of a view is the projection of look_at (0, 0, 0)
# points listed left to right + positive offset = dimension BELOW the line (checked: bbox y -10..-2)
dim_length = ExtensionLine(border=[(x0, y_bottom, 0), (x1, y_bottom, 0)], offset=8, draft=draft)
sheet = TechnicalDrawing(title="L-bracket", sub_title="drawing_views.py example",
                         drawing_number="BB-EX-1", page_size=PageSize.A4, drawing_scale=1.0)

svg = ExportSVG(unit=Unit.MM, margin=5)
svg.add_layer("visible", line_weight=0.35)
svg.add_layer("hidden", line_weight=0.18, line_type=LineType.ISO_DASH)
svg.add_layer("dims", fill_color=(0, 0, 0), line_weight=0.18)
svg.add_layer("sheet", fill_color=(0, 0, 0), line_weight=0.5)
svg.add_shape(visible_all, layer="visible")
svg.add_shape(hidden_all, layer="hidden")
svg.add_shape(dim_length, layer="dims")
svg.add_shape(sheet, layer="sheet")
svg.write("bracket_views.svg")

dxf = ExportDXF(unit=Unit.MM)
dxf.add_layer("visible")
dxf.add_layer("hidden", line_type=LineType.ISO_DASH)
dxf.add_shape(visible_all, layer="visible")
dxf.add_shape(hidden_all, layer="hidden")
dxf.write("bracket_views.dxf")

result = part
print(f"volume={part.volume:.3f} visible_edges={len(visible_all)} hidden_edges={len(hidden_all)}")
