# -*- coding: utf-8 -*-
"""Display names of the built-in layers and line types: translated for the eye only. The German
identifiers (what drawing files store) are never changed; German and user-made names stay as they are."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401  (installs the tkinter stand-in)
import relaycad.common.i18n as I
from relaycad.common import bezeichner as B
from relaycad.model.core import LINIENTYPEN

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


I.SPRACHE["aktuell"] = "en"
check(B.anzeige("Volllinie (schmal)") == "Continuous (thin)", "Linientyp schmal")
check(B.anzeige("Strichpunktlinie (Achse)") == "Dash-dot (centre)", "Linientyp Achse")
check(B.anzeige("Konstruktion") == "Construction", "Ebene Konstruktion")
check(B.anzeige("Bemaßung") == "Dimensions", "Ebene Bemassung")
check(B.anzeige("0") == "0" and B.anzeige("E_LINES") == "E_LINES", "Ebene 0 und E_* bleiben")
check(B.anzeige("Meine Ebene") == "Meine Ebene", "eigene Namen bleiben")
check(B.anzeige("") == "", "leer bleibt leer")

# every line type the program knows has a display name in every language
for lang in ("en", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    for name in LINIENTYPEN:
        check(B.anzeige(name) != name, "%s hat Anzeigenamen in %s" % (name, lang))

# a whole sentence (status line): identifiers inside are replaced, other words are not touched
I.SPRACHE["aktuell"] = "en"
check(B.anzeige_text("Layer 'Konstruktion' assigned to 3 object(s)") == "Layer 'Construction' assigned to 3 object(s)", "Satz")
check(B.anzeige_text("Linientyp: Volllinie (schmal), 3 Objekte") == "Linientyp: Continuous (thin), 3 Objekte", "Satz mit Linientyp")
check(B.anzeige_text("Schriftfeld und Schrift") == "Schriftfeld und Text", "Wortgrenze: Schriftfeld bleibt")
check(B.anzeige_text("Verdeckte Kanten") == "Verdeckte Kanten", "Verdeckte bleibt")
check(B.anzeige_text("nothing here") == "nothing here" and B.anzeige_text("") == "", "ohne Treffer unveraendert")

# German keeps the identifiers; the stored identifiers themselves are untouched
I.SPRACHE["aktuell"] = "de"
check(B.anzeige("Volllinie (schmal)") == "Volllinie (schmal)", "Deutsch bleibt Deutsch")
check(B.anzeige_text("Ebene Konstruktion") == "Ebene Konstruktion", "Deutscher Satz bleibt")
check("Volllinie (schmal)" in LINIENTYPEN and "Strichlinie (verdeckt)" in LINIENTYPEN, "gespeicherte Bezeichner unveraendert")
I.SPRACHE["aktuell"] = "en"

print("OK     test_bezeichner - OK (%d Pruefungen)" % ok)
