# Changes

## 1.8.13 (RelayCAD)

- Changing a wire's colour colours every wire and junction connected to it. Lesson 4 shows it.
- Wires follow when you move a symbol (drag, arrow keys, Move), and bend at right angles. Lesson 4 shows it.
- Fixed: a wire that drew itself can be deleted. It stays deleted until one of its two symbols is moved. Lesson 4 shows it.

## 1.8.12 (RelayCAD)

- Edit > Rotate is now a submenu: 90°, 180°, a typed angle, or around a picked point. A single symbol turns on the spot. Lesson 13 uses it.

## 1.8.11 (RelayCAD)

- Lesson 13 is new: you wire two push-buttons, a limit switch, a selector switch and two sensors into a PLC input card. It replaces the drawing shapes, which lesson 22 teaches.
- PLC modules: every supply option (M, L+ and M, 2× L+ and M, L+) is now also available on the same side as the channels, top or bottom.

## 1.8.10 (RelayCAD)

- PLC modules have a new layout: channels at the bottom with L+ and M at the bottom too. Lesson 12 uses it.
- New: **Blocks > Manage variants** lists every block of the library with its variants and previews, and filters to blocks without variants. Selected variants can be renamed, deleted, made the default or copied to other blocks, with undo. Export writes a variant package (`.relayvariants`); import shows what it will do first and replaces no variant unless you choose that. Lesson 11 shows it.

## 1.8.9 (RelayCAD)

- Fixed: the block attributes window showed German field names and internal codes (SPS, VP1_SYM) for PLC modules in every language. Lesson 12 has you comment a channel there.
- Block browser: size and attribute names of the chosen block are behind a Details switch, closed at first. Lesson 31 shows it.

## 1.8.8 (RelayCAD)

- PLC symbols have layout variants: channels on top or at the bottom, supply pins M, L+ and M, two of each, L+ only or none (CPU: top or bottom). Double-click a module to choose; channel addresses and comments are kept. Lesson 12 shows it.
- New PLC symbols: Siemens S7-1200 CPU 1214C (supply, inputs, outputs, analog), S7-1500 and ET 200SP digital modules, Allen-Bradley 1769-IQ16, IQ32, OB16, OB32 and OF4, each with layout variants.

## 1.8.7 (RelayCAD)
- New: sheets have a function (=) next to the installation location (+); a device, terminal or cable can set its own. The device windows show the full designation such as =A1+CAB1-K1. Cross-references, Show all uses, numbering, pasting and the project check tell devices apart by function and location: K1 in two places are two devices.
- New: the lists (devices, terminals, cables, connections, parts, plugs, PLC, labels, checklist, test certificate), the terminal, cable and plug drawings, label and netlist export, wire list, navigator and device list write the full designation such as =A1+CAB1-K1 where the same short tag occurs in more than one place; project check messages show it too. Devices in different places are no longer merged into one row. This also applies to projects that so far only use the sheets' installation location. Lesson 7 shows it in the device list.
- Fixed: a log file that is still open is closed before a new one is started (Windows could not rename it). Three tests that failed on Windows now pass.
- New: variant blocks for directional valves 2/2 and 3/2 (normally closed or open), 4/2, 5/2, 4/3 and 5/3 (16 Fluid power), with variants for actuation (solenoid, air pilot, hydraulic, button, lever, roller, pedal, spring) and centre positions.
- New: MCP tool and script command `create_block_variant` saves drawn elements as a named variant of a block, with pins and a device tag.
- Fixed: a block with a single variant keeps that variant's own name instead of showing "A" after the next one is added.
- New: library symbol "Hydraulic pump" (16 Fluid power) with 15 variants: fixed and variable, reversible, case drain, pressure compensated, load sensing, pump-motor, electric motor driven, hand pump, double pump and compressor. Double-click the pump to choose; the names follow the interface language.
- New: variant blocks for single-acting and double-acting cylinders (16 Fluid power): spring return or extend, cushioning, through rod, magnetic piston, telescopic and more.
- New: variant blocks for relief, reducing, sequence and counterbalance valves, throttle and flow control valves, check valves (also pilot operated) and one-way flow control valves (16 Fluid power).
- New: variant blocks for hydraulic and pneumatic motors (fixed or variable, one or two directions), air compressor and vacuum pump (16 Fluid power).
- New: variant blocks for filters (drain types, clogging indicator), accumulators (gas, spring, weight), coolers, heaters and the air preparation unit (16 Fluid power).
- New: variant blocks for push-buttons and latching switches (mushroom, key, turn and more), PNP and NPN sensors, and three-phase motors with brake, encoder and separate fan.

## 1.8.6 (RelayCAD)
- Changed: the Project menu is grouped into sub menus (Sheets, Devices and terminals, Control cabinet, Calculations, Export and compare, Project settings).

## 1.8.5 (RelayCAD)
- Fixed: tutorial 11 explains the base point and sends you back to your sheet after copying, instead of asking for a new one.
- Fixed: a tutorial step reached with Back offers Next.
- Changed: shorter tutorial names in the Help menu.

## 1.8.4 (RelayCAD)
- Changed: tutorial 11 teaches block variants instead of duplicating, renaming and deleting sheets.
- Fixed: a block with variants but no attributes opens on double-click, also a copy placed before the variant was added.

## 1.8.3 (RelayCAD)
- Changed: the About window says that RelayCAD is a fork of KatieCAD (© Merecete).
- New: SVG export of the open sheet (File > Export) and of the whole project (one file per sheet).
- New: Project > Export PLC tags writes files for TIA Portal, Studio 5000, TwinCAT and CODESYS.
- New: Project > Export labels: one row per label for devices, terminals, cables and wire ends (Excel or CSV).
- New: findings of the project check can be ignored and restored; the project file remembers it.
- New: a command line without a window to check and export (python main.py --cli, installed RelayCAD.exe --cli).
- Fixed: multi-line from single-line, the panel layout and the I/O list import put their symbols on the page, not below or beside it.
- Fixed: the cable cross-section screen named the standard of the heat-load calculation.

Merged from KatieCAD 1.2.4 to 1.2.6 (© Merecete); RelayCAD keeps its file formats and does not rename sheet files by itself:
- New: DXF/DWG as real file formats (open, save, layouts and 3D bodies), control cabinet bar with cable duct, company logo in the title block, 15 more symbols.
- New: Project > Export lists (Excel, OpenDocument, CSV) replaces the separate CSV and Excel commands.
- Changed: faster 3D (graphics card), view cube with two rings, zoom in 3D; better trim and break; many fixes.
- Fixed: lessons placed devices above the page when started on a larger sheet than the one drawn on.
- New: the tutorials also frame the menu entry itself once the menu is open, not only the menu heading.
- Fixed: a garbled sentence on the first card of lesson 10.
- Changed: the side bar and the block browser are no longer hidden; they collapse to a thin strip at the edge with an arrow to expand them.
- New: end stops, end plates and partition plates of terminal strips can be counted in the parts list (Project > Terminal strip from template).
- New: terminal, cable and plug drawings as documentation sheets.
- New: wiring checklist for the workshop, as a documentation sheet and table export.
- New: panel report with duct fill, heat map, drill list and NC program (Project > Panel report).
- New: design aids for short circuit/selectivity and safety functions (ISO 13849), and an IEC 60364-6 test record in the documentation.
- New: three example projects of rising difficulty under examples/projects.
- New: the project check reports unconnected pins and wire ends that only touch another wire.

## 1.8.2 (RelayCAD)
- New: Help > User guide opens the guide (English) in its own window, with chapters and search; the guide now lists the newer project tools.
- Removed: the symbol Pilot lamp, a near duplicate of Indicator Lamp. Drawings that already contain it keep it.

## 1.8.1 (RelayCAD)
- New: a small jump is drawn where wires cross without being connected (on by default, Electrical menu).
- New: wire numbers sit centred in the line, which is broken around them, and move along the wire rather than sit on a crossing or jump.
- New: right-click a wire number to lock or unlock it; locked numbers are kept by renumbering and not used again.
- Fixed: a wire ending on the centre of a junction is connected to it, also for wire numbers.
- Fixed: Height and Angle in Properties are translated; changing the display setting redraws at once.
- Changed: the tutorial explains the numbers under a coil; the contact mirror is described as an option.
- New: the block browser bar has a row of quick buttons above the search field with the eight symbols you placed most recently or use most (kept on this computer only).
- Fixed: the cable table for installation method E held the values for two loaded conductors and rated three-phase cables 5 to 9 % too high. Check cross-sections calculated with method E in 1.8.0 again.
- Fixed: busbar taps placed before 1.8.0 are one net too, without placing them again.
- Fixed: the scripting module and its examples come with the installed program; lesson 45 names the right command.
- Fixed: the two scripting examples of lesson 45 stopped with an error (wrong element after automatic wiring; a sheet without wires).

