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
- **Two guided tutorials** in the Help menu, with yellow rings and cards that wait for you: *Tutorial 1* builds a motor starter (it offers itself the first time RelayCAD starts); *Tutorial 2* sets up a project with sheets, brings the L1, L2, L3 supply across the top, takes your own breaker and motor, and generates the table of contents and a parts list. *Tutorials 3 to 20* are the PLC-controls series, one running project (project template, 24 V supply, latching, second motor, forward/reverse, star-delta, soft starter and VFD, motor protection, PLC layout, digital I/O, analog I/O, safety relay, terminals and cables, panel layout, 3D cabinet, ducts and layout sheet, parts list, final check), grouped in the Help menu under *Tutorials: PLC controls series*

**Look**
- EPLAN-style workspace: charcoal interface, white drawing sheet, blue symbols and device tags, red wires
- Drawings and PDFs use the same colours

## Electrical CAD feature list

Everything RelayCAD does for electrical engineering, grouped by task. The right-hand column is
free: tick it (change `[ ]` to `[x]`) for the items you want improved or extended.

**Legend:** ✅ available · 🟡 available but basic / manual · ⬜ not built

### Projects and sheets

| Feature | State | Improve |
|---|---|---|
| Multi-sheet projects (`.relayprj`) with a sheet list in the side bar | ✅ | [ ] |
| New, rename, duplicate, delete sheets; sheet properties (F2) | ✅ | [ ] |
| Title blocks with automatic fields, templates, frame; check of title block fields | ✅ | [ ] |
| Coordinate grid (columns and rows) per sheet: A4, A3 or custom | ✅ | [ ] |
| Installation location (sheet properties) | ✅ | [ ] |
| Project data (plant, customer, order, drawing number, revision, date) | ✅ | [ ] |
| Several drawings side by side; autosave and `.bak` backup | ✅ | [ ] |
| Revision table in the title block | ✅ | [ ] |
| Revision history (who changed what, when, per sheet) | ⬜ | [ ] |

### Schematic drawing

| Feature | State | Improve |
|---|---|---|
| Wires drawn automatically where pins meet; manual wire tool; free wire | ✅ | [ ] |
| Junctions (corner, T, crossing, with dot) | ✅ | [ ] |
| PE and PEN nets drawn dashed / dash-dot automatically | ✅ | [ ] |
| Wire numbering (one number per potential, kept when you run it again) | ✅ | [ ] |
| Cross-references between sheets (outgoing / incoming arrows) with automatic target sheet, column, row | ✅ | [ ] |
| Devices with main and auxiliary parts linked by the same designation | ✅ | [ ] |
| Contact mirror under coils (below, right, or as a reference list) | ✅ | [ ] |
| Device mask fields: designation (IND), manufacturer (MAN), type (TYP), description (PER), reference (REF) | ✅ | [ ] |
| Pins with labels; pin and device texts movable with grips | ✅ | [ ] |
| Create your own device from a drawing (symbol + pins + mask) | ✅ | [ ] |
| Single-pole representation and number of poles | ✅ | [ ] |
| Function texts that describe the devices behind them | ✅ | [ ] |
| Terminals (strips, automatic numbering, appearances, bridges) | ✅ | [ ] |
| Cables with core markers where wires cross them | ✅ | [ ] |
| Copy, paste and duplicate devices with automatic renumbering (K1 to K2) | ✅ | [ ] |
| Mirror, rotate, scale, stretch, array, copy with base point | ✅ | [ ] |
| Properties palette (Ctrl+1) | ✅ | [ ] |
| Find and replace across the whole project | ✅ | [ ] |
| Dynamic device selection from a manufacturer catalogue | 🟡 | [ ] |

### Symbol library

