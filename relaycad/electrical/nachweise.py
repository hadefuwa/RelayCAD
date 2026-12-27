# -*- coding: utf-8 -*-
"""
relaycad/electrical/nachweise.py - short circuit, selectivity and safety performance level
(BSD-3-Clause, NO Tkinter). DESIGN AIDS with simplified methods, not certified calculations; the screens say so.

Short circuit (after IEC 60909, radial feeder, copper): the source is taken from the short-circuit current at the
start of the cable; its impedance is added to the cable's. Selectivity: only what can be said without the maker's
tables. Performance level: the simplified procedure of ISO 13849-1 (category, MTTFd, DCavg, CCF).
"""
import math

RHO_KALT, RHO_WARM = 0.018, 0.0225      # ohm mm2/m: 20 degC (largest current) and warm (smallest current)
X_JE_M = 0.00008                        # ohm/m reactance of a cable
C_MAX, C_MIN = 1.05, 0.95
K_PVC = 115.0                           # k of a PVC copper conductor for k2S2 >= I2t
AUSLOESUNG = {"B": (3.0, 5.0), "C": (5.0, 10.0), "D": (10.0, 20.0)}     # magnetic trip band, x In


def kurzschluss(ik_start_ka, laenge_m, querschnitt, spannung=400.0, nennstrom=16.0, kennlinie="B",
                schaltvermoegen_ka=6.0):
    """-> {"ik_max_ende_a", "ik_min_ende_a", "schaltvermoegen_ok", "abschaltung_ok", "ansprech_a",
    "t_zulaessig_s"}; raises ValueError for values that make no sense."""
    if min(ik_start_ka, querschnitt, spannung, nennstrom, schaltvermoegen_ka) <= 0 or laenge_m < 0:
        raise ValueError("values must be positive")
    u0 = spannung / math.sqrt(3.0)
    xq = u0 / (ik_start_ka * 1000.0)                        # source impedance, taken as reactive
    x = X_JE_M * laenge_m
    z_max = math.hypot(RHO_KALT * laenge_m / querschnitt, xq + x)
    ik_max = C_MAX * u0 / (C_MAX * z_max)                   # c cancels: the start value already contains it
    z_min = math.hypot(2 * RHO_WARM * laenge_m / querschnitt, 2 * (xq + x))       # line and return conductor
    ik_min = C_MIN * u0 / z_min
    ansprech = AUSLOESUNG[kennlinie][1] * nennstrom
    return {"ik_max_ende_a": ik_max, "ik_min_ende_a": ik_min,
            "schaltvermoegen_ok": schaltvermoegen_ka >= ik_start_ka,
            "abschaltung_ok": ik_min >= ansprech, "ansprech_a": ansprech,
            "t_zulaessig_s": (K_PVC * querschnitt / (ik_start_ka * 1000.0)) ** 2}


def selektivitaet(oben_art, oben_in, unten_art, unten_in, oben_kennlinie="C"):
    """oben = upstream, unten = downstream; art "sicherung" (gG fuse) or "schalter" (circuit breaker).
    -> (verdict, limit in A or None): "selektiv", "nicht", "teilweise" (up to the limit) or "tabelle" (only the
    maker's tables can tell)."""
    if oben_in <= unten_in:
        return "nicht", None
    if oben_art == "sicherung" and unten_art == "sicherung":
        return ("selektiv" if oben_in / unten_in >= 1.6 else "nicht"), None
    if oben_art == "schalter":
        return "teilweise", AUSLOESUNG[oben_kennlinie][0] * oben_in       # below the upstream breaker's trip
    return "tabelle", None


# ------------------------------------------------------------------ ISO 13849-1
STUFEN = "abcde"
_PL = {("B", "keine"): ("a", "b", "b"), ("1", "keine"): (None, None, "c"),
       ("2", "niedrig"): ("a", "b", "c"), ("2", "mittel"): ("b", "c", "d"),
       ("3", "niedrig"): ("b", "c", "d"), ("3", "mittel"): ("c", "d", "d"),
       ("4", "hoch"): (None, None, "e")}


def plr(schwere, haeufigkeit, vermeidbar):
    """Required performance level from S (1/2), F (1/2), P (1/2): the risk graph."""
    return STUFEN[max(0, (schwere - 1) * 2 + (haeufigkeit - 1) + (vermeidbar - 1))]


def mttfd_aus_b10d(b10d, betaetigungen_je_jahr):
    return b10d / (0.1 * betaetigungen_je_jahr)


def mttfd_klasse(jahre):
    """0 low (3 to 10 years), 1 medium (10 to 30), 2 high (30 and more, capped at 100); None below 3."""
    return None if jahre < 3 else 0 if jahre < 10 else 1 if jahre < 30 else 2


def dc_klasse(prozent):
    return "keine" if prozent < 60 else "niedrig" if prozent < 90 else "mittel" if prozent < 99 else "hoch"


def pl(kategorie, mttfd_jahre, dc_prozent, ccf_punkte=0):
    """-> (performance level "a".."e" or None, reason key or ""). Categories 2, 3, 4 need 65 CCF points."""
    k = str(kategorie)
    if k in ("2", "3", "4") and ccf_punkte < 65:
        return None, "ccf"
    m = mttfd_klasse(mttfd_jahre)
    if m is None:
        return None, "mttfd"
    dc = dc_klasse(dc_prozent)
    if k in ("B", "1"):
        dc = "keine"                        # diagnostics do not count for B and 1
    elif k in ("2", "3") and dc == "hoch":
        dc = "mittel"                       # more diagnostics than the category needs
    zeile = _PL.get((k, dc))
    if zeile is None:
        return None, "dc"
    return (zeile[m], "") if zeile[m] else (None, "mttfd")
