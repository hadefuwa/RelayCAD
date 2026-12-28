# Scripting RelayCAD

A script is a Python file that drives the RelayCAD window that is already open. It is meant for batch jobs: number
the wires of every sheet, export one PDF per sheet, draw a standard circuit with different values. The window does
the work, so you see it happen and can undo it.

## Switching it on

Start RelayCAD with the automation bridge: `python main.py --bridge` (or tick "Allow AI drawing assistants" in the
installer). The bridge listens on 127.0.0.1 only. Port 8765, or the number in the environment variable
`RELAYCAD_BRIDGE_PORT`.

## Running a script

```
python -m relaycad.script_api my_script.py [arguments]
```

The script finds a connection called `rc`. Arguments land in `sys.argv`. A script runs with your rights, like any
Python file: run only scripts you trust.

## With the installed program

The installer and the portable build put the scripting module and the examples into the folder
`_internal\scripting` of the program (normally `C:\Program Files\RelayCAD\_internal\scripting`). You need Python 3
on the computer. In that folder:

```
python script_api.py number_all_sheets.py
python script_api.py C:\path\to\my_script.py [arguments]
```

## Commands

Every bridge command is a method of `rc`, with the command's name and keyword arguments:

```python
rc.draw_line(x1=0, y1=0, x2=50, y2=0)
rc.place_symbol(name="Coil", x=60, y=100, values={"IND": "K1"})
sheets = rc.list_sheets()["sheets"]
```

A command that fails raises `RelayCADError` with the message of the window. `rc.befehle()` lists the commands the
running window knows. The main ones:

| Group | Commands |
|---|---|
| Draw | `draw_line`, `draw_circle`, `draw_rectangle`, `draw_arc`, `draw_polyline`, `draw_text`, `draw_wire`, `draw_cross_reference`, `add_coordinate_frame` |
| Symbols | `list_symbols`, `place_symbol`, `get_pins`, `set_symbol_values`, `place_terminal`, `place_cable`, `pick_symbol` |
| Blocks | `create_block_variant` |
| Elements | `list_elements`, `find_elements`, `get_element`, `move_element`, `rotate_element`, `mirror_element`, `delete_elements`, `undo`, `zoom_extents` |
| Nets | `number_wires`, `list_nets` |
| Project | `create_project`, `open_project`, `save_project`, `list_sheets`, `add_sheet`, `switch_sheet` |
| Output | `export_pdf`, `save_drawing`, `screenshot` |

Helpers on `rc`: `blaetter()` (the sheets), `fuer_jedes_blatt(funktion)` (calls the function with each sheet active
in turn and goes back to the one that was active) and `pin(index, name)` (the position of a symbol's pin).

## Examples

`examples/scripts/` holds three: `number_all_sheets.py`, `pdf_per_sheet.py` and `start_stop_circuit.py`.

## Without a window: check and export

Scripts above drive an open window. To only check or export a saved project, no window is needed:

```
python main.py --cli check  project.relayprj --report check.txt
python main.py --cli export project.relayprj --format svg --out folder
```

With the installed program use `RelayCAD.exe --cli ...`; it has no console output there, so pass
`--report`. Formats: pdf, svg, csv, xlsx, labels, tia, studio, twincat, codesys. Exit code 0 = fine,
1 = the check found errors, 2 = it could not be done. Ignored findings do not count. The project is
not changed.

## Limits

* A script drives the open window one command at a time; it is not a second copy of the program.
* Commands are the bridge's, which an AI assistant uses too: new bridge commands are scriptable at once.
* The bridge answers on the main thread, so a script waits while the window shows a modal dialog.
