# -*- coding: utf-8 -*-
"""Gemeinsames Werkzeug der Variantenbloecke (make_*_varianten.py).

Ein Baustein ist ein Block mit mehreren Zeichenvarianten: gleiche Anschluesse (Name und Lage), gleiche
Funktion, nur das Aussehen wechselt. Wie bei make_pump_variants.py gilt: NUR HINZUFUEGEN, eine vorhandene
Datei wird nie ueberschrieben; jeder neue Block wird in tools/drawn_symbols.json eingetragen.
"""
import json
import math
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.dirname(HIER))

import make_symbols as ms                                    # noqa: E402
from relaycad.model.core import (BlockDefinition, ElektroMaske, Schraffur,   # noqa: E402
                                 vp_tags_eindeutig)
from relaycad.model.blocks import block_speichern, vorschlag_dateiname       # noqa: E402

ORDNER = os.path.join(os.path.dirname(HIER), "symbols")
REGISTER = os.path.join(HIER, "drawn_symbols.json")
FLUID = "16 Fluid power"


class Zeichnung(ms.Sym):
    """Sammelt die Elemente einer Variante."""

    def __init__(self):
        super().__init__("", "", "")

    def maske(self, x, y=-5.0, ind="-Q", rolle="haupt"):
        self.el.append(ElektroMaske(x, y, {"IND": ind, "MAN": "MAN", "TYP": "TYP", "PER": "PER"},
                                    rolle=rolle, staerke=None, **ms.STYLE))

    def flaeche(self, punkte):
        self.el.append(Schraffur([tuple(p) for p in punkte], muster="solid", staerke=None, **ms.STYLE))

    def spitze(self, x, y, winkel, h=1.2):
        """Offene Pfeilspitze bei (x, y) in Richtung `winkel` (Grad)."""
        for d in (150, -150):
            a = math.radians(winkel + d)
            self.line(x, y, x + h * math.cos(a), y + h * math.sin(a))

    def pfeil(self, x1, y1, x2, y2, h=1.2, strich=False):
        self.line(x1, y1, x2, y2, dash=strich)
        self.spitze(x2, y2, math.degrees(math.atan2(y2 - y1, x2 - x1)), h)

    def feder(self, x1, y1, x2, y2, n=4, amp=1.0):
        dx, dy = x2 - x1, y2 - y1
        laenge = math.hypot(dx, dy)
        nx, ny = -dy / laenge, dx / laenge
        punkte = [(x1, y1)]
        for i in range(1, 2 * n):
            t = i / (2.0 * n)
            s = amp if i % 2 else -amp
            punkte.append((x1 + dx * t + nx * s, y1 + dy * t + ny * s))
        punkte.append((x2, y2))
        self.poly(punkte)

    def dreieck(self, spitze_x, spitze_y, winkel, groesse=1.6, gefuellt=False):
        """Energiedreieck: Spitze bei (spitze_x, spitze_y), zeigt in Richtung `winkel`.
        Hohl = pneumatisch, gefuellt = hydraulisch."""
        a = math.radians(winkel)
        ux, uy = math.cos(a), math.sin(a)
        bx, by = spitze_x - groesse * ux, spitze_y - groesse * uy
        w = 0.62 * groesse
        punkte = [(spitze_x, spitze_y), (bx - w * uy, by + w * ux), (bx + w * uy, by - w * ux)]
        if gefuellt:
            self.flaeche(punkte)
        self.poly(punkte, closed=True)

    def anschluss(self, name, x, y, vx, vy):
        """Leitung von (vx, vy) zum Anschluss (x, y) und der Verbindungspunkt."""
        self.line(vx, vy, x, y)
        self.pin(x, y, name)


def elemente(zeichnen):
    z = Zeichnung()
    zeichnen(z)
    vp_tags_eindeutig(z.el)
    return z.el


def speichern(ordner, datei, deutsch, varianten):
    """Schreibt symbols/<ordner>/<datei>.relayblock mit den Varianten [(Name, Zeichenfunktion)]."""
    name = vorschlag_dateiname(datei)
    pfad = os.path.join(ORDNER, ordner, name)
    if os.path.exists(pfad):
        print("skip (exists):", name)
        return None
    fertig = [(n, elemente(fn)) for n, fn in varianten]
    block_speichern(pfad, BlockDefinition(deutsch, (0.0, 0.0), fertig[0][1], fertig))
    with open(REGISTER, encoding="utf-8") as f:
        reg = json.load(f)
    rel = "%s/%s" % (ordner, name)
    if rel not in [e["symbol"] for e in reg]:
        reg.append({"symbol": rel, "source": "drawn for RelayCAD", "licence": "own work"})
    with open(REGISTER, "w", encoding="utf-8", newline="\n") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False)
    print("wrote", pfad, len(fertig))
    return pfad
