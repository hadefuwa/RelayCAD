# -*- coding: utf-8 -*-
"""
relaycad/electrical/navigator.py - navigator lists of a project (B7 of docs/FEATURE_PLAN.md; NO Tkinter).

One flat list of everything you look for in a project: devices, terminals, cables and connectors, each with the sheet
and position, so that a double click can jump to the symbol. suchen() filters it by kind and text.
"""
from relaycad.electrical.pruefung import _geraet_daten
from relaycad.model.core import BlockReferenz, ElektroMaske, Kabel, Klemme, ist_einpolig
from relaycad.reports.daten_listen import ist_stecker
from relaycad.reports.netz import leisten_ermitteln, wert_gesetzt

GERAET, KLEMME, KABEL, STECKER = "device", "terminal", "cable", "connector"
ARTEN = (GERAET, KLEMME, KABEL, STECKER)


def eintraege(blaetter):
    """[{"art", "name", "info", "blatt", "blatt_name", "x", "y"}] for all sheets ([(index, name, elements)]), sorted
    by kind, then name (natural order), then sheet."""
    out = []

    def add(art, name, info, b, el):
        out.append({"art": art, "name": str(name).strip(), "info": str(info or "").strip(), "blatt": b[0],
                    "blatt_name": b[1], "x": float(getattr(el, "x", 0.0)), "y": float(getattr(el, "y", 0.0))})
    for b in blaetter:
        elemente = b[2]
        leisten = leisten_ermitteln([e for e in elemente if isinstance(e, Klemme) and not ist_einpolig(e)])
        for el in elemente:
            if ist_einpolig(el):
                continue
            g = _geraet_daten(el)
            if g is not None:
                per, rolle = g[0], g[1]
                if rolle != "haupt" or not per:
                    continue
                typ = el.werte.get("TYP", "") if isinstance(el, ElektroMaske) else el.attribute.get("TYP", "")
                art = STECKER if ist_stecker(per, typ) else GERAET
                add(art, per, typ if typ != "TYP" else "", b, el)
            elif isinstance(el, Kabel):
                c = el.werte.get("CAB", "").strip()
                if c:
                    add(KABEL, c, el.werte.get("TYP", ""), b, el)
            elif isinstance(el, Klemme):
                leiste = leisten.get(id(el), "") or el.werte.get("IND", "").strip()
                num = el.werte.get("NUM", "").strip()
                if leiste or num:
                    add(KLEMME, (leiste + ":" if leiste else "") + num, el.werte.get("TYP", ""), b, el)
    out.sort(key=lambda e: (ARTEN.index(e["art"]), _natuerlich(e["name"]), e["blatt"]))
    return out


def _natuerlich(s):
    import re
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def suchen(liste, text="", arten=ARTEN):
    """Entries of the given kinds whose name, info or sheet name contains every word of `text` (case-insensitive)."""
    worte = str(text).lower().split()
    out = []
    for e in liste:
        if e["art"] not in arten:
            continue
        heu = (e["name"] + " " + e["info"] + " " + e["blatt_name"]).lower()
        if all(w in heu for w in worte):
            out.append(e)
    return out
