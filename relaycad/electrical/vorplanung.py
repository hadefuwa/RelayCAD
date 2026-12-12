# -*- coding: utf-8 -*-
"""
relaycad/electrical/vorplanung.py - pre-planning (B8 of docs/FEATURE_PLAN.md; NO Tkinter).

A plan is a list of devices you intend to draw: {"ind": "K1", "typ": "Contactor", "funktion": "Main contactor",
"symbol": "Contactor 3-pole"}. It is stored in the project (Projekt.daten["vorplanung"]). The project check
reports devices that are planned but not drawn yet, and drawn main devices that are not in the plan.
"""
import csv
import io

FELDER = ("ind", "typ", "funktion", "symbol")
SCHLUESSEL = "vorplanung"


def normalisieren(eintrag):
    """-> clean dict with the four text fields (stripped), or None without an identifier."""
    if not isinstance(eintrag, dict):
        return None
    e = {f: str(eintrag.get(f, "") or "").strip() for f in FELDER}
    if e["ind"].startswith("-"):
        e["ind"] = e["ind"][1:]
    return e if e["ind"] else None


def plan_lesen(projekt_daten):
    """The plan of a project's daten dict; no duplicates (the first of an identifier wins)."""
    gesehen, plan = set(), []
    for roh in (projekt_daten or {}).get(SCHLUESSEL, []) or []:
        e = normalisieren(roh)
        if e and e["ind"].lower() not in gesehen:
            gesehen.add(e["ind"].lower())
            plan.append(e)
    return plan


def plan_schreiben(projekt_daten, plan):
    projekt_daten[SCHLUESSEL] = [e for e in (normalisieren(x) for x in plan) if e]


def ids_erzeugen(praefix, anzahl, start=1):
    """['K1', 'K2', ...] - convenience for adding several devices of one kind."""
    return ["%s%d" % (praefix, start + i) for i in range(int(anzahl))]


def zeichnet_geraete(blaetter):
    """Identifiers (lower case, no leading '-') of the main devices that are drawn in `blaetter`
    ([(index, name, elements)]). The same test as the project check uses."""
    from relaycad.electrical.pruefung import _geraet_daten
    from relaycad.model.core import ist_einpolig
    ids = {}
    for _i, _n, elemente in blaetter:
        for el in elemente:
            if ist_einpolig(el):
                continue
            g = _geraet_daten(el)
            if g and g[1] == "haupt" and g[0]:
                ids.setdefault(g[0].lstrip("-").lower(), g[0].lstrip("-"))
    return ids


def status(plan, blaetter):
    """-> (offen, gezeichnet, ungeplant): planned entries not drawn, planned entries drawn, and the
    identifiers drawn but not planned."""
    ist = zeichnet_geraete(blaetter)
    offen = [e for e in plan if e["ind"].lower() not in ist]
    fertig = [e for e in plan if e["ind"].lower() in ist]
    geplant = {e["ind"].lower() for e in plan}
    ungeplant = sorted(v for k, v in ist.items() if k not in geplant)
    return offen, fertig, ungeplant


def aus_csv(text):
    """CSV or tab text (header optional; columns ind, typ, funktion, symbol) -> plan list."""
    text = text.lstrip("﻿")
    probe = text.splitlines()[0] if text.strip() else ""
    delim = max(";,\t", key=probe.count) if probe else ";"
    zeilen = [z for z in csv.reader(io.StringIO(text), delimiter=delim) if any(c.strip() for c in z)]
    if not zeilen:
        return []
    kopf = [c.strip().lower() for c in zeilen[0]]
    if "ind" in kopf or "device" in kopf or "name" in kopf:
        zuordnung = {}
        for f, namen in (("ind", ("ind", "device", "name")), ("typ", ("typ", "type")),
                         ("funktion", ("funktion", "function")), ("symbol", ("symbol",))):
            for n in namen:
                if n in kopf:
                    zuordnung[f] = kopf.index(n)
                    break
        daten = zeilen[1:]
    else:
        zuordnung = {f: i for i, f in enumerate(FELDER)}
        daten = zeilen
    plan = []
    for z in daten:
        plan.append({f: (z[i] if i < len(z) else "") for f, i in zuordnung.items()})
    gesehen, aus = set(), []
    for e in map(normalisieren, plan):
        if e and e["ind"].lower() not in gesehen:
            gesehen.add(e["ind"].lower())
            aus.append(e)
    return aus


def nach_csv(plan, kopf=("ind", "typ", "funktion", "symbol")):
    out = io.StringIO()
    w = csv.writer(out, delimiter=";", lineterminator="\n")
    w.writerow(kopf)
    for e in plan:
        w.writerow([e.get(f, "") for f in FELDER])
    return out.getvalue()


def befunde_texte(plan, blaetter):
    """[('fehlt', entry)] for planned-but-undrawn and [('ungeplant', ind)] for drawn-but-unplanned.
    Empty plan -> empty list (a project without a plan is not checked)."""
    if not plan:
        return []
    offen, _f, ungeplant = status(plan, blaetter)
    return [("fehlt", e) for e in offen] + [("ungeplant", i) for i in ungeplant]


def symbol_pfad(name, wurzel):
    """File of the library symbol under `wurzel` whose file name (without extension, blanks collapsed) equals
    `name`, case-insensitive; '' without a match or without a name. The first match in folder order wins."""
    import os
    einfach = lambda t: " ".join(str(t).split()).lower()
    ziel = einfach(name)
    if not ziel:
        return ""
    for ordner, dirs, dateien in os.walk(wurzel):
        dirs.sort()
        for f in sorted(dateien):
            stamm, ext = os.path.splitext(f)
            if ext.lower() == ".relayblock" and einfach(stamm) == ziel:
                return os.path.join(ordner, f)
    return ""
