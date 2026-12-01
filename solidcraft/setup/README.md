# SolidCraft setup

Full reference: [`mcp.md`](mcp.md) (copied from upstream `docs/mcp.md`).

## Connect Claude Code

With [uv](https://docs.astral.sh/uv/) nothing else needs installing:

```sh
claude mcp add solidcraft -- uvx solidcraft mcp
```

With the SolidCraft app installed, `solidcraft-cli` is on `PATH`:

```sh
claude mcp add solidcraft -- solidcraft-cli mcp
# or let SolidCraft write the client config (add --dry-run to preview):
solidcraft-cli mcp setup --client claude-code
```

Windows, if `solidcraft-cli` is not found (older installers):

```powershell
claude mcp add solidcraft -- "C:\Program Files\SolidCraft\solidcraft-cli.exe" mcp
```

## Modes

| Mode | Command | Use |
|---|---|---|
| Auto (default) | `solidcraft-cli mcp` | bridges to the open app if it allows agents, otherwise headless |
| Bridged | `solidcraft-cli mcp --connect 127.0.0.1:7878` | watch the agent model live in the app |
| Headless | `solidcraft-cli mcp --headless` | automation, CI, no window |

To watch the agent in the app: Preferences → Assistant → Agents through MCP →
"Let AI agents connect".

## Allowed folders

The server only reads and writes inside allowed folders. Add the course repo's
`projects/` folder, e.g. `solidcraft-cli mcp --allow-path <repo>/projects`
(see "allow-path" in `mcp.md`).
