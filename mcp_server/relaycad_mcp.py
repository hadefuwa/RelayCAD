"""MCP server for RelayCAD (stdio). Talks to a running RelayCAD started with
`python main.py --bridge` over 127.0.0.1 (RELAYCAD_BRIDGE_PORT, default 8765).

Coordinates are in drawing units (mm by default); angles in degrees.
"""
import base64
import json
import os
import socket

from mcp.server.fastmcp import FastMCP, Image

PORT = int(os.environ.get("RELAYCAD_BRIDGE_PORT")
           or os.environ.get("KATIECAD_BRIDGE_PORT")      # name before the rename
           or "8765")
mcp = FastMCP("relaycad")


def _call(cmd, **args):
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=5) as s:
            s.settimeout(40)
            s.sendall((json.dumps({"cmd": cmd, **args}) + "\n").encode())
            buf = b""
            while not buf.endswith(b"\n"):
                chunk = s.recv(1 << 20)
                if not chunk:
                    break
                buf += chunk
    except OSError as e:
        raise RuntimeError(
            f"Cannot reach RelayCAD on port {PORT} ({e}). Start it with "
            "'python main.py --bridge'.")
    res = json.loads(buf)
    if not res.pop("ok", False):
        raise RuntimeError(res.get("error", "unknown error"))
    return res


def _style(layer, color):
    return {k: v for k, v in (("layer", layer), ("color", color)) if v}


@mcp.tool()
def get_info() -> dict:
    """Element count, layer names, active layer and unit of the open drawing."""
    return _call("info")


@mcp.tool()
def draw_line(x1: float, y1: float, x2: float, y2: float,
              layer: str = "", color: str = "") -> dict:
    """Draw a line. `color` is an optional hex colour like '#ff0000'."""
    return _call("draw_line", x1=x1, y1=y1, x2=x2, y2=y2, **_style(layer, color))


@mcp.tool()
def draw_circle(cx: float, cy: float, r: float,
                layer: str = "", color: str = "") -> dict:
    """Draw a circle from centre and radius."""
    return _call("draw_circle", cx=cx, cy=cy, r=r, **_style(layer, color))


@mcp.tool()
def draw_rectangle(x1: float, y1: float, x2: float, y2: float,
                   layer: str = "", color: str = "") -> dict:
    """Draw an axis-aligned rectangle from two opposite corners."""
    return _call("draw_rectangle", x1=x1, y1=y1, x2=x2, y2=y2, **_style(layer, color))


@mcp.tool()
def draw_arc(cx: float, cy: float, r: float, start: float, end: float,
             layer: str = "", color: str = "") -> dict:
    """Draw an arc from centre, radius and start/end angle in degrees."""
    return _call("draw_arc", cx=cx, cy=cy, r=r, start=start, end=end,
                 **_style(layer, color))


@mcp.tool()
def draw_polyline(points: list[list[float]], closed: bool = False,
                  layer: str = "", color: str = "") -> dict:
    """Draw a polyline through [[x, y], ...] (at least 2 points)."""
    return _call("draw_polyline", points=points, closed=closed, **_style(layer, color))


@mcp.tool()
def draw_text(x: float, y: float, text: str, height: float = 3.5,
              angle: float = 0.0, layer: str = "", color: str = "") -> dict:
    """Place text with its lower-left corner at (x, y)."""
    return _call("draw_text", x=x, y=y, text=text, height=height, angle=angle,
                 **_style(layer, color))


@mcp.tool()
def create_block_variant(block: str, variant: str, indices: list[int], base_x: float, base_y: float,
                         pins: list[dict] | None = None, tag: str = "", folder: str = "",
                         replace: bool = False) -> dict:
    """Save drawn elements (indices from list_elements) as one named variant of a block; call it once
    per variant with the same `block` name. The first call creates the block file, later ones add to
    it. (base_x, base_y) becomes the insertion point: use the same spot on every variant's drawing,
    e.g. the centre of the symbol. `pins` = connection points [{"name": "P", "x": .., "y": ..}] in
    drawing coordinates, on the 2.5 mm grid relative to the base point; `tag` adds a device tag such
    as "-P". The file goes to the project's block folder, or `folder`. The drawing stays unchanged;
    a variant name that exists is only overwritten with replace=true."""
    return _call("create_block_variant", block=block, variant=variant, indices=indices, base_x=base_x,
                 base_y=base_y, pins=pins or [], tag=tag, folder=folder, replace=replace)


