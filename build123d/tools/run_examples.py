"""Run build123d example scripts headless and report PASS/FAIL per file.

Usage:
    python -I build123d/tools/run_examples.py <file-or-folder> [...] [--out DIR] [--timeout S] [--json]

- Each script runs in its own subprocess (python -I) with the working
  directory set to --out (default: a temp folder), so files the example
  exports land there, not in the repo.
- `ocp_vscode` and `ocp_viewer` are stubbed (show, show_object, set_port,
  ... become no-ops), so examples written for the OCP CAD Viewer run without it.
- A script PASSES when it exits 0. Asserts inside the script (for example
  the Too Tall Toby mass checks) therefore count.
- The volume and bounding box of the script's top-level `result` (or else
  of the largest-volume Shape/BuildPart it leaves) are printed.

Our own code (BB SimTech). Tested with build123d 0.13.0.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# Code that runs inside the child process: stub ocp_vscode, run the file,
# then report the volume/bbox of the most likely result object.
_CHILD = r'''
import sys, types, runpy, json
def _noop(*a, **k):
    return None
_NAMES = ("show", "show_object", "show_all", "show_clear", "set_port",
          "set_defaults", "reset_show", "save_screenshot", "set_viewer_config",
          "push_object", "Camera", "Collapse", "status")
for _mod in ("ocp_vscode", "ocp_viewer"):
    stub = types.ModuleType(_mod)
    for _n in _NAMES:
        setattr(stub, _n, _noop)
    stub.__all__ = list(_NAMES)
    stub.__getattr__ = lambda name: (_ for _ in ()).throw(AttributeError(name)) if name.startswith("__") else _noop
    sys.modules[_mod] = stub
path = sys.argv[1]
ns = runpy.run_path(path, run_name="__main__")
try:
    import build123d as bd
    obj = ns.get("result")
    if obj is None:
        # otherwise the largest-volume Shape or BuildPart in the namespace
        best = -1.0
        for v in ns.values():
            if isinstance(v, bd.BuildPart):
                v = v.part
            if isinstance(v, bd.Shape):
                try:
                    vol = v.volume
                except Exception:
                    continue
                if vol > best:
                    best, obj = vol, v
    if isinstance(obj, bd.BuildPart):
        obj = obj.part
    if isinstance(obj, bd.Shape):
        bb = obj.bounding_box()
        info = {"volume": round(obj.volume, 3),
                "bbox_size": [round(bb.size.X, 3), round(bb.size.Y, 3), round(bb.size.Z, 3)],
                "solids": len(obj.solids())}
        print("__RESULT__" + json.dumps(info))
except Exception as exc:  # reporting is best effort only
    print("__RESULT__" + json.dumps({"note": f"no result measured: {exc}"}))
'''


def collect(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        pp = Path(p)
        if pp.is_dir():
            files += sorted(x for x in pp.rglob("*.py") if not x.name.startswith("_"))
        elif pp.suffix == ".py":
            files.append(pp)
    return files


def run_one(py: str, child: Path, f: Path, out: Path, timeout: float) -> dict:
    env = dict(os.environ, MPLBACKEND="Agg")  # -I ignores PYTHON* variables; -X utf8 sets the encoding
    try:
        r = subprocess.run([py, "-I", "-X", "utf8", str(child), str(f.resolve())], cwd=out,
                           capture_output=True, text=True, timeout=timeout,
                           env=env, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return {"file": str(f), "status": "TIMEOUT"}
    res = {"file": str(f), "status": "PASS" if r.returncode == 0 else "FAIL"}
    for line in r.stdout.splitlines():
        if line.startswith("__RESULT__"):
            res.update(json.loads(line[len("__RESULT__"):]))
    if r.returncode != 0:
        tail = (r.stderr or r.stdout).strip().splitlines()[-3:]
        res["error"] = " | ".join(tail)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", default=None, help="working/output folder (default: temp)")
    ap.add_argument("--timeout", type=float, default=300)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    out = Path(a.out) if a.out else Path(tempfile.mkdtemp(prefix="b3d_examples_"))
    out.mkdir(parents=True, exist_ok=True)
    child = out / "_b3d_child_runner.py"
    child.write_text(_CHILD, encoding="utf-8")
    results = [run_one(sys.executable, child, f, out, a.timeout) for f in collect(a.paths)]
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            extra = f" vol={r['volume']} bbox={r['bbox_size']}" if "volume" in r else ""
            err = f"  {r['error']}" if "error" in r else ""
            print(f"{r['status']:7} {Path(r['file']).name}{extra}{err}")
        n_ok = sum(r["status"] == "PASS" for r in results)
        print(f"{n_ok}/{len(results)} passed; outputs in {out}")
    return 0 if all(r["status"] == "PASS" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
