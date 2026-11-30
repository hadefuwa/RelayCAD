"""RelayCAD brand and colour palette (EPLAN-inspired: charcoal chrome, white sheet,
meaning-coded drawing colours). Everything the skin changes visually is set here.
"""

NAME = "RelayCAD"
NAME_HAUPT, NAME_AKZENT = "Relay", "CAD"      # wordmark: light part + blue part
UPSTREAM_NAME = "KatieCAD"

BRAND_BLUE = "#1f6fc5"

# ---- Interface chrome -------------------------------------------------
# Upstream FARBEN keys -> new values (replaces the "violett" default scheme).
CHROME = {
    "bg_dunkel":   "#191919",   # title bar, darkest
    "bg_mittel":   "#2d2d2d",   # ribbon / toolbars
    "bg_hell":     "#383838",   # panels, inputs
    "bg_hover":    "#454545",
    "rand":        "#555555",   # panel borders
    "text":        "#d0d0d0",
    "text_dim":    "#8f8f8f",
    "text_hell":   "#ffffff",
    "cyan":        "#5aa0e6",   # accent (active toggles, icons' highlight)
    "cyan_dunkel": "#0063b1",
    "magenta":     "#d16969",
    "gruen":       "#6ccb5f",
    "gelb":        "#e5c07b",
    "rot":         "#e65b5b",
    "orange":      "#e8a33d",
    "select_bg":   "#0078d4",   # selection highlight
    "select_fg":   "#ffffff",
}

# Literal upstream colours that are hard-coded in the UI code (not via FARBEN):
# old violet value -> new chrome value. Applies to every widget.
CHROME_LITERALE = {
    "#120a1f": CHROME["bg_dunkel"],
    "#1c132d": CHROME["bg_mittel"],
    "#281c3d": CHROME["bg_hell"],
    "#362452": CHROME["bg_hover"],
    "#4a396b": CHROME["rand"],
    "#d8d0e8": CHROME["text"],
    "#8b7ea8": CHROME["text_dim"],
    "#c29bff": CHROME["cyan"],
    "#b886fb": "#8fb8e8",
    "#805ad5": CHROME["cyan_dunkel"],
    "#321f5c": CHROME["select_bg"],
    "#e2d4ff": CHROME["select_fg"],
    "#7a5ab8": "#6a6a6a",
    "#ff2d95": CHROME["magenta"],
    "#39ff14": CHROME["gruen"],
    "#ffe600": CHROME["gelb"],
    "#ff1744": CHROME["rot"],
    "#ff9500": CHROME["orange"],
}

# ---- Drawing sheet ----------------------------------------------------
SHEET_BG = "#ffffff"
SHEET_RASTER = "#b4b4b4"      # grid base colour on the white sheet (mixed lighter by the app)
# Default model-space backgrounds of upstream that the skin replaces by the white
# sheet (any other colour the user picks is kept).
ALTE_HINTERGRUENDE = {"#120a1f", "#1c132d"}

# Element colours on the drawing canvas only (files keep their original colours,
# so drawings stay compatible with upstream KatieCAD).
ZEICHNUNG = {
    "#c29bff": "#2525df",   # layer 0 / symbols / device tags -> EPLAN blue
    "#b886fb": "#4a4a4a",   # construction
    "#ff2d95": "#008a00",   # dimensions -> green
    "#d8d0e8": "#1a1a1a",   # text layer
    "#8b7ea8": "#7a7a7a",   # hidden
    "#ff2d2d": "#e65b5b",   # wires (E_LINES)
    "#39ff14": "#00a000",
    "#ffe600": "#b08800",   # yellow would vanish on white
    "#ff1744": "#d03030",
    "#ff9500": "#d97a00",
    "#7a5ab8": "#c4c4c4",   # grid
    # theme colours the app also draws on the sheet (viewport frames, markers, ...)
    CHROME["cyan"]: "#2525df",
    CHROME["text"]: "#1a1a1a",
    CHROME["magenta"]: "#008a00",
    CHROME["gelb"]: "#b08800",
    CHROME["gruen"]: "#00a000",
}

# Menu label of the default colour scheme (upstream calls it "Violet").
SCHEMA_NAME = {"de": "Graphit (Standard)", "en": "Graphite (default)",
               "es": "Grafito (predeterminado)", "fr": "Graphite (par défaut)"}
