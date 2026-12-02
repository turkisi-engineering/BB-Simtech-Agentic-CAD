---
name: build123d-checking
description: Verify and repair build123d 0.13.0 geometry by measuring it, never by trusting that the script ran. Use after building or changing any build123d part or assembly, and when asked to verify, QA, review, measure or compare - is_valid, solid count, volume vs hand calculation, bounding box, hole positions from cylinder faces, cut-removed-material check, interference via intersect volume, parameter sweeps, STEP round trip, IoU/diff against a reference STEP (model_diff.py), the Too Tall Toby eval set, and the repair ladder for invalid or imported shapes (ShapeFix, defeaturing, sewing). Gives numbers for an APPROVED/REVISE verdict.
---

# build123d checking (0.13.0)

A script that exits 0 proves nothing about the shape. Every claim about a part
("the holes are at +-14", "it is one solid", "the cut went through") needs a
measured number next to it. Sources: our own text, the repair ladder adapted from
pzfreo/build123d-mcp `b123d-repair` (Apache-2.0; its MCP tool calls rewritten as
plain python), and text-to-cad's `inspection-and-validation.md` (MIT, copied to
`references/`). Licenses: `build123d/LICENSES/SOURCE.md`.

Tools (repo root, local python):

```
python -I build123d/tools/measure.py  projects/<task>/model.py [--param k=v]   # JSON facts
python -I build123d/tools/measure.py  part.step
python -I build123d/tools/interfere.py a.step b.step --min-gap 0.4               # clashes
python -I build123d/tools/export.py   projects/<task>/model.py --out projects/<task>/out
python -I .claude/skills/build123d-checking/scripts/model_diff.py ref.step new.step --json --no-export
```

## 1. The checks, in order

| # | Check | How | Fails when |
|---|---|---|---|
| 1 | Valid | `shape.is_valid` | False (but True does not prove correctness) |
| 2 | Topology | `len(shape.solids())`, `len(shape.shells())` | solids != intended (usually 1); extra shells = sealed cavity |
| 3 | Not empty | `shape.solids()` non-empty, `volume > 0` | a cut removed everything (booleans do not raise) |
| 4 | Volume | vs the hand-worked DESIGN_SPEC number | off by more than the stated tolerance (0.5 % default) |
| 5 | Bounding box | `bounding_box().min/.max/.size` | any axis off by more than 0.01 mm (or the spec tolerance) |
| 6 | Feature positions | cylinder faces: `measure.py` `cylinders[]` gives axis origin, direction, diameter, `hole`/`boss` | a hole missing, moved, wrong size, or a boss reported where a hole should be |
| 7 | Each boolean did something | volume before/after every cut and join | a cut that leaves the volume unchanged missed; a join that adds a solid did not touch |
| 8 | Interference (assemblies) | `interfere.py` / `a.intersect(b)` volume and `a.distance_to(b)` | overlap > 1e-3 mm^3, or gap < required clearance |
| 9 | Parameters | sweep `Params` over the allowed range (`measure.py --param`) | any allowed value fails to build or fails checks 1-6 |
| 10 | Export | STEP written, re-imported, same volume (`export.py` does it) | round-trip volume differs |

Positions of holes and bosses come from the cylinder faces, **not** from the
volume or the centre of mass (a symmetric part hides a mirrored hole). Shell count:
one outer shell plus one per sealed internal cavity.

Worked, runnable version of all ten: `examples/verify_loop.py`.

## 2. Cut and join helpers (use them in model code)

```python
def cut_checked(body, tool, label):
    before = body.volume
    out = body - tool
    if not out.solids():
        raise RuntimeError(f"{label}: cut removed everything")
    if out.volume >= before - 1e-9:
        raise RuntimeError(f"{label}: cut removed nothing (tool missed)")
    if len(out.solids()) != 1:
        raise RuntimeError(f"{label}: cut split the body into {len(out.solids())} solids")
    return out
```

A join must not lose volume (`(a + b).volume >= max(a.volume, b.volume)`) and must
leave one solid when the parts are meant to merge. A shallow cut can lower the
volume and still leave a membrane: for a through hole, check that the cylinder face
spans the full thickness (its `area` = pi * d * t) or cut a section.

## 3. Interference and clearance

- Intersect **solid by solid** (`for sa in a.solids(): for sb in b.solids(): sa.intersect(sb)`);
  intersecting moved nested Compounds can miss (text-to-cad note).
- `intersect` can return `None` (nothing shared) - treat as 0.0 only after checking
  that it did not raise. A boolean that raises means **cannot verify**, never PASS.
- `a.distance_to(b)` gives the minimum gap (0 when touching or overlapping).
- Keep `tol` for touching faces tiny (1e-3 mm^3); never raise it to hide a clash.
- All parts in one frame, in mm, before checking. `build123d/tools/interfere.py` does
  all of this and returns `pass` plus per-pair numbers.

## 4. Compare with a reference

`scripts/model_diff.py` (rawwerks/VibeCAD, MIT, verbatim): IoU, Dice, precision/recall,
missing (A-B) and extra (B-A) volume, centre offset, bbox ratios, face/edge counts.
Run with `--json --no-export` in pipelines; without `--no-export` it writes GLB files
to `-o DIR`. On a Windows console add `-X utf8` (`python -I -X utf8 model_diff.py ...`; `-I` ignores `PYTHONIOENCODING`), since it prints box-drawing
characters. IoU > 0.99 and |missing|, |extra| near zero is a match; a lower IoU says
*where* to look (missing vs extra).

## 5. Eval set: Too Tall Toby puzzles