## 1.8.0 (RelayCAD)
- Fixed: the library PLC modules carry their PLC attributes, so the PLC list and I/O import find them.
- Fixed: the three pins of the busbar tap are one net. A tap already on a drawing has to be placed again.
- Fixed: tutorial highlights near the window edge are drawn and their card is placed; the symbol wizard shows the role in the interface language.
- New: 30 hand-drawn symbols (Phase A1 to A3, tools/make_symbols_a.py, additive: never overwrites an existing file): 2-pole changeover, load-break switch 1- and 3-pole, key, foot and pull-cord switches (NO and NC), level and flow switches, moulded-case breakers 3- and 4-pole, thermal-magnetic breakers, arc-fault protection, fuse switch-disconnectors 3- and 4-pole, motor protection switch trip contacts, relay coil, latching and impulse relay, solid-state relay, solenoid, brake coil, contactor with auxiliary block and plug-in relay with socket. tests/test_imported_symbols.py puts each into a circuit and net-traces it.
- New: **macros (B1, window macro).** Edit > Save as macro ... saves the selection as a file, Edit > Insert macro ... places it like a paste, and devices are renumbered (K1 -> K2). One folder for the user and one for the project. Page macros, variants and macro projects follow.
- New: **net rules in the project check (D1, first two rules).** A net that joins different potentials (L1 and N, +24V and 0V; potentials are cross-reference arrows named after a potential) and several outputs (PLC outputs Q0.0, sensor output OUT) on one net are reported as errors. The rules can be switched off with pruefe(netz_regeln=...); a switch in the check dialog and voltage ratings per device follow with C1 and C3.
- New: **PDF with bookmarks and cross-reference links (B10).** The project PDF has a bookmark per sheet, and every cross-reference arrow jumps to the sheet holding its counterpart when clicked. 
- New: **ratings in the parts catalogue (C1).** The catalogue holds voltage, current, power, power loss and size per type (typed as printed on the part: 0,75 kW, 500 mA). The parts list shows voltage, current and power. The button "Add standard parts" adds a small catalogue of generic parts (breakers, contactors, power supply, PLC modules, motors ...) so the calculations work on the tutorial projects; existing entries are never changed. The values are typical, not a data sheet.
- New: **cable cross-section and voltage drop (D2)** and **heat load and cabinet size (D3)**. Project > Calculate cable cross-section: from current, length, voltage, installation method (B1, C, E), ambient temperature and bundling it gives the smallest cross-section that carries the current and keeps the voltage drop under 5 %. Project > Check heat load and cabinet: adds up the power loss from the parts catalogue (C1) and names the smallest cabinet in the list that needs no cooling (simplified method of IEC/TR 60890). Both say on screen that they are a design aid, not a certified calculation. **The tables in relaycad/electrical/kabel_tabellen.json were entered from the published values and must be checked against the standard before use.**
- New: **snapshots (C2, revision control).** Project > Snapshots: save the state of the project under a name (with author and description), compare two states or a state with the project now sheet by sheet (new and removed sheets; added, removed and changed elements, devices matched by their designation) and restore a state. The current state is saved automatically before a restore, so a restore can itself be undone. The files are in the project folder under schnappschuesse/. The revision list in the title block and revision clouds follow.
- New: scripting interface for batch jobs: `python -m relaycad.script_api script.py` drives the open window through the automation bridge (`rc.draw_line(...)`, `rc.fuer_jedes_blatt(...)`). Examples in `examples/scripts/`, guide in `docs/SCRIPTING.md`.
- New: pre-planning (Project > Pre-planning): a table of the planned devices with status open/drawn, CSV import and export; "Place" starts inserting the symbol. The project check reports devices planned but not drawn (warning) and drawn but not planned (hint).
- New: translate project texts (Project > Translate texts): all free texts in a table with a column per language, CSV import/export and a PDF language for the project. The drawing stays unchanged; only the project PDF print uses the translation (texts in layouts and attributes not yet).
- New: import an I/O list (Project > Import I/O list): CSV or Excel (.xlsx) with address, symbol and comment. PLC modules already on the sheet get symbol and comment (only changed channels are touched, a second import changes nothing); for channels without a module RelayCAD places matching modules from the library. The PLC list reads the values.
- New: terminal strip from template (Project > Terminal strip from template): built-in templates (power, 24 V, motor feeder ...), own templates from a selection, reserve terminals (type RES) and numbering. Stacked terminals are still open.
- New: function classes for symbols (coil, contact, switch, protective device, motor, load, indicator, supply, drive, PLC, terminal, connector, sensor ...), derived from the name and the library group; the block attribute FUNKTION overrides them. New net rule in the project check: a motor, drive or load with no protective device in its feeder (warning; paths that leave the sheet through a cross reference are not judged).
- New: the net rules of the project check can be switched on and off one by one in the check dialog.
- New: multi-line from single-line (Project > Multi-line from single-line): the single-pole symbols of a sheet (breaker, fuse, motor protection, motor ...) become the multi-pole power circuit per feeder on a new sheet, with the same device names and values, wired pole by pole. Feeders whose pole counts differ are reported and not wired.
- New: project navigator (Project > Navigator): devices, terminals, cables and connectors of the whole project in one searchable list; double-click jumps to the symbol.
- New: systems and configurations (Project > Systems, Project > Configurations). A sheet can be saved as a reusable system with parameters (placeholders like {N} or {POWER} in texts and device fields) and inserted again with its own values. Options, sheet assignment and named configurations: the project PDF print leaves out the sheets of options that are off. The CSV and Excel list exports follow the active configuration too; the project DXF/DWG export does too.
- New: panel layout from the diagram (Project > Generate panel layout): a footprint for every device (contactor, breaker, power supply, drive, PLC module, terminal strip ...) is placed on a panel sheet with the device name in the DEV field. The footprint comes from the new "Footprint" column of the parts catalogue, else from a default assignment. Running it again adds new devices, keeps the ones you moved and reports removed ones. Placement is simple (rows from left to right); automatic placement on the mounting plate (E2) is still to come.
- New: automatic placement on the mounting plate (Project > Arrange layout on mounting plate): footprints rail by rail, 40 mm of duct between rails, 20 percent of every rail free, devices of one circuit sheet together; what does not fit is reported. One undo step for the whole arrangement.
- New: wire list with lengths and harness (Project > Wire list with lengths): every wire of the diagram with colour (PE green-yellow, N/0 V blue, +24 V red, else black), cross-section and an estimated length from the footprints on the panel sheet (distance between device centres plus 100 mm of loop at each end), plus the bundles per device pair; CSV export. The length is an estimate, not a path routed through the ducts.
- New: manufacturer catalogue (CSV or JSON with type, manufacturer, order number, description, ratings, footprint and symbol): import in the parts catalogue ("Import catalogue file"; parts already there stay as they are) and Project > Catalogue part for selection: pick a fitting part and its type and manufacturer go into the device mask. New columns Footprint and Symbol in the parts catalogue.
- New: neutral netlist (Project > Export netlist (XML), Project > Compare with netlist): devices with pins, terminal strips and nets as documented XML; the comparison shows what differs between project and file (devices, pins, terminals, nets). A real third-party format with a round-trip test against a sample file is still missing.
- New: sheet locks for teamwork (Project > Sheet locks): whoever edits a sheet locks it (lock file in the project folder with name, computer and time; stale after 12 hours). Also Project > Compare sheet with a copy: shows what another copy of the sheet added, removed or changed. Locks are advisory; opening a sheet that a colleague has locked shows a note in the status line; real-time multi-user editing is not included.
- New: project check rule 3 (voltage): warns when a device whose parts-catalogue entry has a rated voltage sits on a potential of another voltage (e.g. a 230 V coil on +24V, or AC and DC swapped). Mains phases L1/L2/L3 are not judged because the plant voltage is not known.
- New: project check rule 5 (coil and contact): warns about a contact with no coil or driving device of the same identifier (same installation location, across sheets) and about a relay coil with no contact. Devices without a numbered identifier (e.g. "-K") are not judged. Every net rule can be switched in the check dialog.
- New: lesson 32 "The rule check" (Help > Tutorials > Data and checks) for the net rules of the project check.
- New: multi-level terminals: Project > Stack selected terminals turns the selected terminals into the levels of one terminal (same strip and number, level mark E2, E3 ... in the box). The project check does not report the same number on different levels as a duplicate; the terminal list shows the level as "3 (E2)". The level is saved in the file.
- New: revision cloud: Project > Revision cloud around the selection draws a cloud around the selected elements and a triangle with the last index of the revision table (project properties).
- New: **fluid power** (folder 16 Fluid power, 33 symbols after ISO 1219-1, IEC only): compressed-air and hydraulic sources, filter, pressure regulator, service unit, tank, exhaust, compressor, hydraulic pumps, hydraulic and pneumatic motors, cylinders (single-acting, double-acting, cushioned), rotary actuator, 2/2, 3/2, 4/2, 5/2 and 5/3 directional valves with solenoid, spring, push button or roller, check, throttle, shuttle, dual-pressure and pressure relief valves, pressure gauge. The function class "fluid" keeps them out of the electrical rules of the project check; valve coils (Y...) no longer count as relay coils without a contact. No separate net type yet.
- New: lesson 33 "A pneumatic circuit" (Help > Tutorials > Fluid power).
- New: **symbol wizard** (Blocks > Symbol wizard): enter the pin names for each side and the wizard puts the pins on the 2.5 mm grid (with a stub line, pointing outward) and adds the device mask, either around a selected drawing or as a new rectangle device; the normal "create block/device" flow follows. With lesson 34 "Your own symbol with the wizard".
- New: lessons 35 to 44 (Help > Tutorials): I/O list, single-line to multi-line, pre-planning, systems and configurations, ratings/snapshots/revisions, cable and heat load, terminal strips, panel, languages, catalogues/exchange/teamwork. They guide you through the menus and explain the steps; they do not yet check what you did. A scripting lesson is missing (see docs/SCRIPTING.md).
- New: plug connectors in parts: a connector (X...) may be drawn on several sheets as long as each part shows other pins; the project check no longer reports it as a duplicate. The connector overview lists the parts under one designation.
- New: Export netlist (Project menu) can also write the KiCad netlist format (file type .net), an open text format with devices, pins and nets.
- New: the sheet list shows a lock sign when a colleague has locked the sheet.
- New: fluid nets: a line with only fluid power symbols on it is a fluid net (air or oil line) and gets no wire number. The table of contents of the project PDF is clickable (each row jumps to its sheet), and the project DXF/DWG export follows the active configuration. Lesson 45 on scripting.
- New: tutorial series 3 (new features): lesson 30 (the new symbols) and lesson 31 (macros), Help > Tutorials: new features series.

## 1.7.36 (RelayCAD)
- New: 42 symbols from the QElectroTech element collection (CC BY 3.0) and Schematico (MIT), each credited in symbols/THIRD_PARTY_SYMBOLS.md: transistors, thyristor, triac, MOSFET, IGBT, photodiode, potentiometer, heating element, current and voltage transformers, DC-DC converter, power inverter, energy meters, hour, frequency and watt meters, 4-pole breaker and switches, fuse-disconnectors, generators, a 6-terminal motor, thermostats, thermocouple, horn, bell, valve actuator, pilot lamp, buzzer, bonding, protective earth, busbar tap and connectors. Each was wired into a circuit and net-traced before it went in.

## 1.7.35 (RelayCAD)
- New: five symbols in the contacts folder: NO and NC contacts with on-delay and with off-delay, and a push-button with one NO and one NC contact. They are converted from the QElectroTech element collection (CC BY 3.0) and credited in symbols/THIRD_PARTY_SYMBOLS.md.
- Fixed: "Show all uses..." now has Spanish and French texts.
- Docs: research sources document, and import tools for symbols from other projects (tools/import_elmt.py, tools/import_schematico.py).

## 1.7.34 (RelayCAD)
- New: a second tutorial series, the CAD tools series (lessons 21 to 29), for features that were in the program but in no lesson: drawing and editing tools, layers, blocks and attributes, your own symbol with pins and device mask, single-pole drawings, function texts, terminal bridges and PE, import and export with autosave and backup, title block templates, installation and floor plan, and the AI assistant bridge. Help > Tutorials: CAD tools series.
- Docs: the feature plan describes a third series for the features still to build.

## 1.7.33 (RelayCAD)
- Changed: lessons 8 to 11 use more of the program. Star-delta copies the contactor with Copy precisely, renames the copies, changes the delay with Find and Replace and runs the project check. Soft starter and drive edit a device in the Properties palette, use cross-references and number the wires. Motor protection pastes the feeder from lesson 7. The PLC lesson moves an address block with Find and Replace and uses the project check.

## 1.7.32 (RelayCAD)
- Changed: lesson 3 now has you use the command line: type a line with L and @50,0, a rectangle with REC, undo with U, then open the full command list with F1.

## 1.7.31 (RelayCAD)
- New: **lesson 17, the control cabinet in 3D** (size the cabinet from the panel layout, build it with the cabinet tool, check plate, depth and plinth in 3D) and **lesson 18, ducts and a layout sheet** (draw and join cable ducts, put the plate on a layout sheet at 1:5).
- Changed: the series is shorter and tighter, 18 lessons (3 to 20). Soft starter and VFD are one lesson (9), digital inputs and outputs are one (12), terminals and cables are one (15). Later lessons were renumbered; the parts list is now lesson 19 and finishing the project lesson 20.

## 1.7.30 (RelayCAD)
- New: **lesson 20, parts and bill of materials**: two identical motors share one type, the parts catalogue holds manufacturer and order number once, and the parts list counts them (quantity 2). Excel and CSV export for purchasing.
- Changed: lesson 19 (panel layout) ties the footprints to the device names of the circuit sheets. The closing lesson is now lesson 21.

## 1.7.29 (RelayCAD)
- Changed: **the tutorial series is one running project.** Lessons 4 to 19 no longer start from an empty drawing: each adds a sheet to the project from lesson 3 (an empty sheet is reused, otherwise you add one with +).
- Changed: **lesson 6 is now "a second motor"**: copy the start/stop circuit onto a new sheet, watch the devices renumber themselves, fill in a type, and add an on-delay timer whose contact points back at a coil on another sheet.
- Changed: **lesson 7** duplicates the contactor with Ctrl+D instead of fetching it again, explains the contact mirror under a coil (it is drawn by RelayCAD, nothing to place or delete), and adds wire numbering and the project check.
- Changed: lesson 5 explains the contact mirror the first time it appears.

## 1.7.28 (RelayCAD)
- Fix: the tutorial card can be dragged while a device dialog is open, and it keeps clear of the dialog.

## 1.7.27 (RelayCAD)
- New: a small button at the bottom right collapses and expands the status and view bars (the setting is remembered).

## 1.7.26 (RelayCAD)
- Fix: tutorials 3 to 20 place their devices higher on sheets taller than A4.

## 1.7.25 (RelayCAD)
- Fix: in the command line, `150,80` after the first point is a position (it was read as the length 150.80). Decimals use a dot.
- Fix: tutorial 5 builds the circuit near the top of the sheet; the placing hints name the fields as the dialog does.

## 1.7.24 (RelayCAD)
- New: **Help > Using the command line** opens a short guide; the command line card in tutorial 3 points to F1 for all commands.

## 1.7.23 (RelayCAD)
- New: a link to the GitHub project at the bottom right of the window.

## 1.7.22 (RelayCAD)
- Fix: the attributes dialog of a device shows full field names (Device tag, Manufacturer, Type, Rating) instead of IND, MAN, TYP, PER.

## 1.7.21 (RelayCAD)
- Changed: **the tutorials follow the workspace tabs.** Tutorial 1 explains the tab strip (menus, toolbars and side panels follow the tab) and asks for the Electrical schematic tab; tutorial 2 and lessons 3 to 19 do the same before they use the Electrical menu, the Electrical tools or the symbol bar. The yellow ring finds the Select arrow on every tab, the symbol bar only where it is shown, and the Insert menu when the Frame button is not on a toolbar. Lesson 19 says which tab holds the 3D menu and the duct tool.

