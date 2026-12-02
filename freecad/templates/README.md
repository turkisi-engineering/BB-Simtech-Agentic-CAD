# templates - starter files for a FreeCAD task

| File | What |
|---|---|
| `model.py` | headless FreeCAD 1.1 script: PARAMS dict -> Spreadsheet -> PartDesign Body -> DoF-0 sketch on XY_Plane -> Pad -> hole sketch -> Pocket through all; named constraints driven by spreadsheet aliases; checks (states, DoF, validity, solids, volume, bbox, hole position) printed as JSON; saves `.FCStd`, STEP (shape-level) and STL |

Use: copy to `projects/<NN>_<name>/cad/model.py`, edit `PARAMS`, `build()` and `expected()`, run

```bash
"C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecadcmd.exe" cad/model.py out < /dev/null
```

Exit codes: 0 all checks passed (files written), 2 a check failed (no files written), 1 script
error (traceback printed). Tested on FreeCAD 1.1.4 with freecadcmd and with the bundled
python.exe: exit 0, volume 23528.761 mm3 = hand value.
