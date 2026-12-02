# measure.py - measure a FreeCAD model and print the facts as JSON (our own code).
#
# Usage (FreeCAD 1.1):
#   FC="C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin"
#   "$FC/freecadcmd.exe" freecad/tools/measure.py <model.FCStd|.step> [options] < /dev/null
#   "$FC/python.exe"     freecad/tools/measure.py <model.FCStd|.step> [options]
# Options are written WITHOUT dashes (freecadcmd rejects unknown --options after the script);
# under python.exe the --dash form works as well:
#   object=NAME        measure only this object (Name or Label); default: every result object
#   all                also list every shape object (features inside Bodies, booleans' inputs)
#   no-holes           skip the cylinder-face listing
#   recompute          recompute and compare each result with the shape stored in the file
#                      (regression check: volume / bbox / face count must not change)
#   spec=FILE.json     check expected values with tolerances (format below); exit 2 on a failure
#   out=FILE.json      also write the JSON to a file
#
# Spec format (every numeric check carries its own tolerance):
#   {"object": "Body",                      # optional when there is one result object
#    "checks": [
#      {"metric": "valid", "expected": true},
#      {"metric": "solids", "expected": 1},
#      {"metric": "volume", "expected": 23528.76, "tol": 1.0},
#      {"metric": "bbox_x" | "bbox_y" | "bbox_z", "expected": 80, "tol": 0.01},
#      {"metric": "bbox_min" | "bbox_max", "expected": [-40, -25, 0], "tol": 0.01},
#      {"metric": "hole_count", "expected": 4, "diameter": 6.6, "tol": 0.01},
#      {"metric": "hole", "diameter": 10, "at": [0, 0, 0], "axis": [0, 0, 1], "tol": 0.01}
#    ]}
#   "hole" passes when a concave cylinder of that diameter has its axis through "at"
#   (distance from the point to the axis line <= tol) and is parallel to "axis".
#
# Exit codes: 0 ok, 1 script error, 2 a check failed (state problem, invalid shape, spec failure).
import json
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCAD as App  # noqa: E402
import fclib  # noqa: E402


def parse(argv):
    opts, pos = fclib.parse_opts(argv, flags=("all", "no_holes", "recompute"),
                                 valued=("object", "spec", "out"))
    if len(pos) != 1:
        raise SystemExit("usage: measure.py <model.FCStd|.step> [object=N] [all] [recompute] "
                         "[spec=spec.json] [out=out.json] [no-holes]")
    opts["path"] = pos[0]
    opts["holes"] = not opts["no_holes"]
    return opts


def summary_for_regression(shape):
    if shape.isNull():
        return None
    bb = shape.BoundBox
    return {"volume": shape.Volume, "faces": len(shape.Faces), "solids": len(shape.Solids),
            "bbox": [bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax]}


def regression(before, after):
    diffs = []
    if (before is None) != (after is None):
        return ["null shape before/after recompute differs"]
    if before is None:
        return diffs
    if abs(before["volume"] - after["volume"]) > 1e-6 * max(1.0, abs(before["volume"])):
        diffs.append("volume %.6f -> %.6f" % (before["volume"], after["volume"]))
    for k in ("faces", "solids"):
        if before[k] != after[k]:
            diffs.append("%s %d -> %d" % (k, before[k], after[k]))
    if any(abs(a - b) > 1e-6 for a, b in zip(before["bbox"], after["bbox"])):
        diffs.append("bbox changed")
    return diffs


def point_axis_distance(p, base, axis):
    import math
    d = [p[i] - base[i] for i in range(3)]
    t = sum(d[i] * axis[i] for i in range(3))
    perp = [d[i] - t * axis[i] for i in range(3)]
    return math.sqrt(sum(c * c for c in perp))


