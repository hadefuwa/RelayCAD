# -*- coding: utf-8 -*-
"""
relaycad/common/bezeichner.py - display names of the built-in layers and line types (NO Tkinter).

Drawing files store these as German identifiers ("Volllinie (schmal)", "Konstruktion" ...), and the
program looks them up by that spelling, as KatieCAD does. So the identifiers never change; only
what the user SEES is translated: the interface layer (relaycad/ui/kt) passes the text of
comboboxes, lists and labels through anzeige() / anzeige_text() when it draws them.

German stays as it is. Layers and line types the user made up are shown as typed.
"""

import re

from relaycad.common.i18n import SPRACHE

NAMEN = {
    # line types
    "Volllinie (breit)":        {"en": "Continuous (thick)",   "es": "Continua (gruesa)",   "fr": "Continu (épais)"},
    "Volllinie (schmal)":       {"en": "Continuous (thin)",    "es": "Continua (fina)",     "fr": "Continu (fin)"},
    "Strichlinie (verdeckt)":   {"en": "Dashed (hidden)",      "es": "Trazos (oculta)",     "fr": "Tirets (caché)"},
    "Strichpunktlinie (Achse)": {"en": "Dash-dot (centre)",    "es": "Trazo y punto (eje)", "fr": "Mixte (axe)"},
    "Freihandlinie":            {"en": "Freehand",             "es": "A mano alzada",       "fr": "Main levée"},
    "Schraffur":                {"en": "Hatch",                "es": "Sombreado",           "fr": "Hachures"},
    # built-in layers ("0" needs no translation)
    "Konstruktion":             {"en": "Construction",         "es": "Construcción",        "fr": "Construction"},
    "Bemaßung":                 {"en": "Dimensions",           "es": "Cotas",               "fr": "Cotation"},
    "Schrift":                  {"en": "Text",                 "es": "Texto",               "fr": "Texte"},
    "Verdeckt":                 {"en": "Hidden",               "es": "Oculto",              "fr": "Masqué"},
}

# longest first, so "Strichpunktlinie (Achse)" is never cut by a shorter match
_MUSTER = re.compile("|".join(r"(?<![\w])%s(?![\w])" % re.escape(k)
                              for k in sorted(NAMEN, key=len, reverse=True)))


def _sprache():
    return SPRACHE["aktuell"]


def anzeige(name):
    """Display name of an identifier ('' and unknown names unchanged)."""
    lang = _sprache()
    if lang == "de":
        return name
    t = NAMEN.get(name)
    if t:
        return t.get(lang) or t["en"]
    return _symbolname(name)


_ALTE_SYMBOLE = {
    "Schütz": "Contactor", "Spule": "Coil", "Sicherung": "Fuse", "Sicherung 1pol": "Fuse 1-pole",
    "Sicherung 1 pol": "Fuse 1-pole", "Sicherung 2pol": "Fuse 2-pole", "Sicherung 3pol": "Fuse 3-pole",
    "Leistungsschalter": "Circuit breaker", "Motorschutzschalter": "Motor protection switch",
    "Leitungsschutzschalter 1pol": "Circuit breaker 1-pole", "Hauptschalter 1p": "Main switch 1-pole",
    "FI 1pol": "RCD 1-pole", "FI 3pol": "RCD 3-pole", "FI 1p": "RCD 1-pole",
    "FI Schutzschalter 4pol": "RCD 4-pole", "CEE-Steckdose": "CEE socket", "Verbindung": "Connection",
    "Elektroherd Allg": "Electric cooker", "Schriftkopf A3": "Title block A3",
    "Schriftkkopf": "Title block", "Grenzen Blatt": "Sheet limits",
    "Stromlaufplan Verbindungspunkt": "Schematic connection point",
}


def _symbolname(name):
    """Library symbols carry German internal names ("Schütz", "Taster Öffner"); a text that is
    exactly such a name is shown with the English name of the symbol file (blocks.anzeigename)."""
    if not name or len(name) > 60:
        return name
    if name in _ALTE_SYMBOLE:                        # old names that have no symbol file any more
        return _ALTE_SYMBOLE[name]
    try:
        from relaycad.model.blocks import anzeigename
        return anzeigename(name)
    except Exception:
        return name


def anzeige_text(text):
    """A whole text (status line, label) with every identifier in it replaced by its display name."""
    if not text or _sprache() == "de":
        return text
    if not any(k in text for k in NAMEN):            # cheap test before the regular expression
        return _symbolname(text) if "\n" not in text else text
    return _MUSTER.sub(lambda m: anzeige(m.group(0)), text)
