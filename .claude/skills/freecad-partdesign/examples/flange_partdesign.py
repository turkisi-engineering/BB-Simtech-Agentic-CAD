# flange_partdesign.py - PartDesign example for FreeCAD 1.1 headless (our own code, BB SimTech).
#
# Spreadsheet -> Body -> Revolution of a DoF-0 profile on XZ_Plane -> bolt-hole Pocket ->
# PolarPattern -> tapped PartDesign::Hole (ISO metric) on an offset sketch -> Mirrored ->
# Fillet + Chamfer picked by geometry -> measure against the hand calculation -> parameter
# sweep through the spreadsheet (recompute, re-measure, check every feature state).
#
#   "C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecadcmd.exe" flange_partdesign.py [out_dir] < /dev/null
# Exit 0 = every check passed, 2 = a check failed, 1 = script error (traceback printed).
import json
import math
import os
import sys
import traceback

import FreeCAD as App
import Part
import Sketcher

V = App.Vector
P = {  # mm / count
    "r_bore": 10.0, "r_flange": 50.0, "t_flange": 10.0, "r_hub": 20.0, "h_total": 30.0,
    "pcd": 80.0, "d_bolt": 6.6, "n_bolt": 6,
    "r_tap": 30.0, "tap_depth": 8.0,
    "fillet": 2.0, "chamfer": 1.0,
}


def script_args():
    me = os.path.basename(__file__).lower()
    for i, a in enumerate(sys.argv):
        if os.path.basename(a).lower() == me:
            return sys.argv[i + 1:]
    return sys.argv[1:]


def origin(body, role):
    for f in body.Origin.OriginFeatures:
        if f.Role == role:
            return f
    raise KeyError(role)


def named(sk, constraint, name, expr=None):
    i = sk.addConstraint(constraint)
    sk.renameConstraint(i, name)
    if expr:
        sk.setExpression("Constraints." + name, expr)
    return i


def circle_edge(shape, radius, z):
    for i, e in enumerate(shape.Edges, start=1):
        c = e.Curve
        if isinstance(c, Part.Circle) and abs(c.Radius - radius) < 1e-6 and abs(c.Center.z - z) < 1e-6:
            return "Edge%d" % i
    raise RuntimeError("edge r=%s z=%s not found" % (radius, z))


def repick_edges(doc, p):
    """(Re)select the fillet/chamfer edges by geometry. Edge names like "Edge26" are only valid
    for the shape they were read from; after a size change the stored reference can point to
    nothing (toponaming), so a script re-picks them instead of trusting the old name."""
    mir, fil, ch = doc.getObject("TapMirror"), doc.getObject("HubFillet"), doc.getObject("HubChamfer")
    doc.recompute()
    fil.Base = (mir, [circle_edge(mir.Shape, p["r_hub"], p["t_flange"])])
    doc.recompute()
    ch.Base = (fil, [circle_edge(fil.Shape, p["r_hub"], p["h_total"])])
    doc.recompute()