## 1.7.20 (RelayCAD)
- New: the workspace tabs now run the whole window. **Menus follow the tab**: Electrical only on the Electrical tab, 3D only on the 3D tab, the building items of the Insert menu only on Building, Blocks on 2D and Electrical; File, Project, Edit, View, Format, Settings and Help are always there. The **3D tab opens the 3D view** and leaving it returns to the sheet (and switching the 3D view by hand selects the tab). The **block browser** is shown on 2D and Electrical and closed on Building and 3D; your chosen side is remembered.
- Changed: the bottom status bar keeps OSNAP, SNAP, ORTHO and GRID. Dotted grid, line weights, grid spacing and snap spacing moved to the Format menu (EPLAN style; Classic keeps them).
- Tutorial 3 text updated accordingly.

## 1.7.19 (RelayCAD)
- New: **Format menu** (between Electrical and 3D) in the EPLAN-style interface. Layers, active layer, line type, line weight, colour, unit, scale and zoom moved there from the two toolbar rows, which are gone. Options of the current tool (circle, text, dimension...) still appear under the toolbars. The classic interface keeps its rows.

## 1.7.18 (RelayCAD)
- New: **workspace tabs** above the toolbars (EPLAN style): *2D drawing*, *Electrical schematic*, *Building*, *3D* and *All*. Each tab shows only its own toolbar, so the screen is no longer full of buttons. The Select arrow is on every bar. The tab is remembered, choosing a tool from a menu or a tutorial switches to the tab that holds it, and *All* gives the old layout with every bar. The classic interface is unchanged.

## 1.7.17 (RelayCAD)
- New: **pasted and duplicated devices are numbered automatically.** Copy a circuit with Q1, K1 and M1 and the copy becomes Q2, K2 and M2 (the next free number in the whole project). Contacts follow their coil. A lone contact copied next to its coil keeps its designation, and designations without a number (-K) are still handled by Number devices automatically. The status bar shows what was renumbered.

## 1.7.16 (RelayCAD)
- Fix: **the Free wire tool now creates the junction by itself** when a wire ends on another wire (for example a drop from a busbar): the busbar is split there and a dotted T-junction is placed. A point that is a little beside the wire is moved onto it.
- Fix: **arrow keys did not move the selected component** when the command line at the bottom still had the keyboard focus (which happens after drawing or pasting). They now move it as long as nothing is typed in the command line.

## 1.7.15 (RelayCAD)
- New: **Free wire tool** (Electrical toolbar and menu). Draws wires by hand, point by point, snapping to the grid, without needing connection points. Each click adds a straight wire from the previous point; ESC ends the chain. Turn Ortho on for horizontal/vertical only.

## 1.7.14 (RelayCAD)
- Fix: **wire corners were too big on small offsets.** When the pins are less than 5 mm out of line, the Wire tool now uses shorter corner arms, so the corners no longer stick out past the wires.

## 1.7.13 (RelayCAD)
- Fix: **the Wire tool still drew a diagonal when the pins were only a few mm out of line** (for example pin 4 and N, 2 to 3 mm apart). Any offset over 0.5 mm is now routed at right angles; for offsets under 5 mm the two corner arms overlap a little. Pins within 0.5 mm of each other get a straight wire.

## 1.7.12 (RelayCAD)
- New: **click and drag moves objects.** Press on an object and drag: an unselected object moves on its own, a selected object moves the whole selection. It follows the grid snap and Ortho. A click without dragging still selects or deselects as before; dragging from empty space still draws the selection window, and grips still edit.
- New: **arrow keys move the selection**: one snap step per press (1 mm when the grid snap is off), Shift = five steps, Ctrl = 1 mm. Not while typing in a field or while a drawing tool is active. Every press is one undo step.
- Change: **the Wire tool routes wires at right angles.** Click two pins and the wire is drawn horizontal and vertical (down, across on a grid line, down; or an L when there is little room; a straight wire when the pins are in line) with corner junctions, so every piece counts as connected. The preview shows the route. In the tutorials a routed wire counts as one wire.

## 1.7.11 (RelayCAD)
- New: **search field in the block browser** (docked bar and dialog). Type "fuse" and every block whose name or folder contains it is listed, from all folders; clicking the folder list again ends the search.
- Fix: **the Wire tool had no button or menu entry**, so tutorials that say "click the Wire tool" could not point at it. It is now the second icon of the Electrical toolbar and in Electrical > Draw wire; the tutorial ring highlights it.
- Fix: **blocks listed twice** (the same block as .relayblock and .katieblock after an update). Each block is listed once, and the installer now replaces the symbol library completely.
- Device and terminal dialogs show full field names instead of abbreviations (Device tag, Manufacturer, Type, Rating ...).

## 1.7.10 (RelayCAD)
- Change: the device and terminal dialogs show full field names instead of abbreviations: Device tag, Manufacturer, Type, Rating, Terminal number, Cable tag (in German, English, Spanish and French). The stored data and reports are unchanged. Tutorial wording follows.

## 1.7.9 (RelayCAD)
- Fix: **title block values stay inside their cell.** A value such as a date is now shrunk to fit even in templates that have no vertical line between two fields (the next field on the same row ends the cell), and the width is measured with the font the text really uses.
- The Page setup box in the sheet properties is tidier: aligned rows and equal-width buttons, no light-grey frame.
- Fix: tutorial 3, step "Add a second sheet", now completes as soon as the project has two drawing sheets, also when the sheet was added earlier.

## 1.7.8 (RelayCAD)
- Change (EPLAN style): **the toolbar is lighter.** Sheet size, Page view, Frame + title block, Clear sheet and the background and grid colours moved into the sheet properties (F2, "Page setup" box), because you set them once per sheet. Without a project, F2 opens just the Page setup. The Classic style keeps them on the toolbar.
- Tutorial 3 now also explains the bars at the bottom (coordinates, OSNAP, SNAP, ORTHO, GRID, DOTTED, LWT, grid and snap spacing, command line).

## 1.7.7 (RelayCAD)
- Change: **Tutorial 3 reworked.** It now explains the screen (sheet list, Page vs. Layout1), names and types the first sheet, fills in the plant data, inserts the frame and title block, adds a second sheet that inherits them, places the coordinate grid on the circuit sheet and introduces the device navigator. Each step has a skip button.
- Lesson 4's "empty sheet" check ignores a copied coordinate grid.

## 1.7.6 (RelayCAD)
- New: **Interface style** (Settings > Interface style). **EPLAN style** is the default; **Classic** brings back the original interface at any time, without a restart. Nothing is removed in either style; the style only decides what the interface shows.
- New (EPLAN style): **device navigator** at the bottom of the sheet list. It lists the devices of the open sheet (tag and type, sorted K1, K2, K10 ...); double-click selects a device and centres it in the drawing.
- New (EPLAN style): **sheet types now do something.** Choosing "Panel layout" in the sheet properties sets grid and snap to 10 mm; "Circuit diagram" and "Overview" use 5 mm. A new sheet copies the coordinate grid only from a circuit diagram sheet (frame and title block always).
- The Classic style hides the Type column, the location header rows, the device navigator, the hint line next to the view buttons, and calls the view "Model" again; new sheets start blank, as before.
- Macros: no separate macro feature was added. RelayCAD's Blocks (Blocks menu: save a block/device to a file, load it again, symbol folders) are the closest existing thing to EPLAN's window macros.

## 1.7.5 (RelayCAD)
- Change: **a sheet is a page, like in EPLAN.** The view button "Model" is now called **Page**, and the hint says that Layout is an advanced, optional print page. Nothing was removed.
- New: **a new sheet starts with the frame, title block and coordinate grid of the sheet you were on** (not when that sheet is a report sheet).
- New: **Frame + title block** can now be inserted in the Page view too (Insert menu and a button in the page toolbar), not only in a Layout.
- New: the sheet list shows a header row wherever the **location** changes, so sheets are grouped by plant location. The sheet order is not changed.
- Tutorial 3 uses the new names.

## 1.7.4 (RelayCAD)
- Change: **Every sheet is a page of its chosen size.** Page view is now on for all sheets, including older ones that still showed the endless grid; turn it off under View if you want the old behaviour (the choice is remembered per sheet). When an older sheet is opened and some of its objects lie outside the page, the status bar says how many, because those are not printed in full.
- New: the sheet list has a **Type** column that shows the sheet type chosen in the sheet properties (it is only a label).
- New: a one-line hint next to the Model / Layout1 buttons says what each view is.
- Change: Tutorial 3 now starts with "How RelayCAD is organised" (project, sheets, Model, optional Layout), explains the coordinate grid in plain words, and says what the sheet type is.
- Fix: printing the whole project skips empty drawing sheets again (and reports them) also in page view.

## 1.7.3 (RelayCAD)
- New: **The tutorial card can be moved.** Drag it by its text and it stays where you put it for the rest of the tour, so you can move it out of the way. When a menu is open the card also keeps clear of it.
- Fix: tutorial steps that ask you to name the first sheet (Tutorial 2 and the PLC series) and to fill in the plant data now complete by themselves when the sheet is already called that, or the plant and customer are already filled in. Before, the step waited for a change that could never happen.

## 1.7.2 (RelayCAD)
- New: **Back button in the tutorials.** Every step card has a Back button that returns to the previous step (the step then waits for you to press Next instead of moving on by itself).
- Fix: the tutorial card no longer covers an open menu. It now moves to the right of the dropdown so you can still click the menu items (for example Project > Project properties).

## 1.7.1 (RelayCAD)
- Fix: **Title block text now fits its cell.** A long value (a long drawn-by name, title or sheet name) is made smaller automatically so it stays inside its field instead of running into the next one.

## 1.7.0 (RelayCAD)
- New: **Page view.** The drawing area now shows the sheet you chose (A4, A3, A2, A1 or A0) as a white page of exactly that size, with the grid on the page only and a dark surround, instead of an endless grid. Pick the size next to "Page view" in the Model toolbar (View > Page view turns it on or off). Anything you put outside the page is shown faded and is **not printed or exported**: PDF, Print and Print project cut the page at its edge, and DXF/DWG leave out what lies completely off the page. Exports keep the sheet size you selected (a 1:1 page, no more fitting to the drawing). The frame and title block of the layout are shown on the page and printed with it. Zoom Extents fits the page. New drawings and new project sheets start in page view; older files open as before (switch it on under View). The Layout view uses the same white sheet on a dark surround.
- Change: layouts that have viewports are composed on paper exactly as before; page view applies to sheets without viewports.
## 1.6.0 (RelayCAD)
- New: **Tutorials 3 to 20, the PLC-controls series** (Help > Tutorials: PLC controls series, grouped into six tracks). Every lesson is a guided tour inside the program with the yellow ring and card, and a "place it for me" button on every placing step. *Foundations:* 3 project template (title block, plant data, coordinate grid, designation scheme), 4 the 24 V DC supply. *Motor circuits:* 5 start/stop with a latching contactor, 6 relay logic and timers, 7 forward/reverse, 8 star-delta starter, 9 soft starter, 10 variable frequency drive, 11 motor protection with a thermistor relay. *PLC:* 12 power and I/O layout, 13 digital inputs, 14 digital outputs, 15 analog I/O. *Safety:* 16 E-stop and safety relay. *Terminals and cables:* 17 terminal management, 18 cables and connection lists. *Layout and finishing:* 19 panel layout, 20 finish the project (check, number, document, export). The lessons use the symbol pack of 1.5.0 and end with a button that starts the next lesson. The plan is in docs/TUTORIAL_PLAN.md.
- Change: Tutorial 2 now ends with a button that starts Tutorial 3.

## 1.5.0 (RelayCAD)
- New: **PLC-controls symbol pack** (33 symbols) for 24 V control panels. *13 Drives and starters:* VFD and soft starter (power part and control terminals), overload relay with its contacts. *14 Relays and monitoring:* thermistor (PTC) motor protection relay, safety relay with its contact. *15 Sensors and field devices:* 3-wire proximity and photoelectric sensors, PTC thermistor, limit and pressure switches, 3-position selector switch, 4-20 mA and 3-wire transmitters. *Panel layout:* DIN rail and front-view footprints (MCBs, contactor, relay, power supply, PLC module, terminal block, VFD) in real millimetres.
- Change: the MCP drawing tools (`list_symbols`, `place_symbol`) now find symbols in nested folders too (the panel-layout and floor-plan symbols).

