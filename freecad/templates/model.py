# model.py - BB SimTech FreeCAD 1.1 headless model template (our own code).
#
# Copy to projects/<NN>_<name>/cad/model.py, edit PARAMS, build() and EXPECTED, then run:
#   "C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecadcmd.exe" model.py [out_dir] < /dev/null
# (or with FreeCAD's bundled "C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/python.exe")
# out_dir defaults to ../out when this file sits in a cad/ folder, else ./out.
#
# What it shows: Spreadsheet parameters -> PartDesign Body -> fully constrained Sketch on the
# body's XY_Plane -> Pad -> hole Sketch -> Pocket through all, constraints driven by
# spreadsheet aliases, recompute, measurement as JSON, saveAs .FCStd, STEP and STL export.
#
# freecadcmd traps handled here (see freecad/docs/known-traps.md):
#  - an uncaught exception gives exit code 0, no traceback, and the script is run a second time:
#    so everything is inside try/except with traceback + sys.exit(1).
#  - __name__ is the module name, not "__main__", under freecadcmd: no __main__ guard.
#  - sys.argv is [exe, script, args...] under freecadcmd, [script, args...] under python.exe.
import json
import math
import os
import sys
import traceback

import FreeCAD as App
import Part
import Sketcher

PARAMS = {              # mm
    "name": "plate",
    "length": 80.0,     # X
    "width": 50.0,      # Y
    "thickness": 6.0,   # Z
    "hole_d": 10.0,     # centre through-hole diameter
}


def expected(p):
    """Hand-calculated values the measurement must match."""
    vol = p["length"] * p["width"] * p["thickness"] - math.pi * (p["hole_d"] / 2) ** 2 * p["thickness"]
    return {
        "volume": vol,
        "bbox_size": [p["length"], p["width"], p["thickness"]],
        "solids": 1,
        "holes": [{"diameter": p["hole_d"], "xy": [0.0, 0.0]}],
    }


TOL_VOL = 0.01      # relative
TOL_LEN = 0.01      # mm


def script_args():
    me = os.path.basename(__file__).lower()
    for i, a in enumerate(sys.argv):
        if os.path.basename(a).lower() == me:
            return sys.argv[i + 1:]
    return sys.argv[1:]


def origin_feature(body, role):
    """Body origin planes/axes by Role. Names get suffixes (XY_Plane001) in the 2nd body."""
    for f in body.Origin.OriginFeatures:
        if f.Role == role:
            return f
    raise KeyError(role)


def add_params_sheet(doc, p):
    sheet = doc.addObject("Spreadsheet::Sheet", "Params")
    row = 1
    for key, val in p.items():
        if isinstance(val, (int, float)):
            sheet.set("A%d" % row, key)
            sheet.set("B%d" % row, "%r mm" % float(val))
            sheet.setAlias("B%d" % row, key)
            row += 1
    doc.recompute()
    return sheet


def centered_rectangle(sk, length, width, name_l, name_w):
    """4 lines, closed, symmetric about the sketch origin. Ends at DoF 0."""
    a, b = length / 2, width / 2
    V = App.Vector
    pts = [V(-a, -b, 0), V(a, -b, 0), V(a, b, 0), V(-a, b, 0)]
    first = sk.GeometryCount
    for i in range(4):
        sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]), False)
    g = [first + i for i in range(4)]
    for i in range(4):  # end of line i (pos 2) on start of line i+1 (pos 1)
        sk.addConstraint(Sketcher.Constraint("Coincident", g[i], 2, g[(i + 1) % 4], 1))
    sk.addConstraint(Sketcher.Constraint("Horizontal", g[0]))
    sk.addConstraint(Sketcher.Constraint("Horizontal", g[2]))
    sk.addConstraint(Sketcher.Constraint("Vertical", g[1]))
    sk.addConstraint(Sketcher.Constraint("Vertical", g[3]))
    # corner 0 and corner 2 symmetric about the root point (GeoId -1, PosId 1)
    sk.addConstraint(Sketcher.Constraint("Symmetric", g[0], 1, g[1], 2, -1, 1))
    il = sk.addConstraint(Sketcher.Constraint("DistanceX", g[0], 1, g[0], 2, length))
    sk.renameConstraint(il, name_l)
    iw = sk.addConstraint(Sketcher.Constraint("DistanceY", g[1], 1, g[1], 2, width))
    sk.renameConstraint(iw, name_w)


def centered_circle(sk, diameter, name_d, x=0.0, y=0.0):
    gi = sk.addGeometry(Part.Circle(App.Vector(x, y, 0), App.Vector(0, 0, 1), diameter / 2), False)
    if x == 0.0 and y == 0.0:
        sk.addConstraint(Sketcher.Constraint("Coincident", gi, 3, -1, 1))  # centre (pos 3) on origin
    else:
        sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, gi, 3, x))
        sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, gi, 3, y))
    idx = sk.addConstraint(Sketcher.Constraint("Diameter", gi, diameter))
    sk.renameConstraint(idx, name_d)
    return gi


