# tools - helper scripts for FreeCAD (our own code, tested on FreeCAD 1.1.4)

Run with `"C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin/freecadcmd.exe" <tool>.py ... < /dev/null`
or the bundled `python.exe`. Options are plain words or `key=value` (freecadcmd rejects
`--options`; python.exe accepts both forms). Each prints one JSON block between `===JSON===`
and `===END===`. Exit codes: 0 ok, 2 a check failed, 1 script error.

| Tool | Does |
|---|---|
| `measure.py <file.FCStd/.step> [object=N] [all] [recompute] [spec=s.json] [out=o.json] [no-holes]` | per result object: valid, solids, volume, area, bbox (global), centre of mass, cylinder features (hole/boss, diameter, axis, position, length); object states; sketch DoF; `recompute` compares stored vs recomputed shape; `spec` runs tolerance checks |
| `lint.py <file.FCStd> [sliver_area=0.01] [short_edge=0.001] [recompute]` | saved-file health: bad states, broken element references, lost sketch support, DoF, null/invalid shapes, Body not one solid, sliver faces, short edges |
| `interfere.py <asm.FCStd or a.step b.step ...> [objects=A,B] [max_common=0.001] [min_clearance=0]` | pairwise common volume (clash) and gap (`distToShape`) between result objects or files |
| `export.py <file.FCStd> <out_dir> [step] [stl] [object=N] [deflection=0.05] [angular=10] [name=N] [separate]` | STEP via shape-level export of global shapes (re-read: volume and bbox compared), STL via MeshPart with absolute deflection |
| `fclib.py` | shared helpers: argument parsing, result objects, global shapes (App::Part placements), cylinder features, reports |

Tests run on 2026-12-01: template plate (spec all pass; a wrong hole position fails with exit 2);
a test assembly with an overlapping pair (clash 100 mm3 found), a 2 mm gap (flagged with
`min_clearance=3`), a Body inside a moved App::Part (global z=100 measured and exported);
the PartDesign flange (`recompute` regression empty, 6 + 2 holes and both bosses listed);
a file with a broken fillet reference and an orphan sketch (lint: state, broken_reference,
lost_support, dof).
