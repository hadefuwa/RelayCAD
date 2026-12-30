# -*- coding: utf-8 -*-
"""SPS-Symbole gaengiger Geraete: Siemens S7-1200, S7-1500, ET 200SP und Allen-Bradley 1769.
Eigene Zeichnungen; die Produktnamen nennen nur, wozu die Klemmenbezeichnungen passen.

    python tools/make_plc_vendor.py

Vier Aufbauten je Block: Kanaele oben oder unten, Versorgung in derselben Reihe (wie am Klemmenblock)
oder gegenueber. Vorhandene Dateien werden nie ueberschrieben.
"""
import json
import os
from copy import deepcopy

import make_plc_variants as pv
from relaycad.model.blocks import block_speichern, vorschlag_dateiname
from relaycad.model.core import (AttributDefinition, BlockDefinition, Linie, Polylinie, Text,
                                 Verbindungspunkt, ElektroMaske)

REGISTER = os.path.join(pv.HIER, "drawn_symbols.json")


def bits(vorsilbe, n, start=0):
    return ["%s%d.%d" % (vorsilbe, start + i // 8, i % 8) for i in range(n)]


def reihe(name, n, start=0):
    return ["%s%d" % (name, start + i) for i in range(n)]


def paare(n):
    return [x for i in range(1, n + 1) for x in ("%dL+" % i, "%dM" % i)]


S12, S15, ET, AB = "Siemens S7-1200", "Siemens S7-1500", "Siemens ET 200SP", "Allen-Bradley 1769"
# (Ordner, Dateiname, deutscher Name, Kasten, Art, Kanaele, Versorgung, Ausgang, Hauptgeraet)
BLOECKE = [
    (S12, "S7-1200 CPU 1214C supply", "S7-1200 CPU 1214C Versorgung", "CPU 1214C", "CPU",
     [], ["L+", "M", "PE", "L+ OUT", "M OUT"], False, True),
    (S12, "S7-1200 CPU 1214C inputs", "S7-1200 CPU 1214C Eingänge", "DI 14", "DI",
     bits("I", 14), ["1M"], False, False),
    (S12, "S7-1200 CPU 1214C outputs", "S7-1200 CPU 1214C Ausgänge", "DQ 10", "DO",
     bits("Q", 10), ["3L+", "3M"], True, False),
    (S12, "S7-1200 CPU 1214C analog inputs", "S7-1200 CPU 1214C Analogeingänge", "AI 2", "AI",
     ["AI0", "AI1"], ["2M"], False, False),
    (S15, "S7-1500 DI 16x24VDC", "S7-1500 Digitaleingang 16x24VDC", "DI 16x24VDC", "DI",
     bits("I", 16), ["1M", "2M"], False, True),
    (S15, "S7-1500 DI 32x24VDC", "S7-1500 Digitaleingang 32x24VDC", "DI 32x24VDC", "DI",
     bits("I", 32), ["1M", "2M"], False, True),
    (S15, "S7-1500 DQ 16x24VDC", "S7-1500 Digitalausgang 16x24VDC", "DQ 16x24VDC", "DO",
     bits("Q", 16), paare(2), True, True),
    (S15, "S7-1500 DQ 32x24VDC", "S7-1500 Digitalausgang 32x24VDC", "DQ 32x24VDC", "DO",
     bits("Q", 32), paare(4), True, True),
    (ET, "ET 200SP DI 16x24VDC", "ET 200SP Digitaleingang 16x24VDC", "DI 16x24VDC", "DI",
     bits("I", 16), ["L+", "M"], False, True),
    (ET, "ET 200SP DQ 16x24VDC", "ET 200SP Digitalausgang 16x24VDC", "DQ 16x24VDC", "DO",
     bits("Q", 16), ["L+", "M"], True, True),
    (AB, "1769-IQ16 inputs", "1769-IQ16 Eingänge", "1769-IQ16", "DI",
     reihe("IN", 16), ["DC COM 1", "DC COM 2"], False, True),
    (AB, "1769-IQ32 inputs", "1769-IQ32 Eingänge", "1769-IQ32", "DI",
     reihe("IN", 32), ["DC COM 1", "DC COM 2", "DC COM 3", "DC COM 4"], False, True),
    (AB, "1769-OB16 outputs", "1769-OB16 Ausgänge", "1769-OB16", "DO",
     reihe("OUT", 16), ["+VDC", "DC COM"], True, True),
    (AB, "1769-OB32 outputs", "1769-OB32 Ausgänge", "1769-OB32", "DO",
     reihe("OUT", 32), ["+VDC 1", "DC COM 1", "+VDC 2", "DC COM 2"], True, True),
    (AB, "1769-OF4 analog outputs", "1769-OF4 Analogausgänge", "1769-OF4", "AO",
     [p for i in range(4) for p in ("V%d+" % i, "I%d+" % i)], ["ANLG COM"], True, True),
]

AUFBAUTEN = [("Kanäle oben, Versorgung daneben", True, True), ("Kanäle unten, Versorgung daneben", False, True),
             ("Kanäle oben, Versorgung gegenüber", True, False), ("Kanäle unten, Versorgung gegenüber", False, False)]


class Vorlage:
    """Stil der Elemente aus 'PLC DI 8' (Kasten, Strich, Anschluss, Maske, Attribute)."""

    def __init__(self):
        _pfad, d = pv.laden("PLC DI 8")
        els = d.elemente
        self.kasten = next(e for e in els if isinstance(e, Polylinie))
        self.linie = next(e for e in els if isinstance(e, Linie))
        self.text = next(e for e in els if isinstance(e, Text) and not isinstance(e, AttributDefinition))
        self.pin = next(e for e in els if isinstance(e, Verbindungspunkt))
        self.maske = next(e for e in els if isinstance(e, ElektroMaske))
        self.attr = {e.tag: e for e in els
                     if isinstance(e, AttributDefinition) and not isinstance(e, Verbindungspunkt)}

    def attribut(self, muster, tag, wert, prompt):
        a = deepcopy(self.attr[muster])
        a.tag, a.wert, a.prompt = tag, wert, prompt
        a.inhalt = wert
        return a


def zeichnen(v, titel, art, kanaele, versorgung, oben, daneben, haupt):
    namen = kanaele + versorgung
    # x-Lage: in derselben Reihe steht die Versorgung links vor den Kanaelen, mit einer Luecke
    if daneben:
        versatz = 5.0 * len(versorgung) + (5.0 if versorgung and kanaele else 0.0)
        lage = [(versatz + 5.0 * i, oben) for i in range(len(kanaele))]
        lage += [(5.0 * j, oben if kanaele else not oben) for j in range(len(versorgung))]
        breite = versatz + 5.0 * max(len(kanaele) - 1, 0) if kanaele else 5.0 * (len(versorgung) - 1)
    else:
        lage = [(5.0 * i, oben) for i in range(len(kanaele))]
        lage += [(5.0 * j, not oben) for j in range(len(versorgung))]
        breite = 5.0 * (max(len(kanaele), len(versorgung)) - 1)
    breite = max(breite, 20.0)

    els = []
    kasten = deepcopy(v.kasten)
    kasten.punkte = [(-4.0, -8.0), (breite + 4.0, -8.0), (breite + 4.0, 8.0), (-4.0, 8.0)]
    text = deepcopy(v.text)
    text.x, text.y, text.inhalt = breite / 2.0, 0.0, titel
    els += [kasten, text]
    for n, (name, (x, o)) in enumerate(zip(namen, lage), 1):
        stich = deepcopy(v.linie)
        stich.x1 = stich.x2 = x
        stich.y1, stich.y2 = (8.0, 10.0) if o else (-10.0, -8.0)
        p = deepcopy(v.pin)
        p.x, p.y = x, 10.0 if o else -10.0
        p.winkel, p.text_dx, p.text_dy = (90.0 if o else 270.0), -1.8, 0.0
        p.richtungen = [90 if o else 270]
        p.wert = p.inhalt = name
        p.tag, p.prompt = "VP%d" % n, "Pin %d" % n
        els += [stich, p]
    maske = deepcopy(v.maske)
    maske.y = -2.0
    maske.rolle = "haupt" if haupt else "hilfs"
    maske.werte["IND"] = "-A"
    els.append(maske)
    els.append(v.attribut("SPS", "SPS", art, "SPS"))
    els.append(v.attribut("STATION", "STATION", "", v.attr["STATION"].prompt))
    els.append(v.attribut("PLATZ", "PLATZ", "", v.attr["PLATZ"].prompt))
    muster_sym = next(t for t in v.attr if t.endswith("_SYM"))
    muster_kom = next(t for t in v.attr if t.endswith("_KOM"))
    for i in range(1, len(kanaele) + 1):
        els.append(v.attribut(muster_sym, "VP%d_SYM" % i, "", "Symbol Kanal %d" % i))
        els.append(v.attribut(muster_kom, "VP%d_KOM" % i, "", "Kommentar Kanal %d" % i))
    return els


def main():
    v = Vorlage()
    with open(REGISTER, encoding="utf-8") as f:
        reg = json.load(f)
    for ordner, datei, deutsch, titel, art, kanaele, versorgung, ausgang, haupt in BLOECKE:
        rel = "10 PLC/%s/%s" % (ordner, vorschlag_dateiname(datei))
        pfad = os.path.join(os.path.dirname(pv.ORDNER), rel)
        if os.path.exists(pfad):
            print("skip (exists):", rel)
            continue
        # Voreinstellung wie am Geraet: Eingaenge oben, Ausgaenge unten, Versorgung daneben
        aufbauten = sorted(AUFBAUTEN, key=lambda a: (a[2] is False, a[1] is ausgang))
        if not kanaele:                              # reine Versorgung: nur oben oder unten
            aufbauten = [("Versorgung oben", False, True), ("Versorgung unten", True, True)]
        varianten = [(n, zeichnen(v, titel, art, kanaele, versorgung, o, d, haupt)) for n, o, d in aufbauten]
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        block_speichern(pfad, BlockDefinition(deutsch, (0.0, 0.0), varianten[0][1], varianten))
        if rel not in [e["symbol"] for e in reg]:
            reg.append({"symbol": rel, "source": "drawn for RelayCAD", "licence": "own work"})
        print("wrote", rel, len(varianten), "variants,", len(kanaele), "channels")
    with open(REGISTER, "w", encoding="utf-8", newline="\n") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
