# Plan: electrical CAD features still to build

This plan covers every ⬜ row of the *Electrical CAD feature list* in
[`.github/README.md`](../.github/README.md), plus the gaps found by comparing RelayCAD with
EPLAN Electric P8, SOLIDWORKS Electrical and SkyCAD Electrical. **Electrical engineering comes
first; fluid power (hydraulic and pneumatic) is last.**

Sizes are rough: **S** = a day or two, **M** = about a week, **L** = several weeks. They were
guessed from the code layout and the user guide, not from a design review.

Every item ends the same way: tests under `tests/`, entries in `docs/CHANGELOG.md` and
`CHANGELOG.en.md` (and the four-language strings in `relaycad/common/i18n.py`), the README
row flipped to ✅, and a tutorial step where the feature is something a user does by hand.

## Order

```
Phase A  a complete electrical symbol library
Phase B  reuse and automation       macros, I/O list import, single-line to multi-line, variants
Phase C  data foundation            ratings per type, revision control, function definitions
Phase D  checks and sizing          rule check, cable sizing, heat load
Phase E  panel                      footprints from the diagram, auto placement, harness lengths
Phase F  manufacturer catalogue, other ECAD formats, multi-user
Phase G  fluid power symbols        hydraulic and pneumatic (last)
```

Phase A comes first because every other feature draws on symbols. Phase B is next because it
is what saves a user the most time, and macros were asked for by name. Phases C to E need the
ratings and function data that C adds.

## What the comparison found

How this was done: the vendors' own pages for the three products (links at the end), compared
with the README feature list. Where a feature is known from general ECAD practice and not from
a page I read, it is marked *(general knowledge)*. The vendors' feature pages are marketing
summaries, so the detail of how each feature behaves has to be checked when it is built.

| Feature seen in | What it does | In RelayCAD? | Plan item |
|---|---|---|---|
| EPLAN | Window, symbol and page macros, macro projects, variants; insert with renumbering | no | B1 |
| SkyCAD Advanced | Import an I/O list from Excel and generate the PLC drawings | no | B2 |
| SOLIDWORKS | Single-line schematic translated into multi-line power, control and PLC schematics | no | B3 |
| SkyCAD Pro | Configuration management and design by systems / sub-assemblies | no | B4 |
| SkyCAD Pro, EPLAN | Revision control: rollback, open any version, compare versions | no | C2 |
| EPLAN | Function definitions: each symbol knows what it is (coil, contact, terminal ...) | partly (main / auxiliary role) | C3 |
| EPLAN *(general knowledge)* | Potential and signal tracking, voltage and current per potential | no | D1 |
| SkyCAD Advanced | Stacked (multi-level) terminals, pin-to-pin wiring lists | partly (terminals, connection list) | B6 |
| EPLAN *(general knowledge)* | Plug connectors with pins; device, terminal and cable navigators | no | B7 |
| EPLAN *(general knowledge)* | Pre-planning: plan devices and functions before drawing | no | B8 |
| EPLAN *(general knowledge)* | Translation of project texts into other languages | no | B9 |
| SkyCAD | "Intelligent PDF" (clickable cross-references and bookmarks) | no | B10 |
| SOLIDWORKS | Import your own parts and symbols; symbol wizard | partly (create device from selection) | A7 |
| SOLIDWORKS Professional | 3D cabinet with wire, cable and harness routing | partly (3D cabinet) | E3 |
| SkyCAD Pro | Wire harness tools | no | E3 |
| All three | Manufacturer parts catalogue | no | F1 |
| EPLAN | An API to extend the program | partly (MCP bridge) | B5 |

## Phase A: a complete electrical symbol library

Compared against what the shipped folders hold today (see the README symbol table) and the
categories of IEC 60617 that control and distribution panels use. The comparison is against
typical ECAD library coverage, not against the standard document itself. Each symbol needs
pins, a mask with the right role (main or auxiliary), and an entry in `symbols/README.md`;
they are built with `tools/make_symbols.py`. Every folder also gets a test that each symbol
loads and has its pins.

