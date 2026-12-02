# Sources of the build123d material

Every file under `.claude/skills/build123d-*/`, `.claude/agents/build123d-*.md` and
`build123d/` that was copied or adapted from another project, with the exact
commit. "Verbatim" files carry a header line (HTML comment in .md, `#` comment in
.py) naming the source and license; nothing else in them was changed. "Adapted"
means rewritten in our own words or code using that source. Files not listed here
are our own (BB SimTech) work. All sources were read with `gh api` on 2026-12-01.

License texts in this folder:

| File | For |
|---|---|
| `LICENSE-MIT-text-to-cad` | earthtojake/text-to-cad `skills/cad/LICENSE` ("Copyright (c) 2026 Thompson Labs LLC") |
| `LICENSE-MIT-VibeCAD` | rawwerks/VibeCAD `LICENSE` ("Copyright (c) 2025 Raymond Weitekamp") |
| `LICENSE-MIT-Multi-Agent-CAD` | Pan-Chera/Multi-Agent-CAD `LICENSE` ("Copyright (c) 2026 Tsinghua University · IEI Lab") |
| `LICENSE-MIT-cad-cae-copilot` | armpro24-blip/cad-cae-copilot `LICENSE` ("Copyright (c) 2026 armpro24-blip") |
| `LICENSE-CC0-awesome-build123d` | phillipthelen/awesome-build123d `LICENSE` (CC0-1.0) |
| `LICENSE-Apache-2.0` + `NOTICE-Apache-2.0.md` | gumyr/build123d, taucad/tau, pzfreo/build123d-mcp, build123d/bd_warehouse, jmwright/cadquery-llm-skill, jefftan969/dycraft, heibench/partspec, bernhard-42/vscode-ocp-cad-viewer |

Commits (short -> full):
text-to-cad `bc9d27d8` = bc9d27d8b271c797c9d3d3ede56ddbca1eb0cd24;
VibeCAD `609e8885` = 609e8885270cfdaeb73d96dda2e29362194d544d;
build123d `38effd34` (tag v0.13.0) = 38effd343e1508964673faf59300a5cc68fbedc1;
build123d `088a0ef3` (dev) = 088a0ef3987e18e80c4692bf9e8ed154d249af28;
tau `bb617777` = bb617777bf393d35b5f90089f2a1af7015f8dbd2;
build123d-mcp `a86c963e` = a86c963e6191477af06fdc4dd910e306a45cecf1;
bd_warehouse `00d0dc3f` = 00d0dc3fcce16134ac84952e781ff097996c8827;
cadquery-llm-skill `270c94be` = 270c94be12897eea3fbfa450be43d1803a67cca7;
Multi-Agent-CAD `fa279076` = fa279076cf412d90533144702f9b11bc953fa989;
cad-cae-copilot `ecf57c4a` = ecf57c4a84c0b916808d114e1cd0f92a5f8dc591;
awesome-build123d `01c2313d` = 01c2313de3b26ea6bdddbfca7b4b336cdc8c43e6;
dycraft `4d0fd0d3` = 4d0fd0d3e03b5ab4e948c91006ee2ad86f7bb73e;
partspec `c3caf615` = c3caf61517ad14500fd2a3587b8a1884c5057b8b.

## Verbatim copies