`examples/ttt/*.py` (gumyr/build123d v0.13.0 docs, Apache-2.0, verbatim): 13 parts,
each ending with an assert on the known target mass. Run them all:

```
python -I build123d/tools/run_examples.py .claude/skills/build123d-checking/examples/ttt
```

| File | Target mass | Density (g/mm^3) | Target volume (mm^3) | Tol (g) |
|---|---|---|---|---|
| ttt-ppp0101.py | 797.15 g | 0.0078 | 102 199 | 1 |
| ttt-ppp0102.py | 43.09 g | 0.00102 | 42 245 | 1 |
| ttt-ppp0103.py | 96.13 g | 0.0027 | 35 604 | 1 |
| ttt-ppp0104.py | 310 g | 0.0078 | 39 744 | 1 |
| ttt-ppp0105.py | 57.08 g | 0.00102 | 55 961 | 1 |
| ttt-ppp0106.py | 328.02 g | 0.0078 | 42 054 | 1 |
| ttt-ppp0107.py | 372.99 g | 0.0027 | 138 144 | 1 |
| ttt-ppp0108.py | 3387.06 g | 0.0078 | 434 238 | 1 |
| ttt-ppp0109.py | 307.23 g | 0.0027 | 113 789 | 1 |
| ttt-ppp0110.py | 211.30 g | 0.00102 | 207 157 | 1 |
| ttt-23-02-02-sm_hanger.py | 1028 g | 0.0078 | 131 795 | 10 |
| ttt-23-t-24-curved_support.py | 1294 g | 0.0078 | 165 897 | 3 |
| ttt-24-SPO-06-Buffer_Stand.py | 3.923 lb (1779.4 g) | 0.0078 | 228 134 | 0.02 lb |

Use them to test an agent: give it the puzzle drawing (link in
`build123d/docs/upstream-links.md`), let it model from scratch, then compare its
volume with the target and its shape with the reference script's output
(`model_diff.py`). The files import `ocp_vscode`; `run_examples.py` stubs it.

## 6. Repair ladder (invalid shape, usually an imported STEP)

Diagnose first: if the shape was valid before your last operation, the defect is
self-made - undo that step and rebuild it differently (overlap instead of touching,
nudge a tangency 0.3 mm, cut instead of add). Surgery is for imports. After **every**
rung: `is_valid`, solid count, volume and bbox vs before (the change must be on the
scale of the defect, never of a feature), then export STEP, re-import, re-check -
an in-memory heal can fail after the round trip.

Find the bad faces with one analyzer over the whole solid:

```python
from OCP.BRepCheck import BRepCheck_Analyzer
an = BRepCheck_Analyzer(part.wrapped)
bad = [(i, f.geom_type, f.area, f.center()) for i, f in enumerate(part.faces())
       if not an.IsValid(f.wrapped) or abs(f.area) < 1e-6]
```

Wrap raw OCCT results back into one solid with `as_solid()` from
`scripts/repair_helpers.py` (refuses several solids or mixed content instead of
silently picking one). The same file has `bad_faces()`, `shapefix()`,
`drop_face_and_sew()` and `compare(before, after)`; its self-test runs with
`python -I .claude/skills/build123d-checking/scripts/repair_helpers.py`.

| Rung | Tool (OCP) | Use when | Watch for |
|---|---|---|---|
| 1 | `ShapeFix_Shape(shape.wrapped).Perform()` | reversed faces, zero-area slivers | whole-shape fix: reject if anything beyond the defect moved |
| 2 | clean fuse (`BRepAlgoAPI_Fuse` with a small buried solid) | BRepCheck-invalid import | booleans can silently DROP an invalid solid - volume check |
| 3 | `BRepAlgoAPI_Defeaturing` (`AddFaceToRemove`) | one discrete bad face, healthy neighbours | can fill a bore (+14 % volume seen); kill it if it hangs |
| 4a | rebuild the face from its own wires (`BRepBuilderAPI_MakeFace`, outer then inner wires) + `BRepTools_ReShape` | planar sliver | check `IsDone()` before `.Add()` (segfaults otherwise); keep inner wires or the hole vanishes |
| 4b | `BRepFill_Filling` over the face's edges, then re-sew at 0.005-0.05 mm | non-planar face, intact wire | |
| 4c | drop the face + `BRepBuilderAPI_Sewing(tol > sliver width)` | broken wire, narrow sliver | wide slivers go non-manifold - use 4b |
| 5 | cut the sliver region out with a thin box | intrinsic sliver | changes geometry by the sliver volume (last resort) |

Full recipes with code: pzfreo/build123d-mcp `b123d-repair/SKILL.md` (link in
`build123d/docs/upstream-links.md`). Its `validate()/export()/locate_gate_defects()`
calls are MCP tools we do not run; the equivalents here are `measure.py`
(validity, counts, volume, bbox) plus a STEP export and re-import.

Prevent rather than repair:
- Coincident faces do not fuse reliably: bury added features 1-2 mm.
- Prefer removal over addition when both give the same shape.
- Tangencies leave open edges: nudge 0.3 mm or extend coaxially.
- Patterned features must interpenetrate the base, or they become loose solids.

## 7. Report format

Report numbers, expected vs measured, and a verdict per check:

```
volume   9086.0 expected 9086.0 (+-0.5 %)  PASS
bbox     40.000 x 30.000 x 8.000 expected 40 x 30 x 8   PASS
holes    4 x d4.4 at (+-14, +-9)                         PASS
solids   1                                               PASS
```

Never write "the part is correct" without these lines (see the evidence policy in
`.claude/agents/build123d-reviewer.md`).
