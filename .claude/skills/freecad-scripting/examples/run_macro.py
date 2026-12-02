# run_macro.py - run a headless FreeCAD macro in a fresh document and measure what it built.
# Our own code (BB SimTech). Idea of a runner that executes the macro and exports the final
# solids follows BaratiLab/mechanical-engineering-skills query2cad-freecad (MIT); no code copied.
#
# Usage:
#   FC="C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin"
#   "$FC/freecadcmd.exe" run_macro.py <macro.py> <out_dir> < /dev/null
#   "$FC/python.exe"     run_macro.py <macro.py> <out_dir>
# The macro may use App.ActiveDocument (created here) or Part.show(). Result objects are the
# shape objects no other object consumes. For each: valid / solids / volume / bbox, then STEP
# and STL of the results are written to out_dir. Exit codes: 0 ok, 1 macro raised (traceback
# printed), 2 ran but produced no valid solid (e.g. an open wire extruded to a shell).
import json
import math
import os
import sys
import traceback

import FreeCAD as App
import Part


def script_args():
    me = os.path.basename(__file__).lower()
    for i, a in enumerate(sys.argv):
        if os.path.basename(a).lower() == me:
            return sys.argv[i + 1:]
    return sys.argv[1:]


def results(doc):
    out = []
    for o in doc.Objects:
        if not hasattr(o, "Shape") or o.TypeId.startswith("Sketcher::") or o.TypeId.startswith("App::"):
            continue
        if o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body":
            continue
        if [p for p in o.InList if hasattr(p, "Shape") and not p.TypeId.startswith("App::")]:
            continue
        out.append(o)
    return out


try:
    args = script_args()
    if len(args) != 2:
        raise SystemExit("usage: run_macro.py <macro.py> <out_dir>")
    macro, out_dir = os.path.abspath(args[0]), os.path.abspath(args[1])
    os.makedirs(out_dir, exist_ok=True)
    doc = App.newDocument("macro_run")
    App.setActiveDocument(doc.Name)
    code = open(macro, "r", encoding="utf-8").read()
    try:
        exec(compile(code, macro, "exec"), {"__name__": "__macro__", "__file__": macro})
    except Exception:
        traceback.print_exc()
        sys.stdout.flush()
        sys.exit(1)
    rep = {"macro": macro, "objects": {}, "ok": False}
    shapes = []
    for d in App.listDocuments().values():   # Part.show() may have used another document
        d.recompute()
        for o in results(d):
            s = o.Shape
            r = {"type": o.TypeId, "shape_type": s.ShapeType if not s.isNull() else None,
                 "null": s.isNull(), "valid": (not s.isNull()) and s.isValid(),
                 "solids": 0 if s.isNull() else len(s.Solids),
                 "volume": 0.0 if s.isNull() else round(s.Volume, 6),
                 "state": list(o.State)}
            if not s.isNull():
                bb = s.BoundBox
                r["bbox"] = [round(v, 6) for v in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)]
            rep["objects"][d.Name + "/" + o.Name] = r
            if r["valid"] and r["solids"] > 0:
                shapes.append(s)
    if shapes:
        stem = os.path.splitext(os.path.basename(macro))[0]
        comp = shapes[0] if len(shapes) == 1 else Part.makeCompound(shapes)
        step = os.path.join(out_dir, stem + ".step")
        stl = os.path.join(out_dir, stem + ".stl")
        comp.exportStep(step)
        import MeshPart
        MeshPart.meshFromShape(Shape=comp, LinearDeflection=0.05, AngularDeflection=math.radians(10),
                               Relative=False).write(stl)
        rep["files"] = [step, stl]
        rep["ok"] = True
    print("===JSON===")
    print(json.dumps(rep, indent=2))
    print("===END===")
    sys.stdout.flush()
    sys.exit(0 if rep["ok"] else 2)
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    sys.exit(1)