| Item | Symbols to add | Size |
|---|---|---|
| A1 Contacts and switches | on-delay and off-delay contacts (NO and NC), disconnector / isolator, load-break switch, key switch, foot switch, pull-cord switch, temperature, level and flow switches, 2-pole and 4-pole changeover | M |
| A2 Protection | circuit breaker 4-pole, moulded-case breaker, RCBO, arc-fault protection, fuse switch disconnector, surge arrester, thermal-magnetic motor protection with trip contact | M |
| A3 Coils and relays | relay coil (distinct from the contactor coil), latching / impulse relay, solid-state relay, solenoid, brake coil, contactor with its auxiliary blocks, plug-in relay with socket pins | M |
| A4 Motors, drives, sources | servo motor, stepper, generator, brake motor, two-speed (Dahlander), UPS, rectifier, 3-phase transformer, current and voltage transformers, DC power supply variants | M |
| A5 Measuring and signalling | energy meter, wattmeter, frequency meter, shunt, coloured indicator lamps, beacon, siren, display, push-button with lamp | S |
| A6 Sensors, safety, communication | PT100 and thermocouple, level, flow, encoder, inductive, capacitive and ultrasonic sensors, light curtain, safety door switch, two-hand control, safety PLC, Ethernet switch, fieldbus connectors (M8, M12, RJ45) | M |
| A7 Installation and panel parts | one-way and two-way switches, dimmer, distribution board, emergency lighting, data outlet, fuse and ground terminals, double-deck terminals, cable glands, fan, filter, heater, thermostat, cabinet light | M |
| A8 Symbol tools | a symbol wizard (draw once, pins and mask placed for you) and import of other users' symbols | M |

Fluid power symbols are not part of this phase (see Phase G).

## Phase B: reuse and automation

### B1 Macros (L)
EPLAN has four kinds, and they are the model to follow:
- **Window macro:** a selected area of a sheet (devices, wires, texts) saved as a file and
  inserted anywhere. This is the first thing to build.
- **Symbol macro:** one device with its attached parts.
- **Page macro:** whole sheets saved together and inserted as new sheets.
- **Macro project:** a project that holds your macros, so a company library is one folder.
- Behaviour to build: save a selection with *Edit > Save as macro*; insert from a macro
  browser with a preview; devices renumber on insert (the paste renumbering already exists);
  optional **variants** inside one macro (for example a 3-pole or 4-pole version); a per-user
  macro folder and a project macro folder.
- Tutorial: a lesson that saves the start/stop circuit as a macro and uses it for motor 2.
- Build order: window macro, then page macro, then variants, then the macro project.

### B2 I/O list import to PLC drawings (L)
Read an Excel or CSV I/O list (address, symbol, description, module) and generate the PLC
module drawings with the channels filled in, plus the PLC list. Round trip: edit the list,
re-import, and only the changed channels move.

### B3 Single-line to multi-line (L)
From a single-line sheet (the single-pole library already exists), generate the power circuit
as multi-pole symbols on a new sheet: breaker, contactor, overload, motor for each feeder,
keeping the device names so both views stay linked.

### B4 Design by systems and configuration management (L)
Group sheets into a reusable system (for example "motor feeder with VFD"), insert it with its
parameters (power, voltage), and keep named configurations of a project (options on or off).

### B5 Scripting (M)
A documented script interface (Python) for batch jobs: renumber, report, generate drawings.
The MCP bridge already exposes drawing commands; this adds a plain script runner and a short
manual with examples.

### B6 Terminal strip depth (M)
Stacked and multi-level terminals, strip templates (for example "X1 power: PE, L1, L2, L3, N"),
reserve terminals, and a pin-to-pin wiring list report.

### B7 Plug connectors and navigators (M)
A connector with numbered pins that can be placed on two sheets, and navigator panes for
devices, terminals and cables (list, search, double-click to jump to the symbol).

### B8 Pre-planning (M)
A table view where you list devices and functions before drawing them (name, type, function),
then place them from the list; the project check reports planned but undrawn devices.

### B9 Translation of project texts (M)
Collect every text of a project into a table, translate it into a second language, and switch
the drawing language without redrawing. Start with the four interface languages.

### B10 Intelligent PDF (S)
The project PDF with a bookmark per sheet and a clickable link on every cross-reference and
table-of-contents line.

## Phase C: data foundation

### C1 Ratings per type (M)
Extend the parts catalogue (`BauteilkatalogDialog`, `p.daten["bauteile"]`) with optional rated
voltage, rated current, rated power, power loss (W) and dimensions. Show them in the parts
list and Excel export, and ship a small starter catalogue for the symbols we provide so the
calculations work on the lesson projects.

### C2 Revision control (M)
A project revision list (letter, date, author, description) edited in *Project properties*,
feeding the title block revision fields and a revision report. Then: save a named snapshot of
the project, restore it, and compare two snapshots sheet by sheet (added, removed, changed
elements). An optional revision marker (cloud and triangle) on the sheet.

### C3 Function definitions (M)
Give every symbol a function class (coil, contact, terminal, motor, power supply, sensor,
PLC channel ...) next to the existing main / auxiliary role. The rule check, the parts
catalogue and the navigators use the class; existing symbols get one by default.

## Phase D: checks and sizing