def build(doc):
    sheet = doc.addObject("Spreadsheet::Sheet", "Params")
    for row, (k, v) in enumerate(P.items(), start=1):
        sheet.set("A%d" % row, k)
        sheet.set("B%d" % row, str(v) if k == "n_bolt" else "%r mm" % v)
        sheet.setAlias("B%d" % row, k)
    doc.recompute()

    body = doc.addObject("PartDesign::Body", "Body")

    # --- revolved profile on XZ_Plane: sketch x -> global X, sketch y -> global Z
    prof = body.newObject("Sketcher::SketchObject", "ProfileSketch")
    prof.AttachmentSupport = [(origin(body, "XZ_Plane"), "")]
    prof.MapMode = "FlatFace"
    pts = [V(P["r_bore"], 0, 0), V(P["r_flange"], 0, 0), V(P["r_flange"], P["t_flange"], 0),
           V(P["r_hub"], P["t_flange"], 0), V(P["r_hub"], P["h_total"], 0), V(P["r_bore"], P["h_total"], 0)]
    for i in range(6):
        prof.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 6]), False)
    for i in range(6):
        prof.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 6, 1))
    for i in (0, 2, 4):
        prof.addConstraint(Sketcher.Constraint("Horizontal", i))
    for i in (1, 3, 5):
        prof.addConstraint(Sketcher.Constraint("Vertical", i))
    prof.addConstraint(Sketcher.Constraint("PointOnObject", 0, 1, -1))       # p0 on H_Axis (GeoId -1)
    named(prof, Sketcher.Constraint("DistanceX", -1, 1, 0, 1, P["r_bore"]), "r_bore", "Params.r_bore")
    named(prof, Sketcher.Constraint("DistanceX", -1, 1, 1, 1, P["r_flange"]), "r_flange", "Params.r_flange")
    named(prof, Sketcher.Constraint("DistanceY", -1, 1, 2, 1, P["t_flange"]), "t_flange", "Params.t_flange")
    named(prof, Sketcher.Constraint("DistanceX", -1, 1, 3, 1, P["r_hub"]), "r_hub", "Params.r_hub")
    named(prof, Sketcher.Constraint("DistanceY", -1, 1, 4, 2, P["h_total"]), "h_total", "Params.h_total")

    rev = body.newObject("PartDesign::Revolution", "Revolution")
    rev.Profile = prof
    rev.ReferenceAxis = (prof, ["V_Axis"])   # sketch V axis = global Z here
    rev.Angle = 360.0
    prof.Visibility = False

    # --- one bolt hole, then a polar pattern of it
    bolt = body.newObject("Sketcher::SketchObject", "BoltSketch")
    bolt.AttachmentSupport = [(origin(body, "XY_Plane"), "")]
    bolt.MapMode = "FlatFace"
    g = bolt.addGeometry(Part.Circle(V(P["pcd"] / 2, 0, 0), V(0, 0, 1), P["d_bolt"] / 2), False)
    bolt.addConstraint(Sketcher.Constraint("PointOnObject", g, 3, -1))       # centre on H_Axis
    named(bolt, Sketcher.Constraint("DistanceX", -1, 1, g, 3, P["pcd"] / 2), "pcd_half", "Params.pcd / 2")
    named(bolt, Sketcher.Constraint("Diameter", g, P["d_bolt"]), "d_bolt", "Params.d_bolt")
    pocket = body.newObject("PartDesign::Pocket", "BoltHole")
    pocket.Profile = bolt
    pocket.Type = "ThroughAll"
    pocket.SideType = "Symmetric"
    bolt.Visibility = False

    polar = body.newObject("PartDesign::PolarPattern", "BoltPattern")
    polar.Originals = [pocket]
    polar.Axis = (origin(body, "Z_Axis"), [""])
    polar.Angle = 360.0
    polar.Occurrences = P["n_bolt"]
    polar.setExpression("Occurrences", "Params.n_bolt")
    body.Tip = polar   # 1.1: a pattern made with body.newObject does NOT become the Tip by itself

    # --- tapped hole from a sketch lifted to the flange top (datum plane + offset, no face pick)
    tap = body.newObject("Sketcher::SketchObject", "TapSketch")
    tap.AttachmentSupport = [(origin(body, "XY_Plane"), "")]
    tap.MapMode = "FlatFace"
    tap.AttachmentOffset = App.Placement(V(0, 0, P["t_flange"]), App.Rotation())
    tap.setExpression(".AttachmentOffset.Base.z", "Params.t_flange")
    g = tap.addGeometry(Part.Circle(V(0, P["r_tap"], 0), V(0, 0, 1), 2.0), False)
    tap.addConstraint(Sketcher.Constraint("PointOnObject", g, 3, -2))        # centre on V_Axis (GeoId -2)
    named(tap, Sketcher.Constraint("DistanceY", -1, 1, g, 3, P["r_tap"]), "r_tap", "Params.r_tap")
    named(tap, Sketcher.Constraint("Diameter", g, 4.0), "d_marker")         # Hole sets the real size
    doc.recompute()   # Hole property setters read the base shape: recompute before setting them
    hole = body.newObject("PartDesign::Hole", "TapHole")
    hole.Profile = tap
    hole.ThreadType = "ISOMetricProfile"
    hole.ThreadSize = "M5x0.8"
    hole.Threaded = True
    hole.ModelThread = False           # cosmetic thread: the bore is the tap-drill size
    hole.DepthType = "Dimension"
    hole.Depth = P["tap_depth"]
    hole.setExpression("Depth", "Params.tap_depth")
    hole.DrillPoint = "Flat"
    tap.Visibility = False

    mir = body.newObject("PartDesign::Mirrored", "TapMirror")
    mir.Originals = [hole]
    mir.MirrorPlane = (origin(body, "XZ_Plane"), [""])
    body.Tip = mir     # same for Mirrored
    doc.recompute()

    # --- fillet and chamfer: pick edges by geometry on the current tip, by name at this moment
    fil = body.newObject("PartDesign::Fillet", "HubFillet")
    fil.Radius = P["fillet"]
    ch = body.newObject("PartDesign::Chamfer", "HubChamfer")
    ch.Size = P["chamfer"]
    repick_edges(doc, P)
    return body, hole


