# data/ - size tables

Copied verbatim (unchanged bytes) from
`build123d/bd_warehouse@00d0dc3fcce16134ac84952e781ff097996c8827:src/bd_warehouse/data/`
under the Apache License 2.0 (text: `freecad/LICENSES/LICENSE-Apache-2.0`).

| File | Columns | Units |
|---|---|---|
| `clearance_hole_sizes.csv` | Size, Close, Normal, Loose | metric rows (M1..M150) in mm; imperial rows (#0..4) give drill letters/numbers/fractions or inches |
| `tap_hole_sizes.csv` | Size, Soft, Hard | metric rows (`M6-1` = size-pitch) in mm; imperial rows give drill numbers/letters/fractions |
| `drill_sizes.csv` | Size, Diameter | letter and number drills, diameter in inches |

CSV files cannot carry a header comment, so the attribution lives here and in
`freecad/LICENSES/SOURCE.md`. These tables are meant to move to `shared/standards/` so
FreeCAD, build123d and SolidCraft share one copy (that folder is outside this writer's scope).