### D1 Potentials and the electrical rule check (L)
Builds on the net builder that already feeds the connection list (`netz_aufbauen`) and the
project check (`pruefung.py`). First add **potential definition**: a supply point (L1, +24V,
0V, PE) carries its voltage into its whole net.
Rules, each switchable in the check dialog:
1. A net that joins two different supply potentials.
2. An output driving an output (two sources on one net).
3. A voltage mismatch: a device rated for 24 V DC on a 230 V AC net (needs C1).
4. A motor or load feeder with no protective device.
5. Coil and contact pins beyond the open-pin rule that exists today.
Start with rules 1 and 2: they need only the net.

### D2 Current and cable cross-section (M)
Per cable: load current from the connected device (C1) times a derating factor, the smallest
standard cross-section that carries it for the installation method, and the voltage drop for
the length (manual at first, from the layout once E3 exists). Tables in a data file so the
standard can change (IEC 60364 by default). It is a design aid, not a certified calculation;
the screen says so.

### D3 Heat load and cabinet sizing (M)
Sum the power loss of the devices in a panel (C1), compare with the dissipation of the
cabinet chosen from `relaycad/model/schrank.py`, and report "fits / needs cooling".

## Phase E: panel

### E1 Footprints generated from the diagram (M)
*Project > Generate panel layout* places a footprint for each device on a new sheet, with the
same names in the `DEV` field, from a footprint column in the parts catalogue. Devices with no
footprint are listed. Updating adds new devices, flags removed ones and keeps the positions
you moved.

### E2 Automatic placement on a plate (L)
Place the footprints rail by rail with 40 mm duct space and 20 percent spare, grouped by
feeder, and report what did not fit. Deterministic and undoable as one step.

### E3 Wire length and harness list (M)
Route each wire along the ducts between the placed devices, add a service loop, and write a
wire list (number, from, to, cross-section, colour, length). Feeds D2's voltage drop and a
harness (wire bundle) report.

## Phase F: catalogue, exchange, teams

- **F1 Manufacturer catalogue (L):** a catalogue file format (CSV or JSON) with manufacturer,
  order number, description, ratings, footprint and symbol; import in the parts catalogue;
  pick a catalogue part from a placed symbol and fill TYP, MAN and order number.
- **F2 Other ECAD formats (L):** a neutral XML or CSV export and import of devices, pins, nets
  and terminals first; then one real format with a round-trip test against a sample file.
- **F3 Multi-user (L):** project locking first (a lock file per sheet, shown in the sheet
  list); then a merge view comparing two copies of a sheet. Real-time co-editing needs a
  server and is out of scope unless you ask for it.

## Phase G: hydraulic and pneumatic (last)

New symbol folders (cylinders, valves with position boxes, pumps, filters, lines) built like
the electrical sets, and a net type "fluid" so the electrical rule check skips them (M for
the symbols, S for the net type). The IEC / ANSI symbol set switch (L) sits here too: a second
set of the common symbols in ANSI style, a *Project properties* standard setting and a *swap
symbols* command that keeps names and wiring.

## Tutorials for the features

**Rule:** a feature is not finished until its lesson exists. Each item above ships with a
hands-on lesson, written like lessons 3 to 20: it continues the running project (one sheet per
lesson), has steps that check what you did, and runs in all four languages. The lesson
numbers continue after the current series.

### Catch-up: features that exist today but no lesson teaches

Checked by searching the lesson code for each feature. Lessons 1 to 20 teach: placing symbols,
automatic wires, junctions and cross-reference arrows (lesson 2), sheets, the title block,
coordinate grid and parts catalogue, copy / paste / duplicate with renumbering, Number devices,
Find and Replace, the Properties palette, wire numbers, project check, terminals, cables, the
reports and Excel export, panel layout, 3D cabinet, ducts, layout viewport, command line.

These are in the app but are in no lesson (or only named in passing):

| Missing lesson | Features it would teach | Size |
|---|---|---|
| Your own symbol | draw a symbol, pins, the device mask (IND, MAN, TYP, PER), main and auxiliary role, *Create device from selection*, save to the block folder | S |
| Drawing and editing tools | line, polyline, circle, arc, rectangle, hatch, dimensions, trim, fillet, offset, array, stretch, scale, rotate, text, grips | M |
| Layers, blocks and attributes | layers and line weights, blocks with attributes, block list, explode, external references (XREF) | S |
| Single-pole drawings | single-pole representation, number of poles, the "12 Single-pole" library, the "evaluate single-pole" option | S |
| Function texts and terminal bridges | function text on layer F-Text in the lists, terminal appearances and bridges, PE and PEN nets drawn dashed | S |
| Import and export | DXF, DWG, PDF and image import, project as one DXF / DWG, PDF export, autosave and backup | S |
| Title block templates | save a drawing as a title block template, check title block fields, document font | S |
| Installation and floor plan | the installation symbols (sockets, luminaire), floor plan symbols, building tools | S |
| AI assistants (MCP) | what the bridge is, turning it on, a first drawing request | S |

