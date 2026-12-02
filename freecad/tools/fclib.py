# fclib.py - shared helpers for the BB SimTech FreeCAD tools (our own code).
# Runs inside FreeCAD 1.1: freecadcmd.exe <tool>.py ...  or  FreeCAD's bundled python.exe <tool>.py ...
# Units: mm, mm^2, mm^3, degrees.
import json
import math
import os
import sys

import FreeCAD as App
import Part

# Object types that carry a Shape but are never a deliverable result.
SKIP_TYPES = (
    "Sketcher::SketchObject",
    "App::Origin",
    "App::Line",
    "App::Plane",
    "App::Point",
    "PartDesign::Plane",
    "PartDesign::Line",
    "PartDesign::Point",
    "PartDesign::CoordinateSystem",
    "PartDesign::ShapeBinder",
    "PartDesign::SubShapeBinder",
    "Spreadsheet::Sheet",
    "App::VarSet",
)


def script_args(script_file):
    """Arguments after the script name.

    freecadcmd puts [exe, script, args...] in sys.argv; python.exe puts [script, args...].
    """
    me = os.path.basename(script_file).lower()
    for i, a in enumerate(sys.argv):
        if os.path.basename(a).lower() == me:
            return sys.argv[i + 1:]
    return sys.argv[1:]


def parse_opts(tokens, flags=(), valued=()):
    """Parse tool options so they survive freecadcmd's own option parser.

    freecadcmd rejects unknown "--options" after the script ("unrecognised option"), so every
    option is also accepted without dashes:  recompute   spec=spec.json   object=Body
    Under python.exe the usual "--recompute --spec spec.json" works too. "--pass" is ignored.
    Returns (opts dict, positional list).
    """
    opts = {f: False for f in flags}
    opts.update({v: None for v in valued})
    pos = []
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t == "--pass":
            i += 1
            continue
        key = t[2:] if t.startswith("--") else t
        val = None
        if "=" in key:
            key, val = key.split("=", 1)
        key = key.replace("-", "_")
        if key in flags and val is None:
            opts[key] = True
        elif key in valued:
            if val is None:
                if not t.startswith("--") or i + 1 >= len(tokens):
                    raise SystemExit("option %s needs a value (%s=VALUE)" % (key, key))
                val = tokens[i + 1]
                i += 1
            opts[key] = val
        elif t.startswith("--"):
            raise SystemExit("unknown option: " + t)
        else:
            pos.append(t)
        i += 1
    return opts, pos


def emit(obj):
    """Print one JSON document between markers so callers can cut it out of freecadcmd's banner."""
    sys.stdout.write("===JSON===\n" + json.dumps(obj, indent=2, default=_jsonable) + "\n===END===\n")
    sys.stdout.flush()


def _jsonable(o):
    if isinstance(o, App.Vector):
        return [round(o.x, 6), round(o.y, 6), round(o.z, 6)]
    return str(o)


def r6(x):
    return round(float(x), 6)


def vec(v):
    return [r6(v.x), r6(v.y), r6(v.z)]


def bbox_dict(bb):
    return {
        "min": [r6(bb.XMin), r6(bb.YMin), r6(bb.ZMin)],
        "max": [r6(bb.XMax), r6(bb.YMax), r6(bb.ZMax)],
        "size": [r6(bb.XLength), r6(bb.YLength), r6(bb.ZLength)],
    }


