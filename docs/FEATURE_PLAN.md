# Plan: the features marked "not built"

This plan covers every ⬜ row of the *Electrical CAD feature list* in
[`.github/README.md`](../.github/README.md). Sizes are rough: **S** = a day or two,
**M** = about a week, **L** = several weeks. The plan was written from the existing code
layout and the user guide, not from a design review, so treat the sizes as first guesses.

Every item ends the same way: tests under `tests/`, entries in `docs/CHANGELOG.md` and
`CHANGELOG.en.md` (and the four-language strings in `relaycad/common/i18n.py`), the README
row flipped to ✅, and a tutorial step where the feature is something a user does by hand.

## Order and why

The items depend on each other, so they are grouped into phases. Phase 1 adds the data the
later phases calculate with.

```
Phase 1  data foundation      ratings in the parts catalogue, revision history
Phase 2  checks and sizing    electrical rule check, cable cross-section, heat load
Phase 3  panel automation     footprints from the diagram, auto placement, harness lengths
Phase 4  libraries            hydraulic and pneumatic symbols, IEC / ANSI sets, manufacturer catalogue
Phase 5  exchange and teams   other ECAD formats, multi-user editing
```

## Phase 1: data foundation

### 1.1 Electrical ratings per type (M)
Needed by cable sizing, heat load and the rule check.
- Extend the parts catalogue (`BauteilkatalogDialog`, `p.daten["bauteile"]`) with optional
  fields: rated voltage, rated current, rated power, power loss (W), width x height x depth.
- Show them in the catalogue dialog and carry them into the parts list and Excel export.
- Pre-fill a small starter catalogue for the symbols we ship (breakers, contactors, motors,
  VFDs, power supplies) so the calculations work on the lesson projects.
- Tests: round trip through project save/load; parts list shows the new columns.

### 1.2 Revision history (S)
- Add a per-project revision list (letter, date, author, description) stored in the
  project data, edited in *Project properties*.
- Feed the existing title block revision fields from the latest entry; add a revision
  report to the documentation generator (and a tick in the dialog).
- Optional: a revision marker (cloud and triangle) element on the sheet.

## Phase 2: checks and sizing

### 2.1 Electrical rule check (L)
Extends the project check in `relaycad/electrical/pruefung.py`, using the net builder that
already feeds the connection list (`netz_aufbauen`).
- Rules, one at a time, each switchable in the check dialog:
  1. A net that joins two different supply potentials (for example +24V and 0V, or L1 and N).
  2. A voltage mismatch: a device rated 24 V DC on a 230 V AC net (needs 1.1).
  3. An output driving an output (two sources on one net).
  4. A protective device missing in a feeder (a motor with no breaker or overload).
  5. Unconnected coil or contact pins beyond the "open pin" rule that exists today.
- Start with rules 1 and 3: they need only the net, not ratings.
- Tests: small hand-built nets, each rule with a failing and a passing case.

### 2.2 Current and cable cross-section calculation (M)
- Per cable: load current from the connected device (1.1) times a derating factor; pick the
  smallest standard cross-section (1.5, 2.5, 4, 6, 10 ... mm²) that carries it for the chosen
  installation method; show voltage drop for the cable length (needs 3.3, otherwise a
  manually entered length).
- Write the result into the cable's fields and into the cable plan report.
- Keep the tables in a data file (`report_templates` style) so the user can change the
  standard (IEC 60364 values as default).
- Include a visible disclaimer: it is a design aid, not a certified calculation.

### 2.3 Heat load and cabinet sizing (M)
- Sum the power loss of all devices placed in a panel (1.1), add a margin, compare with the
  dissipation of the chosen cabinet from the size list in `relaycad/model/schrank.py`
  (surface area and the simple natural-convection formula), and report "fits / needs
  cooling".
- Show the result in the 3D cabinet lesson and as a line in the documentation.

## Phase 3: panel automation

### 3.1 Footprints generated from the diagram (M)
- A *Project > Generate panel layout* command reads the device list, maps each type to a
  footprint (a new catalogue column "footprint", defaulting by symbol family), and places
  the footprints on a new sheet with the same device names in the `DEV` field.