| Folder | Contents | State | Improve |
|---|---|---|---|
| Connections | earth, chassis | ✅ | [ ] |
| Contacts and switches | NO, NC and changeover contacts (1, 3 and 4 pole), push buttons, rotary and latching switches, emergency stop (also 2-channel), main switches | ✅ | [ ] |
| Protection | circuit breakers (1 to 3 pole), fuses (1 to 4 pole, NH), motor protection switch, RCD, overvoltage protection | ✅ | [ ] |
| Coils and actuators | coils, coils with pull-in or drop-out delay, valve coil, indicator lamp, horn / buzzer | ✅ | [ ] |
| Motors and drives | 1-phase, 3-phase, DC and slip-ring motors | ✅ | [ ] |
| Passive components, semiconductors, sources and transformers, measuring | resistors, capacitors, inductor, diodes, LED, Zener, bridge rectifier, battery, AC-DC power supply, transformers, ammeter, voltmeter, universal instrument | ✅ | [ ] |
| PLC | CPU, DI 8/16, DO 8/16, AI 4, AO 4, single channels | ✅ | [ ] |
| Drives and starters | soft starter, VFD (power and control terminals), overload relay | ✅ | [ ] |
| Relays and monitoring | safety relay, thermistor relay | ✅ | [ ] |
| Sensors and field devices | proximity (NPN and PNP), photoelectric, limit and pressure switches, PTC thermistor, selector switch, 2-wire and 3-wire transmitters | ✅ | [ ] |
| Installation | sockets (1 and 2 pole, CEE), luminaire | ✅ | [ ] |
| Single-pole | overview and distribution-board symbols | ✅ | [ ] |
| Panel layout | DIN rail and device footprints in real millimetres | ✅ | [ ] |
| Floor plan | electrical installation and fire protection symbols | ✅ | [ ] |
| Hydraulic and pneumatic symbols | | 🟡 | [ ] |
| Standard-specific symbol sets (IEC / ANSI switchable) | | ⬜ | [ ] |

### Checks and numbering

| Feature | State | Improve |
|---|---|---|
| Project check (duplicate designations, open pins, contacts without a coil, missing cross-references) | ✅ | [ ] |
| Automatic device numbering across the whole project (K1, K2, ...) | ✅ | [ ] |
| Parts catalogue: manufacturer, order number and description per type | ✅ | [ ] |
| Electrical rule check for short circuits and incompatible voltages | 🟡 short circuit between potentials and outputs driving outputs; feeder without a protective device (warning); voltage mismatch against the catalogue rated voltage on potentials named like +24V or 230VAC (warning); relay coils and contacts that do not pair (warning); each rule can be switched off in the check dialog | [ ] |
| Current and cable cross-section calculation | 🟡 manual input (current, length, method) in Project > Calculate cable cross-section; not yet taken from the connected device or the 3D layout; tables must be verified against the standard | [ ] |

### Documentation and lists

| Feature | State | Improve |
|---|---|---|
| Cover sheet and table of contents | ✅ | [ ] |
| Device list | ✅ | [ ] |
| Terminal diagram | ✅ | [ ] |
| Cable plan | ✅ | [ ] |
| Connection list (from / to with cable and core) | ✅ | [ ] |
| Parts list (bill of materials) grouped by type with quantities | ✅ | [ ] |
| PLC list (I/O addresses, modules, symbols, comments) | ✅ | [ ] |
| Cross-reference list, potentials list, label list | ✅ | [ ] |
| A4 or A3 report sheets, document font, own column templates | ✅ | [ ] |
| Export lists to Excel (one sheet per list) and CSV | ✅ | [ ] |
| PDF output of the whole project | ✅ | [ ] |

### Panel design

| Feature | State | Improve |
|---|---|---|
| Panel layout on a mounting plate with DIN rail and real device footprints | ✅ | [ ] |
| Cable ducts in 2D and 3D, joined at corners | ✅ | [ ] |
| Control cabinet in 3D (standard sizes, mounting plate, door, plinth, side panels) | ✅ | [ ] |
| Layouts with viewports at a chosen scale (for example 1:5) | ✅ | [ ] |
| Footprints generated from the circuit diagram devices automatically (today you place them by hand and give them the same names) | 🟡 | [ ] |
| Heat load calculation and cabinet sizing | 🟡 sums the catalogue power loss and names the smallest cabinet that needs no cooling (Project > Check heat load and cabinet) | [ ] |
| Automatic placement of devices on a plate | 🟡 | [ ] |
| Wire length and harness list from the 3D layout | 🟡 | [ ] |

