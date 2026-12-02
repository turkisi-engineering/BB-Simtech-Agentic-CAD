"""Repair helpers for invalid build123d / OCCT shapes (rungs 1 and 4c of the
build123d-checking repair ladder) plus the as_solid wrapper.

Adapted from pzfreo/build123d-mcp@a86c963e src/build123d_mcp/skills/b123d-repair/SKILL.md
(Apache-2.0): the as_solid idea (refuse several solids / mixed content instead of
silently picking one) and the ShapeFix / sewing recipes, rewritten as plain
functions. Tested with build123d 0.13.0:
    python -I .claude/skills/build123d-checking/scripts/repair_helpers.py   (self-test)

Every result is a CANDIDATE: compare is_valid, solid count, volume and bbox with
the input, then export STEP, re-import and re-check before trusting it.
"""
from build123d import Box, Compound, Pos, Solid
from build123d.topology.shape_core import downcast
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeFix import ShapeFix_Shape, ShapeFix_Solid
from OCP.TopAbs import TopAbs_COMPOUND, TopAbs_SHELL, TopAbs_SOLID
from OCP.TopoDS import TopoDS_Iterator


def as_solid(raw):
    """One Solid from a raw TopoDS_Shape; refuse several solids or mixed content."""
    t = raw.ShapeType()
    if t == TopAbs_SOLID:
        return Solid(downcast(raw))
    if t == TopAbs_SHELL:
        return Solid(ShapeFix_Solid().SolidFromShell(downcast(raw)))
    if t != TopAbs_COMPOUND:
        raise RuntimeError(f"no solid in shape type {t}")
    solids, shells, other, stack = [], [], 0, [raw]
    while stack:
        it = TopoDS_Iterator(stack.pop())
        while it.More():
            c = it.Value(); ct = c.ShapeType()
            if ct == TopAbs_COMPOUND: stack.append(c)
            elif ct == TopAbs_SOLID: solids.append(c)
            elif ct == TopAbs_SHELL: shells.append(c)
            else: other += 1
            it.Next()
    if other or (solids and shells) or len(solids) + len(shells) != 1:
        raise RuntimeError(f"{len(solids)} solids, {len(shells)} shells, {other} other: not one solid")
    return as_solid(solids[0] if solids else shells[0])



def bad_faces(shape):
    """(index, geom_type, area, center) of faces BRepCheck rejects or with ~zero area.
    One analyzer over the whole solid (one per face is very slow on big imports)."""
    an = BRepCheck_Analyzer(shape.wrapped)
    return [(i, f.geom_type, f.area, f.center()) for i, f in enumerate(shape.faces())
            if not an.IsValid(f.wrapped) or abs(f.area) < 1e-6]


def shapefix(shape):
    """Rung 1: ShapeFix_Shape over the whole shape."""
    fix = ShapeFix_Shape(shape.wrapped)
    fix.Perform()
    return as_solid(fix.Shape())


def drop_face_and_sew(shape, bad_face, tol):
    """Rung 4c: remove one face and sew the rest with tol > the sliver width."""
    sew = BRepBuilderAPI_Sewing(tol)
    for f in shape.faces():
        if not f.wrapped.IsSame(bad_face.wrapped):
            sew.Add(f.wrapped)
    sew.Perform()
    return as_solid(sew.SewedShape())


def compare(before, after):
    """Numbers to judge a repair candidate by."""
    bb0, bb1 = before.bounding_box(), after.bounding_box()
    return {"valid_before": before.is_valid, "valid_after": after.is_valid,
            "solids_after": len(after.solids()),
            "volume_before": before.volume, "volume_after": after.volume,
            "volume_change_rel": (after.volume - before.volume) / before.volume if before.volume else None,
            "bbox_size_before": tuple(bb0.size), "bbox_size_after": tuple(bb1.size)}


if __name__ == "__main__":
    part = Box(10, 10, 10) - Pos(5, 0, 0) * Box(4, 4, 20)   # a Compound-wrapped valid part
    healed = shapefix(part)
    rep = compare(part, healed)
    assert rep["valid_after"] and abs(rep["volume_change_rel"]) < 1e-9, rep
    print("shapefix on a valid part leaves it unchanged:", round(rep["volume_after"], 3))
    try:
        as_solid(Compound([Box(1, 1, 1), Pos(5, 0, 0) * Box(1, 1, 1)]).wrapped)
        raise SystemExit("as_solid should have refused two solids")
    except RuntimeError as e:
        print("as_solid refused:", e)
    print("bad faces of a valid part:", bad_faces(part))
