# Agents

One Markdown file per sub-agent (Claude Code agent format: YAML front matter
with `name`, `description`, `tools`, then the agent's instructions).

Naming:

| Prefix | Use |
|---|---|
| `freecad-<role>.md` | agents that work only in FreeCAD |
| `solidcraft-<role>.md` | agents that work only in SolidCraft |
| `build123d-<role>.md` | agents that work only in build123d |
| `cad-<role>.md` | tool-independent roles (lead engineer, reviewer, QA, docs) |

Keep files directly in this folder (no subfolders) so Claude Code finds them.

## Installed

| Agent | Tool | Role |
|---|---|---|
| `build123d-designer` | build123d | writes `projects/<task>/model.py`, runs, measures, exports |
| `build123d-reviewer` | build123d | independent measured APPROVED/REVISE verdict (read-only) |
| `freecad-designer` | FreeCAD | headless FreeCAD 1.1 script, measures, saves .FCStd + STEP/STL |
| `freecad-reviewer` | FreeCAD | independent measured verdict (read-only) |
