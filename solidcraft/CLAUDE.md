# SolidCraft — agent guide

SolidCraft is a parametric CAD app. Agents drive it through its **MCP server**
(`solidcraft-cli mcp` / `uvx solidcraft mcp`): every tool runs the same engine commands as
the toolbar, and never opens a dialog. Units are mm and degrees; Z is up.

## Which skill to load

| Task | Skill (`.claude/skills/`) |
|---|---|
| Build a new part (plate, bracket, enclosure, flange…) | `solidcraft-modeling` |
| Change, fix or extend an existing design (`.sc` file or open design) | `solidcraft-editing` |
| Always alongside the two above: parameter ranges, STEP comparison, regression tests, porting from build123d/CadQuery/OpenSCAD | `solidcraft-checking` |
| Sheet metal: flanges, hems, folds, unfold, flat pattern, DXF, bend table | `solidcraft-sheetmetal` |
| Assemblies and mechanisms: components, joints, motion links, contact sets, motion studies | `solidcraft-mechanisms` |
| Something went wrong (crash, failed command, wrong shape): minimal repro + bug report | `solidcraft-reporting` |
| Writing a SolidCraft command plugin (not needed for normal modelling) | `solidcraft-plugins` |

`solidcraft-editing`, `-checking` and `-reporting` use `solidcraft-modeling/reference.md`,
so keep `solidcraft-modeling` loaded with them. If the files are not available, the MCP
server's `skill_reference` tool returns the same modelling documents.

## Method (from the skills — read them for details)

1. **Look first:** `inspect_design` to see what is already there.
2. **Plan as numbers:** parameters, expected volume and bounding box after each stage, the
   world point for every edge/face pick.
3. **Build in a few `batch` calls,** every feature named, positions as expressions of
   parameters, every sketch at dof 0.
4. **Verify every stage with `measure`** against your own numbers. `ok: true` proves nothing:
   a cut that leaves the volume unchanged missed. Hole/boss positions come from
   `body_topology`.
5. **Check parametrics:** change parameters (one rebuild), measure, set them back.
6. **Fix, don't rebuild:** `timeline.edit` / `parameters.change`, checkpoints to go back.

## Setup and reference

- Connecting the MCP server (Claude Code, modes, allowed folders): `setup/README.md`, full
  reference in `setup/mcp.md`.
- Skill index with version notes: `docs/skills-index.md`.
- Press-in sheet metal hardware sizes: `docs/hardware-catalogue.md`.
- Further upstream reading (links only): `docs/upstream-links.md`.

## Rules

- Save designs and exports in `projects/<task>/` (the MCP server only writes inside allowed
  folders; see `setup/mcp.md`, "allow-path").
- Version notes: modelling skills need SolidCraft 0.8+, `solidcraft-mechanisms` main after
  0.11.1, `solidcraft-reporting` 0.18+, `solidcraft-sheetmetal` a build with edge-flange
  `segments`.
- Third-party files: see `LICENSES/SOURCE.md` before editing copied skills.
