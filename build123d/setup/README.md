# build123d setup (this PC)

| Item | Value |
|---|---|
| Python | `C:/Users/marya/AppData/Local/Programs/Python/Python313/python.exe` (3.13) |
| build123d | 0.13.0 (installed in that Python) |
| uv | available (for throw-away venvs: `uv venv`, `uv run --with ...`) |
| bd_warehouse | **not installed** (standard parts; install only with the user's OK) |
| ocp_vscode / ocp_viewer | **not installed** (optional viewer, see `viewer.md`) |
| build123d MCP | **not installed** (optional, see `mcp.md`) |

One-line check:

```
C:/Users/marya/AppData/Local/Programs/Python/Python313/python.exe -c "import build123d; print(build123d.__version__)"
```

Expected output: `0.13.0`. If it differs, the skills' version notes (sheet metal,
`Select.NEW`, signatures) may no longer hold: rerun the examples
(`python -I build123d/tools/run_examples.py .claude/skills/build123d-modeling/examples`)
and fix what fails.

Check optional packages without installing anything:

```
C:/Users/marya/AppData/Local/Programs/Python/Python313/python.exe -m pip show bd_warehouse ocp_vscode
```

No MCP server and no viewer are needed: agents write a `model.py`, run it with the
python above, and verify by measuring (`build123d/tools/measure.py`). Do not install
CadQuery or other OCP-based packages into this Python (they can overwrite the shared
`OCP` package, see `docs/known-traps.md`); use `uv venv` in the scratch folder for
experiments.

Files here:
- `viewer.md` - optional OCP CAD Viewer (VS Code extension or standalone).
- `mcp.md` - optional build123d MCP servers (recommended: pzfreo/build123d-mcp).
