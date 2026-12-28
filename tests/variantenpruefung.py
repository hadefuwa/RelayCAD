"""Gemeinsame Pruefungen fuer Variantenbloecke (kein eigener Test): gleiche Anschluesse in allen Varianten,
Anschluesse im Raster und angezeichnet, Uebersetzung in vier Sprachen, eindeutige Namen, Umschalten."""
import json
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as i18n
import relaycad.ui.app as A
from relaycad.model.blocks import block_laden, variantenanzeige
from relaycad.model.core import BlockReferenz, Verbindungspunkt, Linie, Polylinie

holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)
ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def _bibliothek():
    """[(Pfad, Blockname)] aller Bibliotheksdateien."""
    out = []
    for wurzel, _d, dateien in os.walk(os.path.join(ROOT, "symbols")):
        for f in dateien:
            if f.endswith(".relayblock"):
                p = os.path.join(wurzel, f)
                with open(p, encoding="utf-8") as fh:
                    out.append((p, json.load(fh)["block"]["name"]))
    return out


def _linien_enden(els):
    enden = set()
    for e in els:
        if isinstance(e, Linie):
            enden |= {(round(e.x1, 3), round(e.y1, 3)), (round(e.x2, 3), round(e.y2, 3))}
        elif isinstance(e, Polylinie):
            enden |= {(round(x, 3), round(y, 3)) for x, y in e.punkte}
    return enden


def pruefe_block(rel, anzahl, pins):
    """rel = "Ordner/Datei" ohne Endung, anzahl = Zahl der Varianten, pins = erwartete Anschlussnamen."""
    pfad = os.path.join(ROOT, "symbols", rel + ".relayblock")
    check(os.path.exists(pfad), rel + ": file exists")
    d = block_laden(pfad, holder._dict_zu_element)
    liste = d.variante_liste()
    namen = [n for n, _e in liste]
    check(len(namen) == anzahl and len(set(namen)) == anzahl,
          "%s: %d variants with different names (got %d)" % (rel, anzahl, len(namen)))
    bib = _bibliothek()
    check(sum(1 for _p, n in bib if n == d.name) == 1, rel + ": German block name is unique in the library")
    datei = os.path.basename(pfad).lower()
    check(sum(1 for p, _n in bib if os.path.basename(p).lower() == datei) == 1, rel + ": file name is unique")
    with open(os.path.join(ROOT, "tools", "drawn_symbols.json"), encoding="utf-8") as f:
        check(rel + ".relayblock" in [e["symbol"] for e in json.load(f)], rel + ": registered")

    soll = None
    bilder = set()
    for name, els in liste:
        vp = [e for e in els if isinstance(e, Verbindungspunkt)]
        lage = sorted((p.wert, round(p.x, 3), round(p.y, 3)) for p in vp)
        soll = soll or lage
        check(sorted(p.wert for p in vp) == sorted(pins), "%s / %s: pins %s" % (rel, name, [p.wert for p in vp]))
        check(lage == soll, "%s / %s: same pin positions as the first variant" % (rel, name))
        check(all(abs(v / 2.5 - round(v / 2.5)) < 1e-6 for p in vp for v in (p.x, p.y)),
              "%s / %s: pins on the 2.5 mm grid" % (rel, name))
        enden = _linien_enden(els)
        check(all((round(p.x, 3), round(p.y, 3)) in enden for p in vp), "%s / %s: a line ends at every pin" % (rel, name))
        bilder.add(json.dumps(sorted(json.dumps(e.to_dict(), sort_keys=True) for e in els)))
    check(len(bilder) == anzahl, rel + ": all variants look different")

    for sprache in ("de", "en", "es", "fr"):
        i18n.SPRACHE["aktuell"] = sprache
        for n in namen:
            check("var." + n in i18n.TEXTE[sprache], "%s: %s text for %s" % (rel, sprache, n))
        check(len({variantenanzeige(n) for n in namen}) == anzahl, "%s: %s shown names differ" % (rel, sprache))
    i18n.SPRACHE["aktuell"] = "en"

    ref = BlockReferenz(0, 0, d.name, d.elemente, varianten=d.varianten)
    for i, n in enumerate(namen):
        if i:
            check(ref.setze_variante(i), "%s: switch to %s" % (rel, n))
        check(ref.geraet_maske() is not None, "%s / %s: device mask" % (rel, n))
    return d
