# -*- coding: utf-8 -*-
"""Aufbau-Varianten der SPS-Symbole: Kanaele oben oder unten, mit und ohne Versorgungsanschluesse.
Vom Projektstamm:

    python tools/make_plc_variants.py

Anders als die uebrigen Variantenbloecke wechselt hier auch die LAGE der Anschluesse. Damit Adressen,
Symbolnamen und Kommentare beim Umschalten erhalten bleiben, hat jeder Anschluss in allen Varianten
dieselbe Kennung (tag): die vorhandenen Anschluesse wie bisher, jede neue Versorgungsklemme eine eigene.
Die bisherige Zeichnung bleibt unveraendert die erste Variante. Bloecke, die schon Varianten haben,
werden nicht angefasst. Die Masse (Kasten, Lage der Anschluesse) kommen aus der vorhandenen Zeichnung.
"""
import os
import sys
import types
from copy import deepcopy

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))
sys.path.insert(0, os.path.join(os.path.dirname(HIER), "tests"))
import stub  # noqa: F401,E402
import relaycad.ui.app as A  # noqa: E402
from relaycad.model.blocks import block_laden, block_speichern  # noqa: E402
from relaycad.model.core import BlockDefinition, Linie, Polylinie, Verbindungspunkt  # noqa: E402

ORDNER = os.path.join(os.path.dirname(HIER), "symbols", "10 PLC")

MODULE = ("PLC DI 8", "PLC DI 16", "PLC DO 8", "PLC DO 16", "PLC AI4", "PLC AO 4")
VERSORGUNG = {"M": ("M",), "L+ und M": ("L+", "M"), "2× L+ und M": ("1L+", "1M", "2L+", "2M"),
              "L+": ("L+",), "ohne Versorgung": ()}
CPU_VERSORGUNG = {"L1 und M": ("L1", "M"), "L+ und M": ("L+", "M"), "2× L+ und M": ("1L+", "1M", "2L+", "2M")}


def laden(name):
    holder = types.SimpleNamespace()
    holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)
    pfad = os.path.join(ORDNER, name + ".relayblock")
    return pfad, block_laden(pfad, holder._dict_zu_element)


class Aufbau:
    """Zerlegt die vorhandene Zeichnung in Kasten (bleibt) und Anschluesse (werden neu gesetzt)."""

    def __init__(self, d):
        pins = [e for e in d.elemente if isinstance(e, Verbindungspunkt)]
        self.pins = {p.wert: p for p in pins}
        self.linie = next(e for e in d.elemente if isinstance(e, Linie))
        self.rest = [e for e in d.elemente if not isinstance(e, (Verbindungspunkt, Linie))]
        kasten = next(e for e in d.elemente if isinstance(e, Polylinie))
        ys = [y for _x, y in kasten.punkte]
        self.unten, self.oben = min(ys), max(ys)
        self.tags = {p.wert: p.tag for p in pins}
        self.naechste = 1 + max(int(p.tag[2:]) for p in pins)
        self.vorlage = pins[0]

    def tag(self, name):
        if name not in self.tags:
            self.tags[name] = "VP%d" % self.naechste
            self.naechste += 1
        return self.tags[name]

    def anschluss(self, name, x, oben, laengs):
        """Stichleitung und Anschluss; laengs = Beschriftung in Leitungsrichtung (enge Reihe)."""
        kante = self.oben if oben else self.unten
        y = kante + (2.0 if oben else -2.0)
        stich = deepcopy(self.linie)
        stich.x1, stich.y1, stich.x2, stich.y2 = x, kante, x, y
        p = deepcopy(self.vorlage)
        p.x, p.y = x, y
        p.winkel = (90.0 if oben else 270.0) if laengs else 0.0
        p.text_dx, p.text_dy = (-1.8 if laengs else 0.0), 0.0
        p.richtungen = [90 if oben else 270]
        p.wert = p.inhalt = name
        p.tag = self.tag(name)
        p.prompt = "Pin %s" % p.tag[2:]
        return [stich, p]


def speichern(pfad, d, varianten):
    block_speichern(pfad, BlockDefinition(d.name, d.basispunkt, varianten[0][1], varianten))
    print("wrote", os.path.basename(pfad), len(varianten))


def vorhanden(name, d):
    if d.varianten:
        print("skip (has variants):", name)
    return bool(d.varianten)


def modul(name):
    pfad, d = laden(name)
    if vorhanden(name, d):
        return
    a = Aufbau(d)
    kanaele = sorted((p for n, p in a.pins.items() if n != "M"), key=lambda p: p.x)
    for namen in VERSORGUNG.values():                # feste Reihenfolge der neuen Kennungen
        for n in namen:
            a.tag(n)

    def variante(oben, art):
        els = deepcopy(a.rest)
        for p in kanaele:
            els += a.anschluss(p.wert, p.x, oben, True)
        namen = VERSORGUNG[art]
        for j, n in enumerate(namen):
            els += a.anschluss(n, 5.0 * j, not oben, len(namen) > 2)
        return els

    varianten = [("Kanäle oben, M", d.elemente)]
    varianten += [("Kanäle %s, %s" % ("oben" if o else "unten", v), variante(o, v))
                  for o in (True, False) for v in VERSORGUNG if not (o and v == "M")]
    speichern(pfad, d, varianten)


def einzelkanal(name):
    pfad, d = laden(name)
    if vorhanden(name, d):
        return
    a = Aufbau(d)
    kanal = next(n for n in a.pins if n != "M")

    def variante(oben, mit_m):
        els = deepcopy(a.rest) + a.anschluss(kanal, 0.0, oben, False)
        return els + (a.anschluss("M", 0.0, not oben, False) if mit_m else [])

    varianten = [("Kanäle oben, M", d.elemente), ("Kanäle unten, M", variante(False, True)),
                 ("Kanäle oben, ohne Versorgung", variante(True, False)),
                 ("Kanäle unten, ohne Versorgung", variante(False, False))]
    speichern(pfad, d, varianten)


def cpu():
    pfad, d = laden("PLC CPU")
    if vorhanden("PLC CPU", d):
        return
    a = Aufbau(d)
    for namen in CPU_VERSORGUNG.values():
        for n in namen:
            a.tag(n)

    def variante(oben, art):
        namen = CPU_VERSORGUNG[art]
        lagen = (0.0, 10.0) if len(namen) == 2 else (-2.5, 2.5, 7.5, 12.5)
        els = deepcopy(a.rest)
        for x, n in zip(lagen, namen):
            els += a.anschluss(n, x, oben, len(namen) > 2)
        return els

    varianten = [("L1 und M unten", d.elemente)]
    varianten += [("%s %s" % (v, "oben" if o else "unten"), variante(o, v))
                  for v in CPU_VERSORGUNG for o in (False, True) if not (v == "L1 und M" and not o)]
    speichern(pfad, d, varianten)


def main():
    for name in MODULE:
        modul(name)
    for name in ("PLC channel DI", "PLC channel DO"):
        einzelkanal(name)
    cpu()


if __name__ == "__main__":
    main()
