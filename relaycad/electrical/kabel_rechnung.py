# -*- coding: utf-8 -*-
"""
relaycad/electrical/kabel_rechnung.py - cable cross-section and voltage drop (D2 of docs/FEATURE_PLAN.md;
NO Tkinter).

For one cable: the design current (from the connected device's rating, C1) times the derating factors for
ambient temperature and grouping, the smallest standard cross-section that carries it for the installation
method, and the voltage drop over the length. The tables are in kabel_tabellen.json so the standard can
change; they were entered from the published values and are marked "VERIFY" in the file.

This is a DESIGN AID, not a certified calculation (see HINWEIS): it ignores short-circuit withstand, harmonics,
buried cables, cables in thermal insulation and the protective device's tripping curve. The screen must say so.
"""
import json
import math
import os

HINWEIS = ("Design aid, not a certified calculation. Check the cable, the protective device and the installation "
           "against the current standard.")
_TABELLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kabel_tabellen.json")
_cache = {}


def tabellen(pfad=None):
    """The tables of the standard (cached per file)."""
    pfad = pfad or _TABELLE
    if pfad not in _cache:
        with open(pfad, "r", encoding="utf-8") as f:
            _cache[pfad] = json.load(f)
    return _cache[pfad]


def _stufe(tab, wert):
    """Linear lookup in a factor table keyed by number text: the entry at or above `wert` (between two
    entries the more careful one: the lower factor); outside the table the nearest end."""
    schluessel = sorted(tab, key=float)
    zahlen = [float(k) for k in schluessel]
    if wert <= zahlen[0]:
        return tab[schluessel[0]]
    if wert >= zahlen[-1]:
        return tab[schluessel[-1]]
    for i in range(len(zahlen) - 1):
        if zahlen[i] <= wert <= zahlen[i + 1]:
            return min(tab[schluessel[i]], tab[schluessel[i + 1]])
    return tab[schluessel[-1]]


def umgebungsfaktor(temperatur_c, tab=None):
    return _stufe((tab or tabellen())["umgebung_faktor"], temperatur_c)


def gruppenfaktor(anzahl, tab=None):
    t = (tab or tabellen())["gruppen_faktor"]
    anzahl = max(1, int(anzahl))
    return t.get(str(anzahl), t[max(t, key=int)])


def strom_belastbarkeit(querschnitt, verlegeart="C", temperatur_c=30.0, gruppe=1, tab=None):
    """Current in A the cross-section may carry, with derating, or None if it is not in the table."""
    tab = tab or tabellen()
    if querschnitt not in tab["querschnitte_mm2"]:
        return None
    i = tab["querschnitte_mm2"].index(querschnitt)
    return tab["belastbarkeit_A"][verlegeart][i] * umgebungsfaktor(temperatur_c, tab) * gruppenfaktor(gruppe, tab)


def nennstrom_aus_leistung(leistung_w, spannung_v, phasen=3, cosphi=0.85, wirkungsgrad=0.9):
    """Design current in A of a motor-like load from its output power."""
    if spannung_v <= 0 or leistung_w < 0:
        raise ValueError("voltage must be positive")
    p_ein = leistung_w / max(wirkungsgrad, 1e-6)
    faktor = math.sqrt(3.0) if phasen == 3 else 1.0
    return p_ein / (faktor * spannung_v * max(cosphi, 1e-6))


def waehle_querschnitt(i_betrieb, verlegeart="C", temperatur_c=30.0, gruppe=1, mindest=1.5, tab=None):
    """The smallest standard cross-section (mm2, at least `mindest`) whose derated current carries i_betrieb,
    or None if even the largest does not."""
    tab = tab or tabellen()
    for q in tab["querschnitte_mm2"]:
        if q < mindest:
            continue
        if strom_belastbarkeit(q, verlegeart, temperatur_c, gruppe, tab) >= i_betrieb:
            return q
    return None


def spannungsfall(i_betrieb, laenge_m, querschnitt, spannung_v, phasen=3, cosphi=0.85, material="Cu", tab=None):
    """Voltage drop over `laenge_m` (one way): (volts, percent of spannung_v). Three-phase:
    sqrt(3) I L (R cos + X sin); single-phase or DC: 2 I L (R cos + X sin) (DC: cos = 1, X ignored)."""
    tab = tab or tabellen()
    rho = tab["spezifischer_widerstand_ohm_mm2_pro_m"][material]
    r = rho / querschnitt
    x = tab["reaktanz_ohm_pro_m"]
    sinphi = math.sqrt(max(0.0, 1.0 - cosphi * cosphi))
    faktor = math.sqrt(3.0) if phasen == 3 else 2.0
    if phasen == 0:                      # DC
        dU = 2.0 * i_betrieb * laenge_m * r
    else:
        dU = faktor * i_betrieb * laenge_m * (r * cosphi + x * sinphi)
    return dU, 100.0 * dU / spannung_v


def berechne(i_betrieb, laenge_m, spannung_v, phasen=3, cosphi=0.85, verlegeart="C", temperatur_c=30.0,
             gruppe=1, material="Cu", mindest=1.5, tab=None):
    """The whole result for one cable. If the cross-section chosen for the current gives too much voltage
    drop, the next larger ones are tried (reason 'spannungsfall'). Returns
    {'querschnitt', 'strom_zul', 'dU_v', 'dU_prozent', 'grenze', 'grund', 'ok', 'hinweis'}; querschnitt is None
    when no table value is large enough."""
    tab = tab or tabellen()
    grenze = tab["spannungsfall_grenze_prozent"]
    q0 = waehle_querschnitt(i_betrieb, verlegeart, temperatur_c, gruppe, mindest, tab)
    res = {"querschnitt": q0, "strom_zul": None, "dU_v": None, "dU_prozent": None, "grenze": grenze,
           "grund": "strom", "ok": False, "hinweis": HINWEIS}
    if q0 is None:
        return res
    q = q0
    for kandidat in [c for c in tab["querschnitte_mm2"] if c >= q0]:
        q = kandidat
        dU, p = spannungsfall(i_betrieb, laenge_m, q, spannung_v, phasen, cosphi, material, tab)
        if p <= grenze:
            break
        res["grund"] = "spannungsfall"
    res.update(querschnitt=q, strom_zul=strom_belastbarkeit(q, verlegeart, temperatur_c, gruppe, tab),
               dU_v=dU, dU_prozent=p, ok=p <= grenze)
    if q == q0:
        res["grund"] = "strom"
    return res
