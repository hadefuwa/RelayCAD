# RelayCAD

RelayCAD is [KatieCAD](https://github.com/Merecete/KatieCAD) (BSD 3-Clause, © Merecete)
with a professional, EPLAN-inspired skin: charcoal interface, white drawing sheet,
blue symbols and device tags, red wires, and RelayCAD branding.

## Run

Double-click `start_relaycad.bat`. On first run it creates `.venv` and installs the
dependencies, then starts RelayCAD with the MCP drawing bridge on. Equivalent:

```
python relaycad.py --bridge
```

`python main.py` still starts plain, unskinned KatieCAD.

## How the skin works

Nothing under `katiecad/` is edited. `relaycad.py` starts the app and calls
`relaycad_skin.anwenden()`, which patches a few points at start-up:

| What | Where |
|---|---|
| Interface colours | `relaycad_skin/palette.py` → `CHROME`, `CHROME_LITERALE` |
| Drawing colours (main canvas only) | `palette.py` → `ZEICHNUNG`, `SHEET_BG`, `SHEET_RASTER` |
| Product name | `palette.py` → `NAME` |
| Logo, icon, About banner | `relaycad_skin/assets/` (regenerate with `python relaycad_skin/make_assets.py`) |

Drawing colours are swapped only on screen and in coloured PDF/print output, so saved
files keep upstream's colours and stay compatible with KatieCAD. Only upstream's exact
palette colours are swapped; a colour a user picks is drawn as picked. Dialogs that list
raw colour values (e.g. the Layers dialog) still show upstream's hex codes. The skin needs the default Kivy interface
(not `KATIECAD_UI=tk`).

## Tutorial: first circuit

**Help > Tutorial: first circuit** walks a new user through a motor starter (breaker Q1,
contactor K1, motor M1) inside the program. A pulsing yellow ring marks where to click and a
yellow card beside it says what to do. Nothing is simulated: the user does each step, and the
tour watches the program's own state (symbol bar open, symbol picked, block placed, wires
drawn) to move on. A symbol placed off its target is undone with an explanation, because its
pins would not meet the next symbol's pins. The card can always be left with "Quit tour".

It lives in `relaycad_skin/tutorial.py` and adds its Help entry by wrapping
`CadApp._build_menu`. Texts are English and German (Spanish and French show English).
For tests, the MCP bridge has `pick_symbol` and `click_canvas`, which do what a double-click
in the symbol bar and a mouse click on the drawing do.

## Project files

RelayCAD projects are saved as `<name>.relayprj` (same content as KatieCAD's
`.katieprj`). Older `.katieprj` projects open normally and keep saving to their own
file; renaming a project converts it. Sheets stay `.cadjson`.

## Taking upstream updates

```
git fetch upstream
git merge upstream/main
```

Conflicts can only come from the 4-line MCP bridge hook in `main()` of
`katiecad/ui/app.py`. If upstream renames one of the patched functions
(`_base.farbe`, `_symbol_datei`, `lade_konfiguration`, `CadApp.__init__`,
`Wm.title`), adjust `relaycad_skin/__init__.py`.
