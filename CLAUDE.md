# BB SimTech Agentic CAD — agent guide

Read this first. It tells every agent where its instructions, skills and
sub-agents live. This repo is meant to work the same way on Claude Code
desktop, Claude Code on the web (cloud) and a VPS.

## The three CAD tools

| Tool | What it is | How agents drive it | Folder |
|---|---|---|---|
| FreeCAD | Open-source parametric CAD | Python API / macros (and MCP if set up) | `freecad/` |
| SolidCraft | Parametric CAD app | SolidCraft MCP tools | `solidcraft/` |
| build123d | Code-first Python CAD library (OCCT kernel) | Python scripts | `build123d/` |

## Routing: what to read for your task

1. Find which tool the task uses (the task, prompt or spec says so).
2. Read that tool's guide: `<tool>/CLAUDE.md`.
3. Load the skills whose names start with that tool: `.claude/skills/<tool>-*/`.
4. Shared, tool-independent skills start with `cad-`: `.claude/skills/cad-*/`.
5. Sub-agents live in `.claude/agents/` with the same prefixes
   (`<tool>-<role>.md` or `cad-<role>.md` for shared roles).
6. Specs, QA checks and house standards that every tool uses are in `shared/`
   (read `shared/CLAUDE.md`).

If a task uses more than one tool, read each tool's guide.

## Repo map

```
CLAUDE.md            this file (router)
.claude/agents/      sub-agent definitions   <tool>-<role>.md | cad-<role>.md
.claude/skills/      skills                  <tool>-<topic>/SKILL.md | cad-<topic>/SKILL.md
freecad/             FreeCAD guide, docs, setup, examples, templates, tools
solidcraft/          SolidCraft guide, docs, setup, examples, templates, tools
build123d/           build123d guide, docs, setup, examples, templates, tools
shared/              specs, QA checks and standards for all tools
projects/            task work: one folder per task (see projects/README.md)
```

Each tool folder has the same layout:

| Folder | Holds |
|---|---|
| `CLAUDE.md` | how an agent works with this tool |
| `docs/` | reference notes, API cheat sheets, known traps |
| `setup/` | install and connection steps (MCP config, environments) |
| `examples/` | small working models that show a technique |
| `templates/` | starter files to copy into a new task |
| `tools/` | helper scripts and modules agents may call |

## Rules for every agent

- Units are millimetres and degrees unless the spec says otherwise.
- Work for a task goes in `projects/<task>/`, never in the tool folders.
- Verify geometry by measuring it (volume, bounding box, positions), not by
  trusting a successful command.
- Do not invent commands, versions or results. If a skill or doc is missing,
  say so.

> Status: SolidCraft skills and guide in place (`solidcraft/CLAUDE.md`).
> FreeCAD and build123d guides, and all agents, are still to be added.
