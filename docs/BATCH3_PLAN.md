# Batch 3 plan

Status: steps 1 to 3 of structure identifiers (data, matching, output) are built; the rest is a proposal. Panel footprints (one per short tag) and pre-planning still go by the short tag.

## What exists today

| Area | Today | Missing |
|---|---|---|
| Structure identifiers | A device tag is one string (`IND`, for example `-K1`). A sheet has a mounting location (`einbauort`). | A function aspect (`=`), a location per device, the full `=A1+CAB1-K1` form |
| Page configurator | Systems (`.relaysystem`) hold whole sheets with `{PARAM}` placeholders. Project configurations filter which sheets print. | Choosing options and getting the matching sheets generated in one step |
| Release and approval | Revision table, revision cloud, snapshots with author, sheet locks, checked-by name and date | A status per sheet, a release step, review comments |
| Symbol standards, languages | IEC symbols, 4 languages | Other standards and languages |

## 1. Structure identifiers (first)

`IND` stays the short tag. Function and location are separate, optional fields, and the full designation is composed from
them. It is never written into `IND`, so projects without these fields behave exactly as they do today.

- A sheet gives the default function and location (location is the existing `einbauort`).
- A device can override either one, for example a sensor drawn on a cabinet sheet but mounted in the field.
- A sheet shows the short tag. The full form appears where it is needed: cross-references to another structure, reports,
  terminal targets, exports.

### Steps

Each step ends with tests, changelog lines and a release that is usable on its own.

1. **Data and helpers.** One module that composes, parses, compares and sorts designations. Sheet function field, device
   override fields, entry in the dialogs. No change in matching yet.
2. **Matching.** Cross-references and the contact mirror, numbering and copy/paste renumbering, project check, the
   coil/contact potential check. Today the project check tells devices apart by location and tag, while cross-references
   match the tag alone; this step makes them agree.
3. **Output.** Device, terminal, cable, connection, PLC and label lists, terminal and cable drawings, netlist export,
   navigator and sidebar.
4. **Tutorial.** One lesson: two locations, a `-K1` in each, and a wire between them.

### Risks

- Several places cut a tag apart as text (leading `-`, split at `:`, first letter for the device class). A `=A1+CAB1`
  prefix breaks them, so they must go through the new module.
- The CSV export guards against formulas by prefixing an apostrophe to text starting with `=`. Full designations need a
  way through that keeps the guard.
- KatieCAD compatibility (checked in its code): it opens the files, but drops the new fields when it saves. The device
  fields are stored inside the value list for that reason; a new key on the element itself would make KatieCAD skip the
  whole device.

## 2. Page configurator

Builds on systems: a list of options, each tied to a system and its parameter values; the user picks, the sheets are
inserted and numbered. Much smaller than a new engine.

## 3. Release and approval

Status per sheet (draft, checked, released) with name and date, released sheets read-only until a new revision is
started, a snapshot taken on release, and review comments pinned to a sheet. It stays advisory, like sheet locks: there
is no sign-in.

## 4. Standards and languages

Only when someone asks. The symbol library is IEC only by decision.

## Decisions needed before step 1

1. Is `-K1` in `+CAB1` a different device from `-K1` in `+FIELD`? Proposed: yes, once locations are set.
2. Function and location only, or also the product and installation aspects (`-`, `==`, `++`)? Proposed: `=` and `+` only.
3. Must files stay readable in KatieCAD with these fields kept? Proposed: readable yes, kept if KatieCAD allows it.
