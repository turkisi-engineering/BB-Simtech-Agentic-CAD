# build123d upstream sources and links

Every repository used for the build123d skills, agents, docs and tools, pinned to
the commit that was read (opened with `gh api` on 2026-12-01). Stars and licenses
are as GitHub reported them that day. What was copied or adapted from each is
listed file by file in `build123d/LICENSES/SOURCE.md`.

Raw file of any pinned path:
`gh api repos/OWNER/REPO/contents/PATH?ref=SHA -H "Accept: application/vnd.github.raw"`.

## Copied or adapted (pinned)

| Repo | Commit | License | Stars | Used for |
|---|---|---|---|---|
| [gumyr/build123d](https://github.com/gumyr/build123d) | `38effd343e1508964673faf59300a5cc68fbedc1` (tag v0.13.0) | Apache-2.0 | 3924 | cheat sheet, docs read for the skills, Too Tall Toby eval files |
| gumyr/build123d | `088a0ef3987e18e80c4692bf9e8ed154d249af28` (dev, after 0.13.0) | Apache-2.0 | | example scripts (tea_cup, cast_bearing_unit, fast_grid_holes, loft) - run and passed on 0.13.0 |
| [earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad) | `bc9d27d8b271c797c9d3d3ede56ddbca1eb0cd24` | MIT | 27947 | references: build123d-modeling, positioning, inspection-and-validation, exports, 2d-profiles-and-dxf |
| [rawwerks/VibeCAD](https://github.com/rawwerks/VibeCAD) | `609e8885270cfdaeb73d96dda2e29362194d544d` | MIT | 129 | examples 01-08, 21-27; quick-reference, advanced-patterns, bd-warehouse and gggears references; model_diff.py |
| [taucad/tau](https://github.com/taucad/tau) | `bb617777bf393d35b5f90089f2a1af7015f8dbd2` | Apache-2.0 | 60 | Params/main contract and 0.13 native joints (`packages/plugins/build123d/agent/cad-build123d/SKILL.md`), adapted |
| [pzfreo/build123d-mcp](https://github.com/pzfreo/build123d-mcp) | `a86c963e6191477af06fdc4dd910e306a45cecf1` | Apache-2.0 | 175 | repair ladder (`src/build123d_mcp/skills/b123d-repair/SKILL.md`), adapted; `b123d-modeling/SKILL.md` read |
| [build123d/bd_warehouse](https://github.com/build123d/bd_warehouse) | `00d0dc3fcce16134ac84952e781ff097996c8827` | Apache-2.0 | 119 | standard-parts skill text (docs/fastener, thread, gear, bearing, pipe, flange .rst) |
| [jmwright/cadquery-llm-skill](https://github.com/jmwright/cadquery-llm-skill) | `270c94be12897eea3fbfa450be43d1803a67cca7` | Apache-2.0 | 14 | `concepts/brep-mindset.md` copied |
| [Pan-Chera/Multi-Agent-CAD](https://github.com/Pan-Chera/Multi-Agent-CAD) | `fa279076cf412d90533144702f9b11bc953fa989` | MIT | 1095 | designer/reviewer agent roles (`multi_agent_cad/prompts/geometric_architect.md`, `python_coder.md`, `qa_judge.md`), adapted |
| [armpro24-blip/cad-cae-copilot](https://github.com/armpro24-blip/cad-cae-copilot) | `ecf57c4a84c0b916808d114e1cd0f92a5f8dc591` | MIT | 101 | evidence-claim policy for the reviewer, adapted |
| [phillipthelen/awesome-build123d](https://github.com/phillipthelen/awesome-build123d) | `01c2313de3b26ea6bdddbfca7b4b336cdc8c43e6` | CC0-1.0 | 109 | `docs/resources.md` (verbatim) |
| [jefftan969/dycraft](https://github.com/jefftan969/dycraft) | `4d0fd0d3e03b5ab4e948c91006ee2ad86f7bb73e` | Apache-2.0 | 46 | placement traps and silent failures, rewritten (metres -> mm) into `known-traps.md` |
| [heibench/partspec](https://github.com/heibench/partspec) | `c3caf61517ad14500fd2a3587b8a1884c5057b8b` | Apache-2.0 | 1 | version and topology hazards (`docs/FAILURE-MODES.md`), rewritten into `known-traps.md` |
| build123d docs `llms.txt` | https://build123d.readthedocs.io/llms.txt (fetched 2026-12-01) | Apache-2.0 | | `docs/llms.txt` (index, verbatim) |

## Link only (read, not copied)

- **llms-full.txt** (959 KB, built from the dev docs, newer than 0.13.0):
  https://build123d.readthedocs.io/llms-full.txt - not stored; check anything from it
  against 0.13.0.
- **Sheet metal (dev only, NOT in 0.13.0)**: gumyr/build123d@088a0ef3
  `docs/how_to/build_sheet.rst` and `docs/how_to/sheet_metal/*.rst` (bend, flange,
  hem, jog, bend_relief, corner_relief, cutouts, concepts). `examples/din_rail.py` and
  `din_rail_algebra.py` use it and fail on 0.13.0.
- **build123d v0.13.0 docs pages read for the skills** (all at
  `https://github.com/gumyr/build123d/blob/38effd343e1508964673faf59300a5cc68fbedc1/docs/`):
  `key_concepts.rst`, `key_concepts_builder.rst`, `key_concepts_algebra.rst`,
  `location_arithmetic.rst`, `tips.rst`, `topology_selection.rst`, `selectors.rst`,
  `tutorial_selectors.rst`, `import_export.rst`, `tech_drawing_tutorial.rst`,
  `OpenSCAD.rst`, `joints.rst`, `moving_objects.rst`, `tttt.rst` (Too Tall Toby
  puzzle drawings, images in `docs/assets/ttt/`).
- **pzfreo/build123d-mcp** `llms.md` and `src/build123d_mcp/skills/b123d-modeling/SKILL.md`,
  `b123d-drawing`, `b123d-edit`: MCP-centred; read only. See `build123d/setup/mcp.md`.
- **text-to-cad** `skills/cad/SKILL.md`: tied to its own `cad` server and viewer; not
  copied. Other references there (manufacturing-*, kinematics, snapshot-review) are
  worth reading for those topics.
- **rawwerks/VibeCAD** examples 09-14 (bd_warehouse) and 15-20 (gggears): not copied
  because neither library is installed here, so they could not be run.
  `plugins/build123d/skills/build123d/scripts/harness.py` (runs a script and prints
  geometry properties): not copied; `build123d/tools/run_examples.py` and
  `measure.py` cover it.
- **bd_warehouse** `examples/pillow_block.py`, `examples/captive_nuts.py`: not copied
  (bd_warehouse not installed, could not run); the pillow block is quoted in the
  standard-parts skill.
- **cyberchitta/cad-khana** (Apache-2.0, 20 stars) @`99ef3863e92b7c167e43e65f3026e2dd4aac3374`:
  `skills/cad-khana/references/build123d_quickref.md`, `assertions.md` (assertion style
  for mechanisms), `composition.md` (assembly composition).
- **jdilla1277/agentcad** (Apache-2.0, 231 stars) @`334c918690d79009372528db02e9c69b4e03c885`:
  "CAD CLI and MCP server for AI agents" - alternative MCP (setup/mcp.md).
- **partcad/partcad** (Apache-2.0, 587 stars) @`a812e7f6380271b6a17a5955479afdf181405ffe`:
  package manager for parts, supports build123d sources.
- **ezuk/llm-cad-studio** (Apache-2.0, 0 stars) @`233176c69167bf9ac6a73ac45ebdacb476f76e04`:
  parametric build123d with a live slider studio.
- **ryanjdillon/agents** (MIT, 0 stars) @`d21d26521f54173a1f576bee12f490457e2a7c61`:
  `skills/build123d/SKILL.md` ("verified on build123d 0.11.1"): dimensions in a dataclass with
  `__post_init__` range checks raising `ValueError`, one test per invalid value, add all
  material before cutting - the pattern our `templates/main.py` follows (our own code).
- **bernhard-42/vscode-ocp-cad-viewer** (Apache-2.0, 426 stars)
  @`4bc83bb6d3fd61b769a559e4ac502db580d768f9`: README for `ocp_vscode` and the standalone
  viewer (setup/viewer.md).
- **[GarryBGoode/gggears](https://github.com/GarryBGoode/gggears)** (Apache-2.0, 79 stars): advanced gears (reference copied in the
  standard-parts skill from VibeCAD; library not installed).
