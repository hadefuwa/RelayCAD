# Research sources: where to look for each feature

This is the companion of [FEATURE_PLAN.md](FEATURE_PLAN.md). The plan says **what** to build and
in which order. This document says **where to look** for each item: which open project already
has it, which file or documentation page describes it, what its licence lets us do, and what we
take from it.

Written 12 December 2026 from nine repositories cloned (shallow, one commit each) to
`C:\Users\Adefu\OneDrive\Documents\ECAD_research\`. Nothing from them has been built, run or
copied into RelayCAD yet. Everything below was read from their files and documentation, not
tested. Items I could not confirm are marked **(unverified)**.

## 1. The sources

| Folder in `ECAD_research` | Project | Commit | Licence (decisive file) | What it is best for |
|---|---|---|---|---|
| `FaseCAD` | [Brandix97/FaseCAD](https://github.com/Brandix97/FaseCAD), QElectroTech fork | `7d2d831` (2026-12-11) | Code GPL v2 (`LICENSE`). Elements CC BY 3.0 with extra terms (`elements/ELEMENTS.LICENSE`, `licenses/QET-Elements.NOTICE`) | The biggest IEC symbol collection (4,273 `.elmt` files) |
| `Schematico` | [vitals5/schematico](https://github.com/vitals5/schematico), TypeScript panel builder | `994201e` (2026-12-04) | MIT (`LICENSE`) | Hand-coded IEC control symbols with pins; panel-builder workflow ideas |
| `PanelCAD` | [merchantg-cmyk/panelcad](https://github.com/merchantg-cmyk/panelcad), Python control-panel CAD | `669c37c` (2026-12-07) | AGPL-3.0-or-later (`LICENSE`, `NOTICE`) | Ideas only (wire numbering, vendor strip import, troubleshooting) |
| `basverdoes-ElectricalSymbolLibrary` | [basverdoes/ElectricalSymbolLibrary](https://github.com/basverdoes/ElectricalSymbolLibrary) | `ed1c2a3` (2025-12-20) | Symbols in `src/symbols/` CC0; everything else CC BY-NC-SA 4.0 (`README.md`) | Passives, diodes, meters (35 IEC SVGs) |
| `chille-electricalsymbols` | [chille/electricalsymbols](https://github.com/chille/electricalsymbols) | `bf64274` (2017-07-17) | CC BY-SA 3.0 (`README.md`) | 33 control symbols, but ShareAlike. Reference only |
| `davillenah-IEC60617` | [davillenah/291_E_IEC60617_Symbols_Generator](https://github.com/davillenah/291_E_IEC60617_Symbols_Generator) | `7c81408` (2026-10-22) | MIT (`LICENSE`), provenance doubtful | Do not use for now (see section 2) |
| `elora-symbol-library` | [elora-grid/electrical-symbol-library](https://github.com/elora-grid/electrical-symbol-library) | `e2821b7` (2026-11-05) | Artwork CC BY 4.0, scripts MIT (`LICENSE`, `ATTRIBUTION.md`) | A catalogue to browse. The art is "concept artwork, not to scale" |
| `powston-electrical-symbols` | [powston/electrical-symbols](https://github.com/powston/electrical-symbols) | `0f7cc28` (2026-02-03) | MIT in `package.json`, no licence file | 21 single-line solar and grid symbols as React code |
| `Acheron-electrical_template` | [AcheronProject/electrical_template](https://github.com/AcheronProject/electrical_template) | `2ccc5f7` (2024-01-09) | Modified BSD-3 (`LICENSE.md`) | ANSI electronics. Not useful (we are IEC only) |

## 2. Rules for using them

**Tier A: may be used, with attribution recorded.** Schematico (MIT,
hand-coded symbols only), the CC0 symbols in basverdoes, FaseCAD's elements (CC BY 3.0, see the
extra terms), Elora artwork (CC BY 4.0).

**Tier B: read for ideas, never copy.** PanelCAD (AGPL, copyleft would reach our whole program),
FaseCAD's C++ code (GPL v2), chille (ShareAlike).

**Tier C: do not use yet.** davillenah. 224 of its SVGs carry a C2PA note saying an AI tool
created or modified them, 28 symbols are marked "extracted" from someone's project sheet, and the
repository redistributes a 10 MB copy of the IEC symbol reference PDF **(unverified: whether that
is permitted)**. The licence is MIT, but we cannot tell who owns the art.

Rules that always apply:

1. **We never paste code.** The sources are TypeScript, C++ and Python/Qt. We read how they
   solve a problem, write our own Python, and note the source in the lesson/changelog.
2. **A symbol is copied only through a script** (`tools/import_*.py`) that records, per
   symbol, the source repo, file path, commit and licence in a generated credits list. No hand
   copying, so the credits file stays complete.
3. **Attribution file.** Before the first imported symbol ships, add `THIRD_PARTY_SYMBOLS.md`
   (shipped in the installer and linked from the README) with one entry per source:
   - *FaseCAD / QElectroTech:* "QElectroTech Elements Collection, CC BY 3.0
     (https://creativecommons.org/licenses/by/3.0/), (c) QElectroTech team and FaseCAD;
     converted to RelayCAD format, shapes modified where noted." Plus the list of `.elmt` paths.
   - *Schematico:* the MIT notice, "Copyright (c) 2026 Schematico contributors".
   - *Elora (if used):* "Elora Grid Open Electrical Symbol Library, version 2.0.0,
     https://eloragrid.ai/tools/electrical-library, CC BY 4.0", with the licence link and a note
     of any change.
4. **No machine-learning use of the QElectroTech elements.** Their licence forbids it. A format
   converter is fine, but their files must not be fed to an AI tool that trains on input. Tell
   any assistant working on them.
5. **Unresolved: the IEC database terms.** The IEC says copying the 60617 database or
   "substantial portions" needs its written approval. FaseCAD says only that 75 of its elements were
   "drawn following IEC 60617", and says nothing for the 912 in `91_en_60617`. **(unverified)** We
   cannot settle this here. Before a
   large import, ask someone qualified, or keep the import small and redraw where unsure.
6. **Do not copy EPLAN-derived work**, including notes on EPLAN file formats written from observation.

## 3. Symbols: what is missing and where it comes from

Our library has 173 symbols; about 130 are schematic symbols. Our gaps, by folder:

| Our folder (count) | What the sources have that we lack | Best source |
|---|---|---|
| 02 Contacts and switches (22) | Delay contacts (on-delay, off-delay, both), early and late closing, passing contacts, pull, key, foot, cam, roller, selector switches with position diagrams, emergency stops with turn, pull or key reset, clock and counter contacts | FaseCAD `10_electric/91_en_60617/en_60617_07`. Schematico `src/model/StandardIecSymbols.ts` |
| 03 Protection (13) | Thermal-magnetic breakers, fuse switch-disconnectors, fuse plus MCB combinations, overload relays in 1, 2 and 3 poles, 1- and 3-pole RCDs, earth electrode | FaseCAD `05_iec_60617_cuadros/04_proteccion`, `05_seccionamiento` |
| 04 Coils and actuators (6) | AC, fast, latched, polarized, thermal, flashing coils, suppressor, over- and undervoltage relays, counters, clock | FaseCAD `05_iec_60617_cuadros/02_bobinas`, `03_contactores` |
| 05 Motors and drives (6) | DC, shunt, EC and series motors, single-phase variants, slip-ring and linear motors, fans, brake, heater | FaseCAD `91_en_60617` ("Shunt motor DC") |
| 09 Measuring (3) | Frequency, power factor, phase, watt and var meters, hour counter, energy meters with variants, current transformers | FaseCAD `91_en_60617` |
| 08 Sources and transformers (8) | Transformer vector groups (Dyn, Yzn ...), taps, autotransformers, bridge rectifiers, bidirectional converters | FaseCAD `91_en_60617` |
| 15 Sensors (11) | 2- and 3-wire inductive and capacitive sensors, magnetic, touch, photoelectric types (retro, diffuse, through-beam), temperature controller | Schematico `StandardIecSymbols.ts` |
| 07 Semiconductors (4) | Diode, LED, Zener, photodiode, NPN/PNP, MOSFET, thyristor, triac, optocoupler | basverdoes `src/symbols` (CC0) |
| 01 Connections (2) / terminals | Terminal variants (PE, N, 4-level, disconnect, fuse), plug pairs, potential symbols | FaseCAD `91_en_60617` |
| 11 Installation (7), Floor plan (22) | Installation-plan symbols (IEC 60617-11) | FaseCAD `91_en_60617/en_60617_11` |
| (new) Fluid power | 94 hydraulic and 343 pneumatic elements in FaseCAD | later, Phase G |

Planning figures **(unverified)**: FaseCAD has 912 files in `91_en_60617` organised by EN 60617
part (02 to 08 and 11; parts 09, 10, 12 and 13 are empty) and 76 in `05_iec_60617_cuadros`.
Schematico has about 68 IEC symbols and 81 installation symbols in TypeScript, with some overlap.

### How a symbol gets from a source into our library

1. **FaseCAD `.elmt`**: XML with `line`, `polygon`, `arc`, `ellipse`, `dynamic_text` and
   `terminal` elements and multilingual names. It maps almost one to one onto our lines,
   circles, arcs, text and pins. Write `tools/import_elmt.py`: read, scale to our units, add pins
   from `terminal`, leave the device mask and function role for a human to set.
2. **Schematico TypeScript**: SVG strings with a `pins` array (x, y, direction) on an 8-unit
   grid. Convert with a small Python script that reads only the symbol tables.
3. **Every imported symbol is checked by eye against the IEC shape** and given our device letter,
   function role, pin names and mask. The import script writes the credits entry. Start with one
   folder (contacts), review the result, and only then do the others.

## 3a. The import tools (built)

Two converters turn other projects' symbols into `.relayblock` files. Both write to a **staging
folder, never into `symbols/`**, so nothing reaches the library without a person looking at it.
Both write `credits.json` (source file, author, licence, commit, what we changed, and a
`similar_to` list) and `preview.html` (a contact sheet), and both are covered by tests
(`tests/test_import_elmt.py`, `tests/test_import_schematico.py`).

```
python tools/import_elmt.py <folder or .elmt files> --out import_staging --commit 7d2d831
        [--base <folder the credits paths are relative to>] [--role auto|haupt|hilfs] [--scale 0.25]
        [--allow-no-pins] [--skip-duplicates] [--limit N]

