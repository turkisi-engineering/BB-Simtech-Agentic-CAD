# standard_features.py - fastener holes, heat-set insert pockets and an involute gear in
# FreeCAD 1.1 headless (our own code, BB SimTech). Every feature is measured afterwards.
#
#   "C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecadcmd.exe" standard_features.py [out_dir] < /dev/null
# Exit 0 = all checks pass, 2 = a check failed, 1 = script error.
#
# Shows:
#  1. PartDesign::Hole with HoleCutType "ISO 4762" (socket head counterbore, sizes from FreeCAD's
#     own tables) and a plain clearance hole sized from data/clearance_hole_sizes.csv.
#  2. PartDesign::Hole countersink "ISO 10642" (countersunk socket screw).
#  3. Heat-set insert pocket (blind Pocket, diameter/depth from the insert maker's sheet).
#  4. Involute spur gear with FreeCAD's own InvoluteGearFeature (Part2DObjectPython) padded in a Body.
import csv
import json
import math
import os
import sys
import traceback

import FreeCAD as App
import Part
import Sketcher

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")


def script_args():
    me = os.path.basename(__file__).lower()
    for i, a in enumerate(sys.argv):
        if os.path.basename(a).lower() == me:
            return sys.argv[i + 1:]
    return sys.argv[1:]


def clearance(size, fit="Normal"):
    """ISO 273 clearance hole (mm) from bd_warehouse's table: fit = Close | Normal | Loose."""
    with open(os.path.join(DATA, "clearance_hole_sizes.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["Size"] == size:
                return float(row[fit])
    raise KeyError(size)


def tap_drill(size_pitch, material="Soft"):
    with open(os.path.join(DATA, "tap_hole_sizes.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["Size"] == size_pitch:
                return float(row[material])
    raise KeyError(size_pitch)


def origin(body, role):
    for f in body.Origin.OriginFeatures:
        if f.Role == role:
            return f
    raise KeyError(role)


def point_sketch(body, name, z, pts, d_marker=2.0):
    """Sketch on XY_Plane lifted to z, with fixed-position marker circles (DoF 0).
    A Hole feature uses each circle centre; the circle size does not matter."""
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = [(origin(body, "XY_Plane"), "")]
    sk.MapMode = "FlatFace"
    sk.AttachmentOffset = App.Placement(V(0, 0, z), App.Rotation())
    for (x, y) in pts:
        g = sk.addGeometry(Part.Circle(V(x, y, 0), V(0, 0, 1), d_marker / 2), False)
        sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, g, 3, x))
        sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, g, 3, y))
        sk.addConstraint(Sketcher.Constraint("Diameter", g, d_marker))
    sk.Visibility = False
    return sk


def cylinders(shape, x, y):
    """(diameter, zmin, zmax) of the concave/convex cylinder faces whose axis passes through (x, y)."""
    out = []
    for f in shape.Faces:
        s = f.Surface
        if isinstance(s, Part.Cylinder) and abs(abs(s.Axis.z) - 1) < 1e-9 \
                and math.hypot(s.Center.x - x, s.Center.y - y) < 1e-6:
            out.append((round(2 * s.Radius, 4), round(f.BoundBox.ZMin, 4), round(f.BoundBox.ZMax, 4)))
    return sorted(out)


def cones(shape, x, y):
    out = []
    for f in shape.Faces:
        s = f.Surface
        if isinstance(s, Part.Cone) and math.hypot(s.Apex.x - x, s.Apex.y - y) < 1e-6:
            out.append((round(math.degrees(s.SemiAngle) * 2, 3), round(f.BoundBox.XLength, 4)))
    return out


