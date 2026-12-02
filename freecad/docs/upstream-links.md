# Upstream material: linked, not copied

Seen through the GitHub API on 2026-12-01 (stars and licences as GitHub reported them that
day). Read them when needed; copy only after checking the licence, and record any copy in
`freecad/LICENSES/SOURCE.md`.

## Used as sources (copied or adapted; see LICENSES/SOURCE.md)

| Repo | Licence | Stars | What we took |
|---|---|---|---|
| [BaratiLab/mechanical-engineering-skills](https://github.com/BaratiLab/mechanical-engineering-skills) | MIT | 37 | `query2cad-freecad` macro guide and star-plate examples (verbatim), the bounded fix loop (idea) |
| [yas1nsyed/CADomatic](https://github.com/yas1nsyed/CADomatic) | Apache-2.0 | 35 | `freecad-verify` checklist (adapted), `freecad-model` rules (read) |
| [Milkdomeda/ai-mechanical-3dcad-design-agent](https://github.com/Milkdomeda/ai-mechanical-3dcad-design-agent) | Apache-2.0 | 55 | spec with tolerances and JSON evidence (idea). Its 52 KB `scripts/freecad_model_validation.py` was **not** copied (not reviewed in full) |
| [spkane/freecad-addon-robust-mcp-server](https://github.com/spkane/freecad-addon-robust-mcp-server) | Apache-2.0 (code) | 281 | PartDesign / sketching workflow rules from `src/freecad_mcp/prompts/freecad.py` (adapted) |
| [ghbalf/freecad-ai](https://github.com/ghbalf/freecad-ai) | LGPL-2.1 | 644 | facts only: `skills/fastener-hole`, `thread-insert`, `gear`, `freecad_ai/core/system_prompt.py` |
| [blwfish/freecad-mcp](https://github.com/blwfish/freecad-mcp) | LGPL-2.1 | 69 | facts only: lint rule names in `TOOLS.md`, issues in `KNOWN_ISSUES.md` |
| [FreeCAD/FreeCAD-documentation](https://github.com/FreeCAD/FreeCAD-documentation) | wiki CC-BY-3.0 | 110 | 7 wiki pages + License page (verbatim, `docs/wiki/`) |
| [FreeCAD/FreeCAD](https://github.com/FreeCAD/FreeCAD) | LGPL-2.1+ | - | facts only: `contrib/guidelines/documents-and-geometry.md` |
| [build123d/bd_warehouse](https://github.com/build123d/bd_warehouse) | Apache-2.0 | 119 | hole and drill size CSVs (verbatim) |

`wiki/Scripting_PartDesign_Workbench.md` was **not** copied: its code block carries its own
licence line "CC BY-NC-ND 4.0" (non-commercial, no derivatives). Read it online:
https://wiki.freecad.org/Scripting_PartDesign_Workbench

## Worth reading later

| Link | Licence | Stars | Why |
|---|---|---|---|
| [HKUDS/CLI-Anything `freecad/agent-harness/cli_anything/freecad/skills/SKILL.md`](https://github.com/HKUDS/CLI-Anything/blob/main/freecad/agent-harness/cli_anything/freecad/skills/SKILL.md) (also `skills/cli-anything-freecad/SKILL.md`) | Apache-2.0 | 69356 | a coverage checklist of FreeCAD operations to compare our skills against |
| [FreeCAD/FreeCAD-macros `Information/`](https://github.com/FreeCAD/FreeCAD-macros/tree/master/Information) (`CenterOfMass.FCMacro`, `GetGlobalPlacement.FCMacro`, `InfoPlus.FCMacro`, ...) | per-file licences (no repo licence) | 277 | measurement macros; most need the GUI. Link only |
| [znlgis/opengis-skills `cad/freecad/SKILL.md`](https://github.com/znlgis/opengis-skills/blob/main/cad/freecad/SKILL.md) | MIT | 87 | FreeCAD 1.1 skill, written in Chinese |
| [miaooo0000OOOO/freecad-automation-skill](https://github.com/miaooo0000OOOO/freecad-automation-skill) (`SKILL.md`) | MIT | 8 | small FreeCAD automation skill |
| [QwenLM/Qwen-MM-Plugins `src/capabilities/freecad/skill/SKILL.md`](https://github.com/QwenLM/Qwen-MM-Plugins/tree/HEAD/src/capabilities/freecad) | Apache-2.0 | 3229 | FreeCAD capability skill of a plugin bundle |
| [Impertio-Studio/IFC-Claude-Skill-Package](https://github.com/Impertio-Studio/IFC-Claude-Skill-Package) | MIT | 2 | IFC/BIM skills, if a task needs IFC export |
| [CREATeNG/freecad-mcp-bridge](https://github.com/CREATeNG/freecad-mcp-bridge) | MIT | 36 | another MCP bridge for a running FreeCAD |
| [BaratiLab `skills/dfm-review/SKILL.md`](https://github.com/BaratiLab/mechanical-engineering-skills/blob/main/skills/dfm-review/SKILL.md) and [`skills/drawing-gdt-review/SKILL.md`](https://github.com/BaratiLab/mechanical-engineering-skills/blob/main/skills/drawing-gdt-review/SKILL.md) | MIT | 37 | candidates for future shared `cad-*` skills (DFM review, drawing / GD&T review) |
| [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) | MIT | 3560 | recommended MCP server for a GUI session (see `../setup/mcp.md`) |
| [spkane/freecad-addon-robust-mcp-server `docs/COMPARISON.md`](https://github.com/spkane/freecad-addon-robust-mcp-server/blob/main/docs/COMPARISON.md) | Apache-2.0 | 281 | comparison of FreeCAD MCP servers |
| FreeCAD wiki: https://wiki.freecad.org/Scripting_PartDesign_Workbench (URL as given in the page itself) | CC-BY-3.0 (page code: CC BY-NC-ND 4.0) | - | current wording of the PartDesign scripting page; read online only |
