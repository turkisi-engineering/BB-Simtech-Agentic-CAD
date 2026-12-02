---
name: build123d-standard-parts
description: Standard mechanical parts for build123d via bd_warehouse - ISO/DIN/ASME screws, nuts, washers, heat-set inserts, threads (IsoThread, Acme, trapezoidal, bottle), involute spur/helical/rack/worm/bevel gears, deep-groove and roller bearings, pipes (Nps) and flanges, plus fastener-matched ClearanceHole, TapHole, InsertHole, ThreadedHole, PressFitHole and captive-nut holes. Use whenever a build123d design needs a bolt, screw, nut, insert, thread, gear, bearing seat, pipe or flange, so agents never hand-model fasteners or guess clearance/tap sizes. Optional - gggears for advanced gears. Check that bd_warehouse is installed first.
---

# build123d standard parts (bd_warehouse)

Never hand-model a screw, nut, thread, bearing or gear tooth, and never type a
clearance or tap-drill diameter from memory: bd_warehouse builds the part from the
standard's table and cuts the matching hole.

Our own summary of build123d/bd_warehouse@00d0dc3f `docs/fastener.rst`,
`thread.rst`, `gear.rst`, `bearing.rst`, `pipe.rst`, `flange.rst` (Apache-2.0).
Longer API notes: `references/bd-warehouse-reference.md` (rawwerks/VibeCAD, MIT).
Licenses: `build123d/LICENSES/SOURCE.md`.

## 0. Status on this PC: NOT INSTALLED

```
C:/Users/marya/AppData/Local/Programs/Python/Python313/python.exe -m pip show bd_warehouse
```

On 2026-12-01 this printed "Package(s) not found". Installing changes the user's
Python environment: **ask the user first**. Once they agree, the upstream install
line is `python -m pip install bd_warehouse` (or from git,
`git+https://github.com/gumyr/bd_warehouse`); then run
`python -c "import bd_warehouse, build123d; print(build123d.__version__)"` and build
one part from section 2 to confirm it works with build123d 0.13.0 (bd_warehouse
tracks build123d's dev branch; a version mismatch shows up as an ImportError).
Until then the code below is quoted from the upstream docs and has **not** been run
here, and no bd_warehouse example files are kept in this skill.

If bd_warehouse cannot be installed: model the fastener **hole** yourself from a
stated table (ISO 273 clearance: M3 3.2/3.4/3.6, M4 4.3/4.5/4.8, M5 5.3/5.5/5.8,
M6 6.4/6.6/7.0, M8 8.4/9.0/10.0 for close/normal/loose) with
`CounterBoreHole`/`CounterSinkHole`, name the source in a comment, and say in the
report that the screw itself was not modelled.

## 1. Fasteners

Classes and `fastener_type` strings (bd_warehouse docs):

| Class | Types |
|---|---|
| `SocketHeadCapScrew` | iso4762, asme_b18.3 |
| `CounterSunkScrew` | iso2009, iso14582, iso14581, iso10642, iso7046, din963, din965, din7991 |
| `ButtonHeadScrew` | iso7380_1 |
| `HexHeadScrew` | iso4017, din931, iso4014 |
| `PanHeadScrew` | asme_b_18.6.3, iso1580, iso14583 |
| `CheeseHeadScrew` | iso14580, iso7048, iso1207 |
| `SetScrew` | iso4026 |
| `HexNut` | iso4033, iso4035, iso4032 |
| `SquareNut` | din557 |
| `HexNutWithFlange` | din1665 |
| `DomedCapNut` | din1587 |
| `HeatSetNut` | McMaster-Carr, Hilitchi (only with `InsertHole`) |
| `PlainWasher` | iso7094, iso7093, iso7089, iso7091 |
| `ChamferedWasher` | iso7090 |

Sizes are strings with the pitch: `"M3-0.5"`, `"M6-1"`, `"#6-32"`. Lengths in mm.
`simple=True` (the default) models the thread as a plain cylinder with the right
envelope - keep it for fit checks; `simple=False` builds real threads (slow, large).
`hand="left"` for left-hand threads. Dimensions use the standard's **maximum**
values, so a clearance check against them is conservative.

The screw knows its holes (docs doctest):

```python
screw = CounterSunkScrew(fastener_type="iso7046", size="M6-1", length=10)
screw.clearance_hole_diameters   # {'Close': 6.4, 'Normal': 6.6, 'Loose': 7.0}
screw.tap_hole_diameters         # {'Soft': 5.0, 'Hard': 5.4}
```

## 2. Holes that match the fastener

Inside a `BuildPart`, at a `Locations` on the entry face (holes go along -Z of
that location):

| Hole | Use | Key arguments |
|---|---|---|
| `ClearanceHole(fastener, fit="Normal", depth=None, counter_sunk=True, captive_nut=False)` | screw passes through; counterbore / countersink for the head from the fastener | `fit`: Close / Normal / Loose; `depth=None` = through |
| `TapHole(fastener, material="Soft", depth=None)` | tap-drill hole to thread later | `material`: Soft / Hard |
| `ThreadedHole(fastener, depth=...)` | modelled internal thread | `depth` required |
| `InsertHole(fastener=HeatSetNut(...))` | heat-set insert pocket | |
| `PressFitHole(bearing, interference=0.025)` | bearing seat | |

Each hole also appends its location to `fastener.hole_locations`, so the assembly
can place copies of the screw exactly where the holes are (pillow block example,
bd_warehouse `examples/pillow_block.py`):

```python
cap_screw = SocketHeadCapScrew(size="M2-0.4", length=16)
bearing = SingleRowDeepGrooveBallBearing(size="M8-22-7")
with BuildPart() as block:
    with BuildSketch():
        RectangleRounded(50, 30, 2)
    extrude(amount=10)
    with Locations((0, 0, 10)):                       # top face
        PressFitHole(bearing=bearing, interference=0.025 * MM)
        with GridLocations(38, 18, 2, 2):
            ClearanceHole(fastener=cap_screw)
asm = Compound(children=[block.part, bearing.moved(bearing.hole_locations[0])]
               + [copy.copy(cap_screw).moved(l) for l in cap_screw.hole_locations])
```

Captive nut: `ClearanceHole(fastener=HexNut(size="M6-1", fastener_type="iso4033"), captive_nut=True)`.

## 3. Threads

`IsoThread(major_diameter, pitch, length, external=True, end_finishes=("fade", "square"))`,
plus `AcmeThread`, `MetricTrapezoidalThread`, `TrapezoidalThread`, `WhitworthThread`,
`BSPPThread`, `PlasticBottleThread` / `PlasticBottleThreadMatch`. A thread is a
separate solid added to a core cylinder; real threads are expensive, so prefer the
fastener's `simple=True` unless the thread itself is the deliverable (printable
threads, bottle necks). A helix that touches itself after one turn is invalid even
when `is_valid` says True (build123d `docs/tips.rst`).