## 1.4.1 (RelayCAD)
- Fix: **Print project / PDF printed blank pages for drawing sheets** that were drawn in the model but had nothing set up on paper (no frame or viewport). A sheet whose layout is empty now prints its drawing, fitted to the page; a layout you did set up is printed as before.
- Fix: more English in the English interface: new sheets are called "Sheet 1, Sheet 2 ..." (Blatt, Hoja or Feuille in the other languages), library symbols show their English names in dialogs and messages (for example "Circuit breaker 3-pole" instead of "Leitungsschutz 3pol"), and the status bar shows the tool's name ("Tool: Line") instead of its internal key.
- Change: the built-in **line types and layers** are shown in the interface language: "Continuous (thin)" instead of "Volllinie (schmal)", and the layers "Construction", "Dimensions", "Text" and "Hidden" instead of "Konstruktion", "Bemaßung", "Schrift" and "Verdeckt" (Spanish and French too). Only the display changes: drawing files still store the German names, so files stay compatible with KatieCAD and older drawings. Names you made up yourself are shown as typed.

## 1.4.0 (RelayCAD)
- New: **Tutorial 2: sheets, supply rails and parts list** (Help menu). A second guided tour, built like the first: you create a project, name and add sheets, bring the three-phase supply L1, L2, L3 across the top of the page, enter your own breaker and motor (manufacturer, type, description), fill the parts catalogue, and generate the cover sheet, table of contents and a parts list (bill of materials). Lesson 1 now ends with a button that starts it.
- Change: the Help menu entries are now "Tutorial 1: first circuit" and "Tutorial 2: sheets, supply rails and parts list".
- Fix: the MCP command that closes dialogs no longer closes tooltips or the tutorial's own windows.

## 1.3.0 (RelayCAD)
- New: **Tutorial: first circuit** (Help menu): a guided tour inside the program. A pulsing yellow ring marks where to click and a yellow card says what to do; you build a motor starter (breaker, contactor, motor) and see the wires draw themselves. It waits for you, undoes a symbol placed off its target and can be left at any time. It also offers itself once, the first time the program starts.
- New: **MCP drawing interface** (54 tools): draw, place library symbols and wires, edit and inspect elements, sheets and projects, terminals and cables, cross references, wire numbers and nets, PDF export, menus, buttons and views, screenshots.
- New: EPLAN-style references (sheet-row-column), wire numbering (Electrical > Number wires), relay coils without contact-mirror graphic, a contact mirror that lists each pole, readable pin labels in rotated symbols.
- Change: **Renamed to RelayCAD throughout.** Program package `relaycad`, settings in `RelayCAD` (the old KatieCAD settings are copied on the first start), environment variables `RELAYCAD_*` (the old `KATIECAD_*` still work), MCP server `relaycad`. Block files are now `*.relayblock` and projects `*.relayprj`; `*.katieblock` and `*.katieprj` files still open. The format marker inside files is unchanged, so contents stay interchangeable with KatieCAD.
- Fix: Layout bar Zoom + / - / Fit work without an active viewport; oversized A3 title block templates (English, French).

The entries below are the changes of KatieCAD, on which RelayCAD is based (BSD 3-Clause, (c) Merecete).

## 1.2.3
- Fix: **Ctrl shortcuts (Ctrl+C, Ctrl+V, Ctrl+X and others) on Windows:** if the system reports the control character instead of the letter for Ctrl+letter, the shortcut was not recognised. The letter is now taken from the key itself. With the environment variable `KATIECAD_TASTENLOG=1` the program prints every key press to the terminal (for troubleshooting).
- Fix: **Input windows in the colours of the program:** the small prompt windows (scale factor, page number, names, dimensions and more) were white in the plain Tk look and in English only ("Cancel", "Illegal value"). They now use the colours and controls of the other dialogs, with labels and error messages in all four languages.
- New: **Spread the window over all monitors on Linux (X11):** the button with the two squares in the title bar, so far Windows only, now also appears on Linux with the X Window System (XWayland too, e.g. with `SDL_VIDEODRIVER=x11`) as soon as more than one monitor is detected (via `xrandr`). Still not on macOS and not on pure Wayland, where programs may not place their windows themselves.

