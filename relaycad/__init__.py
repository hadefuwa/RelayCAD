"""RelayCAD - 2D CAD (Tkinter) with electrical extension."""
import os as _os

# Environment variables were called KATIECAD_* before the rename: they still work.
for _k, _v in list(_os.environ.items()):
    if _k.startswith("KATIECAD_") and ("RELAYCAD_" + _k[len("KATIECAD_"):]) not in _os.environ:
        _os.environ["RELAYCAD_" + _k[len("KATIECAD_"):]] = _v
