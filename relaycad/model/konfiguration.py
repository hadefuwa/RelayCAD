# -*- coding: utf-8 -*-
"""
relaycad/model/konfiguration.py - project options and named configurations (B4 of docs/FEATURE_PLAN.md; BSD-3-Clause).

A project has options ("Cooling", "Conveyor 2"), sheets can belong to one option, and a configuration is a named set of
options that are on. With a configuration active, the project print and export leave out the sheets of options that are
off; sheets without an option are always in. Stored in Projekt.daten["konfiguration"]:

    {"optionen": [name, ...], "konfigurationen": {name: [option, ...]}, "aktiv": name or "",
     "blaetter": {sheet file name: option}}
"""

SCHLUESSEL = "konfiguration"


def lesen(daten):
    roh = (daten or {}).get(SCHLUESSEL)
    roh = roh if isinstance(roh, dict) else {}
    optionen = []
    for o in roh.get("optionen", []) or []:
        o = str(o).strip()
        if o and o not in optionen:
            optionen.append(o)
    konf = {}
    for n, liste in (roh.get("konfigurationen") or {}).items():
        if isinstance(liste, list):
            konf[str(n)] = [str(o) for o in liste if str(o) in optionen]
    blaetter = {str(d): str(o) for d, o in (roh.get("blaetter") or {}).items() if str(o) in optionen}
    aktiv = roh.get("aktiv") if roh.get("aktiv") in konf else ""
    return {"optionen": optionen, "konfigurationen": konf, "aktiv": aktiv, "blaetter": blaetter}


def schreiben(daten, k):
    daten[SCHLUESSEL] = lesen({SCHLUESSEL: k})


def option_entfernen(k, option):
    """Takes an option out everywhere (configurations, sheets)."""
    k["optionen"] = [o for o in k["optionen"] if o != option]
    for n in k["konfigurationen"]:
        k["konfigurationen"][n] = [o for o in k["konfigurationen"][n] if o != option]
    k["blaetter"] = {d: o for d, o in k["blaetter"].items() if o != option}


def ist_aktiv(k, datei):
    """Is the sheet in the active configuration? No active configuration: everything is; a sheet without option: always."""
    if not k["aktiv"]:
        return True
    option = k["blaetter"].get(datei)
    return option is None or option in k["konfigurationen"].get(k["aktiv"], [])


def aktive_blaetter(k, dateien):
    """Indexes (into `dateien`, the sheet file names in order) of the sheets of the active configuration."""
    return [i for i, d in enumerate(dateien) if ist_aktiv(k, d)]


def vergleich(k, a, b):
    """Options on only in configuration a, and only in b: (nur_a, nur_b)."""
    sa, sb = set(k["konfigurationen"].get(a, [])), set(k["konfigurationen"].get(b, []))
    return sorted(sa - sb), sorted(sb - sa)