| File (repo-relative) | Source repo@sha:path | License | Edits |
|---|---|---|---|
| `.claude/skills/build123d-modeling/references/text-to-cad-build123d-modeling.md` | earthtojake/text-to-cad@bc9d27d8:skills/cad/references/build123d-modeling.md | MIT | header only (notes that `cad.build123d`, `@memo` and the `cad` CLI are text-to-cad tooling, not installed) |
| `.claude/skills/build123d-modeling/references/text-to-cad-positioning.md` | earthtojake/text-to-cad@bc9d27d8:skills/cad/references/positioning.md | MIT | header only |
| `.claude/skills/build123d-checking/references/text-to-cad-inspection-and-validation.md` | earthtojake/text-to-cad@bc9d27d8:skills/cad/references/inspection-and-validation.md | MIT | header only |
| `.claude/skills/build123d-drawing-export/references/text-to-cad-exports.md` | earthtojake/text-to-cad@bc9d27d8:skills/cad/references/exports.md | MIT | header only |
| `.claude/skills/build123d-drawing-export/references/text-to-cad-2d-profiles-and-dxf.md` | earthtojake/text-to-cad@bc9d27d8:skills/cad/references/2d-profiles-and-dxf.md | MIT | header only |
| `.claude/skills/build123d-modeling/references/vibecad-quick-reference.md` | rawwerks/VibeCAD@609e8885:plugins/build123d/skills/build123d/references/quick-reference.md | MIT | header only (notes: run with local python, not `uvx`) |
| `.claude/skills/build123d-modeling/references/vibecad-advanced-patterns.md` | rawwerks/VibeCAD@609e8885:plugins/build123d/skills/build123d/references/advanced-patterns.md | MIT | header only |
| `.claude/skills/build123d-standard-parts/references/bd-warehouse-reference.md` | rawwerks/VibeCAD@609e8885:plugins/build123d/skills/build123d/references/bd-warehouse-reference.md | MIT | header only (notes bd_warehouse not installed) |
| `.claude/skills/build123d-standard-parts/references/gggears-reference.md` | rawwerks/VibeCAD@609e8885:plugins/build123d/skills/build123d/references/gggears-reference.md | MIT | header only (notes gggears not installed) |
| `.claude/skills/build123d-modeling/examples/01_simple_shapes.py` .. `08_hole_pattern.py` (8 files) | rawwerks/VibeCAD@609e8885:plugins/build123d/skills/build123d/references/examples/<same name> | MIT | header comment line added above the original first line (shebang now line 2) |
| `.claude/skills/build123d-modeling/examples/21_split_and_mirror.py` .. `27_profile_vs_primitives.py` (7 files) | rawwerks/VibeCAD@609e8885:plugins/build123d/skills/build123d/references/examples/<same name> | MIT | same |
| `.claude/skills/build123d-modeling/examples/gumyr_<name>.py` for tea_cup, tea_cup_algebra, cast_bearing_unit, cast_bearing_unit_algebra, fast_grid_holes, fast_grid_holes_algebra, loft, loft_algebra (8 files) | gumyr/build123d@088a0ef3:examples/<name>.py | Apache-2.0 | header comment line; renamed with `gumyr_` prefix. They import `ocp_viewer` (run through `build123d/tools/run_examples.py`) |
| `.claude/skills/build123d-checking/examples/ttt/*.py` (13 files) | gumyr/build123d@38effd34:docs/assets/ttt/<same name> | Apache-2.0 | header comment line. They import `ocp_vscode` (stubbed by `run_examples.py`) |
| `.claude/skills/build123d-checking/scripts/model_diff.py` | rawwerks/VibeCAD@609e8885:plugins/build123d/skills/model-compare/scripts/model_diff.py | MIT | header comment line; two marked `BB SimTech edit` lines so disjoint models give IoU 0 instead of crashing (read in full before copying; its docstring still says `uvx`) |
| `.claude/skills/build123d-selection/references/brep-mindset.md` | jmwright/cadquery-llm-skill@270c94be:concepts/brep-mindset.md | Apache-2.0 | header only (notes it is CadQuery-specific in API names) |
| `build123d/docs/cheatsheet.md` | gumyr/build123d@38effd34:docs/cheat_sheet.rst | Apache-2.0 | converted RST -> Markdown (cards -> headings, Sphinx roles -> code names, grid tables -> pipe tables); content unchanged; attribution header |
| `build123d/docs/llms.txt` | https://build123d.readthedocs.io/llms.txt (fetched 2026-12-01) | Apache-2.0 (build123d docs) | header only (warns it indexes the dev docs) |
| `build123d/docs/resources.md` | phillipthelen/awesome-build123d@01c2313d:README.md | CC0-1.0 | header only |

## Adapted (rewritten in our own words or code)

