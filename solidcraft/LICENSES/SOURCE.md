# Third-party material: SolidCraft

Files copied from [tangency-labs/solidcraft](https://github.com/tangency-labs/solidcraft)
at commit [`4b5bc3e230c707f03250e50b7822820d2e2d2af1`](https://github.com/tangency-labs/solidcraft/tree/4b5bc3e230c707f03250e50b7822820d2e2d2af1).

SolidCraft is Copyright (c) 2026 SolidCraft contributors, licensed under the MIT License or
the Apache License 2.0, at your option. See `LICENSE-MIT`, `LICENSE-APACHE` and `NOTICE`
in this folder. No SolidCraft branding or artwork (Brand Licence) is copied.

## Copied files

| In this repo | Upstream |
|---|---|
| `.claude/skills/solidcraft-modeling/` | `skills/solidcraft-modeling/` |
| `.claude/skills/solidcraft-editing/` | `skills/solidcraft-editing/` |
| `.claude/skills/solidcraft-checking/` (incl. scripts, tests, templates) | `skills/solidcraft-checking/` |
| `.claude/skills/solidcraft-sheetmetal/` | `skills/solidcraft-sheetmetal/` |
| `.claude/skills/solidcraft-mechanisms/` | `skills/solidcraft-mechanisms/` |
| `.claude/skills/solidcraft-reporting/` | `skills/solidcraft-reporting/` |
| `.claude/skills/solidcraft-plugins/` | `skills/solidcraft-plugins/` |
| `solidcraft/docs/skills-index.md` | `skills/README.md` |
| `solidcraft/setup/mcp.md` | `docs/mcp.md` |
| `solidcraft/docs/hardware-catalogue.md` | `docs/hardware-catalogue.md` |

## Changes made in this repo

Only links and paths were changed, so the files work from this repo's layout:

- .claude/skills/solidcraft-checking/SKILL.md: stale fork link to docs/mcp.md -> local copy (1x)
- .claude/skills/solidcraft-plugins/SKILL.md: relative link docs/book/src/dev/plugins.md -> pinned upstream URL (1x)
- .claude/skills/solidcraft-plugins/SKILL.md: relative link docs/plugins.md -> pinned upstream URL (1x)
- .claude/skills/solidcraft-plugins/SKILL.md: relative link docs/plugin-runtime.md -> pinned upstream URL (1x)
- .claude/skills/solidcraft-plugins/SKILL.md: relative link crates/craft-plugin/wit/plugin.wit -> pinned upstream URL (1x)
- .claude/skills/solidcraft-sheetmetal/reference.md: catalogue path -> this repo's copy (1x)
- solidcraft/setup/mcp.md (from docs/mcp.md): fork links -> tangency-labs; 20 relative links -> pinned upstream URLs
- solidcraft/docs/hardware-catalogue.md (from docs/hardware-catalogue.md): unchanged
- solidcraft/docs/skills-index.md (from skills/README.md): links -> this repo's paths / pinned upstream URLs
## Updating

Re-copy from a newer upstream commit, re-apply the link fixes above, and update the
commit hash in this file.
