# -*- coding: utf-8 -*-
"""
relaycad/reports/etiketten_export.py - Label data for labelling software (NO Tkinter, BSD-3-Clause).

Marker printers import tables (Excel or CSV) and print one label per row. So every label to be
printed is its own row, split by kind because each kind goes on other material: device tags,
terminals, cables (one label per end) and wire ends (one per end, with the far end).
"""

import os

from relaycad.reports import daten_listen as DL
from relaycad.reports.seiten import netz_aufbauen
from relaycad.reports.anwenden import csv_sicher
from relaycad.reports.xlsx import xlsx_schreiben
import csv

ARTEN = ("geraete", "klemmen", "kabel", "adern")


def etiketten(blaetter, nummer, einbauorte=None, funktionen=None):
    """blaetter: [(idx, elements)] -> {kind: [{"text", "ziel", "einbauort"}]}."""
    netz = netz_aufbauen(blaetter, einbauorte, funktionen)
    out = {a: [] for a in ARTEN}
    namen = {"geraet": "geraete", "klemme": "klemmen", "kabel": "kabel"}
    for z in DL.etikettenliste(blaetter, nummer, netz, einbauorte, {k: k for k in namen}, funktionen):
        art = namen[z["art"]]
        zeile = {"text": z["etikett"], "ziel": "", "einbauort": z["einbauort"]}
        out[art].extend([zeile] * (2 if art == "kabel" else 1))
    for z in DL.verbindungsliste(netz, blaetter, nummer, einbauorte):
        for hier, dort in ((z["von"], z["nach"]), (z["nach"], z["von"])):
            out["adern"].append({"text": hier, "ziel": dort, "einbauort": z["einbauort"]})
    return out


def schreiben(pfad, daten, titel, spalten):
    """pfad ending .csv: one file per kind (name_kind.csv), else one workbook with one sheet per kind.
    titel: {kind: sheet name}; spalten: {"text"|"ziel"|"einbauort": heading}.
    Kinds without labels are left out. -> list of the files written."""
    voll = [a for a in ARTEN if daten.get(a)]
    if not voll:
        return []
    keys = lambda a: ["text", "ziel", "einbauort"] if a == "adern" else ["text", "einbauort"]
    if not pfad.lower().endswith(".csv"):
        xlsx_schreiben(pfad, [(titel[a], [(spalten[k], k, False) for k in keys(a)], daten[a]) for a in voll])
        return [pfad]
    basis = os.path.splitext(pfad)[0]
    pfade = []
    for a in voll:
        p = "%s_%s.csv" % (basis, a)
        with open(p, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow([spalten[k] for k in keys(a)])
            for z in daten[a]:
                w.writerow([csv_sicher(z[k]) for k in keys(a)])
        pfade.append(p)
    return pfade
