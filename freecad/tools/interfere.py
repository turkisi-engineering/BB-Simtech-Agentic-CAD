# interfere.py - pairwise interference (common volume) and clearance between solids (our own code).
#
# Usage (FreeCAD 1.1; options without dashes so freecadcmd does not reject them):
#   FC="C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin"
#   "$FC/freecadcmd.exe" freecad/tools/interfere.py <assembly.FCStd | a.step b.step ...> \
#        [objects=A,B,C] [max_common=0.001] [min_clearance=0.0] < /dev/null
# Inputs: one .FCStd (its result objects, or the listed objects) or several STEP/BREP files
# (one body per file; a file with several solids is split into its solids).
#   max_common     common volume above this (mm^3) is a clash (default 0.001)
#   min_clearance  report pairs whose gap is below this (mm); 0 = only report gaps (default 0)
# Allowed overlaps (press fits, threads, seals) belong in a spec; this tool reports, it does not excuse.
# Prints JSON: every pair with common volume and gap (distToShape), and the clashes.
# Exit 0 = no clash, 2 = clash or clearance violation, 1 = script error.
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCAD as App  # noqa: E402
import Part  # noqa: E402
import fclib  # noqa: E402


def collect(paths, names):
    bodies = []
    if len(paths) == 1 and paths[0].lower().endswith(".fcstd"):
        doc = App.openDocument(os.path.abspath(paths[0]))
        doc.recompute()
        if names:
            objs = []
            for n in names:
                o = fclib.find_object(doc, n)
                if o is None:
                    raise SystemExit("object not found: " + n)
                objs.append(o)
        else:
            objs = fclib.result_objects(doc)
        for o in objs:
            s = fclib.global_shape(o)
            if not s.isNull():
                bodies.append((o.Label, s))
        return bodies
    for p in paths:
        s = Part.read(os.path.abspath(p))
        stem = os.path.splitext(os.path.basename(p))[0]
        if len(s.Solids) > 1:
            for i, sol in enumerate(s.Solids):
                bodies.append(("%s#%d" % (stem, i + 1), sol))
        else:
            bodies.append((stem, s))
    return bodies


try:
    opts, pos = fclib.parse_opts(fclib.script_args(__file__), flags=(),
                                 valued=("objects", "max_common", "min_clearance"))
    if not pos:
        raise SystemExit("usage: interfere.py <assembly.FCStd | a.step b.step ...> "
                         "[objects=A,B] [max_common=0.001] [min_clearance=0]")
    names = [n for n in (opts["objects"] or "").split(",") if n]
    max_common = float(opts["max_common"] or 0.001)
    min_clear = float(opts["min_clearance"] or 0.0)
    bodies = collect(pos, names)
    pairs, clashes, tight = [], [], []
    for i in range(len(bodies)):
        for j in range(i + 1, len(bodies)):
            (na, a), (nb, b) = bodies[i], bodies[j]
            if not a.BoundBox.intersect(b.BoundBox) and min_clear <= 0:
                pairs.append({"a": na, "b": nb, "common_volume": 0.0, "gap": None, "note": "bboxes apart"})
                continue
            common = a.common(b)
            cv = 0.0 if common.isNull() else common.Volume
            gap = None
            if cv <= max_common:
                gap = fclib.r6(a.distToShape(b)[0])
            rec = {"a": na, "b": nb, "common_volume": fclib.r6(cv), "gap": gap}
            if cv > max_common:
                bb = common.BoundBox
                rec["clash_bbox"] = fclib.bbox_dict(bb)
                clashes.append(rec)
            elif min_clear > 0 and gap is not None and gap < min_clear:
                tight.append(rec)
            pairs.append(rec)
    rep = {"bodies": [n for n, _ in bodies], "max_common": max_common, "min_clearance": min_clear,
           "pairs": pairs, "clashes": clashes, "clearance_violations": tight,
           "ok": not clashes and not tight}
    fclib.emit(rep)
    sys.exit(0 if rep["ok"] else 2)
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    sys.stderr.flush()
    sys.exit(1)