@mcp.tool()
def list_symbols(category: str = "") -> dict:
    """List the electrical symbol library (contactors, relays, fuses, motors,
    switches, ...) by category. `category` filters by substring."""
    return _call("list_symbols", category=category)


@mcp.tool()
def place_symbol(name: str, x: float, y: float, rotation: float = 0.0,
                 scale: float = 1.0, mirrored: bool = False,
                 values: dict[str, str] | None = None, mirror: str = "",
                 hide: list[str] | None = None) -> dict:
    """Place a library symbol (name from list_symbols, optionally
    'Category/Name'). Symbols are vertical by default with ~5 mm pole pitch.
    `values` fills the device mask, e.g. {"IND": "K1", "TYP": "LC1D09"}.
    `mirror` sets how a coil shows its contacts: "list" (default: coil alone with a
    sheet-reference list; the contacts are separate symbols placed in their own
    circuits, each referring back to the coil), "below" (contact-mirror graphic
    under the coil - end the A2 wire in a bottom rail so it sits under the rail)
    or "right".
    `values` may also set pin labels (VP1, VP2, ...). `hide` lists device fields not
    to show, e.g. ["MAN", "TYP", "PER"].
    Returns the element index and the absolute pin positions; pins that touch
    other pins get wired automatically."""
    return _call("place_symbol", name=name, x=x, y=y, rotation=rotation,
                 scale=scale, mirrored=mirrored, values=values or {}, mirror=mirror,
                 hide=hide or [])


@mcp.tool()
def pick_symbol(name: str) -> dict:
    """Start inserting a library symbol like a double-click in the symbol bar. The next
    click_canvas places it (the program may then ask for the device fields)."""
    return _call("pick_symbol", name=name)


@mcp.tool()
def click_canvas(x: float, y: float) -> dict:
    """Left-click the drawing at model coordinates (x, y), as the mouse would. Use it after
    pick_symbol to place the symbol the way a user does."""
    return _call("click_canvas", x=x, y=y)


@mcp.tool()
def get_pins(index: int) -> dict:
    """Absolute pin positions of a placed symbol (index from list_elements)."""
    return _call("get_pins", index=index)


@mcp.tool()
def draw_wire(points: list[list[float]], color: str = "", width: float = 0.0) -> dict:
    """Draw an electrical wire through [[x, y], ...]; use pin positions from
    place_symbol/get_pins as end points. Optional `color` (e.g. '#111111' for 0 V)
    and line `width` in mm; a styled wire wins over an automatic duplicate."""
    return _call("draw_wire", points=points, color=color, width=width or None)


@mcp.tool()
def draw_cross_reference(x: float, y: float, text: str, direction: str = "down",
                         incoming: bool = True, external: bool = False,
                         show_name: bool = True, text_height: float = 0.0,
                         target_height: float = 0.0) -> dict:
    """Place an off-sheet cross-reference arrow (connector to another sheet), e.g. a
    supply coming in from sheet 3. (x, y) is the centre of the arrow base; `direction`
    is where the tip points (down/up/left/right); `text` is the signal name that
    matches its counterpart (e.g. "L6"). `external` = no counterpart expected.
    `show_name` False prints only the target "(3-A-2)"; the text still pairs the
    arrows (use a unique text per pair, e.g. "L1a") and number_wires can map it to
    a wire name. Returns the base and tip points to wire to."""
    return _call("draw_cross_reference", x=x, y=y, text=text, direction=direction,
                 incoming=incoming, external=external, show_name=show_name,
                 text_height=text_height or None, target_height=target_height or None)


