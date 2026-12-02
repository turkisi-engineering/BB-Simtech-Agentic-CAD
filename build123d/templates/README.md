# templates - starter files for a new build123d task

| File | Use |
|---|---|
| `main.py` | copy to `projects/<NN>_<name>/model.py` (or `cad/model.py`). Frozen `Params` dataclass with range checks, `main(p) -> Part` with no side effects, a DESIGN_SPEC block for the hand-worked expected volume/bbox/features, and a `__main__` block that builds, checks against EXPECTED (validity, solids, volume, bbox, hole positions from cylinder faces) and exports STEP + STL to `projects/<NN>_<name>/out/`. |

The template as shipped is a working 40 x 30 x 8 plate with four holes and corner
fillets; it passes its own checks on build123d 0.13.0 (9085.96 mm^3). Replace the
geometry, the Params and the DESIGN_SPEC numbers, keep the structure.
