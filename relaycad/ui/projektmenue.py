# -*- coding: utf-8 -*-
"""
relaycad/ui/projektmenue.py - how the Project menu is grouped (BSD-3-Clause, NO Tkinter).

The menu is built from AUFBAU, and the tutorials take the path of an entry from it (menu_pfad), so both say the
same. Entries are named by their text keys without "menu.projekt.".
"""
from relaycad.common.i18n import tr

TRENNER = None          # a separator line
_M = "menu.projekt."

# an entry: a key, TRENNER, or (group, entries) for a sub menu
AUFBAU = (
    "erstellen", "oeffnen", "speichern", "schliessen",
    "beispiele",
    ("gr.verwalten", ("eigenschaften", "tbfelder", "konf", "uebers", "sperren", "dateien", "umbenennen",
                      TRENNER, "loeschen")),
    TRENNER,
    "pruefen", "doku", "drucken",
    TRENNER,
    ("gr.blatt", ("blatt_neu", "blatt_duplizieren", "blatt_umbenennen_f2", "blatt_loeschen", TRENNER,
                  "revmarke", "kopie_vergleich", "schnapp")),
    ("gr.geraete", ("nummerieren", "nav", "bauteile", "katteil", TRENNER, "vorplan", "io", "sys", "mehr", TRENNER,
                    "kvorl", "stapel")),
    ("gr.schrank", ("panel", "platte", "draht", "pber", "waerme")),
    ("gr.rechnen", ("kabel", "kurz", "sich")),
    ("gr.export", ("export_projekt", "doku_listen", "sps_export", "etiketten", TRENNER, "netz_export",
                   "netz_vergleich")),
)


def schluessel(kurz):
    """The text key of an entry."""
    return "menu.datei.export_projekt" if kurz == "export_projekt" else _M + kurz


def gruppe_von(key):
    """The text key of the sub menu that holds the entry, or None for an entry at the top level."""
    for e in AUFBAU:
        if isinstance(e, tuple) and key in [schluessel(k) for k in e[1] if k is not TRENNER]:
            return _M + e[0]
    return None


def menu_pfad(key):
    """'Devices and terminals > Parts catalogue...' (only the entry for one at the top level)."""
    g = gruppe_von(key)
    return "%s > %s" % (tr(g), tr(key)) if g else tr(key)