@mcp.tool()
def list_elements() -> dict:
    """List elements (index, type, layer, bounding box) in the active space."""
    return _call("list_elements")


@mcp.tool()
def delete_elements(indices: list[int]) -> dict:
    """Delete elements by index (see list_elements)."""
    return _call("delete_elements", indices=indices)


@mcp.tool()
def undo() -> dict:
    """Undo the last change."""
    return _call("undo")


@mcp.tool()
def zoom_extents() -> dict:
    """Zoom the view to show the whole drawing."""
    return _call("zoom_extents")


@mcp.tool()
def save_drawing(path: str, overwrite: bool = False) -> dict:
    """Save the open drawing as a .cadjson file (like File > Save as, no dialog).
    Refuses to replace an existing file unless `overwrite`, and refuses while a
    project is open."""
    return _call("save_drawing", path=path, overwrite=overwrite)


@mcp.tool()
def create_project(folder: str, name: str, sheet_name: str = "Sheet 1",
                   from_drawing: str = "") -> dict:
    """Create a multi-sheet project in <folder>/<name>/ and open it. The first sheet is
    empty, or a copy of the .cadjson drawing `from_drawing`. Device references
    (relay coil <-> contacts) and cross-reference arrows then work across sheets."""
    return _call("create_project", folder=folder, name=name, sheet_name=sheet_name,
                 from_drawing=from_drawing or None)


@mcp.tool()
def add_sheet(name: str = "", position: int | None = None, from_drawing: str = "") -> dict:
    """Add a sheet to the open project and switch to it. `position` is the 0-based
    place in the sheet order (default: at the end); `from_drawing` copies a .cadjson."""
    return _call("add_sheet", name=name, position=position, from_drawing=from_drawing or None)


@mcp.tool()
def list_sheets() -> dict:
    """Sheets of the open project (index, number, name, active)."""
    return _call("list_sheets")


@mcp.tool()
def switch_sheet(index: int) -> dict:
    """Switch to sheet `index` (0-based); the current sheet is saved first."""
    return _call("switch_sheet", index=index)


@mcp.tool()
def save_project() -> dict:
    """Save the current sheet and the project file."""
    return _call("save_project")


@mcp.tool()
def place_terminal(x: float, y: float, strip: str = "-X1", number: str = "1",
                   style: str = "circle") -> dict:
    """Place a terminal (strip designation e.g. "-X6", terminal number). Placed on a
    wire it snaps into it. `style`: "circle", "box" or "slash" (IEC circle with a
    diagonal stroke, 3 mm). Returns top/bottom points."""
    return _call("place_terminal", x=x, y=y, strip=strip, number=number, style=style)


@mcp.tool()
def open_project(path: str) -> dict:
    """Open a project (.relayprj, or an older .katieprj) - in a new tab when the current
    drawing has content."""
    return _call("open_project", path=path)


@mcp.tool()
def place_cable(x: float, y: float, length: float = 40.0, cab: str = "", typ: str = "",
                man: str = "") -> dict:
    """Place a cable: a horizontal line from (x, y) `length` mm to the right with its
    designation (`cab`, e.g. "-W1"), type and manufacturer. Vertical wires crossing it
    get core markings automatically (see `crossings` in the result)."""
    return _call("place_cable", x=x, y=y, length=length, cab=cab, typ=typ, man=man)


@mcp.tool()
def add_coordinate_frame(x: float, y: float, width: float, height: float,
                         columns: int = 20, rows: int = 12, replace: bool = False,
                         margin: float = 5.0, text_height: float = 3.5) -> dict:
    """Add the sheet's coordinate frame: column numbers along the top, row letters
    (A = top) down the left, lower-left corner at (x, y). Device references and
    cross-reference arrows then name the zone, e.g. "(4-J-15)" = sheet 4, row J,
    column 15. Make it enclose the whole drawing. `margin` = width of the label
    strip (mm), `text_height` of the labels."""
    return _call("add_coordinate_frame", x=x, y=y, width=width, height=height,
                 columns=columns, rows=rows, replace=replace, margin=margin,
                 text_height=text_height)


