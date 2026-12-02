# export.py - export result objects of a .FCStd to STEP and/or STL (our own code).
#
# Usage (FreeCAD 1.1; options without dashes so freecadcmd does not reject them):
#   FC="C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin"
#   "$FC/freecadcmd.exe" freecad/tools/export.py model.FCStd out_dir [step] [stl] \
#        [object=Body] [deflection=0.05] [angular=10] [name=part] < /dev/null
#   (python.exe: the same, or --step --stl --object Body ...)
# Default: both formats, every result object (see fclib.result_objects), one file per format.
#   step         write <name>.step  (shape-level exportStep of the global shapes; geometry only)
#   stl          write <name>.stl   (MeshPart.meshFromShape, absolute LinearDeflection in mm)
#   deflection   max chordal deviation of the STL in mm (default 0.05)
#   angular      max angular deviation of the STL in degrees (default 10)
#   separate     one file per object: <name>_<object>.step/.stl
# Prints JSON with each file, its size and (STL) facet count; re-reads the STEP and compares
# its volume and bounding box with the source so a broken export is caught. Exit 2 if that check fails.
import math
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCAD as App  # noqa: E402
import Part  # noqa: E402
import fclib  # noqa: E402


def write_step(objs, path):
    # Shape-level export of the global shapes. Import.export([one_object]) dropped the object's
    # Placement on FreeCAD 1.1.4 (measured: a box at x=9 came back at x=0), so it is not used.
    shapes = [fclib.global_shape(o) for o in objs]
    shp = shapes[0] if len(shapes) == 1 else Part.makeCompound(shapes)
    shp.exportStep(path)
    back = Part.read(path)
    src = sum(s.Volume for s in shapes)
    b0, b1 = shp.BoundBox, back.BoundBox
    same_box = all(abs(a - b) <= 1e-4 for a, b in zip(
        (b0.XMin, b0.YMin, b0.ZMin, b0.XMax, b0.YMax, b0.ZMax),
        (b1.XMin, b1.YMin, b1.ZMin, b1.XMax, b1.YMax, b1.ZMax)))
    ok = abs(back.Volume - src) <= 1e-6 * max(1.0, abs(src)) + 1e-6 and same_box
    return {"file": path, "bytes": os.path.getsize(path), "volume_source": fclib.r6(src),
            "volume_reread": fclib.r6(back.Volume), "solids_reread": len(back.Solids),
            "bbox_reread": fclib.bbox_dict(b1), "bbox_matches": same_box, "ok": ok}


def write_stl(objs, path, lin, ang_deg):
    import Mesh
    import MeshPart
    mesh = Mesh.Mesh()
    for o in objs:
        mesh.addMesh(MeshPart.meshFromShape(Shape=fclib.global_shape(o), LinearDeflection=lin,
                                            AngularDeflection=math.radians(ang_deg), Relative=False))
    mesh.write(path)
    src = sum(fclib.global_shape(o).Volume for o in objs)
    return {"file": path, "bytes": os.path.getsize(path), "facets": mesh.CountFacets,
            "closed": mesh.isSolid(), "mesh_volume": fclib.r6(mesh.Volume),
            "volume_source": fclib.r6(src), "ok": mesh.CountFacets > 0}


try:
    opts, pos = fclib.parse_opts(fclib.script_args(__file__), flags=("step", "stl", "separate"),
                                 valued=("object", "deflection", "angular", "name"))
    if len(pos) != 2:
        raise SystemExit("usage: export.py model.FCStd out_dir [step] [stl] [object=N] "
                         "[deflection=0.05] [angular=10] [name=N] [separate]")
    src, out_dir = os.path.abspath(pos[0]), os.path.abspath(pos[1])
    if not (opts["step"] or opts["stl"]):
        opts["step"] = opts["stl"] = True
    lin = float(opts["deflection"] or 0.05)
    ang = float(opts["angular"] or 10)
    doc = fclib.open_any(src)
    doc.recompute()
    if opts["object"]:
        o = fclib.find_object(doc, opts["object"])
        if o is None:
            raise SystemExit("object not found: " + opts["object"])
        objs = [o]
    else:
        objs = [o for o in fclib.result_objects(doc) if not o.Shape.isNull()]
    if not objs:
        raise SystemExit("nothing to export")
    bad = [o.Name for o in objs if not o.Shape.isValid()]
    name = opts["name"] or os.path.splitext(os.path.basename(src))[0]
    os.makedirs(out_dir, exist_ok=True)
    groups = [(name + "_" + o.Name, [o]) for o in objs] if opts["separate"] else [(name, objs)]
    files = []
    for stem, group in groups:
        if opts["step"]:
            files.append(write_step(group, os.path.join(out_dir, stem + ".step")))
        if opts["stl"]:
            files.append(write_stl(group, os.path.join(out_dir, stem + ".stl"), lin, ang))
    rep = {"source": src, "objects": [o.Name for o in objs], "invalid_objects": bad,
           "files": files, "ok": (not bad) and all(f["ok"] for f in files)}
    fclib.emit(rep)
    sys.exit(0 if rep["ok"] else 2)
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    sys.stderr.flush()
    sys.exit(1)
