# FreeCAD 1.1 scripting cheat sheet (headless)

Our own condensed notes. Facts checked on FreeCAD 1.1.4 on this PC (2026-12-01) unless
marked *(wiki, verify on 1.1)*. Units: mm, degrees (except Sketcher `Angle` values: radians).

## Run

```text
FC="C:/Users/marya/AppData/Local/Programs/FreeCAD 1.1/bin"
"$FC/freecadcmd.exe" script.py arg1 key=value < /dev/null     # argv = [exe, script.py, arg1, key=value]
"$FC/python.exe" script.py --flag arg                           # argv = [script.py, --flag, arg]
"$FC/freecadcmd.exe" -c "import FreeCAD; print(FreeCAD.Version())" < /dev/null
```

Script body in `try/except Exception: traceback.print_exc(); sys.exit(1)`; no `__main__`
guard under freecadcmd; `sys.stdout.flush()` before every `sys.exit()` or redirected output is
lost (see `known-traps.md`).

## Documents and objects

| Task | Code |
|---|---|
| new / open / save | `doc = App.newDocument("n")`, `App.openDocument(path)`, `doc.saveAs(path)`, `doc.save()` |
| add object | `doc.addObject("Part::Box", "Name")`; in a Body: `body.newObject("PartDesign::Pad", "Pad")` |
| find | `doc.getObject("Name")`, `doc.getObjectsByLabel("Label")`, `doc.Objects` |
| recompute | `doc.recompute()` (nothing updates before this) |
| health | `obj.State` (`Invalid`, `Touched`, `Error`), `obj.getStatusString()`, `obj.isValid()` |
| dependencies | `obj.InList` (users), `obj.OutList` (inputs) |
| remove | `doc.removeObject("Name")` |
| expressions | `obj.setExpression("Length", "Params.length")`, `obj.setExpression(".AttachmentOffset.Base.z", "Params.t")` |
| spreadsheet | `s = doc.addObject("Spreadsheet::Sheet", "Params")`, `s.set("B1", "80 mm")`, `s.setAlias("B1", "length")` |

## Part primitives (document objects)

| Type | Properties | Origin |
|---|---|---|
| `Part::Box` | Length, Width, Height | corner, extends +X +Y +Z |
| `Part::Cylinder` | Radius, Height, Angle | base centre, along +Z |
| `Part::Cone` | Radius1, Radius2, Height | base centre |
| `Part::Sphere` | Radius | centre |
| `Part::Torus` | Radius1 (major), Radius2 (minor) | centre |
| `Part::Prism` | Polygon, Circumradius, Height | centre |
| `Part::Cut` / `Fuse` / `Common` | Base, Tool | result is a Compound with the solid(s) |
| `Part::MultiFuse` | Shapes = [...] | |
| `Part::Feature` | Shape = any Part.Shape | |

## Shape-level API

| Task | Code |
|---|---|
| solids | `Part.makeBox(l,w,h,pnt,dir)`, `Part.makeCylinder(r,h,pnt,dir,angle)`, `Part.makeCone(r1,r2,h,pnt,dir)`, `Part.makeSphere(r)`, `Part.makeTorus(R,r)` |
| wires and faces | `Part.makePolygon([V...])` (repeat the first point to close), `Part.LineSegment(a,b).toShape()`, `Part.Circle(c, n, r)`, `Part.Arc(p1,p2,p3)`, `Part.Wire(edges)`, `Part.Face(wire)` |
| sweep-type | `face.extrude(V(0,0,h))`, `face.revolve(c, axis, deg)`, `Part.makeLoft([w1,w2], True)`, `path.makePipeShell([profile], True, True)`, `Part.makeHelix(pitch, h, r)` |
| booleans | `a.cut(b)`, `a.fuse(b)`, `a.common(b)`, `s.removeSplitter()` |
| edges | `s.makeFillet(r, edges)`, `s.makeChamfer(d, edges)` |
| move | `s.translate(V)`, `s.rotate(c, axis, deg)`, `s.Placement = App.Placement(...)`, `s.copy()` |
| query | `s.isNull()`, `s.isValid()`, `s.Solids`, `s.Faces`, `s.Edges`, `s.Volume`, `s.Area`, `s.BoundBox`, `s.CenterOfMass` (solid), `a.distToShape(b)[0]` |
| surfaces | `isinstance(f.Surface, Part.Cylinder)`: `.Radius`, `.Center`, `.Axis`; `Part.Cone`: `.Apex`, `.SemiAngle`; `Part.Plane`: `f.normalAt(u,v)` |
| file I/O | `s.exportStep(p)`, `Part.read(p)` (STEP/BREP/IGES), `Part.export([objs], p)`, `MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.17, Relative=False).write("x.stl")` |

