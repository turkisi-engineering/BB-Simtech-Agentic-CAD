"""<Part name> - build123d model. Copy to projects/<NN>_<name>/model.py
(or projects/<NN>_<name>/cad/model.py; exports always go to projects/<NN>_<name>/out/).

DESIGN_SPEC (fill in BEFORE writing geometry; numbers are worked out by hand
from the spec, then the __main__ block measures the model against them)
-----------------------------------------------------------------------------
Spec file      : shared/specs/<spec>.md  (or the task prompt)
Units          : mm, degrees. Z up. Origin: centre of the base plate bottom face.
Expected volume: 40*30*8 - 4 * pi*2.2^2*8 = 9600 - 486.5 = 9113.5 mm^3   (+-0.5 %)
Expected bbox  : X [-20, 20]  Y [-15, 15]  Z [0, 8]  (size 40 x 30 x 8)
Expected solids: 1
Features       : 4 x through hole d4.4 at (+-14, +-9), axis Z
                 2 mm fillet on the 4 vertical outside edges (changes volume by
                 -4*(2^2 - pi*2^2/4)*8 = -27.5 mm^3 -> 9086.0 mm^3)
-----------------------------------------------------------------------------

Contract (taucad / ryanjdillon pattern, our own code):
- `Params` is a frozen dataclass: every dimension lives here, with defaults,
  and __post_init__ rejects values that cannot build a valid part.
- `main(p)` builds and RETURNS the shape. No export, no printing, no viewer.
- The __main__ block builds with defaults, prints the facts, checks them
  against EXPECTED, and exports STEP + STL to projects/<task>/out/.

Run:  C:/Users/marya/AppData/Local/Programs/Python/Python313/python.exe model.py
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

from build123d import (Axis, BuildPart, BuildSketch, GridLocations, Hole,
                       Locations, Part, Rectangle, extrude, fillet)


@dataclass(frozen=True)
class Params:
    length: float = 40.0        # X
    width: float = 30.0         # Y
    thickness: float = 8.0      # Z
    hole_d: float = 4.4         # M4 clearance, example value (ISO 273: fine 4.3, medium 4.5)
    hole_dx: float = 28.0       # hole spacing in X
    hole_dy: float = 18.0       # hole spacing in Y
    corner_r: float = 2.0       # vertical edge fillet, 0 = none

    def __post_init__(self):
        if min(self.length, self.width, self.thickness) <= 0:
            raise ValueError("length, width, thickness must be > 0")
        if not 0 < self.hole_d < min(self.length, self.width) / 2:
            raise ValueError("hole_d out of range")
        # holes must stay inside the plate with at least 1 mm of wall
        if self.hole_dx / 2 + self.hole_d / 2 + 1 > self.length / 2:
            raise ValueError("hole_dx puts holes through the X edge")
        if self.hole_dy / 2 + self.hole_d / 2 + 1 > self.width / 2:
            raise ValueError("hole_dy puts holes through the Y edge")
        if not 0 <= self.corner_r < min(self.length, self.width) / 2:
            raise ValueError("corner_r out of range")


def main(p: Params = Params()) -> Part:
    """Order: sketch -> 3D body -> holes/cuts -> fillets LAST."""
    with BuildPart() as part:
        with BuildSketch():
            Rectangle(p.length, p.width)
        extrude(amount=p.thickness)                      # Z 0..thickness
        with Locations(part.faces().sort_by(Axis.Z)[-1]):  # sketch on the top face
            with GridLocations(p.hole_dx, p.hole_dy, 2, 2):
                Hole(radius=p.hole_d / 2)                 # through all
        if p.corner_r > 0:
            # select from the FINAL solid, after the last boolean
            fillet(part.edges().filter_by(Axis.Z).sort_by(lambda e: e.center().X ** 2 + e.center().Y ** 2)[-4:],
                   radius=p.corner_r)
    return part.part


# Hand-worked expectations for the DEFAULT Params (keep in sync with DESIGN_SPEC).
_P = Params()
EXPECTED = {
    "volume": _P.length * _P.width * _P.thickness
    - 4 * math.pi * (_P.hole_d / 2) ** 2 * _P.thickness
    - 4 * (_P.corner_r ** 2 - math.pi * _P.corner_r ** 2 / 4) * _P.thickness,
    "bbox_size": (_P.length, _P.width, _P.thickness),
    "solids": 1,
    "holes": [(sx * _P.hole_dx / 2, sy * _P.hole_dy / 2) for sx in (-1, 1) for sy in (-1, 1)],
}
VOL_TOL = 0.005   # relative
LEN_TOL = 0.01    # mm


def _check(shape) -> list[str]:
    """Return a list of failures (empty = all checks passed)."""
    fails = []
    bb = shape.bounding_box()
    vol = shape.volume
    print(f"is_valid={shape.is_valid} solids={len(shape.solids())} volume={vol:.3f} mm^3")
    print(f"bbox min=({bb.min.X:.3f},{bb.min.Y:.3f},{bb.min.Z:.3f}) size=({bb.size.X:.3f},{bb.size.Y:.3f},{bb.size.Z:.3f})")
    if not shape.is_valid:
        fails.append("shape is not valid")
    if len(shape.solids()) != EXPECTED["solids"]:
        fails.append(f"solids {len(shape.solids())} != {EXPECTED['solids']}")
    if abs(vol - EXPECTED["volume"]) > VOL_TOL * EXPECTED["volume"]:
        fails.append(f"volume {vol:.3f} != expected {EXPECTED['volume']:.3f}")
    for got, want, ax in zip((bb.size.X, bb.size.Y, bb.size.Z), EXPECTED["bbox_size"], "XYZ"):
        if abs(got - want) > LEN_TOL:
            fails.append(f"bbox {ax} {got:.3f} != {want:.3f}")
    # hole positions from the cylindrical faces (not from the volume)
    sys.path.insert(0, str(_repo_root() / "build123d" / "tools"))
    from measure import cylinders
    holes = [c for c in cylinders(shape) if c["kind"] == "hole"]
    got_xy = sorted((round(c["axis_origin"][0], 3), round(c["axis_origin"][1], 3)) for c in holes)
    want_xy = sorted((round(x, 3), round(y, 3)) for x, y in EXPECTED["holes"])
    print(f"holes at {got_xy}")
    if got_xy != want_xy:
        fails.append(f"holes {got_xy} != {want_xy}")
    return fails


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "build123d" / "tools" / "measure.py").exists():
            return parent
    raise SystemExit("cannot find the repo root (build123d/tools/measure.py)")


if __name__ == "__main__":
    from build123d import export_step, export_stl

    shape = main(Params())
    failures = _check(shape)
    here = Path(__file__).resolve().parent
    task = here.parent if here.name == "cad" else here   # projects/<task>/[cad/]model.py
    out = task / "out"
    out.mkdir(exist_ok=True)
    stem = Path(__file__).stem
    export_step(shape, str(out / f"{stem}.step"))
    export_stl(shape, str(out / f"{stem}.stl"), tolerance=0.01, angular_tolerance=0.1)
    print(f"exported {out / (stem + '.step')} and .stl")
    if failures:
        print("CHECK FAILED:\n  " + "\n  ".join(failures))
        sys.exit(1)
    print("CHECK PASSED")