@mcp.tool()
def number_wires(names: dict[str, str] | None = None, start: int = 1,
                 min_length: float = 12.0, height: float = 2.0, keep: bool = True,
                 only_named: bool = False) -> dict:
    """Wire numbers (EPLAN style) for the current sheet: one name per net, written on
    each of its wire segments (along vertical wires). A net continues through
    terminals; devices separate nets. Names: `names` keyed by a pin on the net,
    e.g. {"-PLC1:Q0.0": "5"}, else the number the net already shows (`keep`), else
    the text of a cross-reference arrow on the net (e.g. "L2"), else the next free
    number from `start`. Re-running replaces the labels. Segments shorter than
    `min_length` mm get no label (unless the net has no longer one). Same as
    Electrical > Number wires in RelayCAD. `names` may also be keyed by a
    cross-reference arrow text (e.g. {"L1a": "L1"}); a name "" leaves that net
    unlabelled; `only_named` labels only nets that got a name."""
    return _call("number_wires", names=names or {}, start=start, min_length=min_length,
                 height=height, keep=keep, only_named=only_named)


@mcp.tool()
def list_nets() -> dict:
    """Nets of the current sheet: the pins ("-IND:pin") and arrow texts on each."""
    return _call("list_nets")


@mcp.tool()
def zone_at(x: float, y: float) -> dict:
    """Zone of a point on the current sheet as "row-column" (e.g. "J-15"), or ""."""
    return _call("zone_at", x=x, y=y)


@mcp.tool()
def move_element(index: int, dx: float = 0.0, dy: float = 0.0,
                 x: float | None = None, y: float | None = None) -> dict:
    """Move an element by (dx, dy), or to an absolute position (x and/or y of its
    insertion point - for symbols the point they were placed at)."""
    return _call("move_element", index=index, dx=dx, dy=dy, x=x, y=y)


@mcp.tool()
def rotate_element(index: int, angle: float, cx: float | None = None,
                   cy: float | None = None) -> dict:
    """Rotate an element counter-clockwise by `angle` degrees about (cx, cy),
    default its insertion point."""
    return _call("rotate_element", index=index, angle=angle, cx=cx, cy=cy)


@mcp.tool()
def mirror_element(index: int, axis: str = "vertical") -> dict:
    """Mirror an element. Symbols flip about their own vertical axis (toggle); other
    elements about a vertical or horizontal axis through their insertion point."""
    return _call("mirror_element", index=index, axis=axis)


@mcp.tool()
def set_symbol_values(index: int, values: dict[str, str]) -> dict:
    """Change a symbol's device fields (IND, MAN, TYP, PER), pin labels (VP1, VP2, ...)
    or other attributes; also IND/NUM of terminals and CAB/TYP of cables."""
    return _call("set_symbol_values", index=index, values=values)


@mcp.tool()
def get_element(index: int) -> dict:
    """All properties of one element. Symbols: block name, position, rotation, scale,
    mirrored, device values and role, attributes, absolute pins and references."""
    return _call("get_element", index=index)


@mcp.tool()
def find_elements(type: str = "", name: str = "", ind: str = "") -> dict:
    """Find elements by type (e.g. "block", "leitung", "klemme", "kabel", "text"),
    symbol block name (substring) and/or device designation (`ind`, e.g. "K1" or "-K1")."""
    return _call("find_elements", type=type, name=name, ind=ind)


@mcp.tool()
def open_drawing(path: str) -> dict:
    """Open a .cadjson drawing (in a new tab when the current drawing has content)."""
    return _call("open_drawing", path=path)


@mcp.tool()
def export_pdf(path: str, source: str = "model", colour: bool = True,
               frame: bool = False) -> dict:
    """Write the drawing as a one-page PDF. `source` is "model" or "layout"
    (the active layout sheet); `colour` False prints black; `frame` draws
    viewport frames in layouts."""
    return _call("export_pdf", path=path, source=source, colour=colour, frame=frame)