def run_spec(spec, results):
    name = spec.get("object")
    if name is None:
        if len(results) != 1:
            return [{"check": "spec.object", "pass": False,
                     "message": "spec has no 'object' and the model has %d result objects" % len(results)}]
        name = next(iter(results))
    rep = results.get(name)
    if rep is None:
        for r in results.values():
            if r.get("label") == name:
                rep = r
    if rep is None:
        return [{"check": "spec.object", "pass": False, "message": "object not found: " + name}]
    out = []
    for c in spec.get("checks", []):
        m = c["metric"]
        tol = float(c.get("tol", 0))
        exp = c.get("expected")
        got = None
        ok = False
        if rep.get("null"):
            out.append({"check": m, "expected": exp, "measured": "null shape", "pass": False})
            continue
        if m == "valid":
            got = rep["valid"]; ok = got == exp
        elif m == "solids":
            got = rep["solids"]; ok = got == exp
        elif m == "volume":
            got = rep["volume"]; ok = abs(got - exp) <= tol
        elif m in ("bbox_x", "bbox_y", "bbox_z"):
            got = rep["bbox"]["size"]["xyz".index(m[-1])]; ok = abs(got - exp) <= tol
        elif m in ("bbox_min", "bbox_max"):
            got = rep["bbox"][m[5:]]; ok = all(abs(a - b) <= tol for a, b in zip(got, exp))
        elif m == "hole_count":
            d = float(c["diameter"])
            got = len([h for h in rep.get("cylinders", []) if h["kind"] == "hole" and abs(h["diameter"] - d) <= tol])
            ok = got == exp
        elif m == "hole":
            d = float(c["diameter"])
            at = c["at"]
            axis = c.get("axis")
            best = None
            for h in rep.get("cylinders", []):
                if h["kind"] != "hole" or abs(h["diameter"] - d) > tol:
                    continue
                if axis is not None:
                    import math
                    n = math.sqrt(sum(a * a for a in axis))
                    dot = abs(sum(axis[i] * h["axis"][i] for i in range(3))) / n
                    if abs(dot - 1.0) > 1e-6:
                        continue
                dist = point_axis_distance(at, h["position"], h["axis"])
                if best is None or dist < best:
                    best = dist
            got = None if best is None else round(best, 6)
            exp = {"diameter": d, "at": at, "axis_distance_max": tol}
            ok = best is not None and best <= tol
        else:
            got = "unknown metric"
        out.append({"check": m, "expected": exp, "measured": got, "tol": tol, "pass": bool(ok)})
    return out


try:
    o = parse(fclib.script_args(__file__))
    path = os.path.abspath(o["path"])
    doc = fclib.open_any(path)
    stored = {}
    if o["recompute"]:
        for obj in fclib.result_objects(doc):
            stored[obj.Name] = summary_for_regression(fclib.global_shape(obj))
        doc.recompute()

    if o["object"]:
        obj = fclib.find_object(doc, o["object"])
        if obj is None:
            raise SystemExit("object not found: " + o["object"])
        targets = [obj]
    else:
        targets = fclib.result_objects(doc)

    results = {}
    for obj in targets:
        shp = fclib.global_shape(obj)
        r = {"label": obj.Label, "type": obj.TypeId, "state": list(obj.State)}
        r.update(fclib.shape_report(shp, holes=o["holes"]))
        if o["recompute"] and obj.Name in stored:
            r["regression"] = regression(stored[obj.Name], summary_for_regression(shp))
        results[obj.Name] = r

    report = {
        "file": path,
        "freecad": ".".join(App.Version()[:3]),
        "results": results,
        "state_problems": fclib.state_problems(doc) if path.lower().endswith(".fcstd") else [],
        "sketches": fclib.sketch_report(doc),
    }
    if o["all"]:
        report["all_shapes"] = {
            x.Name: {"type": x.TypeId, "state": list(x.State),
                     "volume": fclib.r6(x.Shape.Volume) if not x.Shape.isNull() else None,
                     "valid": (not x.Shape.isNull()) and x.Shape.isValid()}
            for x in doc.Objects if hasattr(x, "Shape") and x.TypeId not in fclib.SKIP_TYPES}

    problems = []
    if report["state_problems"]:
        problems.append("objects with Invalid/Error/Touched state")
    for n, r in results.items():
        if r.get("null"):
            problems.append(n + ": null shape")
        elif not r.get("valid"):
            problems.append(n + ": invalid shape")
        if r.get("regression"):
            problems.append(n + ": recompute differs from stored shape")
    if o["spec"]:
        with open(o["spec"], "r", encoding="utf-8") as fh:
            spec = json.load(fh)
        report["spec_checks"] = run_spec(spec, results)
        problems += ["spec: " + c["check"] for c in report["spec_checks"] if not c["pass"]]
    report["problems"] = problems
    report["ok"] = not problems

    fclib.emit(report)
    if o["out"]:
        with open(o["out"], "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, default=str)
    sys.exit(0 if report["ok"] else 2)
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    sys.stderr.flush()
    sys.exit(1)
