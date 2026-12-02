"""Export a build123d shape to STEP / STL / 3MF / BREP / GLB with stated tolerances.

Usage (CLI):
    python -I build123d/tools/export.py model.py  --out projects/01_x/out --name bracket --formats step,stl,3mf
    python -I build123d/tools/export.py part.step --out projects/01_x/out --formats stl --stl-tol 0.01 --stl-ang 0.1
    (model.py: Params/main or `result`, loaded like tools/measure.py; --param name=value overrides)

Usage (import):
    from export import export_all
    paths = export_all(shape, "projects/01_x/out", "bracket", ("step", "stl"))

Tolerances (mm / radians, build123d 0.13.0 names):
    STL : export_stl(shape, path, tolerance=, angular_tolerance=)       default here 0.01 mm / 0.1 rad
    3MF : Mesher().add_shape(shape, linear_deflection=, angular_deflection=) then .write(path)
    STEP: exact B-rep, export_step(shape, path, unit=Unit.MM)  (no tessellation)
    GLB : export_gltf(shape, path, binary=True, linear_deflection=, angular_deflection=)

After writing, each STEP is read back and its volume compared with the
in-memory shape (a STEP that does not round-trip is not a deliverable).
Our own code (BB SimTech), tested with build123d 0.13.0.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import build123d as bd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import _parse_value, load  # noqa: E402


def export_all(shape, out_dir, name: str, formats=("step", "stl"),
               stl_tol: float = 0.01, stl_ang: float = 0.1) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    if isinstance(shape, bd.BuildPart):
        shape = shape.part
    report: dict = {"volume": round(shape.volume, 3), "files": {}}
    for fmt in formats:
        fmt = fmt.lower().strip()
        path = out / f"{name}.{fmt}"
        if fmt == "step":
            ok = bd.export_step(shape, str(path), unit=bd.Unit.MM)
            back = bd.import_step(str(path))
            dv = abs(back.volume - shape.volume)
            report["files"]["step"] = {"path": str(path), "ok": bool(ok),
                                       "reimport_volume": round(back.volume, 3),
                                       "roundtrip_ok": dv <= max(1e-6 * abs(shape.volume), 1e-3)}
        elif fmt == "stl":
            ok = bd.export_stl(shape, str(path), tolerance=stl_tol, angular_tolerance=stl_ang)
            report["files"]["stl"] = {"path": str(path), "ok": bool(ok), "tolerance": stl_tol, "angular_tolerance": stl_ang}
        elif fmt == "3mf":
            m = bd.Mesher()
            m.add_shape(shape, linear_deflection=stl_tol, angular_deflection=stl_ang)
            m.write(str(path))
            report["files"]["3mf"] = {"path": str(path), "ok": path.exists(), "linear_deflection": stl_tol}
        elif fmt == "brep":
            ok = bd.export_brep(shape, str(path))
            report["files"]["brep"] = {"path": str(path), "ok": bool(ok)}
        elif fmt in ("glb", "gltf"):
            ok = bd.export_gltf(shape, str(path), binary=(fmt == "glb"),
                                linear_deflection=stl_tol, angular_deflection=stl_ang)
            report["files"][fmt] = {"path": str(path), "ok": bool(ok)}
        else:
            report["files"][fmt] = {"ok": False, "error": "unknown format"}
    for rec in report["files"].values():
        if "path" in rec:
            p = Path(rec["path"])
            rec["bytes"] = p.stat().st_size if p.exists() else 0
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", help="model.py, .step or .brep")
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default=None, help="file stem (default: input stem)")
    ap.add_argument("--formats", default="step,stl")
    ap.add_argument("--stl-tol", type=float, default=0.01)
    ap.add_argument("--stl-ang", type=float, default=0.1)
    ap.add_argument("--param", action="append", default=[])
    a = ap.parse_args()
    overrides = {k: _parse_value(v) for k, _, v in (kv.partition("=") for kv in a.param)}
    shape = load(a.path, overrides)
    rep = export_all(shape, a.out, a.name or Path(a.path).stem, a.formats.split(","), a.stl_tol, a.stl_ang)
    print(json.dumps(rep, indent=2))
    ok = all(r.get("ok") and r.get("roundtrip_ok", True) for r in rep["files"].values())
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