@mcp.tool()
def screenshot(window: bool = False) -> Image:
    """Screenshot (PNG) of the drawing canvas, or of the whole app window with
    menus and dialogs when `window` is true. Taken inside the app: the window is
    not raised and the user's mouse and focus are not touched."""
    return Image(data=base64.b64decode(_call("screenshot", window=window)["png_base64"]),
                 format="png")


@mcp.tool()
def draw_hatch(color: str, points: list[list[float]] | None = None,
               rect: list[float] | None = None, circle: list[float] | None = None,
               outline: bool = False, outline_color: str = "", width: float = 0.35,
               layer: str = "") -> dict:
    """Solid fill in `color` of a polygon `points`, a rectangle `rect` [x1, y1, x2, y2]
    or a circle `circle` [cx, cy, r]; `outline` adds a border (`outline_color`,
    `width` mm). For panel layouts, coloured device faces, logos."""
    return _call("draw_hatch", color=color, points=points, rect=rect, circle=circle,
                 outline=outline, outline_color=outline_color, width=width,
                 **_style(layer, ""))


@mcp.tool()
def draw_styled(items: list[dict]) -> dict:
    """Several primitives in one undo step. Each item: {"type": "line" (x1, y1, x2,
    y2) | "rect" (x1, y1, x2, y2) | "circle" (cx, cy, r) | "arc" (cx, cy, r, start,
    end) | "polyline" (points, closed) | "text" (x, y, text, height, angle, align
    e.g. "middle_center", bold, font), "color", "width" (mm), "linetype" ("solid",
    "thick", "dashed", "dashdot")} | "fill" (points, rect [x1, y1, x2, y2] or circle
    [cx, cy, r], optional outline_color). Later items are drawn on top."""
    return _call("draw_styled", items=items)


@mcp.tool()
def draw_table(x: float, y: float, columns: list[float], rows: list[list[str]],
               row_height: float | list[float] = 7.0, text_height: float = 2.5,
               header: int = 1, title: str = "", title_height: float = 12.0,
               title_text_height: float = 5.0, padding: float = 1.5,
               border_width: float = 0.7, grid_width: float = 0.35, color: str = "",
               text_color: str = "") -> dict:
    """Table with its top-left corner at (x, y): column widths (mm), rows of cell
    texts (use \n for a second line), one height or a list per row; the first
    `header` rows are bold; optional title row. Returns the bottom y."""
    return _call("draw_table", x=x, y=y, columns=columns, rows=rows,
                 row_height=row_height, text_height=text_height, header=header,
                 title=title, title_height=title_height,
                 title_text_height=title_text_height, padding=padding,
                 border_width=border_width, grid_width=grid_width, color=color,
                 text_color=text_color)


@mcp.tool()
def draw_image(path: str, x: float, y: float, width: float, height: float = 0.0) -> dict:
    """Place a PNG/JPG with its lower-left corner at (x, y), `width` mm (height from
    the aspect ratio unless given)."""
    return _call("draw_image", path=path, x=x, y=y, width=width, height=height or None)


@mcp.tool()
def place_black_box(x: float, y: float, width: float, height: float,
                    pins: list[dict], values: dict[str, str] | None = None,
                    texts: list[dict] | None = None, lines: list | None = None,
                    circles: list[list[float]] | None = None, hide: list[str] | None = None,
                    mask_at: list[float] | None = None, color: str = "",
                    text_color: str = "", tag_color: str = "", role: str = "haupt") -> dict:
    """Device drawn as a box with named pins - PLC cards, power supplies, switches,
    PCs - when no library symbol fits. (x, y) = lower-left corner. Each pin:
    {"name", "x", "y" (local, on an edge), "dir": "up"|"down"|"left"|"right",
    "style": "screw"|"circle"|"dot"|"rj45"|"box"|"none", "label", "label_offset",
    "label_height", "note" (e.g. "Spare", drawn rotated further in), "note_offset"}.
    `values` = IND, MAN, TYP, PER; `mask_at` = local lower-right corner of the device
    tag; `texts`/`lines`/`circles` add graphics in local coordinates; `role` "hilfs"
    makes the box an auxiliary part of a device shown elsewhere. Pins join nets like
    symbol pins ("IND:name")."""
    return _call("place_black_box", x=x, y=y, width=width, height=height, pins=pins,
                 values=values or {}, texts=texts or [], lines=lines or [],
                 circles=circles or [], hide=hide or [], mask_at=mask_at, color=color,
                 text_color=text_color, tag_color=tag_color, role=role)


