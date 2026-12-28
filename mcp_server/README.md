# RelayCAD MCP server

Lets an MCP client (Claude) draw in a running RelayCAD window.

1. `pip install -r requirements.txt` (Python 3.10+)
2. Start RelayCAD with the bridge enabled: `python main.py --bridge`
   (or `RELAYCAD_BRIDGE=1`). It listens on 127.0.0.1:8765 only
   (`RELAYCAD_BRIDGE_PORT` to change). Without the flag nothing is opened.
3. Register the server, e.g. in `.mcp.json`:

```json
{
  "mcpServers": {
    "relaycad": {
      "command": "python",
      "args": ["mcp_server/relaycad_mcp.py"]
    }
  }
}
```

Tools:

- Drawing: `get_info`, `draw_line`, `draw_circle`, `draw_rectangle`, `draw_arc`,
  `draw_polyline`, `draw_text`, `list_elements`, `delete_elements`, `undo`,
  `zoom_extents`. Units are the drawing unit (mm), angles in degrees. Every change
  goes through the normal undo history.
- Styled drawing: `draw_hatch` (solid fills), `draw_styled` (several lines, rectangles,
  circles, arcs, polylines and aligned / bold texts with colour and line weight in one
  step), `draw_table`, `draw_image`.
- Electrical: `list_symbols`, `place_symbol`, `get_pins`, `draw_wire` (optional colour and
  width), `place_black_box` (a device as a box with named pins: PLC cards, power supplies,
  network switches), `place_terminal`, `draw_cross_reference`, `number_wires`, `list_nets`.
- Blocks: `create_block_variant` (drawn elements -> a named variant of a block file, with pins and
  device tag; one call per variant).
- Projects: `create_project`, `add_sheet`, `set_sheet_info`, `set_project_data`,
  `setup_sheet_layout` (paper format, 1:1 viewport and title block), `export_project_pdf`
  (all sheets in one PDF).
- Output: `screenshot` (canvas, or `window=True` for the whole window with dialogs),
  `export_pdf`.
- UI: `list_menu`, `invoke_menu` ('Help/About'), `press_button` ('Layers...'),
  `set_view` (model / layout / 3d), `close_dialogs`.

Everything runs inside the app: the user's mouse, keyboard and window focus are
never touched, and screenshots are read from the app's own framebuffer (Kivy
interface), so the window does not need to be in front.