## Placement

```text
App.Placement(App.Vector(x, y, z), App.Rotation(App.Vector(ax, ay, az), deg))
App.Rotation(yaw, pitch, roll)              # degrees, about Z, Y, X
p.multiply(q), p.inverse(), p.multVec(v)
obj.getGlobalPlacement()                    # includes parent App::Part placements
```

Cylinder along X: `App.Rotation(App.Vector(0,1,0), 90)`; along Y: `App.Rotation(App.Vector(1,0,0), -90)`.
More in `wiki/Placement.md` *(wiki, verify on 1.1)*.

## PartDesign and Sketcher

| Task | Code |
|---|---|
| body and planes | `body = doc.addObject("PartDesign::Body","Body")`; planes by `f.Role` in `body.Origin.OriginFeatures` (X_Axis, Y_Axis, Z_Axis, XY_Plane, XZ_Plane, YZ_Plane, Origin) |
| sketch | `sk = body.newObject("Sketcher::SketchObject","S")`, `sk.AttachmentSupport = [(plane, "")]`, `sk.MapMode = "FlatFace"`, `sk.AttachmentOffset = App.Placement(...)` |
| geometry | `sk.addGeometry(Part.LineSegment(a,b), False)`, `Part.Circle(c, V(0,0,1), r)`, `Part.ArcOfCircle(Part.Circle(c,n,r), a0_rad, a1_rad)` |
| constraints | `Sketcher.Constraint("Coincident", g1,p1, g2,p2)`, `("Horizontal", g)`, `("Vertical", g)`, `("PointOnObject", g,p, line)`, `("DistanceX", g1,p1, g2,p2, v)`, `("DistanceY", ...)`, `("Distance", g, v)`, `("Radius", g, r)`, `("Diameter", g, d)`, `("Angle", g1, g2, rad)`, `("Symmetric", g1,p1, g2,p2, g3[,p3])`, `("Equal", g1, g2)`, `("Parallel", g1, g2)`, `("Perpendicular", g1, g2)`, `("Tangent", g1, g2)` |
| ids | GeoId -1 = H_Axis / root point `(-1,1)`, -2 = V_Axis; PosId 1 start, 2 end, 3 centre |
| names / values | `i = sk.addConstraint(...)`, `sk.renameConstraint(i, "w")`, `sk.setDatum(i, App.Units.Quantity("30 deg"))`, `sk.setExpression("Constraints.w", "Params.w")` |
| solver | `sk.DoF`, `sk.FullyConstrained`, `sk.ConflictingConstraints`, `sk.RedundantConstraints`, `sk.MalformedConstraints`; `sk.solve()` returns a status |
| features | `Pad`, `Pocket` (`Type`: Length/UpToLast (Pad)/ThroughAll (Pocket)/UpToFirst/UpToFace/UpToShape; `SideType`: One side/Two sides (+`Length2`)/Symmetric; 1.1 hides the old `TwoLengths` type), `Revolution`/`Groove` (`ReferenceAxis=(sketch,["V_Axis"])`, `Angle`), `Hole`, `Fillet`/`Chamfer` (`Base=(feat,["EdgeN"])`), `PolarPattern`/`LinearPattern`/`Mirrored` (`Originals`, axis/plane, then `body.Tip = pattern`), `AdditiveBox`/`AdditiveCylinder`/`SubtractiveCylinder` |
| hole | `ThreadType="ISOMetricProfile"`, `ThreadSize="M6x1.0"`, `Threaded`, `ModelThread`, `HoleCutType="ISO 4762"` (set after ThreadType/ThreadSize: screw cut types are not in the list before), `DepthType="ThroughAll"`/`"Dimension"`, `Depth`, `DrillPoint="Flat"` |

## Measurement one-liners

```text
s = body.Shape; (s.isValid(), len(s.Solids), s.Volume, s.BoundBox)
[(2*f.Surface.Radius, f.Surface.Center) for f in s.Faces if isinstance(f.Surface, Part.Cylinder)]
a.Shape.common(b.Shape).Volume               # overlap
a.Shape.distToShape(b.Shape)[0]               # gap
```

Full tools: `freecad/tools/measure.py`, `lint.py`, `interfere.py`, `export.py`.
