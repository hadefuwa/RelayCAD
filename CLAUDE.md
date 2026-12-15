# CLAUDE.md

RelayCAD: an electrical CAD program (Python, Tk/Kivy) for circuit diagrams, multi-sheet projects and
automatic documentation. It began as a fork of KatieCAD (BSD 3-Clause; keep `LICENSE` and
`THIRD_PARTY_NOTICES.txt`). Developer notes are in `RELAYCAD.md`; read it for file formats, the look
layer and compatibility with KatieCAD. This file is the short version for working in the repo.

## Run and test

- Run: `python main.py --bridge` (or `start_relaycad.bat`). `--bridge` starts the MCP drawing bridge.
- Tests are standalone scripts: `python tests/test_lektionen.py`. All of them: `python tests/run_all.py`
  (the list inside it is hand-kept; add new tests to it). They run headless on a tkinter stand-in
  (`tests/stub.py`); a test needs no display.
- The user may have RelayCAD open (the `mcp__relaycad__` bridge on port 8765 is their window). Never drive
  or close it; test headless or in a separate instance on another `RELAYCAD_BRIDGE_PORT`.
- The user's shell is Windows. In Git Bash a heredoc containing triple quotes can break the tool
  wrapper: write the script to a file and run it instead.

## Layout

| Path | What |
|---|---|
| `relaycad/` | the program: `model/` (elements, blocks), `electrical/` (logic, checks, numbering), `reports/`, `ui/app.py` (the main window, very large), `common/i18n.py` + `i18n_neu.py` (all UI text) |
| `relaycad_skin/` | the look and the tutorials: `tutorial.py` (engine), `tutorial2.py` (lesson 2), `lektionen.py` (lesson building blocks), `lektionen_plc.py` / `lektionen_cad.py` / `lektionen_neu.py` (lessons 3 to 46) |
| `symbols/` | symbol library (`*.relayblock`) |
| `mcp_server/` | MCP server that talks to the running program |
| `docs/` | user guide, command line, scripting, changelogs, plans, `FEATURES.md` |
| `tools/` | maintenance scripts |

Code identifiers and comments are mostly German (`Leitung` wire, `Klemme` terminal, `Kabel` cable,
`Blatt` sheet, `Querverweis` cross-reference). Keep that style inside existing files.

## Conventions

- Commit and push straight to `main`. No feature branches. Stage only your own files: the user often has
  unrelated edits in the working tree.
- UI text has four languages (de, en, es, fr). Every new string goes into `i18n.py` / `i18n_neu.py` in all
  four. Interface names show no German command abbreviations: menu labels read "Place cable", not
  "Place cable (KABEL)", and dialogs say "cable tag", not "CAB". Internal keys such as `CAB`, `IND`,
  `TYP` still exist in saved data; do not rename those.
- Every feature or fix ends with a test under `tests/`, a line in `docs/CHANGELOG.md` and
  `docs/CHANGELOG.en.md`, and a tutorial step where a user does the thing by hand.

## Tutorials

Goal: the tutorials are feature-led, not electrical-engineering lessons. Each lesson places a few devices
quickly, then teaches app features. Do not repeat a feature a lesson already covers.

- Find what is already taught in `docs/FEATURES.md`, then pick something under "Not taught yet". Regenerate
  it after changing a tutorial: `python tools/feature_map.py`. Features the matcher cannot see are listed by
  hand in `TEACHES` in that script.
- A lesson is `@lektion(nr, ...)` in one of the `lektionen_*.py` files. Lesson numbers are labels baked into
  many strings ("Lesson 9", the number passed to `w.ende(..., next)`, the track tuples in `SPUREN`, ranges in
  `tests/test_lektionen.py`). Inserting a lesson means renumbering all of them; do it with a script and run
  `python tests/test_lektionen.py` (builds every lesson in all four languages) and
  `python tests/test_tutorial.py`.
- Menu words in tutorial text are `{menu.projekt.doku}` placeholders so they follow the language.
- Lessons are laid out for A4: devices sit in columns, `w.dy` shifts them on taller sheets. Keep a lesson's
  devices inside one A4 sheet (x up to about 290 mm).
- Properties palette (Ctrl+1) is the general layer/colour palette; a device's own fields open by
  double-clicking it.
- Tutorials 1 and 2 are written step by step in `tutorial.py` / `tutorial2.py`.