def build(doc, p):
    add_params_sheet(doc, p)
    body = doc.addObject("PartDesign::Body", "Body")

    base = body.newObject("Sketcher::SketchObject", "BaseSketch")
    base.AttachmentSupport = [(origin_feature(body, "XY_Plane"), "")]
    base.MapMode = "FlatFace"
    centered_rectangle(base, p["length"], p["width"], "length", "width")
    base.setExpression("Constraints.length", "Params.length")
    base.setExpression("Constraints.width", "Params.width")

    pad = body.newObject("PartDesign::Pad", "Pad")
    pad.Profile = base
    pad.Length = p["thickness"]
    pad.setExpression("Length", "Params.thickness")
    base.Visibility = False

    hs = body.newObject("Sketcher::SketchObject", "HoleSketch")
    hs.AttachmentSupport = [(origin_feature(body, "XY_Plane"), "")]  # datum plane, not a face: no toponaming
    hs.MapMode = "FlatFace"
    centered_circle(hs, p["hole_d"], "hole_d")
    hs.setExpression("Constraints.hole_d", "Params.hole_d")

    pocket = body.newObject("PartDesign::Pocket", "HolePocket")
    pocket.Profile = hs
    pocket.Type = "ThroughAll"
    pocket.SideType = "Symmetric"   # through all in both directions from z=0
    hs.Visibility = False

    doc.recompute()
    return body


def check(doc, body, exp):
    shape = body.Shape
    rep = {"checks": [], "ok": True}

    def add(name, expect, got, ok):
        rep["checks"].append({"check": name, "expected": expect, "measured": got, "pass": bool(ok)})
        rep["ok"] = rep["ok"] and bool(ok)

    bad = [(o.Name, list(o.State)) for o in doc.Objects
           if any(s in ("Invalid", "Error", "Touched") for s in o.State)]
    add("no failed/stale features", [], bad, not bad)
    for o in doc.Objects:
        if o.TypeId == "Sketcher::SketchObject":
            add("sketch %s DoF" % o.Name, 0, o.DoF, o.DoF == 0 and not o.ConflictingConstraints)
    add("shape valid", True, (not shape.isNull()) and shape.isValid(), (not shape.isNull()) and shape.isValid())
    add("solids", exp["solids"], len(shape.Solids), len(shape.Solids) == exp["solids"])
    v = shape.Volume
    add("volume mm3", round(exp["volume"], 3), round(v, 3), abs(v - exp["volume"]) <= TOL_VOL * exp["volume"])
    bb = shape.BoundBox
    size = [bb.XLength, bb.YLength, bb.ZLength]
    add("bbox size", exp["bbox_size"], [round(s, 4) for s in size],
        all(abs(a - b) <= TOL_LEN for a, b in zip(size, exp["bbox_size"])))
    holes = []
    for f in shape.Faces:
        s = f.Surface
        if isinstance(s, Part.Cylinder):
            holes.append((2 * s.Radius, s.Center.x, s.Center.y))
    for h in exp["holes"]:
        hit = [x for x in holes if abs(x[0] - h["diameter"]) <= TOL_LEN
               and math.hypot(x[1] - h["xy"][0], x[2] - h["xy"][1]) <= TOL_LEN]
        add("hole d%.3g at %s" % (h["diameter"], h["xy"]), True, bool(hit), hit)
    rep["measured"] = {"volume": v, "bbox_min": [bb.XMin, bb.YMin, bb.ZMin],
                       "bbox_max": [bb.XMax, bb.YMax, bb.ZMax], "cylinders": holes}
    return rep


def export(doc, body, out_dir, name):
    import MeshPart
    os.makedirs(out_dir, exist_ok=True)
    fcstd = os.path.join(out_dir, name + ".FCStd")
    step = os.path.join(out_dir, name + ".step")
    stl = os.path.join(out_dir, name + ".stl")
    doc.saveAs(fcstd)
    body.Shape.exportStep(step)   # not Import.export([obj]): it dropped Placement on 1.1.4
    mesh = MeshPart.meshFromShape(Shape=body.Shape, LinearDeflection=0.05,
                                  AngularDeflection=math.radians(10), Relative=False)
    mesh.write(stl)
    return {"fcstd": fcstd, "step": step, "stl": stl, "stl_facets": mesh.CountFacets}


try:
    args = script_args()
    here = os.path.dirname(os.path.abspath(__file__))
    default_out = os.path.join(here, "..", "out") if os.path.basename(here).lower() == "cad" \
        else os.path.join(here, "out")
    out_dir = os.path.abspath(args[0] if args else default_out)

    doc = App.newDocument(PARAMS["name"])
    body = build(doc, PARAMS)
    report = check(doc, body, expected(PARAMS))
    if report["ok"]:
        report["files"] = export(doc, body, out_dir, PARAMS["name"])
    print("===JSON===")
    print(json.dumps(report, indent=2, default=str))
    print("===END===")
    sys.stdout.flush()
    sys.exit(0 if report["ok"] else 2)
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    sys.stderr.flush()
    sys.exit(1)
