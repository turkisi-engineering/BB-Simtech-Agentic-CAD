"""The measure-to-verify loop on a small part, as plain python.

Shows every check of the build123d-checking skill:
  1 validity + solid count     4 hole positions from cylinder faces
  2 volume vs hand calculation 5 interference via intersect volume
  3 bounding box               6 parameter sweep (every value must build + pass)
  plus the "cut removed material" check after each boolean.

Our own example (BB SimTech). Tested with build123d 0.13.0:
    python -I .claude/skills/build123d-checking/examples/verify_loop.py
"""
import math
import sys
from dataclasses import dataclass
from pathlib import Path

from build123d import (Align, Axis, Box, Cylinder, GeomType, Pos, Rot)

# reach build123d/tools/measure.py from the repo root
for parent in Path(__file__).resolve().parents:
    if (parent / "build123d" / "tools" / "measure.py").exists():
        sys.path.insert(0, str(parent / "build123d" / "tools"))
        break
from measure import cylinders, measure  # noqa: E402


@dataclass(frozen=True)
class Params:
    L: float = 50.0
    W: float = 30.0
    T: float = 6.0
    hole_d: float = 5.5
    pitch: float = 36.0


def cut_checked(body, tool, label):
    """A cut must remove material and keep exactly one solid."""
    before = body.volume
    out = body - tool
    if not out.solids():
        raise RuntimeError(f"{label}: cut removed everything")
    if out.volume >= before - 1e-9:
        raise RuntimeError(f"{label}: cut removed nothing (tool missed)")
    if len(out.solids()) != 1:
        raise RuntimeError(f"{label}: cut split the body into {len(out.solids())} solids")
    return out


def main(p: Params):
    body = Box(p.L, p.W, p.T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x in (-p.pitch / 2, p.pitch / 2):
        # overshoot the tool 1 mm past both faces (no coincident faces)
        tool = Pos(x, 0, -1) * Cylinder(p.hole_d / 2, p.T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        body = cut_checked(body, tool, f"hole at x={x}")
    return body


def check(p: Params) -> list[str]:
    part = main(p)
    f = measure(part)
    fails = []
    # 1 validity and topology
    if not f["is_valid"] or f["solids"] != 1:
        fails.append(f"valid={f['is_valid']} solids={f['solids']}")
    # 2 volume vs hand calculation
    want = p.L * p.W * p.T - 2 * math.pi * (p.hole_d / 2) ** 2 * p.T
    if abs(f["volume"] - want) > 1e-3 * want:
        fails.append(f"volume {f['volume']} != {want:.3f}")
    # 3 bounding box
    if [round(v, 3) for v in f["bbox"]["size"]] != [p.L, p.W, p.T]:
        fails.append(f"bbox {f['bbox']['size']}")
    # 4 hole positions + diameters from the cylinder faces
    holes = sorted((c["axis_origin"][0], c["diameter"]) for c in f["cylinders"] if c["kind"] == "hole")
    want_h = sorted(((-p.pitch / 2, p.hole_d), (p.pitch / 2, p.hole_d)))
    if [(round(x, 3), round(d, 3)) for x, d in holes] != want_h:
        fails.append(f"holes {holes} != {want_h}")
    return fails


if __name__ == "__main__":
    p0 = Params()
    fails = check(p0)
    print("default:", "PASS" if not fails else fails)

    # 5 interference: a pin through each hole must not touch the plate
    plate = main(p0)
    pin = Pos(p0.pitch / 2, 0, -5) * Cylinder(2.5, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))
    inter = plate.intersect(pin)
    overlap = sum(s.volume for s in inter.solids()) if inter is not None else 0.0
    print(f"pin d5.0 in hole d{p0.hole_d}: overlap={overlap:.4f} mm^3, gap={plate.distance_to(pin):.3f} mm")
    fat = Pos(p0.pitch / 2, 0, -5) * Cylinder(3.0, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))
    inter = plate.intersect(fat)
    overlap_fat = sum(s.volume for s in inter.solids()) if inter is not None else 0.0
    print(f"pin d6.0 in hole d{p0.hole_d}: overlap={overlap_fat:.4f} mm^3 (must be > 0)")

    # 6 parameter sweep: every combination must build and pass the same checks
    bad = []
    for L in (40, 50, 80):
        for d in (3.4, 5.5, 6.6):
            p = Params(L=L, hole_d=d, pitch=L - 14)
            r = check(p)
            if r:
                bad.append((L, d, r))
    print("sweep:", "PASS (9/9)" if not bad else bad)

    ok = not fails and overlap < 1e-6 and overlap_fat > 0 and not bad
    result = plate
    sys.exit(0 if ok else 1)