def expected(p, tap_d):
    rb, R, t, rh, H = p["r_bore"], p["r_flange"], p["t_flange"], p["r_hub"], p["h_total"]
    v = math.pi * (R ** 2 - rb ** 2) * t + math.pi * (rh ** 2 - rb ** 2) * (H - t)
    v -= p["n_bolt"] * math.pi * (p["d_bolt"] / 2) ** 2 * t
    v -= 2 * math.pi * (tap_d / 2) ** 2 * p["tap_depth"]
    r = p["fillet"]   # concave fillet ring, Pappus: area r^2(1-pi/4), centroid 0.2234 r from the corner
    k = (10 - 3 * math.pi) / (12 - 3 * math.pi)
    v += 2 * math.pi * (rh + k * r) * r ** 2 * (1 - math.pi / 4)
    c = p["chamfer"]  # chamfer ring removed at the hub top outer edge
    v -= 2 * math.pi * (rh - c / 3) * c ** 2 / 2
    return v


def measure(doc, body, p):
    s = body.Shape
    bad = [(o.Name, list(o.State)) for o in doc.Objects if set(o.State) & {"Invalid", "Error", "Touched"}]
    dof = {o.Name: o.DoF for o in doc.Objects if o.TypeId == "Sketcher::SketchObject"}
    cyl = [f.Surface for f in s.Faces if isinstance(f.Surface, Part.Cylinder)]
    bolt = sorted(round(math.degrees(math.atan2(c.Center.y, c.Center.x)) % 360, 3) for c in cyl
                  if abs(c.Radius - p["d_bolt"] / 2) < 1e-6)
    tap_r = sorted({round(c.Radius, 4) for c in cyl
                    if abs(math.hypot(c.Center.x, c.Center.y) - p["r_tap"]) < 1e-6})
    tap_d = 2 * tap_r[0] if tap_r else float("nan")
    tap_y = sorted(round(c.Center.y, 4) for c in cyl if abs(c.Radius * 2 - tap_d) < 1e-6
                   and abs(abs(c.Center.y) - p["r_tap"]) < 1e-6)
    exp_v = expected(p, tap_d)
    bb = s.BoundBox
    checks = {
        "states_clean": not bad,
        "sketches_dof0": all(v == 0 for v in dof.values()),
        "valid_one_solid": s.isValid() and len(s.Solids) == 1,
        "volume": abs(s.Volume - exp_v) <= 1e-3 * exp_v,
        "bbox": all(abs(a - b) < 1e-6 for a, b in zip(
            (bb.XLength, bb.YLength, bb.ZLength), (2 * p["r_flange"], 2 * p["r_flange"], p["h_total"]))),
        "bolt_angles": bolt == [round(i * 360.0 / p["n_bolt"], 3) for i in range(int(p["n_bolt"]))],
        "tap_holes_at_+-r": sorted(set(tap_y)) == [-p["r_tap"], p["r_tap"]],
    }
    return {"ok": all(checks.values()), "checks": checks, "volume": s.Volume, "expected_volume": exp_v,
            "tap_bore_diameter": tap_d, "bolt_angles": bolt, "bad_states": bad, "dof": dof}


try:
    args = script_args()
    doc = App.newDocument("flange")
    body, hole = build(doc)
    results = {"default": measure(doc, body, P)}

    # parameter sweep: drive the spreadsheet, recompute, re-measure, then restore
    sheet = doc.getObject("Params")
    for case in ({"pcd": 84.0, "n_bolt": 8}, {"r_hub": 24.0, "h_total": 36.0}):
        p = dict(P, **case)
        for k, v in case.items():
            row = list(P).index(k) + 1
            sheet.set("B%d" % row, str(v) if k == "n_bolt" else "%r mm" % v)
        doc.recompute()
        first = measure(doc, body, p)
        broke = not first["checks"]["states_clean"]
        if broke:              # stored edge names went stale: re-pick by geometry, then measure
            repick_edges(doc, p)
        r = measure(doc, body, p)
        r["edge_refs_broke_and_were_repicked"] = broke
        results[json.dumps(case)] = r
        for k in case:
            row = list(P).index(k) + 1
            sheet.set("B%d" % row, str(P[k]) if k == "n_bolt" else "%r mm" % P[k])
        doc.recompute()
        if not measure(doc, body, P)["checks"]["states_clean"]:
            repick_edges(doc, P)
    results["restored"] = measure(doc, body, P)

    if args:
        out = os.path.abspath(args[0])
        os.makedirs(out, exist_ok=True)
        doc.saveAs(os.path.join(out, "flange.FCStd"))
        body.Shape.exportStep(os.path.join(out, "flange.step"))
    ok = all(r["ok"] for r in results.values())
    print("===JSON===")
    print(json.dumps(results, indent=1, default=str))
    print("===END===")
    print("RESULT", "PASS" if ok else "FAIL")
    sys.stdout.flush()
    sys.exit(0 if ok else 2)
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    sys.exit(1)