### Exchange and automation

| Feature | State | Improve |
|---|---|---|
| DXF import and export, DWG import and export, whole project as one DXF or DWG | ✅ | [ ] |
| PDF import and image import | ✅ | [ ] |
| MCP bridge so AI assistants can draw, place symbols, number wires and export | ✅ | [ ] |
| Command line with aliases, relative and exact coordinates | ✅ | [ ] |
| Interface languages: English, German, Spanish, French | ✅ | [ ] |
| Built-in tutorials (1 and 2, the 18-lesson PLC controls series, then the 9-lesson CAD tools series; a third series for new features is planned) | ✅ | [ ] |
| Import from or export to other ECAD formats | 🟡 | [ ] |
| Multi-user editing of one project | 🟡 | [ ] |

### Gaps found by comparing with EPLAN, SOLIDWORKS Electrical and SkyCAD

Features the three products list that RelayCAD does not have yet. The order and sizes are in
[`docs/FEATURE_PLAN.md`](../docs/FEATURE_PLAN.md).

| Feature | Seen in | State | Improve |
|---|---|---|---|
| Macros: save a selection or sheets, insert with renumbering, variants, macro library | EPLAN | ✅ window macros (selection, user and project folders); page macros and variants are the systems of Project > Systems (sheets with parameters such as {N}); a macro project is a project folder with its macros and systems folders | [ ] |
| Import an I/O list from Excel and generate the PLC drawings | SkyCAD, SOLIDWORKS | 🟡 | [ ] |
| Single-line to multi-line schematic generation | SOLIDWORKS | 🟡 | [ ] |
| Design by systems and configuration management (options, variants of a project) | SkyCAD | 🟡 | [ ] |
| Revision control: snapshots, rollback, compare versions | SkyCAD, EPLAN | 🟡 named snapshots, restore with automatic safety snapshot, sheet-by-sheet compare (Project > Snapshots); revision cloud and triangle marker (Project > Revision cloud around the selection); the revision table of the project properties feeds the title block | [ ] |
| Function definitions for symbols (coil, contact, terminal, sensor ...) | EPLAN | 🟡 | [ ] |
| Potential and signal tracking with voltage per net | EPLAN | 🟡 supply potentials by arrow name on a net; a voltage is read from names like +24V, 230VAC; mains phases L1 to L3 carry no number | [ ] |
| Stacked and multi-level terminals, terminal strip templates, pin-to-pin wiring list | SkyCAD | 🟡 | [ ] |
| Plug connectors with numbered pins; device, terminal and cable navigators | EPLAN | ✅ navigators for devices, terminals, cables and connectors; a connector can be drawn in parts on several sheets | [ ] |
| Pre-planning: list devices and functions before drawing them | EPLAN | 🟡 | [ ] |
| Translation of project texts into other languages | EPLAN | 🟡 | [ ] |
| PDF with bookmarks and clickable cross-references | SkyCAD | 🟡 bookmark per sheet and clickable cross-reference arrows in the project PDF; table-of-contents lines are not clickable yet | [ ] |
| Symbol wizard and import of other users' symbols | SOLIDWORKS | 🟡 wizard built (pins, mask, rectangle devices); importing other users' symbol files is the existing Blocks > Load block from file |  [ ] |
| Scripting interface for batch jobs | EPLAN | 🟡 | [ ] |
| Missing electrical symbols (A1 to A8 done: 81 drawn symbols and the symbol wizard): time-delay contacts, disconnectors, RCBO, relay coils, servo and stepper motors, UPS, current transformers, energy meters, temperature / level / flow / encoder sensors, light curtains, safety door switches, fieldbus connectors, fan / heater / thermostat | all three | ✅ | [ ] |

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
   iscc /DAppVersion=1.7.36 relaycad_skin\installer\RelayCAD.iss
   ```
   Result: `relaycad_skin\installer\release\RelayCAD-1.7.36-Windows-Setup.exe`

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
