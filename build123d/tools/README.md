# tools - helper scripts for build123d tasks (our own code, tested on 0.13.0)

Run with the local python and `-I`:
`C:/Users/marya/AppData/Local/Programs/Python/Python313/python.exe -I build123d/tools/<tool>.py ...`

| Tool | Does | Example |
|---|---|---|
| `measure.py` | JSON facts of a STEP/BREP or a `model.py` (Params/main or `result`): is_valid, solids, shells, faces, volume, area, bbox, centre of mass, per-solid volumes, cylinder faces (axis, diameter, hole/boss). `--param k=v` overrides Params. Exit 1 if invalid. | `measure.py projects/01_x/model.py --param hole_d=5.5` |
| `export.py` | STEP (re-imported and volume-checked) / STL / 3MF / BREP / GLB with stated tolerances | `export.py projects/01_x/model.py --out projects/01_x/out --formats step,stl,3mf` |
| `interfere.py` | pairwise overlap volume and minimum gap between parts (files, or every solid of one file with `--split`); errors = cannot verify | `interfere.py a.step b.step --min-gap 0.4` |
| `run_examples.py` | runs example scripts headless in a temp folder, stubs `ocp_vscode`/`ocp_viewer`, PASS = exit 0 (so in-script asserts count), prints volume/bbox | `run_examples.py .claude/skills/build123d-checking/examples/ttt` |

Import from python: `sys.path.insert(0, "<repo>/build123d/tools")`, then
`from measure import measure, cylinders`, `from export import export_all`,
`from interfere import interference_report`.
