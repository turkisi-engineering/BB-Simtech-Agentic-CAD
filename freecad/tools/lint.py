# lint.py - static health checks of a saved .FCStd (our own code; rule ideas listed in
# .claude/skills/freecad-checking/SKILL.md, partly inspired by the rule names of
# blwfish/freecad-mcp model_lint, LGPL-2.1, facts only - no code copied).
#
# Usage (FreeCAD 1.1; options without dashes):
#   "C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecadcmd.exe" freecad/tools/lint.py model.FCStd \
#        [sliver_area=0.01] [short_edge=0.001] [recompute] < /dev/null
# Reads what the file stored (no recompute unless "recompute" is given). Rules:
#   state            object State has Invalid / Error / Touched
#   lost_support     sketch with an attachment MapMode but no AttachmentSupport
#   dof              sketch not fully constrained (DoF > 0) or with conflicting/redundant/malformed constraints
#   broken_reference status string mentions an invalid/missing element link (toponaming)
#   null_shape       result object with a null shape
#   invalid_shape    result shape fails isValid()
#   not_one_solid    a PartDesign Body whose shape is not exactly one solid
#   sliver_face      face with area below sliver_area mm^2
#   short_edge       edge shorter than short_edge mm
# Exit 0 = no error findings, 2 = errors found, 1 = script error.
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCAD as App  # noqa: E402
import fclib  # noqa: E402


def finding(rule, obj, msg, severity="error"):
    return {"rule": rule, "object": obj.Name, "label": obj.Label, "severity": severity, "message": msg}


try:
    opts, pos = fclib.parse_opts(fclib.script_args(__file__), flags=("recompute",),
                                 valued=("sliver_area", "short_edge"))
    if len(pos) != 1 or not pos[0].lower().endswith(".fcstd"):
        raise SystemExit("usage: lint.py model.FCStd [sliver_area=0.01] [short_edge=0.001] [recompute]")
    sliver = float(opts["sliver_area"] or 0.01)
    short = float(opts["short_edge"] or 0.001)
    doc = App.openDocument(os.path.abspath(pos[0]))
    if opts["recompute"]:
        doc.recompute()
    out = []
    for o in doc.Objects:
        st = [s for s in o.State if s in ("Invalid", "Error", "Touched")]
        if st:
            out.append(finding("state", o, "State %s: %s" % (list(o.State), o.getStatusString())))
        status = o.getStatusString() if hasattr(o, "getStatusString") else ""
        low = status.lower()
        if ("invalid" in low and "link" in low) or "missing element" in low:
            out.append(finding("broken_reference", o, status))
        if o.TypeId == "Sketcher::SketchObject":
            mm = getattr(o, "MapMode", "Deactivated")
            sup = getattr(o, "AttachmentSupport", None)
            if mm != "Deactivated" and not sup:
                out.append(finding("lost_support", o, "MapMode %s but AttachmentSupport is empty" % mm))
            try:
                o.solve()   # DoF reads 0 after openDocument until the solver ran
            except Exception:
                pass
            issues = {k: list(getattr(o, k, [])) for k in
                      ("ConflictingConstraints", "RedundantConstraints", "MalformedConstraints")}
            issues = {k: v for k, v in issues.items() if v}
            if getattr(o, "DoF", 0) > 0:
                out.append(finding("dof", o, "DoF %d (not fully constrained)" % o.DoF, "warning"))
            if issues:
                out.append(finding("dof", o, "constraint problems %s" % issues))
    for o in fclib.result_objects(doc):
        s = o.Shape
        if s.isNull():
            out.append(finding("null_shape", o, "null shape"))
            continue
        if not s.isValid():
            out.append(finding("invalid_shape", o, "isValid() is False"))
        if o.TypeId == "PartDesign::Body" and len(s.Solids) != 1:
            out.append(finding("not_one_solid", o, "%d solids" % len(s.Solids)))
        slivers = [i + 1 for i, f in enumerate(s.Faces) if f.Area < sliver]
        if slivers:
            out.append(finding("sliver_face", o, "faces %s below %g mm^2" % (slivers[:20], sliver), "warning"))
        shorts = [i + 1 for i, e in enumerate(s.Edges) if e.Length < short]
        if shorts:
            out.append(finding("short_edge", o, "edges %s below %g mm" % (shorts[:20], short), "warning"))
    errors = [f for f in out if f["severity"] == "error"]
    fclib.emit({"file": os.path.abspath(pos[0]), "findings": out, "errors": len(errors), "ok": not errors})
    sys.exit(0 if not errors else 2)
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    sys.exit(1)
