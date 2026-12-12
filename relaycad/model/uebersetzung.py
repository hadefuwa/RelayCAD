# -*- coding: utf-8 -*-
"""
relaycad/model/uebersetzung.py - translation of project texts (B9 of docs/FEATURE_PLAN.md; NO Tkinter).

The free texts of a project (Text elements) are collected into a table: source text -> one column per language.
The table lives in the project (Projekt.daten["uebersetzung"]):

    {"sprachen": ["en", "fr"], "tabelle": {"Motor": {"en": "Motor", "fr": "Moteur"}}, "druck": "en"}

`druck` is the language a project PDF is printed in (empty = as drawn). The drawing itself is not changed:
`uebersetzt(elemente, tabelle, sprache)` returns copies with the texts replaced, for printing and export.
Texts without a translation stay as they are.
"""
import copy
import csv
import io

from relaycad.model.core import Text

SCHLUESSEL = "uebersetzung"
SPRACHEN = ("de", "en", "es", "fr")


def _text_element(el):
    # AttributDefinition / Verbindungspunkt are subclasses of Text but hold names, not prose
    return type(el) is Text and bool(str(el.inhalt).strip())


def sammeln(blaetter):
    """[(text, count)] of all distinct Text contents in `blaetter` ([(index, name, elements)] or lists of
    elements), in order of first appearance."""
    anzahl = {}
    for b in blaetter:
        elemente = b[2] if isinstance(b, tuple) else b
        for el in elemente:
            if _text_element(el):
                anzahl[el.inhalt] = anzahl.get(el.inhalt, 0) + 1
    return list(anzahl.items())


def lesen(daten):
    """-> {"sprachen": [...], "tabelle": {...}, "druck": str} from a project's daten dict (always well formed)."""
    roh = (daten or {}).get(SCHLUESSEL)
    roh = roh if isinstance(roh, dict) else {}
    sprachen = [s for s in roh.get("sprachen", []) if isinstance(s, str) and s]
    tabelle = {}
    for q, d in (roh.get("tabelle") or {}).items():
        if isinstance(d, dict):
            tabelle[str(q)] = {k: str(v) for k, v in d.items() if isinstance(k, str)}
    druck = roh.get("druck") if isinstance(roh.get("druck"), str) else ""
    return {"sprachen": sprachen, "tabelle": tabelle, "druck": druck if druck in sprachen else ""}


def schreiben(daten, u):
    """Stores `u` (as lesen() returns it) in the daten dict; empty translations are dropped."""
    tabelle = {}
    for q, d in u.get("tabelle", {}).items():
        d = {k: v for k, v in d.items() if str(v).strip()}
        if d:
            tabelle[q] = d
    sprachen = [s for s in u.get("sprachen", []) if s]
    daten[SCHLUESSEL] = {"sprachen": sprachen, "tabelle": tabelle,
                         "druck": u.get("druck", "") if u.get("druck", "") in sprachen else ""}


def uebersetzt(elemente, tabelle, sprache):
    """Elements with the Text contents translated into `sprache`. Elements without a translation are returned
    as they are; translated ones are shallow copies (the originals stay untouched)."""
    if not sprache:
        return list(elemente)
    aus = []
    for el in elemente:
        neu = tabelle.get(el.inhalt, {}).get(sprache, "") if _text_element(el) else ""
        if neu:
            el = copy.copy(el)
            el.inhalt = neu
        aus.append(el)
    return aus


def fehlend(blaetter, u, sprache):
    """Source texts that have no translation into `sprache` yet."""
    return [t for t, _n in sammeln(blaetter) if not u["tabelle"].get(t, {}).get(sprache, "").strip()]


def aus_csv(text, u):
    """Reads a CSV (first column = source text, other columns named like languages) into `u`; new languages are
    added, existing translations are overwritten by non-empty cells. Returns the number of cells taken."""
    text = text.lstrip("﻿")
    zeilen = list(csv.reader(io.StringIO(text), delimiter=";"))
    if not zeilen:
        return 0
    kopf = [c.strip().lower() for c in zeilen[0]]
    spalten = {i: k for i, k in enumerate(kopf) if i > 0 and k}
    n = 0
    for z in zeilen[1:]:
        if not z or not z[0].strip():
            continue
        quelle = z[0].replace("\\n", "\n")
        for i, k in spalten.items():
            if i < len(z) and z[i].strip():
                if k not in u["sprachen"]:
                    u["sprachen"].append(k)
                u["tabelle"].setdefault(quelle, {})[k] = z[i].replace("\\n", "\n")
                n += 1
    return n


def nach_csv(blaetter, u):
    """CSV (semicolon) with the project's source texts and one column per language."""
    out = io.StringIO()
    w = csv.writer(out, delimiter=";", lineterminator="\n")
    w.writerow(["text"] + list(u["sprachen"]))
    for t, _n in sammeln(blaetter):
        w.writerow([t.replace("\n", "\\n")] + [u["tabelle"].get(t, {}).get(s, "").replace("\n", "\\n")
                                                for s in u["sprachen"]])
    return out.getvalue()
