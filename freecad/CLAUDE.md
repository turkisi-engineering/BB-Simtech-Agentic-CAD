# FreeCAD - agent guide

Open-source parametric CAD (LGPL). Agents drive it **headless** with Python scripts run by
`freecadcmd` (or FreeCAD's bundled `python.exe`) on FreeCAD 1.1.4. No MCP server is installed
(optional GUI route: `setup/mcp.md`).

## When to use FreeCAD

- The spec asks for FreeCAD, a `.FCStd` file or a FreeCAD macro.
- A parametric history is wanted that a person can open and edit in a free GUI
  (PartDesign Body, Sketcher constraints, Spreadsheet parameters).
- Standard features from FreeCAD's tables: ISO metric holes with counterbores and
  countersinks, threads (cosmetic), involute gears.
- Prefer build123d for code-first geometry with no GUI history, and SolidCraft when the task
  uses SolidCraft or its MCP tools.

## Setup

See `setup/README.md`. In short:

```bash
FC="C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin"
"$FC/freecadcmd.exe" -c "import FreeCAD; print(FreeCAD.Version())" < /dev/null   # ['1','1','4',...]
"$FC/freecadcmd.exe" script.py out_dir key=value < /dev/null
"$FC/python.exe" script.py out_dir --key value                                   # also works
```

The system `python` (3.13) cannot import FreeCAD.

## Skills

| Skill | Load when |
|---|---|
| `freecad-scripting` | always: how to run scripts, Part workbench, shape API, export, the bounded fix loop |
| `freecad-partdesign` | parametric parts: Body, Sketcher at DoF 0, Pad/Pocket/Revolution/Hole/patterns/Fillet, Spreadsheet expressions, toponaming |
| `freecad-checking` | after every build or change, and for any review: measure, spec with tolerances, lint, interference, sweep |
| `freecad-standard-features` | clearance/counterbore/countersink/tapped holes, heat-set inserts, gears; size tables in `data/` |

Shared `cad-*` skills (QA gate, sections, interference) apply as well where they fit.

## Agents

| Agent | Role |
|---|---|
| `.claude/agents/freecad-designer.md` | spec -> `projects/<task>/cad/model.py` -> run -> measure -> `.FCStd` + STEP/STL + report |
| `.claude/agents/freecad-reviewer.md` | independent measured verdict (expected vs measured vs pass/fail); never edits the model |

## Workflow

1. Read the spec; work out parameters, ranges, feature order and the expected volume, bbox
   and key positions **before** writing code.
2. Copy `templates/model.py` to `projects/<NN>_<name>/cad/model.py`; edit PARAMS, build(),
   expected().
3. Run it with freecadcmd (`< /dev/null`), check the exit code and the JSON block.
   Fix one error at a time, at most 3 attempts per step, then stop and report.
4. Measure (`tools/measure.py ... recompute spec=...`, `tools/lint.py`); fix the model, not the
   numbers.
5. Sweep the parameters through the Spreadsheet; recompute; re-check.
6. Save `.FCStd`, export STEP (shape-level, re-read) and STL into `projects/<NN>_<name>/out/`.
7. Write `report.md`; ask `freecad-reviewer` for the verdict.

## Verification by measurement

A run without an error proves nothing. Before calling a model done, all of these must hold
and be shown as expected vs measured:

- no object with `Invalid`, `Error` or `Touched` after `doc.recompute()`;
- every sketch DoF 0, no conflicting/redundant/malformed constraints;
- each result shape valid, the right solid count (a Body: 1);
- volume within tolerance of the hand calculation; bbox size **and** position;
- each hole/boss diameter, axis and position from cylindrical faces; pattern counts;
- no overlap between parts (`tools/interfere.py`) unless the spec allows it;
- the same after a parameter sweep, and after re-opening the saved file (`recompute` check);
- exported STEP re-read with the same volume and bbox.

## Tools (`tools/`, our own code, tested on 1.1.4)

`measure.py` (facts + spec checks as JSON), `lint.py` (saved-file health), `interfere.py`
(pairwise common volume and gaps), `export.py` (STEP/STL with re-read check), `fclib.py`
(shared helpers). Options are plain words / `key=value` because freecadcmd rejects `--options`.

## Known traps (details and more in `docs/known-traps.md`)

- freecadcmd exits **0** on an uncaught exception, prints no traceback and runs the script a
  second time: wrap everything in try/except and `sys.exit(1)`.
- `__name__` is not `"__main__"` under freecadcmd: no `__main__` guard.
- `--options` after the script are rejected by freecadcmd; `-c` plus a file can hang; always
  `< /dev/null`.
- No GUI: never import FreeCADGui.
- Recompute before measuring; a failed feature keeps the old shape (check `State`).
- Tool bodies overshoot the faces they cut; 1.1 booleans return Compounds (count Solids).
- Patterns/Mirrored made with `body.newObject` do not become the Tip: set `body.Tip`.
- Toponaming: dress-up edge references broke after a size change; pick by geometry, re-pick,
  sweep.
- `Import.export([one_object])` lost the object's Placement: use `shape.exportStep()`.
- Body inside an App::Part: apply `getGlobalPlacement()` for global positions.

## Folder map

| Path | Holds |
|---|---|
| `docs/` | `cheatsheet.md`, `known-traps.md`, `upstream-links.md`, `wiki/` (CC-BY-3.0 copies of FreeCAD wiki pages, pre-1.1) |
| `setup/` | paths, version check, argument passing, smoke test; `mcp.md` (optional MCP server) |
| `templates/` | `model.py` starter script |
| `tools/` | measurement, lint, interference, export helpers |
| `LICENSES/` | `SOURCE.md` (every copied/adapted file) and licence texts |
| `examples/` | on GitHub only (see `CLAUDE.local.md`); runnable examples also live in the skills' `examples/` folders |