## 1.2.2
- New: **Arc, ellipse and spline in 3D:** the 2D tools Arc, Ellipse and Spline are now available in the 3D view as well and draw on the work plane or the body face under the mouse (with object snap, input line and preview). *Arc:* start point, point on the arc, end point (so half circles too). *Ellipse:* centre, end of the first axis, point for the second semi-axis; can be pulled up like circle and rectangle. *Spline:* any number of support points, Enter ends. Arc and spline are open and cannot be pulled up.
- Fix: **macOS: 2D tools stayed greyed out after switching from 3D back to 2D** (electrical tools and others): closing the 3D view now always runs to the end, even if something goes wrong on the way, and releases the tools in every case.
- New: **Print and export all layouts of a sheet:** "Print project…" (PDF / print) and "Export project as DWG / DXF…" used only the last active layout of a sheet. Now every (non-empty) layout gets a page of its own, with the same sheet number one after the other (e.g. sheet 2 in A0, then sheet 2 in A1). Report sheets and sheets with a single layout stay as they were.
- Fix: **macOS: right click had no effect** (drawing area, 3D view, toolbars): the Kivy interface reports the right mouse button as button 3 on every system, but on the Mac the code expected the numbering of real Tk (button 2). That mapping now only applies to real Tk (`KATIECAD_UI=tk`).
- Fix: **macOS: "Open project" terminated the program** and a project handed over by double click was not opened. The native file dialogs (and the colour chooser) now open through the system (osascript) on the Mac, because Tk 9 crashes inside the Kivy process (`macOSVersion`); files handed over by the system (double click, "Open with") are accepted through the drop event.
- Fix: **Linux package: empty window** (issue #10): the Roboto fallback font of Kivy was searched in the wrong folder inside the packed program, so the window stayed empty on systems without a matching font (e.g. Manjaro); the font is now bundled, found in every layout and replaced by an installed system font as a last resort. The "minimum_width / minimum_height must be greater than 0" warning is gone.

## 1.2.1
- Security/stability: stairs, roofs and storeys read from files are limited (invalid numbers/NaN, up to 200 risers, storeys 0-15, roofs up to 150 points and 3 s computing time) so manipulated or damaged files cannot freeze the program; external programs (open / print) only get absolute paths.
- New: **Hide / show toolbars:** right click on a bar > hide; the same menu lists hidden bars to show again, "Show all" and "Restore the default layout" (also View > Toolbars, check entry "Show"). If every bar is hidden, a "Show toolbars..." button remains. Bars can also be docked **at the left, next to the project sidebar**. The choice is saved.
- New: **Roof** (Building bar, Insert > Roof, command `ROOF`; 2D and 3D): click the outline of the eaves (the first point closes), with roof slope, **pointed roof** (up to the ridge) or **roof height** (cut horizontally), eaves height, storey and **gable edges** (gable roof). Any outline (L, T, U) gets clean ridges, hips and valleys (weighted straight skeleton). The plan shows outline, ridges, hips and valleys; the storey view hides the roof.
- New: **Stairs: railing, stringers, break line and ceiling opening.** Railing (left / right / both sides, adjustable height, handrail + posts, also for L, U and spiral), stringers as side beams, a break line in the plan (zig-zag at a 1 m cut height, treads above it dashed) and an **automatic opening in the ceiling** of the same storey above the stair (from 2 m headroom; only when the opening lies completely inside the ceiling; can be switched off). Existing stairs get the opening but no railing. In the storey view the storey above shows the opening as an outline in the floor and the stair from below dashed.
- New: **View > Storey...** (opens a selection window): "All" shows every storey, an entry "Storey n" (the window lists only the storeys that exist; storeys 0 to 15 are possible) shows only the walls, doors, windows and stairs plus the floor of that storey (the ceiling above the storey is hidden, so you can look into the interior); the others are hidden (2D and 3D, also for selection, snap and box select) and new parts are created on the chosen storey. View only, not saved
- New: **Stairs** (Building bar, Insert > Stairs, command `STAIR`/`STAIRS`; 2D and 3D): straight stairs, two runs with quarter landing (L), two runs with half landing (U) and spiral stairs. In the dialog: stair width, floor-to-floor height (automatic up to the next floor with storeys), number of risers (0 = automatic, about 175 mm), tread depth, construction (solid or free with thin treads), turn direction, gap (U), inner radius and sweep angle (spiral), storey. Placing: click the start point, then the running direction. Step lines with walking line and arrow in the plan, a solid in 3D; double click changes all values, the rotation grip turns the stair. The status bar shows riser, tread and stride
- New: **Storeys for multi-storey buildings:** wall, door, window, opening and floor/ceiling have a **Storey** field (number, 0 = ground floor). Storey 1 starts on top of the **ceiling over storey 0**, storey 2 on the ceiling over storey 1 and so on; if that ceiling does not exist yet, a message appears. The ceiling is also chosen by storey ("ceiling over storey n"), its height counts from that storey's floor. The last chosen storey applies to all following building parts (2D and 3D); doors and windows automatically belong to the storey of their wall and cut only its walls
- New: **Floor / ceiling:** new tool in the "Building" bar (Insert > Floor / ceiling, command `CEILING` / `FLOOR`): first choose the kind (floor or ceiling), **thickness** and **height** (floor: height = top edge, the slab lies below; ceiling: height = underside, the slab lies above), then click the corner points as for the room; a click on the first point (or Enter) creates the slab. Dashed outline on the layer "Decken" in 2D, a solid in 3D; also works directly in the 3D view. Double click changes kind, thickness and height
- New: **Command line always active:** the input line gets the keyboard focus back automatically as long as no extra window is open and no other input field is in use; Delete, G and Ctrl+C/V/X/A/Z/Y do not act on the drawing while text is in the line
- New: **Building tools in 3D:** Wall, Door, Window, Opening, Join walls and Room (same icons of the "Building" bar) also work directly in the 3D view (wall/room: points on the floor with object snap/ORTHO/input line; door/window: click on the wall). Double click opens the same properties as in 2D, right-click menu with hinge / opening side, Z arrow changes the height above floor
- Fix: **Wall in 3D in one piece:** no more superfluous cut lines at doors and windows
- New: **Walls, doors and windows in 3D:** every wall has a **wall height** (default 2500 mm, in the wall dialog before drawing and by double click) and appears in the 3D view as a solid (also hidden-line view, selection, box select, snap). Doors and windows cut their opening into the wall; for windows "Sill" is now **Height above floor**; door leaf and pane as thin slabs. Old files: 2500 mm
- Fix: **Windows installer with welcome page:** the installer shows the start page "Welcome to the KatieCAD Setup Wizard" with the large banner on the left again (Inno Setup hides it by default)
- New: **3D: Rotate like in 2D:** in the right-click menu of a selection: **Rotate** = click the base point (with object snap), then set the angle with the mouse (preview, ORTHO = 90° steps) or type the degrees in the input line; the rotation is about the vertical axis through the base point. **Rotate 3D** still opens the dialog (axis X, Y or Z)
- New: **PE / PEN line type:** automatic wires of a whole net (joined through junctions) that contains a connection point, terminal or cross reference labelled "PE" or "PEN" are drawn automatically: PE dashed, PEN dash-dot (PEN wins over PE); if the label changes, the wire becomes solid again
- Fix: **3D hidden-line view without flicker:** while rotating, panning and zooming the view stays in hidden mode when the calculation is fast enough (normal models); only very large models still show the wireframe briefly
- New: **Save and Save as:** *File › Save* (Ctrl+S) writes a drawing that already has a file to exactly that file without asking; only a new drawing asks for a name. New: *File › Save as…* (Ctrl+Shift+S) always asks for the file
- New: **Draw order:** *Edit › Draw order* and the right-click menu: bring the selected objects to the front / send to the back or one step forward / backward (what lies on top of what); also in a layout, can be undone
- Fix: **Changing the language:** a help tip (tooltip) that was showing stayed on screen in the old language as a box after switching; tooltips are now closed when their button disappears
- Fix: **Linux: everything was bold:** fonts that fontconfig reports with the style "Book" (DejaVu Sans) or "Roman" were not recognised as the normal cut, so the bold file was used for all normal text
- Fix: **Linux: font and block browser:** the interface font on Linux is now Noto Sans / Open Sans / Liberation Sans when installed (DejaVu Sans looked much heavier and wider than Segoe UI; selectable with `KATIECAD_SCHRIFT=<name>`); the "Dock" button in the block browser is shorter so it no longer overlaps other buttons

## 1.2.0
- Change: **macOS: "About KatieCAD" in the application menu** now opens the KatieCAD info window instead of the standard macOS panel
- Fix: **Kivy logo instead of the KatieCAD logo** in the macOS Dock (and window): the KatieCAD icon is now set for the Kivy window
- New: **Block browser bar: adjustable heights:** the folder list and the preview can be resized in height with two splitter bars (the block list always keeps some room); the heights are remembered
- Fix: **Missing texts:** "Dock as bar" in the block browser and the menu entry View > Block browser bar (off / left / right) had no text in any of the four languages and showed the key (`dlg.bb.andocken`)
- Change: **Own title bar on the Mac too:** the main window has its own title bar there again (buttons on the left, title in the middle); if macOS does not move the window by itself, KatieCAD moves it while the bar is dragged. `KATIECAD_TITELLEISTE=system` still gives the one of the system
- Fix: **Fonts on the Mac:** KatieCAD now finds the system fonts (macOS has no `fc-list`) and takes missing characters such as `⋮⋮` from Apple Symbols; the close "X" of dialogs is drawn as two lines instead of a character (it was a box)
- Fix: **Kivy interface on the Mac (Retina):** on Retina screens everything was half as big as under Tk because Kivy counts in real pixels; KatieCAD now turns the high-dpi mode off there (`KATIECAD_RETINA=1` keeps it on), and the window is never larger than the screen (otherwise the menu bar was cut off)
- New: **Environment variable `KATIECAD_SKALIERUNG`:** enlarges or reduces the font sizes of the Kivy interface (e.g. `1.25`) if it looks too small on a screen
- Fix: **Kivy interface on the Mac:** the menu bar was missing (Kivy has no macOS menu bar, KatieCAD now draws its own bar like on Windows and Linux); the title bar is the system one on the Mac by default (the own one could not be moved there, `KATIECAD_TITELLEISTE=eigen` turns it on); the display is never scaled below 96 dpi (macOS reports 72 dpi, everything was too small)
- Change: **Kivy version range:** `requirements.txt` now allows Kivy 2.3 up to (not including) 3.0; if KatieCAD starts with a version outside the tested range, a warning is written to the log (fallback with `KATIECAD_UI=tk`)
- New: **Several drawings as tabs:** *New*, *Open* and *Open project* open the drawing in a new tab instead of replacing the current one (an empty, unused drawing is reused). Project sheets can be opened in tabs of their own with a right click in the side bar. Every tab has its own drawing, selection and undo history; tabs can be dragged to reorder them; switch with a click or Ctrl+Tab, close with ✕, middle click or Ctrl+W (asking about unsaved changes). The tab bar appears as soon as more than one drawing is open
- New: **Block browser as bar:** the block browser can be docked left or right of the drawing area (*View › Block browser as bar* or the button *Dock as bar* in the block browser). The bar stays open while drawing; double-click a block to insert it. Drag its edge to change the width, switch sides with ⇄; side and width are remembered
- New: **Drawings side by side (tiles):** right-click the tab bar → *Show all side by side* shows up to four open drawings next to each other in the window, each with its own drawing area. A click into a tile makes it the active one; the separators between the tiles can be dragged, and a tile can be dragged by its header to another position. The 3D view opens in the active tile only; the other tiles keep their view, also when switching between tiles. Also on and off via *View › Drawings side by side*; *Show as tabs* returns to the tab view, *Equal widths* spreads the space evenly again
- New: **Several windows:** In a project, *Open in new window* (right click on a sheet) opens the sheet in a sheet window of its own. Copy and paste works between all windows. A sheet is only ever open in one window; adding, deleting, renaming and moving sheets and the project settings stay with the project's main window
- New: **New user interface based on Kivy (OpenGL):** KatieCAD now draws its interface on the graphics card. Look and handling stay as before (same colour scheme, same dialogs, text on Windows still with ClearType). Redrawing is about twice as fast in 2D and more than twice as fast in the 3D view; every frame is still drawn completely. Dialogs appear inside the main window; file and colour dialogs stay the system ones. The previous Tk interface remains available with the environment variable `KATIECAD_UI=tk`; without Kivy KatieCAD starts with it automatically
- New: **Own title bar of the main window:** in the style of the dialogs and in the colours of the colour scheme, the same on every system (on the Mac with the window buttons on the left). Moving, resizing, snapping to screen edges and double click to maximise work as usual. With several monitors (Windows) an extra button next to “minimise” spreads the window over all monitors in one click; a second click restores the previous size. `KATIECAD_TITELLEISTE=system` keeps the title bar of the operating system
- Change: **Faster zoom and pan:** zooming/panning no longer recalculates walls, cables, cross references, devices and title blocks every time (the drawing does not change), and many wheel/mouse-move events are merged into one redraw. The grid is no longer drawn twice. Most noticeable in large drawings
- New: **French user interface:** KatieCAD is now also available in French (Settings › Language › Français): all menus, dialogs, messages and reports, French title blocks (A4, A3, A2–A0), a French quick guide (`docs/USER_GUIDE.fr.md`) and French texts in the Windows installer. The translation was contributed by GeraldBro (pull request #7) and brought up to date; texts that did not exist there yet were added. Dates appear in French as DD/MM/YYYY. The shortcut help stays in English for now

## 1.1.8
- New: **Layer list shows the layer of the selection:** clicking an object shows its layer in the layer list of the toolbar (*VARIES* for a mixed selection); with nothing selected, and while drawing, it shows the current layer again
- Fix: **More robust loading and saving:** drawings are now also written atomically when saving as a single file (a crash in the middle of saving can no longer destroy the file). When opening, damaged or foreign files are checked first and rejected with a message instead of leaving the program half loaded; damaged single objects are skipped. Recovery reads only the newest autosave and sets an unusable one aside as `.defekt`
- New: **Change the layer of a selection with one click:** select objects and pick a layer in the layer list of the toolbar - all selected objects move to that layer (undoable); the current layer for new objects is unchanged
- Fix: **CURSORSIZE:** both arms of the cross-hair are now equally long (below 100 the horizontal one was longer than the vertical one)
- New: **File association:** `.cadjson` and `.katieprj` open with KatieCAD by double click (Windows installer: task "file association", on by default; Linux: MIME types + `MimeType` in the launcher; macOS: document types in the app). `katiecad file.cadjson` on the command line works too; projects open as projects
- New: **Command `CURSORSIZE` (also `FADENKREUZ`):** cross-hair size 1-100 % of the drawing area, default 100 (across the whole area); the value is remembered
- Change: **Manipulator easier to see:** thicker axes (4 px) with a dark edge, larger arrow heads and centre square with outline; length and click zones are unchanged, so drawing is not covered more
- Fix: **Colour is "By layer" by default:** new objects used to get a fixed colour of their own and therefore did not follow a layer colour change. They now follow the layer colour by default (objects drawn earlier can be switched via Properties › Colour › "By layer")
- New: **Backup file and autosave:** when saving, the previous version is kept as `<file>.bak` (File › Keep backup file, on by default; also for project sheets). File › Autosave… backs up unsaved changes every 10 minutes (adjustable, 0 = off) to the configuration folder without touching the original file; after a crash the backup is offered for restoring at the next start. Deleting a project also removes the sheets' `.bak` files
- Change: **Faster menus (Linux):** every menu is now a single canvas instead of about 160 separate widgets (on X11/XWayland each widget is a window of its own, which caused the delay). Look and behaviour (hover, keyboard, sub-menus) are unchanged. Sub-menus are also prepared in the background and the menu appears fully built
- Change: **Wider project sidebar:** the sidebar is wider by default (320 instead of 230 px; at start-up it was unintentionally cut down to the 170 px minimum), so longer sheet names and places are readable. It can still be dragged narrower or wider, your own width is remembered
- Change: **Place centred:** in the sheet list of the sidebar the places are centred in their column again
- Change: **Longer input field:** the field for commands and values is longer, 52 instead of 28 characters
- Fix: **Zoom Extents in a layout:** in a layout the sheet is always included. Before, an empty layout (only the sheet format set) jumped to a fixed zoom around the window centre; now the sheet fills the window and is centred. Elements outside the sheet are included as well

## 1.1.7
- New: **Third-party notices:** new file `THIRD_PARTY_NOTICES.txt` listing the third-party components used (ezdxf, ezdwg, Pillow, pypdf, Python, Tcl/Tk) and their licences. The licence window shows them below the KatieCAD licence. The installers contain `LICENSE`, the notices and a folder `licenses/` with the original licence texts of all bundled packages (created by `tools/lizenzen_sammeln.py`)
- New: **Spanish title blocks:** field names such as `DIBUJADO`, `REVISADO`, `NUMEROPLANO`, `PAGINA`, `FORMATO`, `TITULO1`-`3`, `ESTADO1`, `MODIFICACION1` (with `_NOMBRE`/`_FECHA`) are filled in automatically like the German and English names. New templates `title_block_A4_es`, `_A3_es` and `_A2-A0_es`
- New: **Terminals as a rectangle:** the terminal dialog has an *Appearance* option: besides the **circle** there is now the **rectangle with number** (5 x 8 mm, NUM in the middle, connections at the top/bottom). Terminals placed side by side sit flush and form a terminal strip; both appearances can be mixed, old drawings stay unchanged
- Change: **Licence:** from this version on KatieCAD is released under the **BSD 3-Clause License** instead of the MIT License (`LICENSE`, licence window, info centre, installer, Linux package). Earlier versions stay under MIT
- New: **External references (XREF):** another drawing (`.cadjson`, also `.dxf`/`.dwg`) can be inserted like a block without copying it. Menu *Blocks > External references (XREF)...* or the command `XREF`: window with all references (add, switch on/off, update, change path, remove). References are display-only and cannot be edited, object snap works, hidden layers of the source stay out, walls/doors/windows/rooms/dimensions appear as in the source. Only the path is saved (relative where possible); the reference updates when the source file changes. Commands `XREF`, `XATTACH`
- Fix: **Security – project files:** sheet file names in `projekt.json` are validated; names with path parts (`..`, `/`, `\`) or without `.cadjson` are rejected with an error message, so a manipulated project file cannot read, overwrite or delete files outside the project folder
- Fix: **Security – XREF:** references to network paths (`\\server\share`, `//server/...`) are not opened (status "blocked"), so opening a foreign project does not connect to foreign servers. Mapped drive letters keep working
- Fix: **Security – CSV export:** cells starting with `=`, `+`, `-` or `@` are written with a leading apostrophe so Excel does not run them as a formula (plain numbers stay unchanged)
- Fix: **Security – pictures:** pictures with more than 64 million pixels (embedded in drawing files or imported) are refused, so a manipulated file cannot use up all the memory. The call of LibreDWG (`dwg2dxf`) always gets an absolute file path
- Fix: **Security – overload:** hatches with absurdly large patterns (millions of lines) and font files with an oversized character table are caught instead of freezing the program
- Fix: **Security – wall hatching:** walls with huge dimensions and a very small hatch spacing are no longer split into millions of lines (same limit as for hatches)
- Change: **AppImage build:** `appimagetool` is downloaded in a fixed version (1.9.0) and checked by SHA-256 instead of the unchecked "continuous" build
- Change: **Minimum versions** in `requirements.txt` for Pillow (10.3.0) and pypdf (5.0.0), because of known vulnerabilities in older versions

## 1.1.6
- Change: **DXF/DWG import with an empty model space:** if the content of a file lies only in a layout (paper space), the layout with the most content is imported (viewports are not imported). If there is still nothing to import, the message tells how many objects the model space and the layouts contain
- Change: **Faster drawing of large drawings:** from 800 elements on, simple elements (lines, circles, arcs, polylines, hatches, texts) that lie completely outside the visible area, and lines, circles, arcs and polylines smaller than half a pixel, are no longer drawn. Walls, cable ducts, devices, dimensions etc. are always drawn. On the test project (12,539 elements) drawing used to get slower when zooming in because all elements were processed
- New: **Show drawing speed** (Settings > Show drawing speed): after every redraw the status bar (and the console) shows how long model calculation, elements and grid took, plus the number of elements and canvas objects. Meant for finding bottlenecks in large drawings; not saved
- Fix: **DXF import:** importing a DXF file showed the error "cannot access local variable '_r2007'" (bug in the new R2007 note, DXF only)
- Change: **Info centre text** shortened and extended by DWG export
- Change: **Menu item "Print project…":** renamed (formerly "Print sheets / export PDF…"), matching *File > Print*; the "PDF" suffix suggested that only PDFs could be printed
- New: **One Import and one Export in the File menu:** *Import…* reads DWG, DXF, PDF and images (format by file extension), *Export…* writes DXF or DWG (file type in the save dialog). The separate entries for DXF, DWG, PDF and image are gone; PDF/image output stays under *Print*. When importing DWG/DXF: if something is already drawn (or a project is open), KatieCAD asks whether the file opens as a *new drawing* or is *inserted into the current drawing*; with "new" the current drawing is closed like *File > New* (asking about saving)
- New: **DWG export without an extra program:** Export DWG (format R2018, R2000 if needed) uses the built-in writer of `ezdwg` (MIT). Ellipses, splines and bulge polylines are written as lines/arcs, hatches as outline, elements that cannot be represented are left out; after the export KatieCAD reports what was affected. `ezdwg` at least 0.19.2 (requirements.txt), test script `tools/dwg_test.py`
- New: **Export project as DWG / DXF** (Project menu): one menu item (formerly "Export project as one DXF…"), file type in the save dialog; all sheets are written side by side into one file
- Change: **Export DXF / DWG follows the view:** in a layout view the active layout is exported as a sheet (like the project DXF), in the model area the model area. The status bar names the exported area
- Change: **ODA File Converter removed:** DWG import and export run only through the built-in `ezdwg`; LibreDWG (`dwg2dxf`) is used when reading only as a fallback if installed by the user. The *DWG converter* setting is gone
- New: **Note for DWG files in R2007 format:** if elements were skipped or faulty during import, KatieCAD points out that the built-in reader reads this format only to a limited extent (saving as DXF / newer DWG is more accurate). Diagnosis script `tools/dwg_diagnose.py`
- Fix: **Zoom Extents after DXF/DWG import:** the view was limited to at least 0.001, so very large drawings (e.g. vehicles or site plans in mm) did not fit the window and you had to zoom far out. Hidden layers and invalid sizes no longer count towards the extents
- Fix: **Grid colour:** the colour field next to "Grid:" did not show the new colour after a change (name clash with the grid switch of the status bar, whose colour was changed instead)
- Fix: **Empty selection fields:** the lists next to "Background" and "Grid" stayed empty as long as no preset had been chosen. They now always show a text: the name of the matching preset, otherwise "Custom colour" (also after switching between model and layout)
- New: **Grid colour:** the colour of the grid in the model area can be changed: in the bar next to "Background" (colour field and list with violet, grey, blue, green, red, orange, white, black and "Default") and under *Settings > Grid colour...* or *Reset grid colour (default)*. Dots, minor and major lines are mixed from the chosen colour and the background; the choice is remembered in the program (not in the drawing)
- Fix: **Hatch when selected:** for selected walls and cable ducts the hatch was covered by the selection colour (blue); the selection mark now outlines only the body, the hatch keeps the layer colour
- New: **Wall opening:** new tool in the "Building:" bar (Insert > Wall opening, command `OPENING`). Works like the window, just without glazing: the wall gets an open gap and only the reveal lines are drawn. Width, height and sill adjustable (double click); hatch and wall faces are left out in the gap
- New: **Hatch for cable ducts:** as with walls (none, diagonal, cross, solid fill; line spacing adjustable, default 20 mm). In the dialog before drawing and afterwards by double click; also applies to fittings (double click). 2D only, in 3D the duct stays a body
- New: **Cable duct alignment:** as with walls, the dialog sets whether the drawn line is the duct centre, the left or the right duct edge (2D and 3D)
- Fix: **Toolbars:** when the window was resized or a bar moved elsewhere, all bars jumped back to the original order; the chosen order is now kept
- Fix: **Toolbars:** a bar can now reliably be dragged between two others; the mouse position over the target bar decides (left half = before, right half = behind)
- New: **Cable ducts in 2D and 3D:** new tools *Cable duct* and *Join ducts* (Insert menu, commands `DUCT` / `DUCTJOIN`). Width (in 3D also height) selectable; flat in the model area in 2D, automatically a body on the face in the 3D view. Between two ducts *Join ducts* creates the matching fitting (coupler, elbow or tee) as a component of its own. Corners of duct chains meet flush (outer edge up to the outer corner). Own layer "CD" in red
- Change: **New toolbar "Building:":** Wall, Door, Window, Join walls and Room move from the tool bar into the new "Building:" bar (together with the cable duct tools); position and order adjustable under View > Toolbars
- New: **Documentation with its own font:** the dialog *Project > Create / update documentation...* has a new field **Font of the documents** below the title block template (default Arial; also "ISO" or any other font of the list). It applies to the cover sheet, table of contents and all lists and is saved with the project; the texts of the title block keep their own font
- New: **DXF export of the ISO font:** new setting *Settings > DXF export of the ISO font*: **As text** (DXF text with the text style "ISO", stays editable; font file `isocp.shx`) or **As lines** (every stroke a polyline, looks the same everywhere). Applies to the DXF export of the drawing and of the project
- Fix: **Grid in the model area:** the heavier major lines sometimes fell on every fifth line and sometimes were missing, depending on zoom and pan (rounding error when detecting the major line). The grid is now counted from the origin in whole steps: every major cell always consists of 5 x 5 small cells at any zoom; lines sit on whole pixels and have the same weight everywhere
- New: **Standard lettering:** new built-in single-stroke fonts "ISO" (upright) and "ISO kursiv" (15 degrees), modelled on ISO 3098 / DIN 6776 type B (capitals 10/10 h, lower case 7/10 h, stroke width 1/10 h). Selectable in the font list (toolbar, text dialog, properties, dimensions, rooms); nothing to install, screen and PDF look the same on every computer. Contains A-Z, a-z, 0-9, umlauts, sharp s, Ø ø Ω µ ° ± ² ³ € and common symbols. In the DXF export it stays a normal text

## 1.1.5
- Fix: **Exploding a block keeps attributes:** attributes stay attribute definitions (tag, prompt, size, position); the current value becomes the default. So an exploded block can be changed and made into a block again (before, the attributes became normal texts)
- Fix: **Grips on lines:** when dragging a line end point at its grip, Ortho (relative to the other end) and object snap including the snap marker, also **intersection snap with crossing lines** (a line can be shortened/extended exactly onto another line) now work (before, Ortho and the display of the snap point were missing)
- Fix: **Several monitors (Windows):** the menus of the top menu bar now open on the monitor the program window is on (before, they appeared on the main screen as soon as the window was on a second monitor). The same applies to the automatic dodging of the "Title block template" dialog
- Change: **Background presets in the colour dialog:** the choice of background presets (Default, White, Black, Dark grey, Light grey, Blue, Beige) is now also available in the dialog *Settings > Model background... / Layout background...* (field "Preset", with the free colour choice next to it). The "Background" field in the upper toolbar stays unchanged
- Change: **Model background... / Layout background...** moved from "View" to "Settings"
- Change: **"Insert" menu:** all dimensions (linear, radius, diameter, chain, angle) are now in the **Dimension** submenu
- Change: the menu item **Project > Evaluate single-pole representation too** is removed - the option stays in the "Create / update documentation..." dialog (as before)
- Change: **"Edit" menu more compact:** new submenus **Copy** (copy, copy with base point, precise copy) and **Manipulator** (on/off, move, centre) next to the existing **Align**; the entries are grouped logically: Undo/Redo > clipboard (Cut, Paste, Duplicate) > modify (Move, Rotate, Scale, Mirror, Stretch, Array) > Offset, Length, Trim, Break, Fillet, Chamfer, Align, Manipulator > Properties, Match, Find, Measure > Quick select, Select all > Delete

- Change: **"Settings" menu** instead of "Language": it now contains **Language** (Deutsch / English / Español), **Colour scheme** and **Manage fonts...** (before under "View", although they concern the user interface and not the drawing). "View" now only contains things that concern how the drawing is displayed
- Change: program version 1.1.5 (About window, installer)

## 1.1.4
- New: **Windows installer also in Spanish** (in addition to German and English; language choice when the installer starts)
- Fix: **Title block tags for the title named in English:** the three title parts are now called `TITLE1`, `TITLE2`, `TITLE3` in the documentation as well (the German names `TITEL1`..`3` keep working as aliases). The description of report pages now also reads `TITLE1`..`3` (before: only `TITEL1`..`3`)
- Fix: **Inserting a block creates missing layers:** if a block (or the layer it lands on) uses a layer the drawing does not have, it is created on insertion and shows up in the layer manager - colour/weight from the layer template, else from the block. Existing layers stay unchanged
- New: **Import layers and layer template:** the Layer dialog now has "Import from file..." (copy layers incl. colour/weight from another drawing or project into the current drawing; existing layers stay, one question if the colour differs), "Save as template" (all layers of the current drawing apply to new drawings from now on) and "Reset template". Existing and opened files are never changed. (Background: layer colours belong to the drawing, a block only carries the layer name)
- New: **Block variants (like EPLAN):** a block / device can contain several variants, e.g. the same socket in four orientations with suitably placed function texts. Create: select the drawing > *Blocks > Add variant to block...* > click the base point > choose the block file and enter the variant name (the file is extended directly). Choose: when inserting and via double-click / *Edit attributes* in the field **Variant**. Attribute values, device settings and links are kept when switching; freely moved text positions of the old variant are reset. Additional rotation stays possible (texts are never upside down). Blocks without variants and old files stay unchanged; devices already placed take over variants added later when their dialog is opened
- New: **Texts and attributes in blocks are never upside down:** if a block (e.g. an installation symbol in a building plan) is rotated so that a text would end up upside down (text angle between 90 and 270 degrees), the text is turned by 180 degrees and its anchor mirrored - it stays readable and on the same side of the symbol. Vertical texts (90 / 270 degrees) remain allowed. Applies to free texts and attributes in the block; device masks (IND/TYP/PER ...) have always stayed horizontal. No new setting needed
- Fix/New: **Stretch for walls:** walls can be stretched with "Stretch" (`STR`, crossing window) like polylines - corner points inside the window move along. Doors and windows whose centre lies inside the window are now taken along (before, they stayed behind and hung in empty space)
- New: **Spanish user interface** (menu Language > Español), translated by AnabasaSoft (pull request #6) and adapted by us to the current state: the language is remembered, missing Spanish texts appear in English (instead of German), a test checks that keys and placeholders are identical in all three languages. The F1 overview is translated into Spanish as well, dates appear in Spanish as DD/MM/YYYY
- Change: **all German/English messages that used to be hard-coded in the program** (status line, hints, prompts, viewport menus etc., about 300 texts) are now in the translation dictionary (keys `txt.NNNN`) and exist in German, English and Spanish; a test makes sure that no text is left in the code and that all placeholders match
- Fix: **"Join walls" when a wall already touches another one with one end** (e.g. an angle with one end already on the wall): the already attached end was "joined" (no visible change) and the free end stayed with a gap and a line in between. Now the still free end is attached
- Fix: **"Join walls" on existing angles / connected rooms:** if a wall continued in the extension of an angle (e.g. downwards at the corner of an L), it used to be merged back over the angle with its other end and the join failed or made no sense. Now all four end combinations are tried, joins that run back over the wall are rejected, and the wall is attached as a T junction onto the corner / centre line - without lines in between
- Fix: **ESC while drawing a wall or room** discards the wall / room in progress and keeps the tool active - the next wall can be drawn at once; only a second ESC (nothing in progress) returns to selection. Before, ESC created the started wall and ended the tool
- Change: program version 1.1.4 (About window, installer)

## 1.1.3
- New: **Project > "Evaluate single-pole representation too"** (tick, also in the "Create documentation" dialog): when set, single-pole symbols are evaluated like normal ones (lists, numbering, checks, net, PLC), so purely single-pole projects produce lists as well. Without the tick everything stays as before (never counted). The setting is saved per project.
- New: **Make 3D parts larger/smaller with "Stretch"** (same command as in 2D: Edit > Stretch / `ST`): select 3D objects, click the base point on the side to move (e.g. top edge of the cabinet), click the target point or type the distance (e.g. `200` - towards the mouse, `-200` reverses). Large parts (carcass, door, side panels) become longer/shorter, small parts on that side move along, the rest stays. Not stretchable: bodies on work planes, spheres, merged bodies, bodies with cut-outs.
- Fix: **Switching sheets with the 3D view open** failed with `TclError: window ".!canvas" isn't packed`; the 3D view is now closed cleanly / the display is anchored correctly.
- New: **3D objects can be copied to another sheet with Ctrl+C / Ctrl+X / Ctrl+V:** in the 3D view the copy hangs on the mouse after Ctrl+V (with object snap) and is put down with a click. Fix: pasting in the 2D view placed a 3D body wrongly (the reference point was 0/0)
- New: **3D - exact distance when moving:** while dragging an axis arrow just type the number (e.g. `300`, Backspace deletes, `-` = opposite direction) and confirm with Enter; also after clicking the arrow or via the input line
- New: **3D - object snap when moving and placing also with the edge midpoints of the moving body** (previously only its corners); the edge midpoints of existing bodies were already snapped
- Fix: **moved mask texts (IND, MAN, TYP, PER, number of poles) keep their position on "Create device"** (they used to jump back to the default position); moving a text later on the placed device overrides the preset
- New: **F1 opens an overview of all keyboard shortcuts, mouse actions and commands** (scrollable, with search field; also Help > Keyboard shortcuts and commands). The command list is generated from the program's command table, so it stays complete
- New: generator `tools/make_symbols_einpolig.py` for **single-pole symbols** (folder "12 Single-pole", attribute POLE for the pole count, attribute STRICH for the pole stroke "/" (empty = none), tick "Single-pole representation" preset); writes only into its own output folder
- New: **number of poles for your own single-pole devices** (field "Number of poles" in the device dialog, e.g. 3 or 3+N, shown exactly as typed above the identifier)
- New: **single-pole representation as second drawing:** tick "Single-pole representation" in the dialog of device mask, block, terminal and cable. Symbols marked this way are counted in no list (device, parts, terminal, cable, PLC list), not in the net, not in cross references, not in the project check and not in auto-numbering - drawing the same device single- and multi-pole produces no duplicates
- New: **walls, doors and windows for building floor plans** (Insert > Wall / Door in wall / Window in wall): adjustable wall thickness and position of the line, own layer "Wände", mitred corners, object snap on all wall edges; doors and windows are objects of their own (placed into the wall by click, movable and resizable by grips, double click = only their size, hinge side and opening direction), a door cuts the gap into the wall automatically
- New: **join walls** (click two walls > Insert > Join walls): both become one wall with a mitred corner, centre lines extended or trimmed to their intersection
- New: **hatch walls** directly in the wall dialog (double click) or via right click > Hatch wall: diagonal or cross, adjustable line spacing, door openings stay free
- New: **"Join walls" button** in the toolbar: click the first and second wall, they are merged at once into one wall with a mitred corner
- New: wall hatch also as **solid fill**; default line spacing 180 mm
- Fix: hatch ran through doors and windows; doors and windows on the wall line (position "left/right") were sometimes not recognised in the wall and cut no gap
- Change: **the separate "Change dimension text" window is gone:** double click on a dimension opens its properties again (with the field "Displayed text", the measured value and "Restore measured value", arrow size, end piece ...); the text is also in the properties window (Ctrl+1)
- Fix: **properties window for dimensions:** text height, font and arrow size can be set again (the fields were locked for dimensions)
- New: **end piece of dimensions selectable:** arrow or **diagonal tick** (properties window, properties dialog and toolbar); font of the dimension text adjustable
- New: **decimal places of dimensions** adjustable (0 to 6): in the properties window (Ctrl+1, also for several dimensions at once) and via right click on the dimension > Decimal places
- New: **door models:** single leaf, double door (two equal leaves), double door with one larger leaf (share adjustable, side switchable) and roller shutter (dashed in the wall opening). Choosing "Door" / "Window" first opens the properties window (model, size, hinge), the values apply to all following clicks; double click on a placed door changes it afterwards
- New: **Rooms** (Insert > Room, "Room" button, command `ROOM`): click the corner points of the room (any number, also L-shaped rooms; a click on the first point closes it), enter room number and room name - the area in m² is calculated automatically. The box stays invisible, only the text (number, name, area) is shown; clicking the text shows the box with corner grips to change the room size at will (the area is recalculated); the centre grip moves the text only, double click opens number/name. Font (also bold) and text height can be set in the room dialog. Own layer "Räume", output as text in PDF and DXF
- New: **Close wall:** clicking the same wall twice in the join tool (or right click > Close wall) joins start and end with a clean mitred corner
- Fix: **doors and windows cut their gap and hatch correctly only in the first segment of a wall** (in all further segments, e.g. rooms made of one wall, the hatch ran through the door)
- New: **walls form one common outline automatically:** where walls touch, cross or overlap, faces, end caps and hatch inside the other wall are no longer drawn (T junctions, crossings, overhangs)
- New: **T junction with "Join walls":** if the end of a wall is in front of or in the middle of another, it is extended or trimmed onto its centre line
- Fix: **Ortho** now also applies when dragging wall and polyline points by their grips (relative to the neighbouring point)
- Fix: **"Join walls"** got stuck after the first click (the click was pulled onto the object snap and hit the first wall again); now the actual click position counts, the second wall must be a different one, afterwards the tool returns to selection
- Fix: if several walls lie on top of each other, doors and windows now cut into all of them (before, the hatch of the other wall stayed)
- Change: the layer "Wände" has the colour #c29bff by default
- Change: program version 1.1.3 (About window, installer)
- New: **Hide cabinet doors per viewport** (right-click the viewport > 3D view in this viewport > Hide cabinet doors): door, handle and lock disappear in this viewport only; the same cabinet thus appears in one layout with and without door, without drawing it twice. Saved with the project, applies to object snap and PDF

## 1.1.2
- New: **Switch between viewports**: in the viewport view a double click into another viewport switches straight to it (as in AutoCAD), a double click outside leaves the viewport view; several views of the same 3D model in a layout can thus be set up one by one
- Change: **Linux package (.deb) with complete program information**: description "2D/3D CAD for electrical engineering", open source under the MIT license (AppStream metadata, copyright file), project page GitHub, category Electronics, installed size; the same metadata in the AppImage; the metadata names the package (`katiecad`) so the software centre can match name, icon and licence; icon declared in the AppStream metadata; the package refreshes the software catalogue itself on install/removal
- New: **terminals (and device masks) with a "show" check box per field** (IND, MAN, TYP, PER, NUM): hidden fields stay available for lists and evaluation but do not appear in the drawing; the others move up without a gap
- Fix: **export project as DXF** failed with "No page could be created" (since the fonts of 1.1.1 the DXF page received font arguments it did not know); the message now also names the actual reason
- New: **Windows installer with the KatieCAD banner**: welcome and finish page show mascot and logo, the other pages the mascot at the top right (several sizes for high screen resolutions), own welcome text, publisher and support links; images made from `installer/KatieCAD_Setup_Banner.png` by `tools/make_installer_images.py`
- New: **Linux AppImage**: the program as a single, directly runnable file (`KatieCAD-<version>-Linux-x86_64.AppImage`), no folder and no installation; built by the release workflow together with .deb and .tar.gz (`installer/build_appimage.sh`)
- Change: **minimum size of the main window** (1010 × 600 pixels, down to the screen size on small screens); the window can no longer be made so small that the program becomes unusable
- Change: **viewport view snaps while turning** (middle mouse button, view cube) onto Front/Back/Left/Right/Top/Bottom when within 4 degrees, so dimensions in the layout show true lengths
- Fix: **right-click in the layout over a viewport** only showed the viewport menu, even for dimensions/texts on it (no move/copy with base point); now the menu of the object under the pointer opens, the viewport menu additionally has move/copy
- Fix: a **cabinet without door and without mounting plate** was a closed box with "Hide hidden edges"; it is now open at the front (front taken from the plan, also rotated/mirrored)
- New: **change dimension text**: double-click a dimension or right-click > "Change dimension text..." (command `MASSTEXT`) opens its own dialog for any text (e.g. 150), `<>` = measured value, with a "Restore measured value" button
- New: **object snap in the layout on viewport content** (2D: all snap kinds, 3D: corners, edge midpoints, centres, without activating the viewport); **dimensions in the layout** inside a viewport show the **model value** instead of paper mm
- New: **move/copy from point to point in 3D**: click base point (e.g. a corner) and target point, both snap to corners, edge midpoints and centres, with dashed preview; right-click menu with "Move/Copy with base point"; commands V/M/CO and the Edit menu now work in space in the 3D window; new button in the 3D bar
- New: **view cube and "Hidden" button in the layout**: a selected/active 3D viewport shows the view cube at the top right (face click = standard view, arrows, free rotation) and a button to hide hidden edges; on screen only, not in print/PDF
- Change: **save questions** for unsaved changes (open, quit, open/create/close project) now name the project and sheet in a project and state that "No" discards the changes
- New: **message boxes in the design of the program** (colour scheme, Yes/No/Cancel, Y/N keys, Enter/Esc) instead of the system boxes
- Change: **File > New** always asks: with unsaved changes "Save changes?" (Yes/No/Cancel), otherwise a clear confirmation (default: No); in a project File > New closes the **whole project** (after asking "Save the changes in the project?"); sheets are managed in the side bar only
- New: **own menu bar now on Windows as well**: looks the same everywhere and follows the colour scheme (the Windows menu bar was always white); macOS keeps its native menu bar; set the environment variable `KATIECAD_NATIVE_MENU=1` to force the native bar
- Fix: the About window showed a thin line left of the mascot (1 pixel edge in `KatieCAD_Maskottchen.png`); removed
- Fix (Linux): **sub-menus of the menu bar** (View > Colour scheme, Place toolbars, also nested) could not be opened; they now open by mouse (hover/click) and keyboard (arrows, Enter, Esc); the menu bar follows the colour scheme
- New: in the **light colour scheme** the About window shows the lettering with a dark "Katie" (file `KatieCAD_Banner_dunkel.png`); violet and black keep the light lettering
- Change: **drawing background (model and layout) is a program setting** and no longer stored in the drawing/project file; foreign files open with your own background, old files stay readable
- New: **colour scheme** (View > Colour scheme): Violet (default), Black and Light for menus, bars, side bars and dialogs; applied at once and remembered
- New: **merge 3D bodies** (menu 3D, `3DVERSCHMELZEN`, right-click): several bodies become one body by boolean union, inner edges and overlaps disappear, holes are kept, saved with the project, can be merged again with further bodies
- New: **Manufacturer field `MAN`** in the device mask (order IND, MAN, TYP, PER, REF); *Manufacturer* column in the device list; the parts list uses MAN (otherwise the parts catalogue) and keeps the same type from different manufacturers apart. All symbols get MAN via `tools/symbole_man_ergaenzen.py`
- New: **Hide hidden edges** in the 3D view (button in the 3D bar): bodies look solid, edges behind them disappear, cabinets read unambiguously; a cabinet without a door is open at the front (mounting plate visible)
- New: **Hidden edges in the layout and PDF**: setting per viewport (right-click > 3D view), stored with the project and written to the PDF
- New: **terminals and cables** have the field `MAN` as well (terminal plan, cable plan, device list, parts list)
- Change: readable column titles in the lists: *ID* instead of IND, *Type designation* instead of TYP, *Rating* instead of PER (Terminal strip (ID)); the drawings keep the short tags
- Version jump to 1.1.2

## 1.1.1
- New: **Project > Export lists as Excel file...** - choose the lists, one .xlsx with one sheet per list (no extra library)
- New symbols: category "11 Installation" (socket 1-/2-pole, with protective contact, CEE 4-/5-pole, luminaire) and emergency stop (1- and 2-channel)
- New: **By layer** for colour and weight - check box and button in the colour dialog, "By layer" in the weight list of the toolbar, in the properties window and in the properties palette
- New: **Align at two points** (`ALIGN` / `AUSRICHTEN` / `AL`) like in AutoCAD: source/destination points, move, rotate and optional scale, with preview; the former edge commands stay `AUSLINKS`, `AUSRECHTS`, `AUSOBEN`, `AUSUNTEN`, `AUSMITTEH`, `AUSMITTEV`
- Object snap **Intersection** now also finds intersections of lines, rectangle and polyline edges with **circles and arcs** and of circles/arcs with each other (before: line x line only)
- Fix: the "Edit attributes" window (insert/change device) no longer grows taller than the screen with many pins (e.g. 16-channel PLC module): the list is **scrollable**, OK/Cancel stay visible
- New: **Own fonts** (View > Manage fonts...) - installed TrueType/OpenType fonts selectable, real character widths, embedded in the PDF
- New: 3D right-click menu **Copy** - copy a control cabinet or any 3D body; the copy hangs on the mouse with preview and object snap and is put down with a click
- Find and replace: new scope **Selection only** - searches and replaces only in the selected objects (preset when the window opens with a selection)
- About window: the title text "KatieCAD" is replaced by the **lettering banner** (file `KatieCAD_Banner.png`; without the file the text appears as before)
- Version jump to 1.1.1

## 1.1.0
- Find and replace across the whole project (all sheets); double-click a hit to jump to the object
- Match properties (layer, colour, line type, weight, text height) from one object to others
- Layer window: "Purge" deletes all unused layers (across all sheets in a project)
- Measure between two points (command `MEASURE` / `DI`): distance, dX, dY, angle
- Fillet (`FILLET` / `F`) and chamfer (`CHAMFER`) at the corner of two lines
- New elements ellipse and spline with their own drawing tools (Insert menu, toolbar, commands `ELLIPSE`, `SPLINE`), grips, rotate/scale/mirror, stretch, save/load, DXF export as polyline
- Angle dimension from 3 points or 2 lines (commands `ANGULAR`, `WINKELLINIEN`), grips, scale/mirror/rotate
- Fix: a rectangle was distorted when rotated by arbitrary angles (only two corners were rotated). It now becomes a polyline; in 90° steps it stays a rectangle
- Fillet and chamfer also by clicking rectangles and polylines (corner = that corner only, edge = all corners)
- Offset (`OFFSET` / `O`) for lines, circles, arcs, rectangles and polylines
- Quick select (`QS`) by object type, layer, colour and line type
- Chain dimension (`KETTE`)
- New reports: connection list, parts list (with parts catalogue for manufacturer, order number, description), cross reference list, potential overview, connector overview, label list, revision overview (all also as CSV)
- Project > Parts catalogue...; Project > Number devices automatically (`NUMMERIEREN`)
- Toolbar with icons instead of texts: drawing tools in purple, electrical tools in red; the name appears as a tooltip when the mouse rests on the icon; the active tool is highlighted (without Pillow the texts remain)
- Find and replace as an icon in the toolbar
- "Save block to file" and "Save device to file" merged into one entry "Save block/device to file..." (Blocks menu)
- New symbol category "10 PLC": digital/analogue input and output modules, CPU and single channels; each carries the invisible attribute `SPS` (CPU/DI/DO/AI/AO) and the channel address as pin name - basis for the later PLC list
- PLC: labels of the channel pins now sit to the left of the connection line; extra fields (invisible attributes) controller `STATION`, slot `PLATZ`, per channel symbol `VPn_SYM` and comment `VPn_KOM`
- New **PLC list** (I/O list: controller, module, slot, type, address, data type, symbol, comment, connection, location), also as CSV
- New electrical tool **Function text** (`FTEXT`): multi-line text on the layer "F-Text"; the device list and the terminal diagram show it at the far right in the column "Function" for all devices/terminals behind the insertion point
- "Load device from file..." (Electrical) replaced by "Load block/device from file..." in the Blocks menu (loads the file into the block library)
- Zoom +, Zoom -, Zoom extents and Reset as icons (magnifiers, circular arrows) in the toolbar; the label "Electrical:" is red
- Blocks menu: entry "Block list..." removed (same function as "Insert block/device"; Ctrl+B and `BL` stay)
- A cross reference marked "Handover / external" points nowhere and is never targeted: the same text (e.g. `L1`) can be used any number of times, no `L1.1`, `L2.1` ...
- Change length (`LAENGE`): click a line end, then click the new end or type `+5` / `-5` / `=50`; toolbar icon
- Align (left, right, top, bottom, centre horizontally/vertically) in the Edit menu
- Manipulator (`MANIP`): axis cross on the selection; moves only along the chosen axis (object snap counts only along the axis), distance can be typed, free move via the square
- 3D wireframe in the main view (toolbar group "3D:" after Electrical with icons, menu 3D, `3D`): orbit (middle button), pan (Ctrl+middle), zoom, view cube with direction arrows, perspective, grid on/off; right-click menu and double-click (properties, size, hide layer); pick a face as work plane and draw circle/rectangle/polyline on it, pull it up or cut it into the body as bore/pocket; pull 2D shapes up or down with the Z arrow; create box, cylinder, cone, pyramid, sphere directly; change size afterwards (`3DMASS`); 3D dimensions from any view; 3D view in layout viewports (also in the PDF); 3D manipulator (X/Y/Z); 3D blocks; plain wireframe (no hidden-line removal)
- 3D, round 3: when drawing with Line/Circle/Rectangle/Polyline the **face under the cursor is detected automatically** (highlighted in blue) and drawn on directly - sketches and dimensions no longer end up "in space"; new **Line** tool on the work plane (open sketch)
- 3D, round 5: **basic tools work in 3D** (Line, Polyline, Circle, Rectangle, Dimension act on the work plane / as 3D dimension automatically, duplicate icons removed); rounding also of **top/bottom edges** (dialog); manipulator with its own **orange handle** to move it (2D and 3D)
- 3D, round 6: **2D-only functions** (Arc, Ellipse, Spline, Trim, Break, electrical tools, Length, Fillet/Chamfer, Offset, Align) are **disabled (greyed out)** in the 3D view instead of throwing you back to 2D; **text in the 3D model** (Text tool, double-click to edit); **MEASURE/DI in 3D** measures the distance of two space points (incl. dX/dY/dZ, no new dimension needed); **sidebar button (☰)** with a fixed place at the bottom left of the status bar (no toolbar any more, stays visible while the sidebar is hidden); **drawing in 3D with the input line** (x,y / radius / width,height / length<angle), **OSNAP and ORTHO apply in 3D**; **control cabinet block** (3D > Control cabinet, `CABINET`) with 11 standard sizes, mounting plate on/off, optional door (with handle and lock, right/left selectable) and side panels, **object snap when placing and moving in 3D** (corners snap to existing objects), plinth 100/150/200 mm and free dimensions; **colour picker in the KatieCAD design with RAL Classic palette** and entry of the RAL number (e.g. 5015), hex or RGB value, plus a second "Colour field" tab (hue 0-360, saturation, value) and a third "ACI (AutoCAD)" tab (index 1-255, entry of the number; DXF export uses the most similar ACI colour); **3D text lies on the chosen face** (stroke font, height and angle in the dialog); properties dialog fits its content (no large empty area for 3D bodies); fix: right-click menu in the 3D view on Linux (only flashed up); fix: the "Rotate", "Round edges" and "Move manipulator" icons of the 3D bar turned into empty bars when the 3D view opened; info window now mentions the 3D functions; line properties dialog with **length** (moves the end point, point 1 stays); rectangle properties dialog with **width/height** and resizing from corner 1 or **on both sides about the centre**; Bars at top/bottom are laid out row by row without gaps (one frame per row)
- 3D, round 4: **selection window** like in 2D (cyan from the left = fully inside, green from the right = touching); **3D rotate** about X/Y/Z (`3DDREHEN`); **round vertical edges** (`3DABRUNDEN`); **manipulator can be moved freely** in 2D and 3D (`3DPIVOT`, Shift+click on the square in 2D) and acts as pivot; cut-outs not open to the top are **dashed** in 2D; the bore goes into the correct body when several faces share a plane
- 3D object snap with **visible markers** (endpoint, midpoint, centre, grid) when sketching and dimensioning
- The 3D grid now uses the status bar switch (grid on/off, F7) and can be shown **dotted**
- Fix: a fast second click was treated as a double click and swallowed in drawing modes / move / manipulator, or opened the properties dialog
- Fix: face detection also directly on edges/corners (front view: draw a line exactly on the body corner); toolbar order can be changed (View > Toolbars > Move forward/back, or drop a grip on another bar)
- Fix: the side bar could not be shown again after hiding it in the 3D view
- Toolbars **per department** (Tools, Electrical, 3D) can be docked separately at the top/bottom/right, wrapping into a new row in a narrow window
- 3D in a layout viewport: the 3D icon in a layout switches the chosen viewport to 3D (instead of replacing the layout area); it can be activated and rotated with the middle mouse button
- The symbol toolbar can be docked at the top, bottom or right (drag the grip or View > Toolbar), the choice is saved
- Text can be **bold** (text dialog, properties, properties palette "Arial fett"); also in the PDF (Helvetica-Bold)
- Terminal diagram: the same function text appears only at the first terminal of a strip
- Manipulator: while moving, the object snap no longer snaps to the moved objects themselves (this blocked vertical moves); the toolbar button stays pressed while the manipulator is active
- Toolbar: "Change length" now sits before "Find and replace"; "Mask" sits after "Function text"
- Version jump to 1.1.0

## 1.0.3
- About window: mascot picture on the left of the texts (file `KatieCAD_Maskottchen.png`)
- The About window can only be opened once (opening it again brings the existing one to the front)
- New shortcut Ctrl+B: opens the block list (block selection)
- Title block "Standard (built-in)" removed (identical to "Example A3"); only the templates from the title_blocks folder remain
- Linux: own menu bar without grab instead of the Tk menu bar - open menus close on focus change, click elsewhere and ESC (Windows/macOS unchanged; old menus with `KATIECAD_NATIVE_MENU=1`)
- Cross references: the same name over several sheets is resolved as a chain (outgoing → next sheet, incoming → previous sheet); `L1.1`/`L1.2` are no longer needed
- Coordinate grid: labels 0.1 mm smaller (PDF print looked bolder)
- Menu: "Trim" and "Break" moved from Insert to Edit
- Hatch like AutoCAD: with nothing selected, click straight into an enclosed area (crossing lines allowed), several areas in a row
- Stretch: if objects were preselected with a crossing window, the second window drag is skipped; only the selected objects are stretched
- Cross reference "outgoing west" / "incoming east": identifier next to the arrow tip/base, the target note behind it
- Automatic electrical layers: devices → E_DEVICES, wires/junctions/cross references → E_LINES, cables → E_CABLE, terminals → E_CLAMPS, single pins → E_PIN (instead of layer 0); layers are created on demand
- Coordinate grid: choose DIN A4 (6 x 4), DIN A3 (8 x 5, 395 x 252.59 mm) or custom values
- Cross reference: text heights of identifier and target note adjustable (new default 2.5 / 1.5 mm), texts movable by grip, position resettable
- Documentation: cover sheet, table of contents and lists in DIN A4 or DIN A3 (content scaled)
- Sheet list: select several sheets (Ctrl/Shift + click) to move and delete them together
- Fix: "Create documentation" now shows errors in a window and writes them to the log instead of silently doing nothing
- Cross reference: identifier and target note stand side by side on one line by default
- Terminals: terminal number (NUM) enlarged from 1.0 to 1.75 mm
- Texts freely movable (yellow grips) for terminals, masks, cables, pins and device blocks (per instance); right-click › Reset text positions
- Coordinate grid: labels stay inside their strip in print

## 1.0.2
- Installation location per sheet (sheet properties, F2): appears in the title block (`EINBAUORT` / `PLACE`) and separates the device, terminal and cable lists
- Menu: "Insert block/device" now sits above "Create block"
- Fix: dimension text was offset; it is now centred above the dimension line
- Radius/diameter dimensions named more clearly (DR / DD)
- Terminal diagram: column "Terminal (NUM)" now sits between "Connection top" and "Connection bottom"; new column "Bridge" with a graphic for terminals wired together (only the first terminal of a bridge shows the target)
- Terminal diagram: on potential rails (PE, N, ...) only the potential name is shown instead of every terminal
- Terminal diagram: every terminal strip starts on its own sheet
- Terminal diagram sheets are named "Klemmenplan <strip>" after the terminal strip (e.g. "Klemmenplan X1")
- Table of contents: "type" and "description" are now sheet properties (F2); default type stays "Circuit diagram", the customer is no longer used as description
- Block browser: the symbol library is listed only once ("Symbole" / "symbols"); a second, older "symbols" entry is hidden
- Fix project check: terminals without their own IND inherit the terminal strip like in the terminal diagram (no false "assigned more than once" errors); the same identifier at different installation locations is not a duplicate
- Info window: new subtitle with a focus on electrical engineering
- PDF import (File > Import PDF...): vector lines, circles, text and fills; PDF layers become KatieCAD layers (own reader based on pypdf, BSD licence; the MIT licence is unaffected)
- Image import (File > Import image...): images are stored inside the drawing, written to PDF output, and saved as a file next to the DXF on DXF export
- PDF export writes KatieCAD layers as PDF layers (toggle them in Acrobat, Bluebeam, etc.; re-importable)
- Hatch: selection box (lines/solid fill) with spacing and angle in one dialog instead of typing
- More compact Info window that fits its content
- Info window: Log button opens the log file in the editor (no tabs)

## 1.0.1
- Contact mirror for main devices (right of the symbol or below the relay), freely movable
- Project check: duplicate devices, cross references (with "external"), terminals, open connections
- Properties window (Ctrl+1) for mixed selections, also in the right-click menu
- Scale and mirror for objects, blocks and devices
- Export the whole project as one DXF file (4 sheets per row)
- Info window with change log and program log
- Fix: cables were lost when switching sheets
- Fix: right-click menu on Linux/Wayland, logo in the info window on Linux
- Fix: macOS info shows the correct version

## 1.0.0
- First release: 2D CAD, blocks, projects with sheets, schematics, cross references, terminals, cables,
  reports, title block automation, DXF/DWG import and export, installers for Windows, Linux and macOS
