# -*- coding: utf-8 -*-
"""
relaycad/electrical/katalogdatei.py - manufacturer catalogue files (F1 of docs/FEATURE_PLAN.md; NO Tkinter).

A catalogue file is a CSV (semicolon, comma or tab) or JSON list with one row per part. Columns (header names in German or
English, case ignored):

    typ / type / part            the TYP text that goes into the device mask      (required)
    hersteller / manufacturer    manufacturer (MAN)
    bestellnr / order number     order number
    beschreibung / description
    spannung, strom, leistung, verlust, masse     ratings, as in the parts catalogue
    fussabdruck / footprint      name of the panel footprint symbol
    symbol                       name of the library symbol the part belongs to ("Circuit breaker 3-pole"); empty = any

importieren() merges a file into a catalogue without changing parts that are already in it. waehlbar() lists the parts that fit a
placed symbol and anwenden() writes TYP and MAN of the chosen part into the symbol's device mask.
"""
import csv
import io
import json

from relaycad.electrical import bauteile as B

ALIAS = {
    "typ": ("typ", "type", "part", "typenbezeichnung", "tipo"),
    "hersteller": ("hersteller", "manufacturer", "fabricante", "fabricant", "mfr", "man"),
    "bestellnr": ("bestellnr", "bestellnummer", "order number", "order no", "order", "orderno", "ordernumber",
                  "artikelnummer", "article", "referencia", "référence", "reference"),
    "beschreibung": ("beschreibung", "description", "descripción", "descripcion"),
    "spannung": ("spannung", "voltage", "tensión", "tension"),
    "strom": ("strom", "current", "corriente", "courant"),
    "leistung": ("leistung", "power", "potencia", "puissance"),
    "verlust": ("verlust", "power loss", "loss", "pérdida", "perte"),
    "masse": ("masse", "maße", "dimensions", "size", "dimensiones"),
    "fussabdruck": ("fussabdruck", "fußabdruck", "footprint", "huella", "empreinte"),
    "symbol": ("symbol", "símbolo", "symbole"),
}


class KatalogFehler(Exception):
    pass


def _spalte(name):
    n = str(name).strip().lower().lstrip("﻿")
    for feld, namen in ALIAS.items():
        if n in namen:
            return feld
    return None


def lesen(inhalt):
    """CSV or JSON text/bytes -> [normalised entry]. Rows without a TYP are skipped; a repeated TYP keeps its first row.
    Raises KatalogFehler when the data has no TYP column or is not readable."""
    text = inhalt.decode("utf-8-sig", errors="replace") if isinstance(inhalt, bytes) else str(inhalt).lstrip("﻿")
    if not text.strip():
        return []
    if text.lstrip()[:1] in "[{":
        try:
            roh = json.loads(text)
        except ValueError as e:
            raise KatalogFehler("not valid JSON (%s)" % e)
        if isinstance(roh, dict):
            roh = roh.get("teile") or roh.get("parts") or roh.get("katalog") or []
        zeilen = [{(_spalte(k) or k): v for k, v in z.items()} for z in roh if isinstance(z, dict)]
    else:
        probe = text.splitlines()[0]
        delim = max(";,\t", key=probe.count)
        rows = list(csv.reader(io.StringIO(text), delimiter=delim))
        kopf = [_spalte(c) for c in rows[0]]
        if "typ" not in kopf:
            raise KatalogFehler("no TYP column (type / part) in the header")
        zeilen = [{k: (r[i] if i < len(r) else "") for i, k in enumerate(kopf) if k} for r in rows[1:]]
    out, gesehen = [], set()
    for z in zeilen:
        e = B.normalisieren(z)
        if e["typ"] and e["typ"].upper() not in gesehen:
            gesehen.add(e["typ"].upper())
            out.append(e)
    if not out and zeilen:
        raise KatalogFehler("no row has a TYP")
    return out


def importieren(katalog, inhalt):
    """Merges the file into `katalog` (list of dicts). Parts already there stay as they are. -> (new catalogue, added, kept)."""
    neu = lesen(inhalt)
    vorher = len(katalog or [])
    ergebnis = B.katalog_ergaenzen(katalog, neu)
    return ergebnis, len(ergebnis) - vorher, len(neu) - (len(ergebnis) - vorher)


def nach_csv(katalog):
    felder = ("typ", "hersteller", "bestellnr", "beschreibung") + B.RATING_FELDER + B.EXTRA_FELDER
    out = io.StringIO()
    w = csv.writer(out, delimiter=";", lineterminator="\n")
    w.writerow(felder)
    for e in katalog:
        e = B.normalisieren(e)
        w.writerow([e[f] for f in felder])
    return out.getvalue()


def _einfach(t):
    return " ".join(str(t or "").lower().split())


def waehlbar(katalog, symbol_name_en="", symbol_name_de="", suche=""):
    """Parts that fit a placed symbol: those whose `symbol` equals the symbol's English or German name (case ignored) or
    is empty. `suche` narrows by words in TYP, manufacturer, order number and description. Parts for exactly this symbol first."""
    namen = {_einfach(symbol_name_en), _einfach(symbol_name_de)} - {""}
    worte = str(suche).lower().split()
    genau, allgemein = [], []
    for e in katalog or []:
        s = _einfach(e.get("symbol", ""))
        if s and s not in namen:
            continue
        heu = " ".join(str(e.get(k, "")) for k in ("typ", "hersteller", "bestellnr", "beschreibung")).lower()
        if all(w in heu for w in worte):
            (genau if s else allgemein).append(e)
    return genau + allgemein


def anwenden(ziel, eintrag):
    """Writes TYP and MAN of the part into the symbol: a placed block (attributes TYP, MAN), or a device mask (werte).
    Returns True when something was written. An empty manufacturer leaves MAN as it is."""
    felder = {"TYP": eintrag.get("typ", ""), "MAN": eintrag.get("hersteller", "")}
    if hasattr(ziel, "geraet_maske"):                  # placed block
        m = ziel.geraet_maske()
        schreib = False
        for k, v in felder.items():
            if v and (k in ziel.attribute or (m is not None and k in m.werte)):
                ziel.attribute[k] = v
                if m is not None and k in m.werte:
                    m.werte[k] = v
                schreib = True
        return schreib
    werte = getattr(ziel, "werte", None)
    if werte is None:
        return False
    schreib = False
    for k, v in felder.items():
        if v and k in werte:
            werte[k] = v
            schreib = True
    return schreib