| File | Based on | License | What was taken / changed |
|---|---|---|---|
| `.claude/skills/build123d-modeling/SKILL.md` | taucad/tau@bb617777:packages/plugins/build123d/agent/cad-build123d/SKILL.md; gumyr/build123d@38effd34:docs/key_concepts.rst, key_concepts_builder.rst, key_concepts_algebra.rst, location_arithmetic.rst, tips.rst, OpenSCAD.rst, joints.rst | Apache-2.0 | Params/main contract, native joints and "no invented kwargs" rule from tau; builder vs algebra, placement, 2D-first, fillets-last from the docs. Every API claim re-checked on 0.13.0. |
| `.claude/skills/build123d-selection/SKILL.md` | gumyr/build123d@38effd34:docs/topology_selection.rst, selectors.rst, tutorial_selectors.rst; text-to-cad@bc9d27d8 build123d-modeling.md "Selecting edges and faces" | Apache-2.0 / MIT | summary in our words; Select.LAST/NEW behaviour and filter_by semantics verified on 0.13.0 |
| `.claude/skills/build123d-checking/SKILL.md` | pzfreo/build123d-mcp@a86c963e:src/build123d_mcp/skills/b123d-repair/SKILL.md; text-to-cad inspection-and-validation.md | Apache-2.0 / MIT | repair ladder condensed; MCP tool calls (`validate`, `export`, `locate_gate_defects`, `save_snapshot`) replaced by plain python + `build123d/tools/*` |
| `.claude/skills/build123d-checking/scripts/repair_helpers.py` | pzfreo/build123d-mcp@a86c963e b123d-repair/SKILL.md (as_solid, ShapeFix, sewing snippets) | Apache-2.0 | rewritten as functions with a self-test |
| `.claude/skills/build123d-standard-parts/SKILL.md` | build123d/bd_warehouse@00d0dc3f:docs/fastener.rst, thread.rst, gear.rst, bearing.rst, pipe.rst, flange.rst, examples/pillow_block.py, captive_nuts.py | Apache-2.0 | summary in our words, class/type tables, short code quotes from the docs and the pillow-block example (not run: bd_warehouse not installed) |
| `.claude/skills/build123d-drawing-export/SKILL.md` | gumyr/build123d@38effd34:docs/import_export.rst, tech_drawing_tutorial.rst | Apache-2.0 | our words; signatures checked on 0.13.0 |
| `.claude/agents/build123d-designer.md` | Pan-Chera/Multi-Agent-CAD@fa279076:multi_agent_cad/prompts/geometric_architect.md, python_coder.md | MIT | coordinate math shown, operation order, overshoot rule; the 0.11.1 API listing replaced by pointers to our 0.13.0 cheat sheet |
| `.claude/agents/build123d-reviewer.md` | Pan-Chera/Multi-Agent-CAD@fa279076:multi_agent_cad/prompts/qa_judge.md (27.7 KB, condensed); armpro24-blip/cad-cae-copilot@ecf57c4a:aieng-agent-skills/skills/aieng-cad-authoring/references/evidence-claim-policy.md | MIT | evidence rule, decision boundary, confidence/evidence requirements, "evidence is not a claim"; output changed to APPROVED/REVISE/ESCALATE table |
| `build123d/docs/known-traps.md` | build123d docs tips.rst, OpenSCAD.rst; text-to-cad build123d-modeling.md pitfalls; jefftan969/dycraft@4d0fd0d3 .agents/skills/build123d_authoring/references/placement_traps.md, silent_failures.md; heibench/partspec@c3caf615 docs/FAILURE-MODES.md | Apache-2.0 / MIT | rewritten; dycraft's metre values converted to mm examples; items marked [checked] reproduced on 0.13.0 |
| `build123d/setup/viewer.md` | bernhard-42/vscode-ocp-cad-viewer@4bc83bb6 README.md | Apache-2.0 | facts (pip names, `python -m ocp_viewer`, port 3939) in our words |
| `build123d/tools/interfere.py` | user-level `interference-check` skill (this user's own) | - | same logic, plus: errors are "cannot verify" not PASS, solid-by-solid intersection with an explicit bbox pre-filter (not `BoundBox.overlaps`, which misses contained parts), duplicate file stems kept apart, min distance |

## Our own work (no upstream text)

`build123d/CLAUDE.md`, the README files in `build123d/docs|setup|templates|tools`,
`build123d/docs/upstream-links.md`, `build123d/setup/README.md`, `build123d/setup/mcp.md`,
`build123d/templates/main.py`, `build123d/tools/measure.py`, `export.py`,
`run_examples.py`, `.claude/skills/build123d-selection/examples/selectors_demo.py`,
`.claude/skills/build123d-checking/examples/verify_loop.py`,
`.claude/skills/build123d-drawing-export/examples/drawing_views.py`.
