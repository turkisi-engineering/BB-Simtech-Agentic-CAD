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

_No agents yet._
