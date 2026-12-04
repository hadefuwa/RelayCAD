<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../relaycad_skin/assets/RelayCAD_Banner.png">
    <img alt="RelayCAD" src="../relaycad_skin/assets/RelayCAD_Banner_hell.png" width="420">
  </picture>
</p>

<p align="center"><b>Electrical CAD for control panels, distribution boards and building installation.</b></p>

> **RelayCAD is a fork of [KatieCAD](https://github.com/Merecete/KatieCAD)** by Merecete.
> We reskinned it with a professional, EPLAN-style look (and a new name and logo) so it
> can be presented to management as a serious engineering tool. The CAD engine and its
> features are KatieCAD's; see [Relationship to KatieCAD](#relationship-to-katiecad).

RelayCAD covers the whole electrical project: circuit diagrams over many sheets, wires and
device tags with automatic cross-references, and project documentation (cover sheet, table
of contents, device list, terminal plan, cable plan) generated at the push of a button. It
is also a complete 2D CAD with simple 3D modelling, and AI assistants can draw in it through
a built-in MCP server.

![RelayCAD - direct-on-line motor starter](../relaycad_skin/screenshots/main.png)

## Features

**Electrical**
- Multi-sheet projects with title blocks and automatic fields
- Wires, junctions and cross-references between sheets
- Devices with designation, type and function; main and auxiliary contacts with automatic contact mirrors
- Terminals, cables and a standard symbol library (contactors, relays, breakers, fuses, switches, motors, transformers, PLC I/O, installation)
- Documentation generator: cover sheet, contents, device list, terminal plan, cable plan; CSV, Excel and PDF output

**CAD**
- Lines, polylines, circles, arcs, ellipses, splines, text, hatching and dimensions
- Move, copy, rotate, trim, fillet, offset, arrays and grip editing; object snaps, ortho and typed coordinates
- Layers, line types and weights; blocks with attributes
- Paper-space layouts with viewports and standard sheet formats
- DXF import/export, DWG import, PDF export

**3D**
- Boxes, cylinders, cones, spheres and extrusions with a view cube, orbit, pan and zoom
- 3D views on the same printed sheet as 2D

**Learning**
- **Two guided tutorials** in the Help menu, with yellow rings and cards that wait for you: *Tutorial 1* builds a motor starter (it offers itself the first time RelayCAD starts); *Tutorial 2* sets up a project with sheets, brings the L1, L2, L3 supply across the top, takes your own breaker and motor, and generates the table of contents and a parts list. *Tutorials 3 to 20* are the PLC-controls series (project template, 24 V supply, latching, forward/reverse, star-delta, soft starter, VFD, motor protection, PLC I/O, safety relay, terminals, cables, panel layout and a final check), grouped in the Help menu under *Tutorials: PLC controls series*

**Look**
- EPLAN-style workspace: charcoal interface, white drawing sheet, blue symbols and device tags, red wires
- Drawings and PDFs use the same colours

## Install (Windows)

Run the RelayCAD setup (`RelayCAD-<version>-Windows-Setup.exe`). It installs into its own
program folder (alongside KatieCAD, if present) and can open `.cadjson` drawings and
`.relayprj` projects on double-click. Older KatieCAD projects (`.katieprj`) open too and
keep their file; renaming a project converts it to `.relayprj`. Tick **Allow AI drawing assistants** during setup to start RelayCAD with the
MCP bridge on.

To build the installer yourself, see [Building the installer](#building-the-installer).

## Run from source

Needs Python 3.10 or newer.

```bat
start_relaycad.bat
```

The first run creates `.venv` and installs the dependencies, then starts RelayCAD with the
MCP bridge on. The equivalent by hand:

```bat
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt -r mcp_server\requirements.txt
.venv\Scripts\python main.py --bridge
```

## AI drawing (MCP)

With RelayCAD running (`--bridge`), Claude Code and other MCP clients can draw in the open
window. The `.mcp.json` in this repository registers the server; open the repository folder
in Claude Code and approve the `relaycad` server.

| | Tools |
|---|---|
| Draw | `draw_line`, `draw_circle`, `draw_rectangle`, `draw_arc`, `draw_polyline`, `draw_text` |
| Electrical | `list_symbols`, `place_symbol`, `get_pins`, `draw_wire` |
| Edit | `list_elements`, `delete_elements`, `undo`, `get_info` |
| View and UI | `zoom_extents`, `set_view`, `list_menu`, `invoke_menu`, `press_button`, `close_dialogs` |
| Output | `screenshot`, `export_pdf` |

The bridge listens on `127.0.0.1` only and runs everything inside the app: it never moves
the mouse or takes the keyboard focus. See [mcp_server/README.md](../mcp_server/README.md).

## Building the installer

1. Build the program (PyInstaller, in its own `.venv-build`):
   ```bat
   relaycad_skin\installer\build_windows.bat
   ```
   Result: `relaycad_skin\installer\dist\RelayCAD\RelayCAD.exe`
2. Build the setup with [Inno Setup 6](https://jrsoftware.org/isinfo.php):
   ```bat
   iscc /DAppVersion=1.7.17 relaycad_skin\installer\RelayCAD.iss
   ```
   Result: `relaycad_skin\installer\release\RelayCAD-1.7.17-Windows-Setup.exe`

## Relationship to KatieCAD

RelayCAD began as a fork of [KatieCAD](https://github.com/Merecete/KatieCAD) by Merecete and
keeps its CAD engine. What RelayCAD changes: a sober EPLAN-style workspace, a new name and logo,
EPLAN-style references and wire numbers, a guided first-circuit tutorial and a large MCP drawing
interface. The KatieCAD branding files were removed from this repository.

Since 1.3.0 the code is renamed throughout (the program package is `relaycad`, block files are
`*.relayblock`, projects `*.relayprj`). Older KatieCAD files still open, and the content of the
files stays interchangeable with KatieCAD. New KatieCAD versions are no longer merged
automatically; they are ported by hand. Details are in [RELAYCAD.md](../RELAYCAD.md).

## License

BSD 3-Clause License, see [LICENSE](../LICENSE). Copyright © 2026 Merecete; RelayCAD
additions under the same license. Third-party components: [THIRD_PARTY_NOTICES.txt](../THIRD_PARTY_NOTICES.txt).
