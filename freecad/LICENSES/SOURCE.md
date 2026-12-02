# Sources and licences of third-party material in the FreeCAD folders

Everything not listed here is our own work (BB SimTech): `freecad/CLAUDE.md`, the README
files, `freecad/docs/cheatsheet.md`, `known-traps.md`, `upstream-links.md`,
`freecad/setup/*`, `freecad/templates/model.py`, `freecad/tools/*.py`, the four
`.claude/skills/freecad-*/SKILL.md` files, the example scripts written by us, and
`.claude/agents/freecad-*.md`. All files were fetched with the GitHub API on 2026-12-01.

## Copied verbatim (a header line naming source, commit and licence was added; nothing else changed)

| Our file | Source repo @ commit : path | Licence | Licence text here |
|---|---|---|---|
| `.claude/skills/freecad-scripting/references/freecad_macros.md` | BaratiLab/mechanical-engineering-skills @ 119b1a946e2ea43784f5d045057b59757a1a7dd1 : `skills/query2cad-freecad/references/freecad_macros.md` | MIT, (c) 2026 Amir Barati Farimani | `LICENSE-MIT-BaratiLab` |
| `.claude/skills/freecad-scripting/examples/star_plate/v0.py` | same @ same : `skills/query2cad-freecad/examples/star_plate/v0.py` | MIT | `LICENSE-MIT-BaratiLab` |
| `.claude/skills/freecad-scripting/examples/star_plate/v2.py` | same @ same : `skills/query2cad-freecad/examples/star_plate/v2.py` | MIT | `LICENSE-MIT-BaratiLab` |
| `freecad/docs/wiki/Topological_data_scripting.md` | FreeCAD/FreeCAD-documentation @ 0499378a238ce4c77c643b9cc4a03d0947381e45 : `wiki/Topological_data_scripting.md` | CC-BY-3.0 (FreeCAD wiki); repo LICENSE says CC0-1.0, we follow the wiki licence | `LICENSE-CC-BY-3.0` |
| `freecad/docs/wiki/Part_scripting.md` | same : `wiki/Part_scripting.md` | CC-BY-3.0 | same |
| `freecad/docs/wiki/Headless_FreeCAD.md` | same : `wiki/Headless_FreeCAD.md` | CC-BY-3.0 | same |
| `freecad/docs/wiki/Placement.md` | same : `wiki/Placement.md` | CC-BY-3.0 | same |
| `freecad/docs/wiki/FreeCAD_Scripting_Basics.md` | same : `wiki/FreeCAD_Scripting_Basics.md` | CC-BY-3.0 | same |
| `freecad/docs/wiki/Start_up_and_Configuration.md` | same : `wiki/Start_up_and_Configuration.md` | CC-BY-3.0 | same |
| `freecad/docs/wiki/Sketcher_scripting.md` | same : `wiki/Sketcher_scripting.md` | CC-BY-3.0 | same |
| `freecad/docs/wiki/License.md` | same : `wiki/License.md` | CC-BY-3.0 | same |
| `.claude/skills/freecad-standard-features/data/clearance_hole_sizes.csv` | build123d/bd_warehouse @ 00d0dc3fcce16134ac84952e781ff097996c8827 : `src/bd_warehouse/data/clearance_hole_sizes.csv` | Apache-2.0 | `LICENSE-Apache-2.0` |
| `.claude/skills/freecad-standard-features/data/tap_hole_sizes.csv` | same : `src/bd_warehouse/data/tap_hole_sizes.csv` | Apache-2.0 | same |
| `.claude/skills/freecad-standard-features/data/drill_sizes.csv` | same : `src/bd_warehouse/data/drill_sizes.csv` | Apache-2.0 | same |

CSV files carry no header; their attribution is in `data/SOURCE.md` and here. Wiki pages: the
header also says the export is from 2025-01-15 and must be verified on FreeCAD 1.1; relative
links inside them point to pages that were not copied. Copyright of the wiki pages: the
FreeCAD wiki contributors.

## Adapted (our own words / code, ideas or structure from the source)

