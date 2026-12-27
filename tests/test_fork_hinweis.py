"""The About window names KatieCAD as the origin and keeps its copyright (BSD 3-Clause)."""
import os, sys
ORDNER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ORDNER)
from relaycad.common.i18n import TEXTE

n = 0
for sprache in ("de", "en", "es", "fr"):
    t = TEXTE[sprache]["info.copyright"]
    assert "KatieCAD" in t and "Merecete" in t and "RelayCAD" in t, "FEHLER: Fork-Hinweis " + sprache
    n += 1
with open(os.path.join(ORDNER, "LICENSE"), encoding="utf-8") as f:
    assert "Copyright (c) 2026 Merecete" in f.read(), "FEHLER: LICENSE behaelt den Urheber"
print("OK     test_fork_hinweis - OK (%d Pruefungen)" % (n + 1))
