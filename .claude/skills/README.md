# Skills

One folder per skill, each with a `SKILL.md` (Claude Code skill format: YAML
front matter with `name` and `description`, then the instructions). A skill
may carry extra files (scripts, references) inside its own folder.

Naming:

| Prefix | Use |
|---|---|
| `freecad-<topic>/` | FreeCAD skills |
| `solidcraft-<topic>/` | SolidCraft skills |
| `build123d-<topic>/` | build123d skills |
| `cad-<topic>/` | tool-independent skills (QA gate, interference, printability, sections) |

Keep skill folders directly in this folder (one level) so Claude Code finds them.

## Installed

| Skill | Tool | Source |
|---|---|---|
| `solidcraft-modeling` | SolidCraft | tangency-labs/solidcraft (see `solidcraft/LICENSES/SOURCE.md`) |
| `solidcraft-editing` | SolidCraft | same |
| `solidcraft-checking` | SolidCraft | same |
| `solidcraft-sheetmetal` | SolidCraft | same |
| `solidcraft-mechanisms` | SolidCraft | same |
| `solidcraft-reporting` | SolidCraft | same |
| `solidcraft-plugins` | SolidCraft | same |

Copied skills keep their upstream text; only links were adjusted (listed in the source file).
