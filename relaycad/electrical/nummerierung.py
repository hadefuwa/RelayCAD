# -*- coding: utf-8 -*-
"""
relaycad/electrical/nummerierung.py - Automatic device numbering (BSD-3-Clause, no Tk).

Devices whose designation (IND) is only a prefix without a number
('-K', 'K', '-K?') get the next free number: -K1, -K2 ... The numbers
continue after the highest number that already exists in the whole
project. Only main symbols (role "haupt") are numbered; auxiliary parts
are matched to their main symbol by the identical designation and are
not touched.

Works on element objects (open sheet) and on the plain dicts of the JSON
sheet files (other sheets).
"""

import re

from relaycad.electrical import kennzeichen as KZ


def _ign(flag):
    """single-pole copy left out? (project option may include it)"""
    from relaycad.model.core import einpolig_ignorieren
    return einpolig_ignorieren(flag)

_ZAHL_AM_ENDE = re.compile(r"^(.*?)(\d+)$")


def _typ(el):
    return el.get("typ") if isinstance(el, dict) else getattr(el, "typ", None)


def _get(o, k, default=None):
    return o.get(k, default) if isinstance(o, dict) else getattr(o, k, default)


def geraete_felder(el):
    """-> (holder, key, rolle, x, y) of the IND field of a device or None."""
    t = _typ(el)
    if t == "maske":
        if _ign(_get(el, "einpolig", False)):
            return None                  # single-pole copy keeps the identifier
        werte = _get(el, "werte")
        if isinstance(werte, dict) and "IND" in werte:
            return (werte, "IND", _get(el, "rolle", "haupt"),
                    _get(el, "x", 0.0), _get(el, "y", 0.0))
    elif t == "block":
        attr = _get(el, "attribute")
        if isinstance(attr, dict) and "IND" in attr:
            if isinstance(el, dict):
                maske = next((k for k in el.get("elemente", []) or []
                              if isinstance(k, dict) and k.get("typ") == "maske"), None)
                if maske and _ign(maske.get("einpolig")):
                    return None
                rolle = maske.get("rolle", "haupt") if maske else None
            else:
                m = el.geraet_maske() if hasattr(el, "geraet_maske") else None
                if m is not None and _ign(getattr(m, "einpolig", False)):
                    return None
                rolle = m.rolle if m is not None else None
            if rolle is not None:
                return (attr, "IND", rolle, _get(el, "x", 0.0), _get(el, "y", 0.0))
    return None


def zerlegen(ind):
    """'-K12' -> ('-K', 12);  '-K' / '-K?' -> ('-K', None);  '' -> (None, None)"""
    s = str(ind or "").strip()
    if not s or s.upper() == "IND":      # empty or the field name of the template
        return None, None
    m = _ZAHL_AM_ENDE.match(s)
    if m:
        return m.group(1), int(m.group(2))
    return s.rstrip("?*").strip() or None, None


def plan(blaetter, ziel_blaetter=None, start=1, struktur=None):
    """Computes the new designations.

    blaetter:      [(blatt, elemente)] in project order (all sheets)
    ziel_blaetter: set of sheets to be numbered (None = all)
    struktur:      {blatt: (function, location)}; every function/location counts on its own
    -> (aenderungen, ohne_praefix): aenderungen = [(holder, key, alt, neu,
    blatt)], ohne_praefix = number of main symbols with an empty IND."""
    hoechste = {}
    offen = []                           # (blatt, -y, x, holder, key, praefix)
    ohne = 0
    for blatt, elemente in blaetter:
        for el in elemente:
            f = geraete_felder(el)
            if f is None:
                continue
            holder, key, rolle, x, y = f
            wert = holder.get(key, "")
            praefix, nr = zerlegen(wert)
            wo = KZ.struktur(holder, (struktur or {}).get(blatt))
            if praefix is None:
                if rolle == "haupt" and (ziel_blaetter is None or blatt in ziel_blaetter):
                    ohne += 1
                continue
            if nr is not None:
                hoechste[(wo, praefix)] = max(hoechste.get((wo, praefix), start - 1), nr)
            elif rolle == "haupt" and (ziel_blaetter is None or blatt in ziel_blaetter):
                try:
                    yy, xx = -float(y), float(x)
                except (TypeError, ValueError):
                    yy, xx = 0.0, 0.0
                offen.append((blatt, yy, xx, holder, key, praefix, wo))
    order = {b: i for i, (b, _e) in enumerate(blaetter)}
    offen.sort(key=lambda o: (order.get(o[0], 0), round(o[1], 1), o[2]))
    aenderungen = []
    for blatt, _y, _x, holder, key, praefix, wo in offen:
        n = hoechste.get((wo, praefix), start - 1) + 1
        hoechste[(wo, praefix)] = n
        aenderungen.append((holder, key, holder.get(key, ""), f"{praefix}{n}", blatt))
    return aenderungen, ohne


