# RelayCAD developer notes

RelayCAD is an electrical CAD program for circuit diagrams, multi-sheet projects and
automatic documentation. It began as a fork of [KatieCAD](https://github.com/Merecete/KatieCAD)
by Merecete (BSD 3-Clause, (c) Merecete) and is now its own project. The licence and the
credit to KatieCAD stay (see `LICENSE` and `THIRD_PARTY_NOTICES.txt`).

## Run

Double-click `start_relaycad.bat`. On first run it creates `.venv` and installs the
dependencies, then starts RelayCAD with the MCP drawing bridge on. Equivalent:

```
python main.py --bridge
```

`python -m relaycad` does the same. `RELAYCAD_UI=tk python main.py` starts the plain Tk
interface without the RelayCAD look.

## Layout of the code

| Folder | Content |
|---|---|
| `relaycad/` | the program: model, electrical logic, file I/O, reports, UI, MCP bridge (`automation.py`) |
| `relaycad_skin/` | the RelayCAD look (charcoal interface, white sheet, blue symbols, red wires), behaviour fixes and the tutorial. Applied at start-up by `relaycad_skin.anwenden()` (called from `main.py`) |
| `mcp_server/` | the MCP server (`relaycad_mcp.py`) that talks to the running program |
| `symbols/` | the symbol library (`*.relayblock`) |
| `installer/`, `relaycad_skin/installer/` | PyInstaller hooks and packaging; the Windows build is `relaycad_skin/installer/build_windows.bat` + `RelayCAD.iss` |
| `tests/` | standalone test scripts: `python tests/test_xxx.py` |

## The look (relaycad_skin)

`relaycad_skin.anwenden()` patches a few well-defined points at start-up:

| What | Where |
|---|---|
| Interface colours | `relaycad_skin/palette.py` -> `CHROME`, `CHROME_LITERALE` |
| Drawing colours (main canvas only) | `palette.py` -> `ZEICHNUNG`, `SHEET_BG`, `SHEET_RASTER` |
| Product name | `palette.py` -> `NAME` |
| Logo, icon, About banner | `relaycad_skin/assets/` (regenerate with `python relaycad_skin/make_assets.py`) |

Drawing colours are swapped only on screen and in coloured PDF/print output, so saved files
keep the original colours. Only exact palette colours are swapped; a colour a user picks is
drawn as picked. The look needs the default Kivy interface (not `RELAYCAD_UI=tk`).

## Tutorials

**Help > Tutorial 1: first circuit** walks a new user through a motor starter (breaker Q1,
contactor K1, motor M1) inside the program. A pulsing yellow ring marks where to click and a
yellow card beside it says what to do. Nothing is simulated: the user does each step, and the
tour watches the program's own state (symbol bar open, symbol picked, block placed, wires
drawn) to move on. A symbol placed off its target is undone with an explanation, because its
pins would not meet the next symbol's pins. The card can always be left with "Quit tour".
Tutorial 1 also offers itself once, the first time RelayCAD starts.

**Help > Tutorial 2: sheets, supply rails and parts list** builds on it: create a project, name
and add sheets, bring the three-phase supply L1, L2, L3 across the top (an incoming cross-reference
arrow and a corner junction per phase; the wires draw themselves), enter the real breaker and motor
(MAN / TYP / PER), fill the parts catalogue, and run Project > Create / update documentation with the
parts list ticked to get the cover sheet, table of contents and bill of materials. Repetitive steps
have a "do it for me" button (the starter, rails L2 and L3).

**Help > Tutorials: PLC controls series** holds tutorials 3 to 20 for PLC controls engineers, in six tracks. The plan, with the status of each lesson, is in [docs/TUTORIAL_PLAN.md](docs/TUTORIAL_PLAN.md). They are built from pieces in `relaycad_skin/lektionen.py` (`Geraet` = one symbol: position, pick, detect, "place it for me"; `Werkbank` = collects the steps of a lesson) and defined in `relaycad_skin/lektionen_plc.py`, one short function per lesson. Devices are laid out in columns and shifted so facing pins line up, so the wires draw themselves (`anordnen`); texts quote interface words as `{menu.projekt.doku}` placeholders so they follow the language. `tests/test_lektionen.py` builds every lesson in all four languages and checks the layout.

The engine (ring, card, polling, lesson switching) is `relaycad_skin/tutorial.py`; lesson 2's steps
are `relaycad_skin/tutorial2.py`. A step is a dict: `titel`, `text` (a string or a function, so it can
follow what the user did), `ziel` (where the ring goes), `fertig` (when to move on), and optionally
`vorher`, `pruefen`, `hinweis`, `dialog_text`, `knoepfe`. The Help entries are added by wrapping
`CadApp._build_menu`. Texts are English and German (Spanish and French show English). For tests, the
MCP bridge has `pick_symbol` and `click_canvas`, which do what a double-click in the symbol bar and a
mouse click on the drawing do. `tests/test_tutorial.py` checks both lessons build in every language.

## Files and compatibility

| | RelayCAD writes | Also opens |
|---|---|---|
| Drawings | `.cadjson` | |
| Projects | `<name>.relayprj` | `.katieprj` (keeps its own file; renaming converts it) |
| Block / device files | `*.relayblock` | `*.katieblock` |

The built-in line types and layers ("Volllinie (schmal)", "Konstruktion" ...) are stored under their German
names, as KatieCAD does, but shown in the interface language: `relaycad/common/bezeichner.py` has the
table and the interface layer (`relaycad/ui/kt`) translates the text it draws, so nothing that is stored or
looked up changes.

The `"format"` marker inside these files keeps KatieCAD's spelling (`katiecad-block`,
`katiecad-projekt`), so the contents stay interchangeable with KatieCAD; only the file
extension differs.

Settings live in `%APPDATA%\RelayCAD\` (Windows; `~/.config/RelayCAD` on Linux). On the first
start after the rename the old `KatieCAD` settings folder is copied there and left in place.
Environment variables are `RELAYCAD_*`; the old `KATIECAD_*` names still work.

## Taking changes from KatieCAD

The code is no longer a thin layer over KatieCAD: the package was renamed to `relaycad`,
so `git merge upstream/main` will conflict wherever upstream touched a file. To take a new
KatieCAD release, diff it against the version this code was last synced with
(upstream v1.2.3) and port what is wanted by hand.