def open_any(path):
    """Open .FCStd as a document, or read STEP/BREP into a new document with one Part::Feature."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".fcstd":
        return App.openDocument(path)
    if ext in (".step", ".stp", ".brep", ".brp", ".iges", ".igs"):
        doc = App.newDocument("measure_import")
        shape = Part.read(path)
        f = doc.addObject("Part::Feature", os.path.splitext(os.path.basename(path))[0].replace(" ", "_") or "Imported")
        f.Shape = shape
        doc.recompute()
        return doc
    raise ValueError("unsupported file type: " + path)


def _in_body(obj):
    for p in obj.InList:
        if p.TypeId == "PartDesign::Body":
            return True
    return False


def result_objects(doc):
    """Objects that are final results: Bodies, and shape objects outside a Body that no other
    shape object consumes (booleans hide their inputs this way)."""
    out = []
    for o in doc.Objects:
        if o.TypeId in SKIP_TYPES or not hasattr(o, "Shape"):
            continue
        if o.TypeId == "PartDesign::Body":
            out.append(o)
            continue
        if o.TypeId.startswith("PartDesign::") or _in_body(o):
            continue  # features inside a Body: the Body is the result
        if o.TypeId in ("App::Part", "App::DocumentObjectGroup"):
            continue
        consumers = [p for p in o.InList
                     if hasattr(p, "Shape") and p.TypeId not in ("App::Part", "App::DocumentObjectGroup")]
        if consumers:
            continue
        if o.Shape.isNull():
            out.append(o)  # report it: a null result is a finding
            continue
        out.append(o)
    return out


def global_shape(obj):
    """Shape in global coordinates (accounts for a Body inside an App::Part)."""
    s = obj.Shape.copy()
    if s.isNull() or not hasattr(obj, "Placement"):
        return s
    try:
        parents = obj.getGlobalPlacement().multiply(obj.Placement.inverse())  # App::Part chain
        s.Placement = parents.multiply(s.Placement)
    except Exception:
        pass
    return s


def state_problems(doc):
    """Every object whose State shows a failed or stale recompute."""
    bad = []
    for o in doc.Objects:
        st = list(o.State)
        flags = [s for s in st if s in ("Invalid", "Error", "Touched", "Restore")]
        if flags:
            bad.append({"name": o.Name, "label": o.Label, "type": o.TypeId, "state": st})
    return bad


def sketch_report(doc):
    out = []
    for o in doc.Objects:
        if o.TypeId != "Sketcher::SketchObject":
            continue
        try:
            o.solve()   # DoF reads 0 after openDocument until the solver ran; solve() returns a status, not DoF
        except Exception:
            pass
        out.append({
            "name": o.Name,
            "dof": int(o.DoF) if hasattr(o, "DoF") else None,
            "fully_constrained": bool(getattr(o, "FullyConstrained", False)),
            "conflicting": list(getattr(o, "ConflictingConstraints", [])),
            "redundant": list(getattr(o, "RedundantConstraints", [])),
            "malformed": list(getattr(o, "MalformedConstraints", [])),
        })
    return out


def cylinder_features(shape, tol=1e-4):
    """Cylindrical faces grouped by axis line and radius.

    kind = "hole" (concave, material outside the cylinder) or "boss" (convex).
    position = point on the axis at the lowest end of the face along the axis.
    """
    groups = []
    for face in shape.Faces:
        s = face.Surface
        if not isinstance(s, Part.Cylinder):
            continue
        axis = App.Vector(s.Axis)
        axis.normalize()
        # canonical direction: first non-zero component positive
        for c in (axis.x, axis.y, axis.z):
            if abs(c) > 1e-9:
                if c < 0:
                    axis = axis * -1
                break
        center = App.Vector(s.Center)
        u0, u1, v0, v1 = face.ParameterRange
        um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        p = face.valueAt(um, vm)
        n = face.normalAt(um, vm)
        radial = p - center
        radial = radial - axis * radial.dot(axis)
        kind = "hole" if n.dot(radial) < 0 else "boss"
        # extent along the axis from the face vertices / bbox
        ts = [(v.Point - center).dot(axis) for v in face.Vertexes] or [0.0]
        tmin, tmax = min(ts), max(ts)
        base = center + axis * tmin
        found = None
        for g in groups:
            if abs(g["radius"] - s.Radius) > tol or g["kind"] != kind:
                continue
            if abs(abs(g["_axis"].dot(axis)) - 1.0) > 1e-6:
                continue
            d = base - g["_base"]
            off = d - g["_axis"] * d.dot(g["_axis"])
            if off.Length < 1e-3:
                found = g
                break
        if found:
            found["faces"] += 1
            found["area"] += face.Area
            t0 = (base - found["_base"]).dot(found["_axis"])
            t1 = t0 + (tmax - tmin)
            lo, hi = min(0.0, t0), max(found["length"], t1)
            if lo < 0:
                found["_base"] = found["_base"] + found["_axis"] * lo
            found["length"] = hi - lo
            continue
        groups.append({
            "kind": kind, "radius": s.Radius, "faces": 1, "area": face.Area,
            "_axis": axis, "_base": base, "length": tmax - tmin,
        })
    out = []
    for g in groups:
        out.append({
            "kind": g["kind"],
            "diameter": r6(2 * g["radius"]),
            "radius": r6(g["radius"]),
            "axis": vec(g["_axis"]),
            "position": vec(g["_base"]),
            "length": r6(g["length"]),
            "faces": g["faces"],
            "area": r6(g["area"]),
        })
    out.sort(key=lambda h: (h["kind"], h["position"]))
    return out


def shape_report(shape, holes=True):
    rep = {"null": shape.isNull()}
    if shape.isNull():
        return rep
    rep.update({
        "valid": shape.isValid(),
        "type": shape.ShapeType,
        "solids": len(shape.Solids),
        "shells": len(shape.Shells),
        "faces": len(shape.Faces),
        "edges": len(shape.Edges),
        "volume": r6(shape.Volume),
        "area": r6(shape.Area),
        "bbox": bbox_dict(shape.BoundBox),
    })
    if shape.Solids:
        try:
            rep["center_of_mass"] = vec(shape.Solids[0].CenterOfMass if len(shape.Solids) == 1
                                        else _com(shape))
        except Exception:
            pass
    if holes:
        rep["cylinders"] = cylinder_features(shape)
    return rep


def _com(shape):
    vt, acc = 0.0, App.Vector(0, 0, 0)
    for s in shape.Solids:
        acc = acc + s.CenterOfMass * s.Volume
        vt += s.Volume
    return acc * (1.0 / vt) if vt else acc


def find_object(doc, name):
    o = doc.getObject(name)
    if o is None:
        hits = doc.getObjectsByLabel(name)
        o = hits[0] if hits else None
    return o
