# -*- coding: utf-8 -*-
"""
relaycad/electrical/fussabdruck.py - panel footprints from the circuit diagram (E1 of docs/FEATURE_PLAN.md; NO Tkinter).

Project > Generate panel layout places a footprint (a symbol of the library group "Panel layout") for every device of the
diagram on a panel sheet, with the device name in the attribute DEV. Which footprint a device gets:

1. the "Footprint" column of its parts catalogue entry (by TYP), the name of a footprint symbol;
2. else a default from the function class and the symbol name (a 3-pole breaker gets "Panel MCB 3-pole" ...).

Devices without a footprint are listed. Running it again adds new devices, reports the ones no longer in the diagram and
keeps the footprints you moved.
"""
import os
import re

from relaycad.electrical import funktionsklasse as F
from relaycad.electrical.pruefung import _geraet_daten
from relaycad.model.core import BlockReferenz, Klemme, ist_einpolig
from relaycad.reports.netz import leisten_ermitteln

DEV = "DEV"
ABSTAND = 10.0


def standard_fussabdruck(klasse, englisch):
    """Default footprint name for a function class and the English symbol name, or ''."""
    n = str(englisch or "").lower()
    if klasse == F.SCHUETZ:
        return "Panel interface relay" if "plug-in relay" in n else "Panel contactor 3-pole"
    if klasse == F.SCHUTZ:
        if "motor protection" in n:
            return "Panel motor protection switch"
        if re.search(r"breaker|rcd|arc-fault|overvoltage", n):
            if "1-pole" in n or n.endswith(" 1p"):
                return "Panel MCB 1-pole"
            if "2-pole" in n:
                return "Panel MCB 2-pole"
            return "Panel MCB 3-pole"
        return ""
    if klasse == F.VERSORGUNG and "power supply" in n:
        return "Panel power supply 24 V"
    if klasse == F.ANTRIEB:
        return "Panel VFD" if "vfd" in n else ""
    if klasse == F.SPS:
        return "Panel PLC module" if "plc" in n else ""
    if klasse == F.KLEMME and "terminal" in n:
        return "Panel terminal block"
    return ""


def deutsch_zu_englisch(symbol_dir=None):
    """{German block name: English file stem} of the library (cached with the class table's folder)."""
    import json
    symbol_dir = symbol_dir or F.SYMBOL_DIR
    out = {}
    for wurzel, dirs, dateien in os.walk(symbol_dir):
        dirs.sort()
        for f in sorted(dateien):
            if f.endswith(".relayblock"):
                try:
                    with open(os.path.join(wurzel, f), encoding="utf-8") as fh:
                        out.setdefault(json.load(fh)["block"]["name"], f[:-len(".relayblock")])
                except (OSError, ValueError, KeyError, TypeError):
                    continue
    return out


def geraete_erfassen(blaetter, klassen=None, namen_en=None):
    """The devices of the diagram: [{"ind", "klasse", "englisch", "typ", "blatt"}], one per designation. Main devices
    only (no auxiliary parts, no single-pole copies); each terminal strip counts as one device (its name)."""
    klassen = F.bibliothek_klassen() if klassen is None else klassen
    namen_en = deutsch_zu_englisch() if namen_en is None else namen_en
    out, gesehen = [], set()
    for b in blaetter:
        elemente = b[2]
        leisten = leisten_ermitteln([e for e in elemente if isinstance(e, Klemme) and not ist_einpolig(e)])
        for el in elemente:
            if ist_einpolig(el):
                continue
            if isinstance(el, Klemme):
                leiste = (leisten.get(id(el), "") or el.werte.get("IND", "").strip()).lstrip("-")
                if leiste and leiste.lower() not in gesehen:
                    gesehen.add(leiste.lower())
                    out.append({"ind": leiste, "klasse": F.KLEMME, "englisch": "terminal", "typ": "", "blatt": b[0]})
                continue
            g = _geraet_daten(el)
            if g is None or g[1] != "haupt" or not g[0]:
                continue
            ind = g[0].lstrip("-")
            if ind.lower() in gesehen:
                continue
            gesehen.add(ind.lower())
            klasse = F.klasse_von_referenz(el, klassen) if isinstance(el, BlockReferenz) else F.SONSTIGE
            en = namen_en.get(getattr(el, "block_name", ""), getattr(el, "block_name", ""))
            typ = (el.attribute.get("TYP", "") if isinstance(el, BlockReferenz) else el.werte.get("TYP", ""))
            out.append({"ind": ind, "klasse": klasse, "englisch": en, "typ": "" if typ == "TYP" else typ,
                        "blatt": b[0]})
    return out


def fussabdruck_waehlen(geraet, katalog):
    """Footprint name for a device: catalogue entry (katalog = {TYP.upper(): entry}) first, then the default."""
    e = (katalog or {}).get(str(geraet.get("typ", "")).strip().upper())
    if e and str(e.get("fussabdruck", "")).strip():
        return str(e["fussabdruck"]).strip()
    return standard_fussabdruck(geraet["klasse"], geraet["englisch"])


def abgleichen(geraete, katalog, vorhanden):
    """Compares the diagram with the panel sheet. vorhanden = {DEV text: footprint block name or None}.
    -> {"neu": [(device, footprint)], "behalten": [DEV], "entfernt": [DEV], "ohne": [device]}.
    A device that already has a footprint on the panel sheet is kept as it is, wherever it was moved to."""
    vorh = {k.lstrip("-").lower(): k for k in vorhanden}
    neu, behalten, ohne = [], [], []
    ind_ok = set()
    for g in geraete:
        ind_ok.add(g["ind"].lower())
        if g["ind"].lower() in vorh:
            behalten.append(vorh[g["ind"].lower()])
            continue
        fp = fussabdruck_waehlen(g, katalog)
        if fp:
            neu.append((g, fp))
        else:
            ohne.append(g)
    entfernt = [k for k in vorhanden if k.lstrip("-").lower() not in ind_ok]
    return {"neu": neu, "behalten": behalten, "entfernt": entfernt, "ohne": ohne}


def platzieren(neu, lade_block, x0=0.0, y0=0.0, breite=600.0):
    """Block references for the new footprints, left to right in rows of at most `breite` mm. lade_block(name) ->
    block definition or None (reported in the second result). -> (references, [missing footprint names])."""
    refs, fehlt = [], []
    x, y, zeilenhoehe = x0, y0, 0.0
    for g, fp in neu:
        d = lade_block(fp)
        if d is None:
            fehlt.append(fp)
            continue
        probe = BlockReferenz(0.0, 0.0, d.name, d.elemente)
        try:
            bx1, by1, bx2, by2 = probe.bbox()
        except Exception:
            bx1, by1, bx2, by2 = 0.0, 0.0, 50.0, 80.0
        b, h = bx2 - bx1, by2 - by1
        if x > x0 and x + b > x0 + breite:
            x, y, zeilenhoehe = x0, y - zeilenhoehe - ABSTAND, 0.0
        ref = BlockReferenz(x - bx1, y - by2, d.name, d.elemente)
        ref.attribute[DEV] = g["ind"]
        refs.append(ref)
        x += b + ABSTAND
        zeilenhoehe = max(zeilenhoehe, h)
    return refs, sorted(set(fehlt))
