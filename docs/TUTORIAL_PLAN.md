# RelayCAD tutorial series: PLC controls engineering

Plan for 20 guided tutorials aimed at **PLC / controls engineers**: low voltage under 1000 V,
mostly **24 V DC control circuits**, with soft starters, VFDs, star-delta, latching relay circuits,
thermistor relays, PLC I/O, panel layout and terminal management. Not switchgear.

Written 2 December 2026, updated the same day. Status of the plan when it was written: tutorials 1 and 2 are built and released
(RelayCAD 1.4.0 and later); the symbol pack this series depends on is built (RelayCAD 1.5.0);
tutorials 3 to 20 were built afterwards (RelayCAD 1.6.0, see below).

## The idea: one running project

Every tutorial adds to one project, a **conveyor and pump station control panel**, so viewers learn
each topic and finish with a complete, documented drawing set.

| Item | What it is |
|---|---|
| M1 | conveyor, on a VFD |
| M2 | pump, on a soft starter |
| M3 | fan, star-delta |
| M4 | hydraulic pump, direct-on-line |
| A1 | PLC (CPU, DI and DO modules, analog) |
| 24 V DC | control supply, field I/O, interposing relays |

Each tutorial is **both** an in-app guided lesson (Help menu, yellow ring and cards, like tutorials
1 and 2) **and** a YouTube video. Open question: are tutorials 1 and 2 part of the 20 (this plan
assumes yes, so 18 are new) or is it 20 new ones?

## Status: built in RelayCAD 1.6.0

