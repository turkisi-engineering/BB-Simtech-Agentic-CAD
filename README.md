# BB SimTech Agentic CAD

Course repository for the BB SimTech Agentic CAD course. AI agents (Claude Code)
build CAD models with three tools:

- **FreeCAD** — `freecad/`
- **SolidCraft** — `solidcraft/`
- **build123d** — `build123d/`

Agents start at [`CLAUDE.md`](CLAUDE.md), which routes them to the right guide,
skills (`.claude/skills/`) and sub-agents (`.claude/agents/`).
Tool-independent specs, QA checks and standards are in [`shared/`](shared/).
Task work goes in [`projects/`](projects/).
