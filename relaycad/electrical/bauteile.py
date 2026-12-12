# -*- coding: utf-8 -*-
"""
relaycad/electrical/bauteile.py - ratings in the parts catalogue (C1 of docs/FEATURE_PLAN.md; NO Tkinter).

A catalogue entry is a dict {typ, hersteller, bestellnr, beschreibung} plus optional ratings, all text so a
user can write what is printed on the part:
    spannung   rated voltage        "24 V", "230 V", "400"          -> volts
    strom      rated current        "16 A", "500 mA"                -> amperes
    leistung   rated power          "0,75 kW", "750 W", "1.5 kW"    -> watts
    verlust    power loss           "6 W", "0.8 W"                  -> watts
    masse      dimensions           "90 x 18 x 58" (mm, B x H x T)  -> (w, h, d) in mm
The calculations of D2 (cable sizing) and D3 (heat load) read the numbers through nennwerte().
"""
import json
import os
import re

RATING_FELDER = ("spannung", "strom", "leistung", "verlust", "masse")
EXTRA_FELDER = ("fussabdruck", "symbol")      # panel footprint name (E1), symbol the part belongs to (F1)
_ZAHL = re.compile(r"[-+]?\d+(?:[.,]\d+)?")
_FAKTOR = {"": 1.0, "v": 1.0, "a": 1.0, "w": 1.0, "ma": 1e-3, "ka": 1e3, "mw": 1e-3, "kw": 1e3,
           "mv": 1e-3, "kv": 1e3, "va": 1.0, "kva": 1e3}


def zahl_mit_einheit(text, einheiten=("v", "a", "w", "va", "ma", "ka", "kw", "mw", "kv", "mv", "kva")):
    """'0,75 kW' -> 750.0; '500 mA' -> 0.5; '24 V' -> 24.0; '16' -> 16.0; '' or no number -> None.
    The first number and the unit that follows it count; a unit of another quantity is ignored
    (so '230 V 16 A' read as a voltage gives 230)."""
    t = str(text or "").strip()
    m = _ZAHL.search(t)
    if not m:
        return None
    wert = float(m.group(0).replace(",", "."))
    rest = t[m.end():].strip().lower()
    einheit = re.match(r"[a-z]+", rest)
    f = _FAKTOR.get(einheit.group(0) if einheit else "", None)
    if f is None:
        f = 1.0
    return wert * f


def masse_lesen(text):
    """'90 x 18 x 58' -> (90.0, 18.0, 58.0); fewer numbers fill from the left; None if there is none."""
    zahlen = [float(z.replace(",", ".")) for z in _ZAHL.findall(str(text or ""))]
    if not zahlen:
        return None
    zahlen = (zahlen + [0.0, 0.0, 0.0])[:3]
    return tuple(zahlen)


def nennwerte(eintrag):
    """The numeric ratings of a catalogue entry: {'U': V, 'I': A, 'P': W, 'Pv': W, 'masse': (w, h, d)}.
    Only the ones the entry has."""
    out = {}
    if not isinstance(eintrag, dict):
        return out
    for schl, feld in (("U", "spannung"), ("I", "strom"), ("P", "leistung"), ("Pv", "verlust")):
        v = zahl_mit_einheit(eintrag.get(feld))
        if v is not None:
            out[schl] = v
    m = masse_lesen(eintrag.get("masse"))
    if m is not None:
        out["masse"] = m
    return out


def normalisieren(eintrag):
    """A clean copy: strings stripped, the rating fields always present (empty when unset)."""
    e = {k: str(eintrag.get(k, "") or "").strip() for k in ("typ", "hersteller", "bestellnr", "beschreibung")}
    for k in RATING_FELDER + EXTRA_FELDER:
        e[k] = str(eintrag.get(k, "") or "").strip()
    return e


def start_katalog():
    """A small catalogue of generic parts (no manufacturer) for the symbols RelayCAD provides, so the
    calculations work on the tutorial projects. Values are typical, not a data sheet."""
    pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bauteile_start.json")
    with open(pfad, "r", encoding="utf-8") as f:
        return [normalisieren(e) for e in json.load(f)]


def katalog_ergaenzen(katalog, neue):
    """Adds the entries of `neue` whose TYP is not in `katalog` yet (case ignored). Returns the new list;
    existing entries are never changed."""
    vorhanden = {str(e.get("typ", "")).strip().upper() for e in katalog or [] if isinstance(e, dict)}
    out = list(katalog or [])
    for e in neue:
        t = str(e.get("typ", "")).strip().upper()
        if t and t not in vorhanden:
            out.append(dict(e))
            vorhanden.add(t)
    return out