| Our file | Source repo @ commit : path | Licence | What changed |
|---|---|---|---|
| `.claude/skills/freecad-checking/SKILL.md` | yas1nsyed/CADomatic @ 11da37dbb84b6293869f8c92e454f725c7844e79 : `.claude/skills/freecad-verify/SKILL.md` | Apache-2.0 | rewritten for headless freecadcmd and our tools instead of MCP `execute_code`/`get_view`/`get_objects`; checklist extended (sketch DoF, sweeps, lint, regression); 3-strikes rule kept |
| `.claude/skills/freecad-checking/SKILL.md`, `freecad/tools/measure.py` (spec format) | Milkdomeda/ai-mechanical-3dcad-design-agent @ 06cc0d6cd64b2b6e03dd2d7cd34a00281816304e : `.agents/skills/freecad-model-validation/SKILL.md`, `references/validation-spec.md` | Apache-2.0 | idea of an explicit spec where every numeric check has a tolerance, and JSON evidence; our metric set and format are new; fastener / STEP-provenance gates not taken; `scripts/freecad_model_validation.py` (52 KB) not copied |
| `.claude/skills/freecad-partdesign/SKILL.md` | spkane/freecad-addon-robust-mcp-server @ 1fc92cb029d32bbd7538a81d63e1992789dbded2 : `src/freecad_mcp/prompts/freecad.py` ("partdesign", "sketching", "validation" guidance) | Apache-2.0 (`LICENSE-CODE`) | rules restated in our words (Body first, body.newObject, attach to origin planes, closed profiles, DoF 0, validate after each feature) and replaced MCP tool calls with FreeCAD Python checked on 1.1 |
| `.claude/skills/freecad-scripting/SKILL.md` (loop section), `examples/run_macro.py` | BaratiLab/mechanical-engineering-skills @ 119b1a94... : `skills/query2cad-freecad/SKILL.md` | MIT | the bounded write -> run -> fix (<= 3) and refine (<= 3) loop, described in our words; runner idea only (their `scripts/q2c.py` not copied) |

## Read for facts only (nothing copied)

| Source repo @ commit : path | Licence | Facts used |
|---|---|---|
| ghbalf/freecad-ai @ 64d53074d3d201d7d93737bf56fd05272fcfd365 : `skills/fastener-hole/SKILL.md`, `skills/thread-insert/SKILL.md`, `skills/gear/SKILL.md`, `freecad_ai/core/system_prompt.py` | LGPL-2.1 | which standard features an agent needs; that sizes must come from tables; AttachmentSupport usage. Sizes in our skill come from bd_warehouse CSVs and FreeCAD's own hole tables, the gear from FreeCAD's InvoluteGearFeature |
| blwfish/freecad-mcp @ 07e1ca99966cb21f9308d67d1f7c31edc9576aba : `TOOLS.md`, `KNOWN_ISSUES.md` | LGPL-2.1 | lint rule names (lost_support, sliver_face, ...), stored-vs-recomputed regression idea; GUI-thread / GIL crashes, large DXF imports, spreadsheet expressions on sketch constraints, `solve()` return is not DoF |
| FreeCAD/FreeCAD @ b2f7b0e94bddcfd6d9ed7d835ea6482bf7881532 : `contrib/guidelines/documents-and-geometry.md` | LGPL-2.1+ | an object's Placement is not necessarily its global transform; parent placement changes and recompute ordering |
| neka-nat/freecad-mcp @ 72ec8af8c2dd44455532c2aed643e93ff9cb7512 : `README.md`, `docs/restricted-mode.md` | MIT | install and restricted-mode facts in `freecad/setup/mcp.md` |
| spkane/freecad-addon-robust-mcp-server @ 1fc92cb0... : `docs/COMPARISON.md` | Apache-2.0 | linked from `freecad/setup/mcp.md` |

No LGPL file is copied, so no LGPL licence text is included.

## Not copied on purpose

- FreeCAD wiki `Scripting_PartDesign_Workbench.md`: its code block is licensed
  "CC BY-NC-ND 4.0" (non-commercial, no derivatives). Linked in `docs/upstream-links.md`.
- Milkdomeda `scripts/freecad_model_validation.py`: not reviewed in full.

## Licence texts in this folder

| File | For |
|---|---|
| `LICENSE-MIT-BaratiLab` | BaratiLab/mechanical-engineering-skills (verbatim copy of its LICENSE) |
| `LICENSE-Apache-2.0` | CADomatic, spkane (code), Milkdomeda, bd_warehouse (verbatim copy of bd_warehouse's LICENSE file; the four projects use the standard Apache 2.0 text) |
| `LICENSE-CC-BY-3.0` | FreeCAD wiki pages (pointer to the legal code + attribution notice) |

## Notices carried from Apache-2.0 sources

- spkane/freecad-addon-robust-mcp-server ships a NOTICE file; its attribution line is:
  "FreeCAD Robust MCP Suite - Copyright 2025-2026 Sean P. Kane and contributors".
  Our `freecad-partdesign` rules are adapted (not copied) from its prompts.
- yas1nsyed/CADomatic and build123d/bd_warehouse have no NOTICE file at the commits used.
- Milkdomeda/ai-mechanical-3dcad-design-agent has `THIRD_PARTY_NOTICES.md` about its own
  runtime dependencies; none of those components is used here.