## 4. Gears (bd_warehouse.gear)

`SpurGear(module, tooth_count, pressure_angle, thickness, ...)`, `HelicalGear`,
`RackGear`, `WormGear`/`Worm`/`WormWheel`, `BevelGear`, `MiterGear`; 2D plans
`SpurGearPlan`, `InvoluteToothProfile`. Each exposes `pitch_radius`, `base_radius`,
`addendum_radius`, `root_radius`. Meshing gears share module and pressure angle;
centre distance = `module * (n0 + n1) / 2`. Check the mesh by measuring: place both,
run `build123d/tools/interfere.py` - overlap must be 0 and the gap small.

For planetary, cycloid, bevel sets and racks with automatic meshing, gggears is an
option: `references/gggears-reference.md` (VibeCAD, MIT). Not installed either.

## 5. Bearings, pipes, flanges

- Bearings: `SingleRowDeepGrooveBallBearing`, `SingleRowCappedDeepGrooveBallBearing`,
  `SingleRowAngularContactBallBearing`, `SingleRowCylindricalRollerBearing`; size
  string `"M<bore>-<OD>-<width>"` (e.g. `"M8-22-7"` = 608). Find sizes with
  `SingleRowDeepGrooveBallBearing.sizes("SKT")` or `Bearing.select_by_size("M8-22-7")`.
  Seat with `PressFitHole`.
- Pipes: `Nps` / pipe classes per `docs/pipe.rst`; flanges with `FlangeClass` and
  `FaceType` per `docs/flange.rst`. Read the reference before use.

## 6. Verify

A standard part is still geometry to check: after placing fasteners, run the
interference check (screw vs clearance hole must be clear; screw vs tapped hole
overlaps by design when `simple=False`, so check with `simple=True`), measure the
hole diameters from cylinder faces (`build123d/tools/measure.py`) against
`screw.clearance_hole_diameters[fit]`, and list each standard part in the report
with its size string and standard (the BOM).

Upstream examples to copy once bd_warehouse is installed (and then run before
keeping them): VibeCAD `references/examples/09-14_bd_warehouse_*.py`, bd_warehouse
`examples/pillow_block.py`, `captive_nuts.py` (links in
`build123d/docs/upstream-links.md`).
