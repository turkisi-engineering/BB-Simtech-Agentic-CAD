# Optional: OCP CAD Viewer (not installed)

Source: bernhard-42/vscode-ocp-cad-viewer README @`4bc83bb6d3fd61b769a559e4ac502db580d768f9`
(Apache-2.0). Read on 2026-12-01; nothing here has been installed or run on this PC.

Agents do not need a viewer: geometry is verified by measuring. A viewer helps a
human look at the result.

## VS Code extension (`ocp_vscode`)

- Install the "OCP CAD Viewer" extension in VS Code; its Library Manager installs the
  python side, or `pip install ocp-vscode` (README).
- In a script: `from ocp_vscode import show, show_object, save_screenshot` and
  `show(part)`. Keep these calls in the `__main__` block or a separate preview script,
  never in `main(params)`.
- `save_screenshot(...)`, `status`, `set_port` are listed in the viewer's "Additional
  Python API" docs: https://bernhard-42.github.io/ocp_viewer_docs/api/

## Standalone viewer (`ocp_viewer`, no VS Code)

Per the README: `pip install ocp_viewer`, then `python -m ocp_viewer` starts a server at
`http://127.0.0.1:3939`; scripts then send shapes with `show(...)`. CLI reference and
Docker: https://bernhard-42.github.io/ocp_viewer_docs/viewers/ocp_viewer/installation/

## Before installing

Installing changes the user's Python: ask first, or use a separate venv
(`uv venv` + `uv pip install ocp_viewer`). After installing, upstream examples that
`import ocp_vscode` / `ocp_viewer` run as-is; until then run them through
`build123d/tools/run_examples.py`, which stubs both modules.

Headless pictures without a viewer: the user-level `cad-section` skill draws 2D
sections with matplotlib; `export_gltf` + any glTF viewer works for a quick look.
