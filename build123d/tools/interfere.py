"""Pairwise interference (overlap volume) and minimum gap between parts.

Usage (CLI):
    python -I build123d/tools/interfere.py a.step b.step c.step [--tol 1e-3] [--min-gap 0.4]
    python -I build123d/tools/interfere.py assembly.step --split      # every solid of one file

Usage (import):
    from interfere import interference_report
    rep = interference_report({"housing": housing, "pcb": pcb}, tol=1e-3, min_gap=0.4)
    rep["pass"]  -> True only if no pair overlaps and (if min_gap given) no gap is too small

Per pair it reports the overlap volume (mm^3, of the boolean intersection)
and the minimum distance (mm, 0 when touching or overlapping).

Rules (the logic of the user-level `interference-check` skill, with one fix):
- A boolean that raises is "error" = cannot verify, never PASS.
- Parts are compared solid by solid (placed `.solids()`), not as Compounds,
  because intersecting a moved nested Compound can miss (text-to-cad note).
- tol absorbs only the sliver of touching faces; keep it small.
- All parts must be in ONE frame and in mm.
Our own code (BB SimTech), tested with build123d 0.13.0.
"""
from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations
from pathlib import Path

import build123d as bd


def _solids(shape) -> list:
    if isinstance(shape, bd.BuildPart):
        shape = shape.part
    return list(shape.solids())


def _boxes_touch(b1, b2, tol: float = 1e-6) -> bool:
    """Axis-aligned boxes share any volume or touch. Not BoundBox.overlaps(): in
    0.13.0 that returns False when one box contains the other (a pin inside a
    housing, two identical parts), which would skip a real clash."""
    return (b1.min.X <= b2.max.X + tol and b2.min.X <= b1.max.X + tol and
            b1.min.Y <= b2.max.Y + tol and b2.min.Y <= b1.max.Y + tol and
            b1.min.Z <= b2.max.Z + tol and b2.min.Z <= b1.max.Z + tol)


def overlap_volume(a, b) -> float:
    """Sum of intersection volumes over all solid pairs of a and b. Raises on kernel failure."""
    total = 0.0
    for sa in _solids(a):
        for sb in _solids(b):
            if not _boxes_touch(sa.bounding_box(), sb.bounding_box()):
                continue
            inter = sa.intersect(sb)
            if inter is None:
                continue
            total += sum(s.volume for s in inter.solids()) if hasattr(inter, "solids") else 0.0
    return total


def interference_report(named: dict, tol: float = 1e-3, min_gap: float | None = None) -> dict:
    pairs = []
    ok = True
    for (na, a), (nb, b) in combinations(named.items(), 2):
        rec = {"a": na, "b": nb}
        try:
            v = overlap_volume(a, b)
            rec["overlap_mm3"] = round(v, 4)
            rec["status"] = "clash" if v > tol else "clear"
        except Exception as exc:
            rec["status"] = "error"
            rec["error"] = f"{type(exc).__name__}: {exc}"
        try:
            rec["min_distance_mm"] = round(float(a.distance_to(b)), 4)
        except Exception as exc:
            rec["min_distance_mm"] = None
            rec["distance_error"] = str(exc)
        if min_gap is not None and rec["status"] == "clear":
            d = rec["min_distance_mm"]
            if d is None or d < min_gap:
                rec["status"] = "too_close"
        if rec["status"] != "clear":
            ok = False
        pairs.append(rec)
    return {"pass": ok, "tol_mm3": tol, "min_gap_mm": min_gap, "pairs": pairs}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="STEP/BREP files, one part each (or one file with --split)")
    ap.add_argument("--split", action="store_true", help="treat each solid of the file(s) as its own part")
    ap.add_argument("--tol", type=float, default=1e-3)
    ap.add_argument("--min-gap", type=float, default=None)
    a = ap.parse_args()
    named = {}

    def _key(stem: str) -> str:
        # two inputs with the same stem (a/part.step, b/part.step, or one file
        # given twice) must stay two parts, not silently collapse into one
        k, n = stem, 2
        while k in named:
            k, n = f"{stem}#{n}", n + 1
        return k

    for f in a.files:
        p = Path(f)
        shp = bd.import_brep(str(p)) if p.suffix.lower() == ".brep" else bd.import_step(str(p))
        if a.split:
            for i, s in enumerate(shp.solids()):
                named[_key(f"{p.stem}[{i}]")] = s
        else:
            named[_key(p.stem)] = shp
    rep = interference_report(named, a.tol, a.min_gap)
    print(json.dumps(rep, indent=2))
    return 0 if rep["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