- Devices with no footprint are listed in a report, not skipped silently.
- Updating re-reads the project: footprints for new devices are added, removed devices are
  flagged, positions you moved are kept.

### 3.2 Automatic placement on a plate (L)
- Given a plate size and DIN rails, place the footprints from 3.1 rail by rail: group by
  feeder, keep the 40 mm duct space, leave 20 percent spare, and report what did not fit.
- Start with a simple row packing algorithm; keep it deterministic and undoable as one step.
- Depends on 3.1 and 1.1 (dimensions).

### 3.3 Wire length and harness list from the layout (M)
- From the placed footprints and the duct run, estimate the length of each wire (route along
  the ducts between the two devices' pins, plus a service loop).
- Add a *wire list* report: wire number, from, to, cross-section (2.2), colour, length.
- Feeds the voltage drop in 2.2.
- Depends on 3.1 and the wire numbers that already exist.

## Phase 4: libraries

### 4.1 Hydraulic and pneumatic symbols (M)
- New symbol folders (cylinders, valves with their position boxes, pumps, filters, lines)
  built with `tools/make_symbols.py` like the existing sets, with pins on the ports.
- Check what a fluid net means for the netlist: reuse the electrical net, but label it
  "fluid" so the checks in 2.1 skip it.

### 4.2 IEC / ANSI symbol sets (L)
- Add a second set of the common symbols (contacts, coils, switches, motors, fuses) in ANSI
  style with the same names and pins, so a project can switch sets by swapping blocks.
- A *Project properties* setting chooses the standard; a *swap symbols* command replaces
  placed devices pair by pair, keeping designation and wiring.
- The cost is the drawing of the second set, not the code.

### 4.3 Manufacturer catalogue (L)
- A catalogue file format (CSV or JSON) with manufacturer, order number, description, ratings
  (1.1), footprint (3.1) and the symbol it uses; an import command in the parts catalogue.
- Device selection: from a placed symbol, offer the catalogue entries that fit its type
  and ratings, and fill in TYP, MAN and the order number.
- Decision needed: which manufacturers, and whether we may ship their data (see below).

## Phase 5: exchange and teams

### 5.1 Other ECAD formats (L)
- Start with an export we can verify without the other tool: a neutral XML or CSV of
  devices, pins, nets and terminals (and an import of the same).
- Then pick one real format (see decisions) and write a mapping against a sample file from
  that tool, with a round-trip test using that sample.

### 5.2 Multi-user editing (L)
- Smallest useful step: project locking, so two people cannot save over each other. A lock
  file per sheet with user name and time, shown in the sheet list, released on close or
  after a timeout.
- Next step if wanted: a merge view that compares two copies of a sheet element by element.
- Real-time co-editing would need a server and is out of scope unless you ask for it.

## Decisions I need from you

1. **Which manufacturers** for 4.3, and do you have the right to ship their data? (Otherwise
   the catalogue stays a user-filled file format.)
2. **Which other ECAD format** for 5.1: for example a common neutral format, or a specific
   tool you have to exchange with.
3. **Multi-user:** is file locking enough, or do you need real-time editing?
4. **Standards:** is IEC enough for cable sizing, or do you need NEC (ANSI) tables too?
5. **Priority:** which phase first? Phase 1 unlocks the most, but if you need a single
   feature soon (for example the rule check), it can start on its own after 1.1.

## Suggested release steps

| Release | Contents |
|---|---|
| 1.8.0 | 1.1 ratings, 1.2 revision history |
| 1.9.0 | 2.1 rule check (rules 1 and 3 first), 2.2 cable sizing |
| 1.10.0 | 2.3 heat load, 3.1 footprints from the diagram |
| 1.11.0 | 3.2 auto placement, 3.3 harness list |
| 1.12.0 | 4.1 fluid symbols, 4.2 IEC / ANSI sets |
| 1.13.0 | 4.3 manufacturer catalogue |
| 2.0.0 | 5.1 other formats, 5.2 locking |
