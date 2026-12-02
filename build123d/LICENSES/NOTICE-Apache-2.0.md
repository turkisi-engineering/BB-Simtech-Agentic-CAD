# Apache-2.0 notices for build123d material in this repo

The Apache License 2.0 text is in `LICENSE-Apache-2.0` (copied from gumyr/build123d
@38effd34; the text is identical for every project below). Material from these
Apache-2.0 projects is copied or adapted in this repo, file by file as listed in
`SOURCE.md`. Changes we made are stated there and in each copied file's header.

| Project | Commit | Copyright / NOTICE (as the project states it) | Used |
|---|---|---|---|
| gumyr/build123d | 38effd34 (v0.13.0), 088a0ef3 (dev) | NOTICE: "build123d / Copyright (c) 2022–2025 The build123d Contributors"; "This project was originally derived from portions of the CadQuery codebase ... CadQuery is licensed under the Apache License, Version 2.0." | cheat sheet (converted), Too Tall Toby files, example scripts (verbatim); docs read and summarised in our own words |
| taucad/tau | bb617777 | NOTICE: "Tau / Copyright 2023-2026 Richard Fontein" | Params/main contract and joints pattern, adapted in our own words (no file copied) |
| pzfreo/build123d-mcp | a86c963e | no NOTICE file in the repo | repair ladder adapted (`build123d-checking` SKILL section 6, `scripts/repair_helpers.py`) |
| build123d/bd_warehouse | 00d0dc3f | no NOTICE file in the repo | `build123d-standard-parts` summary of its docs, short code quotes from its docs/examples |
| jmwright/cadquery-llm-skill | 270c94be | no NOTICE file in the repo | `build123d-selection/references/brep-mindset.md` (verbatim) |
| jefftan969/dycraft | 4d0fd0d3 | NOTICE: "dycraft / Copyright 2026 The DyCraft Authors" (its further NOTICE entries cover viewer code and cuRobo docs we did not use) | placement traps / silent failures, rewritten into `docs/known-traps.md` |
| heibench/partspec | c3caf615 | (not checked for NOTICE; nothing copied verbatim) | failure modes, rewritten into `docs/known-traps.md` |
| bernhard-42/vscode-ocp-cad-viewer | 4bc83bb6 | (nothing copied verbatim) | facts from its README in `setup/viewer.md` |
| cyberchitta/cad-khana | 99ef3863 | (nothing copied) | linked only, `docs/upstream-links.md` |

The build123d documentation text (`docs/llms.txt`) is part of gumyr/build123d and
falls under the same license and NOTICE.
