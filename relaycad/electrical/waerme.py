# -*- coding: utf-8 -*-
"""
relaycad/electrical/waerme.py - heat load and cabinet sizing (D3 of docs/FEATURE_PLAN.md; NO Tkinter).

Adds up the power loss of the devices in a panel (ratings from the parts catalogue, C1), compares it with
the heat the cabinet can give off through its walls and reports "fits" or "needs cooling".

Method: the simplified surface method of IEC/TR 60890. The effective cooling surface A (m2) follows from
the cabinet size and its installation (free-standing or against a wall); the cabinet gives off
    P_ab = k * A * (T_inside - T_outside)      [W]
with k about 5.5 W/(m2 K) for painted sheet steel. This is a DESIGN AID for choosing a size, not a
certified calculation: the real value depends on the cabinet maker's data sheet, on air circulation and
on how the parts are placed. The screen must say so (see HINWEIS).
"""
from relaycad.electrical.bauteile import zahl_mit_einheit

HINWEIS = ("Design aid, not a certified calculation (simplified IEC/TR 60890). Check the cabinet maker's "
           "data and the real installation.")

K_STAHL_LACKIERT = 5.5      # W/(m2 K) painted sheet steel
K_EDELSTAHL = 3.7           # stainless steel
K_ALU = 12.0                # aluminium
K_KUNSTSTOFF = 3.5          # plastic (assumption; check the data sheet)

FREISTEHEND = "freistehend"
WAND = "wand"


def wirksame_flaeche(breite_mm, hoehe_mm, tiefe_mm, aufstellung=FREISTEHEND):
    """Effective surface A in m2 (IEC/TR 60890, simplified): a free-standing single cabinet
    A = 1.8 H (W + D) + 1.4 W D, a cabinet mounted against a wall A = 1.4 W (H + D) + 1.8 D H.
    Sizes in mm."""
    b, h, t = breite_mm / 1000.0, hoehe_mm / 1000.0, tiefe_mm / 1000.0
    if min(b, h, t) <= 0:
        raise ValueError("size must be positive")
    if aufstellung == WAND:
        return 1.4 * b * (h + t) + 1.8 * t * h
    return 1.8 * h * (b + t) + 1.4 * b * t


def abfuehrbare_leistung(breite_mm, hoehe_mm, tiefe_mm, aufstellung=FREISTEHEND, t_innen=35.0,
                         t_aussen=25.0, k=K_STAHL_LACKIERT):
    """The heat in W the cabinet gives off through its walls at the given temperatures (0 when the
    inside is not warmer than the outside)."""
    dt = t_innen - t_aussen
    if dt <= 0:
        return 0.0
    return k * wirksame_flaeche(breite_mm, hoehe_mm, tiefe_mm, aufstellung) * dt


def verlustsumme(stueckliste_zeilen):
    """Total power loss in W of a parts list (rows from daten_listen.stueckliste) and the types without a
    loss value: (watts, [typ, ...]). A row counts 'anzahl' times."""
    summe, fehlt = 0.0, []
    for z in stueckliste_zeilen:
        try:
            n = int(float(str(z.get("anzahl", "1") or "1").replace(",", ".")))
        except ValueError:
            n = 1
        v = zahl_mit_einheit(z.get("verlust"))
        if v is None:
            if str(z.get("typ", "")).strip():
                fehlt.append(str(z["typ"]).strip())
        else:
            summe += n * v
    return summe, fehlt


def bewerten(verlust_w, abfuehrbar_w, reserve=0.0):
    """-> {'verlust', 'abfuehrbar', 'fehlt', 'ergebnis'}. `reserve` is a safety margin (0.2 = 20 %).
    ergebnis: 'passt' when the cabinet gives off at least the loss plus the margin, else 'kuehlung'
    with 'fehlt' = the cooling power still needed in W."""
    noetig = verlust_w * (1.0 + reserve)
    fehlt = max(0.0, noetig - abfuehrbar_w)
    return {"verlust": verlust_w, "abfuehrbar": abfuehrbar_w, "fehlt": fehlt,
            "ergebnis": "passt" if fehlt <= 1e-9 else "kuehlung"}


def schrank_pruefen(schrank, stueckliste_zeilen, aufstellung=FREISTEHEND, t_innen=35.0, t_aussen=25.0,
                    reserve=0.2, k=K_STAHL_LACKIERT):
    """`schrank` = (hoehe, breite, tiefe) in mm as in relaycad.model.schrank.SCHRAENKE. Returns bewerten()
    plus 'ohne_wert' (types with no loss value) and 'flaeche'."""
    h, b, t = schrank[0], schrank[1], schrank[2]
    summe, fehlt = verlustsumme(stueckliste_zeilen)
    erg = bewerten(summe, abfuehrbare_leistung(b, h, t, aufstellung, t_innen, t_aussen, k), reserve)
    erg["ohne_wert"] = fehlt
    erg["flaeche"] = wirksame_flaeche(b, h, t, aufstellung)
    return erg


def kleinster_schrank(schraenke, stueckliste_zeilen, **kw):
    """The first cabinet (smallest volume first) whose walls carry the loss without cooling, or None."""
    for s in sorted(schraenke, key=lambda s: s[0] * s[1] * s[2]):
        if schrank_pruefen(s, stueckliste_zeilen, **kw)["ergebnis"] == "passt":
            return s
    return None