python tools/import_schematico.py <Schematico>/src/model/StandardIecSymbols.ts [more .ts files]
        --out import_staging --commit 994201e [--skip-categories connections,structure] [--skip-duplicates]
```

**`import_elmt.py`** (FaseCAD / QElectroTech `.elmt`, XML). Lines, polylines, rectangles, circles,
ellipses (as polylines), arcs, static text and connection points become our elements; y is flipped,
pin directions are kept, the symbol is centred on its pins, a device mask is added (auxiliary
device for contacts, main device otherwise, guessed from the element's own "state" and name).

**`import_schematico.py`** (Schematico TypeScript tables). It reads the object literals as text
(it never runs their code), takes id, German name, category, device-letter prefix, pins and the SVG
fragment, and converts `line`, `rect`, `circle`, `ellipse`, `polygon`, `polyline`, `text` and
`path` (M L A Q T Z; a lone circular arc stays an arc) to our elements. The device-letter prefix
becomes the mask's IND (`-K`, `-F` ...). The block name stays German and the file name comes from
the id, as in our library. Schematico's `connections` category is skipped by default: it is its
wire-routing helper set (corners, T-pieces, potential arrows), not IEC symbols. Installation-plan
symbols have no pins in the source, so one is added at the insertion point and noted in the
credits. **Only the three hand-coded files** (`StandardIecSymbols.ts`, `symbols.ts`,
`InstallationSymbols.ts`) are meant to be used; its `catalog/` folder is imported manufacturer
data of unclear origin.

**Scale.** QElectroTech draws a pole pitch of 20 units: at **0.25 mm per unit** the pole pitch is
our 5 mm, pins land on our 2.5 mm grid and a 3-pole breaker is as wide as ours. Schematico's
8-unit grid maps 8 units to 2.5 mm (a 48-unit symbol becomes our usual 15 mm pin distance). The
QElectroTech symbols are then about 10 mm between pins where ours are 15 mm, which only shortens
the wire between devices. The origin is the centre of the pins on the 2.5 mm grid, or the pin
nearest the centre when the pins sit at half-grid positions.

**Duplicate check (`tools/symbol_dupes.py`).** Each converted symbol is compared with every
symbol under `symbols/` by file name, German block name and pin names, and listed as `likely` or
`maybe` in `similar_to` and in the preview. It is a **name and pin heuristic, not a shape
comparison**: it still calls a thermostat "likely" a push-button and a varistor a resistor, and it
misses real duplicates with different names (RCCB against RCD). Read the list; use
`--skip-duplicates` only after you have.

**First results (12 December 2026), shapes checked by eye on contact sheets:**

| Source | Converted | Skipped | New / likely / maybe duplicates | Verdict |
|---|---|---|---|---|
| FaseCAD `10_electric/05_iec_60617_cuadros` (commit `7d2d831`) | 76 of 76 | 0 | 29 / 31 / 16 | Clean. Contacts, coils, breakers, fuses, motors, meters. Most we already have, so the gain is the delay contacts, RCCB, surge arrester, a 6-terminal motor, transformers and meters |
| FaseCAD `10_electric/10_allpole` | 907 of 941 | 34 (graphics only) | not checked | Mixed: 302 with pins off our grid (elements rescaled by other contributors), 106 with elliptic arcs, many appliance, cable and chip drawings. Needs a per-symbol decision |
| FaseCAD `10_electric/91_en_60617` (912) | not run | | | The standard's building blocks, almost all without pins. Parts to draw with, not devices |
| Schematico (`994201e`), three hand-coded files | 185 | 17 (routing helpers) | 130 / 31 / 24 | Good: contacts, relays, protection, terminals, controls, motors, sensors, and 81 installation-plan symbols. Their own style differs from ours (round contact dots, rounded corners drawn square), so they need a style pass. 14 have pins off the grid. Names are German with the English name made from the id |

First promotion (12 December 2026, via `tools/promote_symbols.py`): five FaseCAD symbols went into `symbols/02 Contacts and switches`: NO and NC contacts with on-delay and off-delay, and the NO+NC push-button. Their credits are in `symbols/THIRD_PARTY_SYMBOLS.md` (shipped with the app) and `tools/imported_symbols.json`. Second promotion (12 December 2026): the pilot lamp and buzzer, then 40 more reviewed symbols from the FaseCAD `05_iec_60617_cuadros` set and Schematico's three hand-coded files, sorted by folder (protection, switches, motors and generators, transformers, meters, semiconductors, sensors, relays, connections). Left out on purpose: symbols the library already has under another name, Schematico's USB and RJ45 sockets, the 81 installation-plan symbols (they have no pins in the source and belong in the floor plan folder with their own conventions), and 8 whose pins are off our 2.5 mm grid (impulse relays, multifunction timer, 4-channel electronic relay, RCBO, room thermostat, solar inverter, switched socket) until a `--snap-pins` option exists. The FaseCAD `10_allpole` and `91_en_60617` sets are still not reviewed. Every imported symbol is checked by `tests/test_imported_symbols.py` (circuit, net trace, rotations) and was also placed and wired in the running app. The converted sets are in
`C:\Users\Adefu\OneDrive\Documents\ECAD_research\_staging\` (`05_iec_60617_cuadros` and
`schematico`; open each `preview.html`).

Still to build: a `--snap-pins` option for the off-grid elements, a style pass (line weight, contact
dots) for imported symbols, a better duplicate check that compares shapes, and the
`THIRD_PARTY_SYMBOLS.md` writer that reads `credits.json`. Which symbols to take, and the IEC
database question (section 2, rule 5), are decisions for you.

## 4. New ideas from the research (not yet in the plan)

These should be added to FEATURE_PLAN.md as the next free letters.

| New item | What | Size |
|---|---|---|
| **H1** message management for the project check | Every message has a stable code and a fingerprint. A user can accept a message as checked (hidden until it changes), set a rule to error, warning, note or off, and carry the settings as a JSON "check scheme" between projects. This makes the rule check usable on real projects | S |
| **H2** structure identifiers | Pages carry `=A1+CAB1`; devices get `=A1+CAB1-K1`; the page shows only what differs; numbering per structure. Touches every later feature, so decide early | L |
| **H3** potential definitions | Potentials with kind, voltage, colour (IEC 60757) and cross-section; wires inherit them, and the check flags manual overrides | M |
| **H4** production wire list and marking export | Wire ends, colour, cross-section, length, ferrule; label export to CSV for marking printers | M |
| **H5** rule sets | Built-in rule sets (IEC 60204-1, IEC 61439-1, ISO 13849, EMC) and customer rules of the form "every item in a scope meeting X must meet Y" | M |
| **H6** parametric project templates | Ask for power, voltage and cos phi, then formulas size the starter (current, protection range, contactor, cross-section, part numbers) | M |
| **H7** numbering schemes with placeholders | Wire numbers from `{page}`, `{column}`, `{potential}`, `{n}`; per-wire numbering for pre-cut wires; potential kinds that get no number | S |
| **H8** short circuit and selectivity | IEC 60909-0, breaking capacity, k²S² cable withstand, selectivity from manufacturer tables | L, later |
| **H9** circuit simulation | Push buttons, relays, lamps, motors run live; PLC in Structured Text; timing diagram | L, much later |

## 5. How to use this document when building a feature

1. Find the plan item in [FEATURE_PLAN.md](FEATURE_PLAN.md) or section 4.
2. Check the tier in section 2. Tier A: study the code if you wish. Tier B: read the docs only.
3. Write down in the feature's changelog entry which source informed it and the commit.
4. If a symbol or data file is imported, it goes through an import script that writes the credits
   (section 2, rule 2). Never by hand.
5. Add the lesson (series 3 in FEATURE_PLAN.md) in the same release.
6. If a source changed since the commit in section 1, re-read the page before relying on it. Run
   `git -C <folder> pull` in `ECAD_research` to refresh.

## 6. Local files and clean-up

- Clones: `C:\Users\Adefu\OneDrive\Documents\ECAD_research\` (about 310 MB in total). They are
  outside the RelayCAD repository and are not committed.
- Likely safe to delete when you are done reading: `Acheron-electrical_template`,
  `elora-symbol-library`, `powston-electrical-symbols`, `davillenah-IEC60617`. Keep
  `FaseCAD` (the `elements` folder matters, not the C++), `Schematico`; keep
  `PanelCAD` only if you want to re-read its README.

## 6a. Manufacturer CAD libraries

Manufacturers publish drawings of their own products. Example found 12 December 2026:
[Sprecher + Schuh D7 pilot devices](https://api.sprecherschuh.com/library/autocad/pilotdevices/d7.html),
a download page with about 93 rows (push buttons, pilot lights, selectors, contact blocks, legend
plates, enclosures), each as 2D DWG and DXF and, for most, a 3D STEP file. These are real product
drawings with the maker's type codes (`D7-X01` and so on), not generic IEC symbols. The page text
shows **no licence or terms of use** **(unverified: the page may carry terms in a part we could
not read)**. Nothing was downloaded.

What they are good for: **E1 footprints and the 3D panel** (real sizes of real devices), and the
**F1 catalogue**. What they are not: schematic symbols.

Rule: treat as **Tier C** until the manufacturer's terms are read. "Free to download" does not
mean "free to redistribute inside our installer". The safe route is a **link or an import the
user runs themselves** (the user downloads, RelayCAD reads the DXF or STEP), which also keeps
us out of the data-rights question in decision 1 of the plan. Other manufacturers publish the
same way (EPLAN data portal, ePLAN macros, BMEcat and EDZ packages); Schematico
imports some of those formats.

## 7. Open points

- The IEC database terms (section 2, rule 5) are unresolved.
- Provenance of FaseCAD's `91_en_60617` elements is unknown **(unverified)**.
- The CC BY 3.0 licence text itself was not read here; attribution is the only condition stated
  in the notice, but confirm before shipping.
- Whether to re-use any of this or stay with our own redrawing is a decision for you. The cheapest
  low-risk start is Schematico's hand-coded MIT symbols and the CC0 symbols from basverdoes.