### Lessons for the new features

Numbers are provisional; they follow the release order above.

| Lesson | Teaches | Comes with |
|---|---|---|
| Macros: save and reuse a circuit | window macro, insert with renumbering, the macro browser | B1 (1.9.0) |
| Macros: variants and sheets | page macros, variants, a macro project | B1 (1.16.0) |
| The new symbols | time-delay contacts, relay coils, protection devices in a working circuit | A1 to A3 |
| Motors, sensors and safety parts | servo, sensors, light curtain, safety door switch in a machine circuit | A4 to A7 |
| Your own symbol with the wizard | the symbol wizard and importing symbols | A8 |
| Ratings and revisions | ratings in the parts catalogue, revision list, snapshot, compare | C1, C2 |
| Function definitions | what a symbol is, and how checks use it | C3 |
| An I/O list becomes a PLC drawing | Excel import, regenerate after a change | B2 |
| From single-line to multi-line | generate the power circuit from the overview | B3 |
| Potentials and the rule check | supply points, the rules, fixing each finding | D1 |
| Cable sizing and heat load | cross-section, voltage drop, cabinet sizing | D2, D3 |
| Terminals, plugs and navigators | stacked terminals, strip templates, plug connectors, navigators | B6, B7 |
| Plan first, then draw | pre-planning table and placing from it | B8 |
| One project in two languages | translation of texts, intelligent PDF | B9, B10 |
| The panel builds itself | generate footprints, auto placement, wire lengths and harness list | E1 to E3 |
| Systems and configurations | design by systems, project options | B4 |
| Scripting | run a script that renumbers and reports | B5 |
| Catalogues, exchange and teamwork | manufacturer catalogue, other formats, locking | F1 to F3 |

Suggested order for the catch-up lessons: do the small ones (own symbol, layers and blocks,
import and export) in the release with Phase A, since a user who draws a new symbol should
find the lesson next to the wizard.

## Decisions I need from you

1. **Which manufacturers** for F1, and do you have the right to ship their data?
2. **Which other ECAD format** for F2: a neutral one, or a specific tool you exchange with.
3. **Multi-user:** is file locking enough, or do you need real-time editing?
4. **Standards:** is IEC enough for cable sizing, or do you also need NEC tables?
5. **Macros first:** do you want B1 before the symbol library (A), since macros are what you
   asked for by name? A can run alongside it: the symbols are drawing work, not program work.

## Suggested release steps

| Release | Contents |
|---|---|
| 1.8.0 | A1 to A3 (contacts, protection, coils and relays) |
| 1.9.0 | B1 window and page macros, with a lesson |
| 1.10.0 | A4 to A8 |
| 1.11.0 | C1 ratings, C2 revision control, C3 function definitions |
| 1.12.0 | B2 I/O list import, B3 single-line to multi-line |
| 1.13.0 | D1 potentials and the rule check, D2 cable sizing, D3 heat load |
| 1.14.0 | B6 to B10 |
| 1.15.0 | E1 to E3 panel |
| 1.16.0 | B4 systems and configurations, B5 scripting, B1 variants and macro projects |
| 2.0.0 | F1 to F3, then G fluid power and IEC / ANSI sets |

## Sources

- EPLAN macro types: [window and symbol macros](https://www.eplan.help/en-us/infoportal/content/Plattform/2022/Content/htm/macrosgui_h_makrosauswaehlen.htm), [macro boxes](https://www.eplan.help/en-us/infoportal/content/Plattform/2.9/Content/htm/macrosgui_k_makrokaesten.htm), [macro projects](https://www.eplan.help/en-us/infoportal/content/Plattform/2.9/Content/htm/macrosgui_k_makroprojekte.htm)
- EPLAN product page: [Electric P8](https://eplan.com/us-en/products/eplan-electric-p8.html) (macro technology, check runs, revision management, 2026 editions Basic, Advanced, Pro, Premium)
- SkyCAD Electrical: [features and pricing](https://skycad.ca/features.php)
- SOLIDWORKS Electrical: [Schematic](https://www.solidworks.com/product/solidworks-electrical-schematic), [Professional](https://www.solidworks.com/product/solidworks-electrical-professional), [what's new](https://help.solidworks.com/2025/english/WhatsNew/c_wn_electrical.htm)
