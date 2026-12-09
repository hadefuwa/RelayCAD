# -*- coding: utf-8 -*-
"""
relaycad/manifest.py - Central list of all modules + version.
Used for a start-up self-check: are all modules present?
"""

VERSION = "1.7.28"

MODULE = {
    "relaycad.ui.app":            "CadApp: UI, events, tools, state, main()",
    "relaycad.ui.dialogs":        "All dialogs + licence window",
    "relaycad.ui.sidebar":        "Side bar: undo/redo + sheet list (resizable)",
    "relaycad.ui.widgets":        "Platform-independent buttons / colour swatches (macOS-safe)",
    "relaycad.ui.kt":             "Tkinter-compatible layer on Kivy (OpenGL user interface)",
    "relaycad.model.core":        "Data model, geometry, electrical elements, PDF writer",
    "relaycad.model.project":     "Project management (folder, sheet list, *.katieprj)",
    "relaycad.model.titleblock": "Title block templates (title_blocks/), frame geometry, automatic fields",
    "relaycad.model.blocks":      "Block / device files (*.relayblock) read/write",
    "relaycad.electrical.logic":  "Electrical logic: cross references, device references, wires",
    "relaycad.fileio.pdf":        "PDF output from model/layout",
    "relaycad.fileio.cad_import": "DXF/DWG import (ezdxf, ezdwg; LibreDWG optional)",
    "relaycad.fileio.dwg_schreiben": "DWG export (ezdwg writer)",
    "relaycad.common.i18n":       "UI texts DE/EN",
    "relaycad.common.config":     "Persistent user settings (language)",
}


def fehlende_module():
    """Returns the modules listed in MODULE that cannot be imported.
    Useful for a self-check at start-up."""
    import importlib.util
    fehlend = []
    for name in MODULE:
        try:
            if importlib.util.find_spec(name) is None:
                fehlend.append(name)
        except (ImportError, ValueError):
            fehlend.append(name)
    return fehlend
