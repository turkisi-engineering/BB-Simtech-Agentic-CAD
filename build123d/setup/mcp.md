# Optional: a build123d MCP server (not installed)

We drive build123d with plain Python scripts; no MCP is needed. If the team later
wants an MCP (a persistent kernel session, render tools, an export gate), these are
the two candidates found on 2026-12-01. Neither is installed or tested here.

| | pzfreo/build123d-mcp (recommended) | jdilla1277/agentcad (alternative) |
|---|---|---|
| Repo @ commit | `a86c963e6191477af06fdc4dd910e306a45cecf1` | `334c918690d79009372528db02e9c69b4e03c885` |
| License | Apache-2.0 | Apache-2.0 |
| Stars | 175 | 231 |
| Says it is | "MCP server for build123d to improve AI cognition when creating 3D CAD models" | "CAD CLI and MCP server for AI agents" |
| Why | build123d-only; ships its own skills (`b123d-modeling`, `b123d-repair`, `b123d-edit`, `b123d-drawing`) and tools such as execute / measure / validate / render_view / export with a validity gate | CLI + MCP, broader scope |

Our `build123d-checking` skill already carries the repair ladder from pzfreo's
`b123d-repair`, rewritten for plain python, so the MCP is not required to use it.

## If adopted

1. Ask the user before installing anything (it adds packages and a server process).
2. Follow the repo's own README for installation and the MCP config; add the server to
   the local `.mcp.json` only (that file is local-only, see `CLAUDE.local.md`).
3. Copy its `llms.md` (43 KB) into `build123d/docs/` as a reference, with a source
   header, and add it to `build123d/LICENSES/SOURCE.md`.
4. Re-check that its build123d version matches ours (0.13.0) before trusting its
   skill text.
5. Keep measuring results with `build123d/tools/measure.py`; an MCP "OK" is not a
   measurement.
