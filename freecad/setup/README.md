# setup - running FreeCAD for agents

Agents drive FreeCAD **headless** with Python scripts: no MCP server is installed (an optional
one for GUI sessions is described in `mcp.md`).

## This PC

| Item | Path / value (checked 2026-12-01) |
|---|---|
| FreeCAD | 1.1.4 (`['1', '1', '4', '20260928 (Git shallow)', ...]`) |
| Console app | `C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecadcmd.exe` |
| Bundled Python | `C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/python.exe` (3.11.14, conda-forge build; `import FreeCAD` works) |
| GUI app | `C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecad.exe` |
| User data | `C:/Users/marya/AppData/Roaming/FreeCAD/v1-1/` |
| System Python | `python` = 3.13: **cannot** import FreeCAD |

On another machine (VPS, cloud) find the paths again and update this table; a Linux
install usually provides `freecadcmd` (or `FreeCADCmd`) on PATH.

## Version check

```bash
FC="C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin"
"$FC/freecadcmd.exe" -c "import FreeCAD; print(FreeCAD.Version())" < /dev/null
"$FC/python.exe" -c "import FreeCAD, Part; print(FreeCAD.Version()[:3], Part.makeBox(1,2,3).Volume)"
```

Expected: `['1', '1', '4', ...]` and `['1', '1', '4'] 6.0`.

## Running a script and passing arguments

```bash
"$FC/freecadcmd.exe" projects/03_x/cad/model.py projects/03_x/out key=value < /dev/null
"$FC/python.exe"     projects/03_x/cad/model.py projects/03_x/out --key value
```

- freecadcmd: `sys.argv = [freecadcmd.exe, model.py, projects/03_x/out, key=value]`.
  Options that start with `--` are taken by freecadcmd itself (`unrecognised option`), so use
  plain words or `key=value`. python.exe: `sys.argv = [model.py, ...]`, anything goes.
- Find your arguments by looking up the script name in `sys.argv` (`script_args()` in
  `freecad/templates/model.py` and `freecad/tools/fclib.py`).
- An environment variable also works for both: `OUT_DIR=... "$FC/freecadcmd.exe" model.py`
  with `os.environ.get("OUT_DIR")`.
- Always redirect stdin (`< /dev/null`): freecadcmd can wait for console input.
- freecadcmd exits 0 even when the script raises; the template and the tools catch every
  exception and exit 1 (see `freecad/docs/known-traps.md`). Check the exit code **and** the
  JSON block the script prints.

## Smoke test (run after an install or upgrade)

```bash
"$FC/freecadcmd.exe" freecad/templates/model.py "$TEMP/fc_smoke" < /dev/null; echo "exit=$?"
"$FC/freecadcmd.exe" freecad/tools/measure.py "$TEMP/fc_smoke/plate.FCStd" recompute < /dev/null; echo "exit=$?"
```

Both must print `exit=0`; the template reports volume 23528.761 mm3 for the 80 x 50 x 6 plate
with a 10 mm hole.

## Optional

- `mcp.md`: an MCP server for an open FreeCAD GUI (not installed).
- Heavy batches can go to the team VPS (see the `contabo-vps` skill if it is installed).