def build_plate(doc, checks):
    L, W, T = 80.0, 40.0, 12.0
    body = doc.addObject("PartDesign::Body", "Plate")
    base = body.newObject("PartDesign::AdditiveBox", "Blank")       # primitive, corner at origin
    base.Length, base.Width, base.Height = L, W, T
    doc.recompute()

    # 1a. counterbore for an ISO 4762 M6 socket head cap screw, through all
    cb = point_sketch(body, "CBSketch", T, [(15.0, 20.0)])
    doc.recompute()                         # Hole setters read the base shape: recompute first
    h1 = body.newObject("PartDesign::Hole", "M6Counterbore")
    h1.Profile = cb
    h1.ThreadType = "ISOMetricProfile"
    h1.ThreadSize = "M6x1.0"     # names carry the pitch: see getEnumerationsOfProperty
    h1.Threaded = False                     # clearance hole for the screw
    h1.ThreadFit = "Medium"
    h1.HoleCutType = "ISO 4762"
    h1.DepthType = "ThroughAll"
    doc.recompute()

    # 1b. plain clearance hole sized from the CSV (M4, normal fit), through all
    m4 = clearance("M4", "Normal")
    cl = point_sketch(body, "ClearSketch", T, [(35.0, 20.0)])
    doc.recompute()
    h2 = body.newObject("PartDesign::Hole", "M4Clearance")
    h2.Profile = cl
    h2.ThreadType = "None"
    h2.Diameter = m4
    h2.DepthType = "ThroughAll"
    doc.recompute()

    # 2. countersink for an ISO 10642 M5 countersunk socket screw
    cs = point_sketch(body, "CSSketch", T, [(50.0, 20.0)])
    doc.recompute()
    h3 = body.newObject("PartDesign::Hole", "M5Countersink")
    h3.Profile = cs
    h3.ThreadType = "ISOMetricProfile"
    h3.ThreadSize = "M5x0.8"
    h3.Threaded = False
    h3.HoleCutType = "ISO 10642"
    h3.DepthType = "ThroughAll"
    doc.recompute()

    # 3. heat-set insert pocket: blind hole, size from the insert datasheet (example value below
    #    is a placeholder: M3 x 5.7 insert, hole 4.0 mm x 6.0 mm deep - check your supplier)
    ins_d, ins_depth = 4.0, 6.0
    ins = point_sketch(body, "InsertSketch", T, [(68.0, 20.0)], d_marker=ins_d)
    doc.recompute()
    h4 = body.newObject("PartDesign::Hole", "M3Insert")
    h4.Profile = ins
    h4.ThreadType = "None"
    h4.Diameter = ins_d
    h4.DepthType = "Dimension"
    h4.Depth = ins_depth
    h4.DrillPoint = "Flat"
    doc.recompute()

    s = body.Shape
    checks["plate_valid_one_solid"] = s.isValid() and len(s.Solids) == 1
    checks["plate_states_clean"] = not [o for o in doc.Objects if set(o.State) & {"Invalid", "Error", "Touched"}]
    c1 = cylinders(s, 15.0, 20.0)
    c2 = cylinders(s, 35.0, 20.0)
    c3 = cylinders(s, 50.0, 20.0)
    k3 = cones(s, 50.0, 20.0)
    c4 = cylinders(s, 68.0, 20.0)
    facts = {
        "M6Counterbore": {"cylinders(d,zmin,zmax)": c1, "HoleCutDiameter": h1.HoleCutDiameter.Value,
                          "HoleCutDepth": h1.HoleCutDepth.Value, "Diameter": h1.Diameter.Value},
        "M4Clearance": {"cylinders": c2, "csv_normal_fit": m4},
        "M5Countersink": {"cylinders": c3, "cones(angle,width)": k3, "HoleCutDiameter": h3.HoleCutDiameter.Value,
                          "Diameter": h3.Diameter.Value},
        "M3Insert": {"cylinders": c4},
    }
    # counterbore: two coaxial cylinders, the big one from the top face down HoleCutDepth
    checks["cb_two_steps"] = len(c1) == 2 and c1[1][0] == round(h1.HoleCutDiameter.Value, 4) \
        and abs(c1[1][2] - T) < 1e-6 and abs(c1[1][1] - (T - h1.HoleCutDepth.Value)) < 1e-6 \
        and abs(c1[0][1]) < 1e-6
    checks["m4_clearance_through"] = c2 == [(round(m4, 4), 0.0, T)]
    checks["cs_cone_and_bore"] = len(k3) == 1 and len(c3) >= 1 and abs(c3[0][1]) < 1e-6
    checks["insert_blind"] = c4 == [(ins_d, T - ins_depth, T)]
    return body, facts


def build_gear(doc, checks, module=2.0, teeth=20, width=10.0, bore=8.0):
    from PartDesign import InvoluteGearFeature as IG
    body = doc.addObject("PartDesign::Body", "Gear")
    App.setActiveDocument(doc.Name)
    g = IG.makeInvoluteGear("GearProfile")       # Part2DObjectPython at the document level
    body.addObject(g)                            # move it into the Body before padding
    g.NumberOfTeeth = teeth
    g.Modules = "%g mm" % module
    g.PressureAngle = "20 deg"
    g.HighPrecision = True
    doc.recompute()
    pad = body.newObject("PartDesign::Pad", "GearPad")
    pad.Profile = g
    pad.Length = width
    doc.recompute()
    bs = body.newObject("Sketcher::SketchObject", "BoreSketch")
    bs.AttachmentSupport = [(origin(body, "XY_Plane"), "")]
    bs.MapMode = "FlatFace"
    gi = bs.addGeometry(Part.Circle(V(0, 0, 0), V(0, 0, 1), bore / 2), False)
    bs.addConstraint(Sketcher.Constraint("Coincident", gi, 3, -1, 1))
    bs.addConstraint(Sketcher.Constraint("Diameter", gi, bore))
    pk = body.newObject("PartDesign::Pocket", "Bore")
    pk.Profile = bs
    pk.Type = "ThroughAll"
    pk.SideType = "Symmetric"
    bs.Visibility = False
    doc.recompute()
    s = body.Shape
    bb = s.BoundBox
    tip_d = module * (teeth + 2)              # addendum coefficient 1
    root_d = module * (teeth - 2.5)           # dedendum coefficient 1.25
    rs = [math.hypot(v.Point.x, v.Point.y) for v in s.Vertexes]
    facts = {"bbox_xy": [round(bb.XLength, 4), round(bb.YLength, 4)], "height": round(bb.ZLength, 4),
             "max_vertex_r": round(max(rs), 4), "volume": round(s.Volume, 3),
             "expected_tip_d": tip_d, "expected_root_d": root_d, "state": list(pad.State)}
    checks["gear_valid_one_solid"] = s.isValid() and len(s.Solids) == 1
    checks["gear_tip_diameter"] = abs(2 * max(rs) - tip_d) < 0.05
    checks["gear_height"] = abs(bb.ZLength - width) < 1e-6
    # volume must sit between the root-circle and tip-circle discs minus the bore
    ring = lambda d: math.pi * ((d / 2) ** 2 - (bore / 2) ** 2) * width
    checks["gear_volume_between_root_and_tip"] = ring(root_d) < s.Volume < ring(tip_d)
    return body, facts


try:
    args = script_args()
    doc = App.newDocument("std_features")
    checks = {}
    _, plate_facts = build_plate(doc, checks)
    _, gear_facts = build_gear(doc, checks)
    ok = all(checks.values())
    if args:
        out = os.path.abspath(args[0])
        os.makedirs(out, exist_ok=True)
        doc.saveAs(os.path.join(out, "std_features.FCStd"))
    print("===JSON===")
    print(json.dumps({"ok": ok, "checks": checks, "plate": plate_facts, "gear": gear_facts}, indent=1))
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
