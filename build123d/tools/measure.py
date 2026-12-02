"""Measure a build123d shape and print the facts as JSON.

Usage (CLI):
    python -I build123d/tools/measure.py model.step            # STEP / STP
    python -I build123d/tools/measure.py model.brep            # BREP
    python -I build123d/tools/measure.py projects/01_x/model.py [--param name=value ...]
    python -I build123d/tools/measure.py model.step --no-cylinders --indent 0

    A .py file is loaded as a module; if it defines `Params` and `main`,
    main(Params(**overrides)) is called, otherwise its top-level `result`
    is used.

Usage (import):
    sys.path.insert(0, "<repo>/build123d/tools")
    from measure import measure
    facts = measure(shape)            # dict, JSON-serialisable

Facts reported (mm, mm^2, mm^3, degrees):
    is_valid, shape_type, solids, shells, faces, edges, vertices,
    volume, area, bbox{min,max,size}, center_of_mass,
    per_solid[{volume, bbox_size}] when there is more than one solid,
    cylinders[{radius, diameter, axis_origin, axis_dir, center, kind}]
      kind = "hole" (concave: material outside the face) or "boss" (convex).
    Coaxial cylinder faces of the same radius (a hole split by a seam or by
    another feature) are merged into one entry with a `faces` count.

These are facts, not a verdict: compare them with the numbers worked out
from the spec. Our own code (BB SimTech), tested with build123d 0.13.0.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import build123d as bd


def _r(x: float, nd: int = 4) -> float:
    v = round(float(x), nd)
    return 0.0 if v == 0 else v


def _vec(v, nd: int = 4) -> list[float]:
    return [_r(v.X, nd), _r(v.Y, nd), _r(v.Z, nd)]


def _bbox(shape) -> dict:
    bb = shape.bounding_box()
    return {"min": _vec(bb.min), "max": _vec(bb.max), "size": _vec(bb.size)}


def cylinders(shape, tol: float = 1e-4) -> list[dict]:
    """Cylindrical faces with their axis, radius and hole/boss kind.

    Coaxial faces of equal radius are merged. The axis origin is moved to
    the point of the axis closest to the world origin's projection, so that
    two faces of the same hole report the same origin.
    """
    out: list[dict] = []
    for f in shape.faces():
        if f.geom_type != bd.GeomType.CYLINDER:
            continue
        ax = f.axis_of_rotation
        d = ax.direction.normalized()
        if (d.X, d.Y, d.Z) < (0, 0, 0):  # one sign per direction
            d = -d
        o = ax.position
        o = o - d * o.dot(d)  # foot of the axis nearest the world origin
        kind = "hole" if f.is_circular_concave else ("boss" if f.is_circular_convex else "other")
        rec = {"radius": _r(f.radius), "diameter": _r(2 * f.radius),
               "axis_origin": _vec(o), "axis_dir": _vec(d), "kind": kind,
               "center": _vec(f.center()), "faces": 1, "area": _r(f.area, 3)}
        for e in out:
            if (abs(e["radius"] - rec["radius"]) < tol and e["kind"] == kind
                    and all(abs(a - b) < 1e-3 for a, b in zip(e["axis_dir"], rec["axis_dir"]))
                    and all(abs(a - b) < 1e-3 for a, b in zip(e["axis_origin"], rec["axis_origin"]))):
                e["faces"] += 1
                e["area"] = _r(e["area"] + rec["area"], 3)
                break
        else:
            out.append(rec)
    out.sort(key=lambda c: (c["kind"], -c["radius"], c["axis_origin"]))
    return out


def measure(shape, with_cylinders: bool = True) -> dict:
    if isinstance(shape, (bd.BuildPart, bd.BuildSketch, bd.BuildLine)):
        shape = shape.part if isinstance(shape, bd.BuildPart) else shape.sketch if isinstance(shape, bd.BuildSketch) else shape.line
    if shape is None:
        return {"error": "shape is None (empty result)"}
    solids = shape.solids()
    facts = {
        "is_valid": bool(shape.is_valid),
        "shape_type": type(shape).__name__,
        "solids": len(solids),
        "shells": len(shape.shells()),
        "faces": len(shape.faces()),
        "edges": len(shape.edges()),
        "vertices": len(shape.vertices()),
        "volume": _r(shape.volume, 3),
        "area": _r(shape.area, 3),
    }
    if facts["faces"] == 0:
        facts["warning"] = "no faces: empty result (a cut that removed everything?)"
        return facts
    facts["bbox"] = _bbox(shape)
    try:
        facts["center_of_mass"] = _vec(shape.center(bd.CenterOf.MASS), 3)
    except Exception as exc:  # e.g. a wire has no mass centre
        facts["center_of_mass"] = f"n/a ({exc})"
    if len(solids) > 1:
        facts["per_solid"] = [{"volume": _r(s.volume, 3), "bbox_size": _vec(s.bounding_box().size, 3)}
                              for s in sorted(solids, key=lambda s: -s.volume)]
    if with_cylinders:
        facts["cylinders"] = cylinders(shape)
    return facts


def _parse_value(v: str):
    for cast in (int, float):
        try:
            return cast(v)
        except ValueError:
            pass
    if v.lower() in ("true", "false"):
        return v.lower() == "true"
    return v


def load(path: str | Path, overrides: dict | None = None):
    """Load a STEP/BREP file, or build a model.py (Params/main or `result`)."""
    p = Path(path)
    suf = p.suffix.lower()
    if suf in (".step", ".stp"):
        return bd.import_step(str(p))
    if suf == ".brep":
        return bd.import_brep(str(p))
    if suf == ".py":
        spec = importlib.util.spec_from_file_location(f"_model_{p.stem}", p)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod  # dataclasses need the module registered
        spec.loader.exec_module(mod)
        if hasattr(mod, "main") and hasattr(mod, "Params"):
            return mod.main(mod.Params(**(overrides or {})))
        if hasattr(mod, "result"):
            return mod.result
        raise SystemExit(f"{p}: defines neither Params+main nor `result`")
    raise SystemExit(f"unsupported file type: {suf} (use .step/.stp/.brep/.py; STL is a mesh, not a solid)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--param", action="append", default=[], help="name=value override for Params (model.py only)")
    ap.add_argument("--no-cylinders", action="store_true")
    ap.add_argument("--indent", type=int, default=2)
    a = ap.parse_args()
    overrides = {}
    for kv in a.param:
        k, _, v = kv.partition("=")
        overrides[k] = _parse_value(v)
    facts = measure(load(a.path, overrides), with_cylinders=not a.no_cylinders)
    print(json.dumps(facts, indent=a.indent or None))
    return 0 if facts.get("is_valid") else 1


if __name__ == "__main__":
    sys.exit(main())
