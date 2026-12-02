# build123d — agent guide

Code-first Python CAD library on the OpenCascade (OCCT) kernel. Agents write a
Python model, run it with the local python, and verify it by measuring. Version on
this PC: **build123d 0.13.0**. Everything below was checked against that version.

## When to use build123d

- Parametric parts that must regenerate from a few numbers (plates, brackets,
  housings, adapters, turned parts, enclosures) and families of variants.
- Work that should live in git as reviewable code, run headless (here, on a VPS, in
  the cloud) and be checked automatically.
- Batch geometry: patterns, many holes, generated variants, parameter sweeps.
- STEP/STL/3MF deliverables and simple 2D drawings/DXF from the same source.

Prefer another tool when: the task asks for SolidCraft or FreeCAD explicitly;
sheet-metal unfolding is needed (the sheet-metal builder is **not** in 0.13.0);
heavy freeform surfacing or a drawing set with full GD&T is the deliverable.

## Setup

See `setup/README.md`. Short version:

```
PY=C:/Users/marya/AppData/Local/Programs/Python/Python313/python.exe
$PY -c "import build123d; print(build123d.__version__)"      # 0.13.0
```

No MCP and no viewer are needed. Not installed (ask the user before installing):
bd_warehouse (standard parts), ocp_vscode/ocp_viewer (`setup/viewer.md`), a build123d
MCP (`setup/mcp.md`). `uv` is available for throw-away venvs.

## Skills

| Skill | Load when |
|---|---|
| `.claude/skills/build123d-modeling/` | always, for writing or changing a model (Params/main contract, builder vs algebra, placement, feature order, joints) |
| `.claude/skills/build123d-selection/` | picking faces/edges for fillets, chamfers, holes, sketches on faces |
| `.claude/skills/build123d-checking/` | after every build/change; verification, interference, reference diff, repair of invalid shapes, TTT eval set |
| `.claude/skills/build123d-standard-parts/` | screws, nuts, inserts, threads, gears, bearings, pipes, flanges (bd_warehouse) |
| `.claude/skills/build123d-drawing-export/` | STEP/STL/3MF/DXF/SVG deliverables, 2D views, importing CAD files |

Shared `cad-*` skills (when present) and the user-level skills `cad-qa-gate`,
`cad-section`, `interference-check`, `printability-check` and `stl2step-build123d`
(scan -> STEP) also apply.

## Agents

| Agent | Role |
|---|---|
| `.claude/agents/build123d-designer.md` | spec -> `projects/<task>/model.py` -> run -> measure -> fix (max 3 rounds) -> export -> report |
| `.claude/agents/build123d-reviewer.md` | independent, measurement-only verdict APPROVED / REVISE / ESCALATE; no write access; max 3 review rounds |

## Workflow

1. Create `projects/<NN>_<name>/` and put the spec there (`spec.md`, from `shared/specs/`).
2. Copy `templates/main.py` to `projects/<NN>_<name>/model.py` (or `cad/model.py`).
3. Fill the DESIGN_SPEC block **before** writing geometry: origin, every feature's
   coordinates with the arithmetic shown, expected volume, bbox, solid count, hole
   positions.
4. Put every dimension in the frozen `Params` dataclass with range checks; write
   `main(p) -> Part` (no export/print/show inside). Order: 2D sketch -> 3D body ->
   holes/cuts -> shell -> fillets/chamfers last, edges picked from the final solid.
5. Run `$PY projects/<task>/model.py`: it prints the facts, checks them against
   EXPECTED and exports STEP + STL to `projects/<task>/out/`.
6. Measure independently: `$PY -I build123d/tools/measure.py projects/<task>/model.py`;
   sweep parameters with `--param`; assemblies through `tools/interfere.py`.
7. Export/round-trip: `$PY -I build123d/tools/export.py projects/<task>/model.py --out projects/<task>/out`.
8. Write `projects/<task>/report.md` (expected vs measured table), then hand off to
   `build123d-reviewer`.

## Verification (by measurement, never by "it ran")

| Check | Tool / call | Pass |
|---|---|---|
| valid, one solid | `measure.py` `is_valid`, `solids`, `shells` | True; as intended (usually 1 solid, 1 shell) |
| volume | `measure.py` `volume` | within 0.5 % of the hand calculation (or the spec tolerance) |
| bounding box | `measure.py` `bbox` | each axis within 0.01 mm (or spec) |
| holes / bosses | `measure.py` `cylinders` (axis origin, direction, diameter, hole/boss) | every feature at its spec position and size |
| every cut / join | volume before vs after | cut removed material, join kept one solid |
| interference | `tools/interfere.py` | overlap 0 (tol 1e-3 mm^3), gap >= spec |
| parameters | `measure.py --param` at the limits | all build and pass |
| deliverable | `tools/export.py` STEP re-import | same volume as the source |
| shape vs reference | `.claude/skills/build123d-checking/scripts/model_diff.py` | IoU, missing/extra volume |

Report the numbers, not adjectives. A check that could not be run is "not verified".

## Known traps (details: `docs/known-traps.md`)

- Primitives are centred: `Box(10, 10, 10)` spans -5..5. Use `align=(..., Align.MIN)`.
- `Plane.XZ` normal is -Y; `Pos(...) * Plane.XZ * s` is not `Pos(...) * (Plane.XZ * s)`.
- `located()` replaces the location (drops rotation); `moved()` composes.
- Booleans fail silently: a cut can remove nothing or everything (empty Compound,
  no exception), a fuse can leave 2 solids. Check volume and `solids()` after each.
- Overlap features that must merge by 1-2 mm; overshoot cut tools past both faces.
- Select fillet edges from the final solid; an old edge is skipped or rounds the old solid.
- Inside `BuildSketch` all Z = 0: do not `sort_by(Axis.Z)` there.
- `BuildSheet`/sheet metal is dev-only, not in 0.13.0. `Shape` is not exported by
  `from build123d import *` (use `build123d.topology.Shape`).
- `import_stl` gives a mesh Face, not a solid. Exporters are top-level imports.
- Upstream examples call `show()` from `ocp_vscode`/`ocp_viewer` (not installed):
  run them with `tools/run_examples.py`.

## Folder map

| Folder | Holds |
|---|---|
| `docs/` | cheat sheet (0.13.0), known traps, llms.txt index, resources, upstream links |
| `setup/` | python/version check, optional viewer and MCP notes |
| `templates/` | `main.py` model template |
| `tools/` | `measure.py`, `export.py`, `interfere.py`, `run_examples.py` |
| `LICENSES/` | license texts, Apache NOTICE list, `SOURCE.md` (every copied/adapted file) |
| `examples/` | GitHub only (not in this local checkout); skill examples live in `.claude/skills/build123d-*/examples/` |