Tutorials 3 to 20 are implemented (`relaycad_skin/lektionen.py`, `relaycad_skin/lektionen_plc.py`, Help > Tutorials: PLC controls series). They follow the tables below, with these differences: the lessons are separate drawings (each starts from an empty sheet) rather than one growing project, because a lesson that needs the previous one cannot be started on its own; only lessons 3 and 20 need a project. Tutorial 12 draws the PLC modules and channels but does not yet wire a full I/O list. Lesson 8 uses the 3-pole motor symbol as a stand-in for a six-terminal motor. The 24 V power supply symbol was reused (the plan's check of a dedicated symbol is still open). None of the lessons has been checked by a person clicking through; they were played through by a script in the running program (every "place it for me" button, wire counts, all texts).

## The 20 tutorials

Status key: **done**, **ready** (works today with what RelayCAD has), **symbols done** (needed
symbols exist since 1.5.0), **needs work** (needs something that does not exist yet).

### Foundations

| # | Title | What you draw / learn | RelayCAD features | Status |
|---|---|---|---|---|
| 1 | First circuit | Breaker, contactor, motor; wires that draw themselves | symbol bar, auto-wiring | done |
| 2 | Sheets, supply rails and parts list | Project and sheets, L1/L2/L3 across the top, breaker and motor data, table of contents, parts list | project, cross-reference arrows, junctions, parts catalogue, documentation generator | done |
| 3 | Project template for controls | Title block, coordinate grid, sheet types (circuit, panel layout, overview), revision table, layer convention, a designation scheme (e.g. Q, K, F, M, X, S, B, H), save as template | sheet properties (F2), title blocks, coordinate field, layers, project data | ready |
| 4 | 24 V DC supply | 400 V in, breaker, 24 V PSU, protected branches, +24V / 0V rails, PE; potential overview report | cross-reference arrows as potentials, PE dashing, "Potential overview" report | ready (check the PSU symbol) |

### Motor circuits

| # | Title | What you draw / learn | RelayCAD features | Status |
|---|---|---|---|---|
| 5 | Start/stop latching circuit | Contactor with overload, E-stop, start/stop with seal-in, pilot lamps; coil on one sheet, contacts on another | contact mirror, device references (same IND), cross references | symbols done (overload relay) |
| 6 | Relay logic | Seal-in, interlocks, hand-off-auto selector, on-delay and off-delay timers | coils with delay, selector switch | symbols done (selector) |
| 7 | Forward / reverse | Two contactors with electrical interlock | contact mirror | ready |
| 8 | Star-delta starter | Three contactors, timer, overload; power and control | timers, contact mirror | ready |
| 9 | Soft starter | Bypass, run and fault signals, control by start/stop and PLC | soft starter power + control symbols | symbols done |
| 10 | VFD | Power side, control terminals, speed reference, shielded motor cable | VFD power + control symbols, cable plan | symbols done |
| 11 | Motor protection | Thermistor (PTC) relay, motor protection breaker, overload; PTC wired into the control chain and a PLC input | thermistor relay, PTC thermistor | symbols done |

### PLC

| # | Title | What you draw / learn | RelayCAD features | Status |
|---|---|---|---|---|
| 12 | PLC power and I/O layout | CPU, DI/DO modules, 24 V feed, addresses; the PLC I/O list | PLC symbols, `SPS` attribute, "PLC list" report | ready |
| 13 | Digital inputs | Push buttons, selector, 3-wire sensors, limit switches, field wiring to terminals | sensor symbols, terminals | symbols done |
| 14 | Digital outputs | Interposing relays, contactor coils, valves, lamps, fuse protection, suppression diodes | coils, solenoid valve, diode | ready |
| 15 | Analog I/O | 4-20 mA transmitters, 0-10 V speed reference, screening | transmitter symbols, cables | symbols done |

### Safety

| # | Title | What you draw / learn | RelayCAD features | Status |
|---|---|---|---|---|
| 16 | E-stop and safety relay | Two-channel E-stop into a safety relay, release contacts | safety relay symbols, E-stop symbols | symbols done |

### Terminals, cables, labels

| # | Title | What you draw / learn | RelayCAD features | Status |
|---|---|---|---|---|
| 17 | Terminal management | Strips for power, 24 V and field I/O; numbering; jumpers; PE terminals; terminal diagram | terminal tool, bridges, "Terminal diagram" report | ready |
| 18 | Cables and wire numbers | Cable plan, core markings, wire numbering, connection list, label list | cable tool, Electrical > Number wires, "Connection list" and "Label list" reports | ready |

### Layout and finishing

| # | Title | What you draw / learn | RelayCAD features | Status |
|---|---|---|---|---|
| 19 | Panel layout | 3D cabinet, mounting plate, DIN rails, ducts, devices as footprints, 2D view on a sheet | 3D Control cabinet, Insert > Cable duct, "Panel layout" footprints, layouts and viewports | symbols done (footprints are generic sizes) |
| 20 | Finish the project | Project check, auto-numbering, full documentation set, revisions, PDF / Excel / DXF export, a review checklist | Project > Check project, Number devices, Create / update documentation, exports | ready |

## What 1.5.0 already built (the symbol pack)

33 symbols from `tools/make_symbols_plc.py` (it only adds its own files):

- **13 Drives and starters:** VFD and soft starter (power part and control-terminal block), 3-pole
  overload relay with NC (95-96) and NO (97-98) contacts.
- **14 Relays and monitoring:** thermistor (PTC) relay with changeover contact, two-channel safety relay
  with release contact.
- **15 Sensors and field devices:** 3-wire proximity sensors (PNP, NPN), photoelectric sensor, PTC
  thermistor, limit and pressure switches (NO, NC), 3-position selector, 4-20 mA and 3-wire transmitters.
- **Panel layout / 01 DIN rail devices:** DIN rail and front-view footprints in real millimetres (MCB
  1/2/3-pole, motor protection switch, contactor, interface relay, 24 V PSU, PLC module, terminal block,
  VFD).

Conventions: a drive's power part is the main device and its control block an auxiliary device with the
same IND. Control-terminal pin names are generic and meant to be renamed. Footprints have no pins or
mask (never counted in lists) and use the attribute `DEV` for the designation; their sizes are typical
generic values.

## Still to do before or during the series

- **Check the symbols against IEC 60617 and the company's rules** before released drawings use them.
- **24 V PSU:** check that the existing "Power supply AC-DC" symbol suits tutorial 4 (DC output pins,
  PE). Add a dedicated 24 V DC PSU symbol if not.
- **Possible extra symbols** (not built): phase monitoring relay, cabinet thermostat / fan / heater,
  encoder, beacon, other selector variants, fuse terminal, motor with PTC.
- **Help menu:** 20 lessons will not fit a flat list. Group them into tracks (Foundations, Motors,
  PLC, Safety, Terminals, Panel) or add a lesson picker.
- **"Do it for me" buttons** for repetitive steps, as in tutorial 2 (the L2 and L3 rails), so videos
  stay short.
- **Lesson-to-lesson state:** each lesson should be able to start from a saved sample project, so a
  viewer can begin at any tutorial (tutorial 2 can only draw the motor starter for you today).

## How a lesson is built (for whoever implements them)

The engine and an example are in `relaycad_skin/tutorial.py` and `relaycad_skin/tutorial2.py`. A lesson
is a list of step dictionaries: `titel`, `text` (a string or a function, so it can follow what the user
did), `ziel` (where the yellow ring goes), `fertig` (when to move on), and optionally `vorher`,
`pruefen` (validate and undo a wrong placement), `hinweis` (live hint), `dialog_text` (text while a
dialog is open), `knoepfe` (buttons, which may run an action) and `nur_wenn` (skip when not needed).
Texts are English and German. `tests/test_tutorial.py` checks every lesson builds in all languages.

Lessons learned while building tutorials 1 and 2:

- **Detect state, not clicks.** The tour watches the program's own state (tool selected, element
  placed, sheet count, report sheets), so it never gets out of step with the user.
- **Validate positions.** Pins only auto-wire when they line up exactly, so undo and explain a symbol
  or junction placed off its target.
- **Switch back to the Select tool** before asking the user to double-click a device. With a placing
  tool active, a double-click places something instead of opening the device.
- **Quote the real on-screen words** with `tr()` keys (dialog buttons differ: the documentation dialog
  confirms with "Create", most others with "OK").
- **Menu paths with a slash** (for example "Create / update documentation") cannot be addressed by the
  MCP `invoke_menu` tool; open those dialogs another way when testing.
- The step count shown ("Step n of N") is fixed when the tour starts so it does not shift.

How the lessons were tested without clicking by hand: a throw-away launcher outside the repo started
RelayCAD with the MCP bridge on and added a `dev_exec` command that runs a snippet inside the app, so a
test script could set tool state exactly like a user (`app.aktives_werkzeug.set(...)`, `app._qv_vorgabe`,
`app._verbindung_platzieren(...)`), open dialogs, press their buttons with `press_button`, and take
screenshots. It is not in the repository on purpose, because it executes code.

## Open questions

1. Are tutorials 1 and 2 counted in the 20, or are there 20 new ones?
2. Is the running-project idea right, or should each tutorial be a standalone example?
3. Which designation convention (IEC 81346 letters or the company's own) should the template use?
4. Release cadence for the videos, and whether each lesson ships in its own RelayCAD release.