@mcp.tool()
def setup_sheet_layout(format: str = "A4", title_block: str = "",
                       title_block_at: list[float] | None = None,
                       values: dict[str, str] | None = None,
                       model_origin: list[float] | None = None, frame: bool = False) -> dict:
    """Make the current sheet print-ready: its layout gets paper `format` (A4..A0), a
    locked 1:1 viewport over the whole page (model point `model_origin`, default 0,0,
    = lower-left paper corner), optionally RelayCAD's frame, and the title block
    template `title_block` (name from title_blocks/ in the program or project folder,
    or a .cadjson path) at `title_block_at` (default: frame corner) with custom field
    `values`. Automatic fields (PAGE, PAGES, SHEET, PROJECT, DRAWN, ...) fill in."""
    return _call("setup_sheet_layout", format=format, title_block=title_block,
                 title_block_at=title_block_at, values=values or {},
                 model_origin=model_origin, frame=frame)


@mcp.tool()
def set_project_data(values: dict) -> dict:
    """Project properties for title blocks (Project > Project properties), e.g.
    {"zeichnungsnummer": "HA0001-1", "gezeichnet": "HA", "firma": "...",
    "rev": [{"stand": "A", "aenderung": "", "name": "", "datum": ""}]}."""
    return _call("set_project_data", values=values)


@mcp.tool()
def set_sheet_info(index: int | None = None, name: str | None = None,
                   description: str | None = None, location: str | None = None) -> dict:
    """Rename a sheet or set its description / installation location."""
    return _call("set_sheet_info", index=index, name=name, description=description,
                 location=location)


@mcp.tool()
def export_project_pdf(path: str, sheets: list[int] | None = None, source: str = "layout",
                       colour: bool = True) -> dict:
    """All sheets (or `sheets`, 0-based) of the open project into one PDF, like
    Project > Print sheets: cross-references, device references and title blocks
    are resolved across the project."""
    return _call("export_project_pdf", path=path, sheets=sheets, source=source,
                 colour=colour)


@mcp.tool()
def list_menu() -> dict:
    """All menu entries as 'Menu/Sub menu/Item' paths with their state."""
    return _call("list_menu")


@mcp.tool()
def invoke_menu(path: str) -> dict:
    """Run a menu entry by its label path, e.g. 'Help/About' or 'Settings/Colour
    scheme/Light' (case-insensitive, '...' optional). Dialogs it opens stay open;
    look with screenshot(window=True) and close them with close_dialogs."""
    return _call("invoke_menu", path=path)


@mcp.tool()
def set_view(view: str, layout: int = 0) -> dict:
    """Switch the view: 'model', 'layout' (sheet `layout`, 0-based) or '3d'."""
    return _call("set_view", view=view, layout=layout)


@mcp.tool()
def press_button(text: str, nth: int = 0) -> dict:
    """Press a button by its text, e.g. 'Layers...' on the toolbar or 'OK' / 'Cancel'
    in an open dialog ('...' optional, case-insensitive). `nth` picks among several
    buttons with the same text."""
    return _call("press_button", text=text, nth=nth)


@mcp.tool()
def close_dialogs() -> dict:
    """Close every open dialog window and menu."""
    return _call("close_dialogs")


if __name__ == "__main__":
    mcp.run()