def kopien_umnummerieren(neue, blaetter, struktur=None, neu_blatt=None):
    """Pasted / duplicated devices get the next free number when their designation (K1, -Q2 ...)
    is already used by a main symbol in the project, so a copied circuit becomes K2, Q2 ...

    neue:     the newly inserted elements
    blaetter: [(blatt, elemente)] of the whole project; the new elements may be in it (they are
              skipped, they are not "existing")
    A designation is only changed when the copy contains a main symbol with it. Auxiliary parts
    (contacts) with the same designation follow the main symbol. A lone contact copied next to
    its coil keeps its designation (it belongs to that coil). Designations without a number
    ('-K') are left for 'Number devices automatically'.
    struktur:  {blatt: (function, location)}; a tag is only taken within the same function and location
    neu_blatt: the sheet the new elements are on (default: the first one of `blaetter`)
    -> {old: new}"""
    if neu_blatt is None and blaetter:
        neu_blatt = blaetter[0][0]
    hier = (struktur or {}).get(neu_blatt)
    neu_ids = {id(e) for e in neue}
    vorhanden = set()
    hoechste = {}
    for blatt, elemente in blaetter:
        for el in elemente:
            if id(el) in neu_ids:
                continue
            f = geraete_felder(el)
            if f is None:
                continue
            holder, key, rolle, _x, _y = f
            wert = str(holder.get(key, "") or "").strip()
            praefix, nr = zerlegen(wert)
            if praefix is None or nr is None:
                continue
            wo = KZ.struktur(holder, (struktur or {}).get(blatt))
            hoechste[(wo, praefix)] = max(hoechste.get((wo, praefix), 0), nr)
            if rolle == "haupt":
                vorhanden.add((wo, wert))
    felder = [f for f in (geraete_felder(el) for el in neue) if f is not None]
    haupt = sorted((f for f in felder if f[2] == "haupt"),
                   key=lambda f: (-_zahl(f[4]), _zahl(f[3])))
    abbild = {}
    for holder, key, _rolle, _x, _y in haupt:
        wert = str(holder.get(key, "") or "").strip()
        praefix, nr = zerlegen(wert)
        wo = KZ.struktur(holder, hier)
        if praefix is None or nr is None or (wo, wert) not in vorhanden or (wo, wert) in abbild:
            continue
        n = hoechste.get((wo, praefix), 0) + 1
        hoechste[(wo, praefix)] = n
        abbild[(wo, wert)] = f"{praefix}{n}"
    for holder, key, _rolle, _x, _y in felder:
        wert = str(holder.get(key, "") or "").strip()
        neu = abbild.get((KZ.struktur(holder, hier), wert))
        if neu:
            holder[key] = neu
    return {alt: neu for (_wo, alt), neu in abbild.items()}


def _zahl(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def anwenden(aenderungen):
    for holder, key, _alt, neu, _blatt in aenderungen:
        holder[key] = neu
    return len(aenderungen)
