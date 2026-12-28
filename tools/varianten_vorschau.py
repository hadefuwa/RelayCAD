# -*- coding: utf-8 -*-
"""Vorschaublatt aller Varianten eines oder mehrerer Bloecke als PNG (braucht Pillow).

    python tools/varianten_vorschau.py ausgabe.png "symbols/16 Fluid power/Relief valve.relayblock" ...

Graues Raster = 2,5 mm, rote Punkte = Anschluesse, gestrichelt wie in der Zeichnung.
"""
import math
import os
import sys
import types

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import stub  # noqa: E402,F401
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import relaycad.ui.app as A  # noqa: E402
from relaycad.model.blocks import block_laden, variantenanzeige  # noqa: E402
from relaycad.common.i18n import setze_sprache  # noqa: E402
from relaycad.model.core import (Linie, Kreis, Bogen, Rechteck, Polylinie, Schraffur, Text,  # noqa: E402
                                 Verbindungspunkt, ElektroMaske)

M = 11.0                         # Pixel je mm
SPALTEN = 4


def schrift(groesse):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(p, int(groesse))
        except OSError:
            pass
    return ImageFont.load_default()


def punkte_bogen(cx, cy, r, a1, a2):
    lauf = (a2 - a1) % 360 or 360
    n = max(8, int(lauf / 6))
    return [(cx + r * math.cos(math.radians(a1 + lauf * i / n)),
             cy + r * math.sin(math.radians(a1 + lauf * i / n))) for i in range(n + 1)]


def zeichne(elemente):
    """Liefert (Linienzuege, Flaechen, Texte, Anschluesse) in mm."""
    linien, flaechen, texte, pins = [], [], [], []
    for e in elemente:
        strich = "Strich" in str(getattr(e, "linientyp", ""))
        if isinstance(e, Linie):
            linien.append(([(e.x1, e.y1), (e.x2, e.y2)], strich))
        elif isinstance(e, Kreis):
            linien.append((punkte_bogen(e.cx, e.cy, e.r, 0, 360), strich))
        elif isinstance(e, Bogen):
            linien.append((punkte_bogen(e.cx, e.cy, e.r, e.start, e.ende), strich))
        elif isinstance(e, Rechteck):
            linien.append(([(e.x1, e.y1), (e.x2, e.y1), (e.x2, e.y2), (e.x1, e.y2), (e.x1, e.y1)], strich))
        elif isinstance(e, Polylinie):
            p = list(e.punkte)
            linien.append((p + p[:1] if e.geschlossen else p, strich))
        elif isinstance(e, Schraffur):
            flaechen.append(list(e.punkte))
        elif isinstance(e, Text):
            texte.append((e.x, e.y, e.inhalt, e.hoehe, "mm"))
        elif isinstance(e, Verbindungspunkt):
            pins.append((e.x, e.y, e.wert))
        elif isinstance(e, ElektroMaske):
            texte.append((e.x, e.y, e.werte.get("IND", ""), 2.0, "rs"))
    return linien, flaechen, texte, pins


def kasten(teile):
    linien, flaechen, texte, pins = teile
    pts = [p for l, _s in linien for p in l] + [p for f in flaechen for p in f]
    pts += [(x, y) for x, y, _n in pins] + [(x + 2.5, y) for x, y, _n in pins]
    for x, y, t, h, anker in texte:
        b = len(t) * h * 0.65
        pts += [(x - b, y + h), (x, y)] if anker == "rs" else [(x - b / 2, y - h / 2), (x + b / 2, y + h / 2)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def strichlinie(d, p, q, farbe, breite):
    laenge = math.dist(p, q)
    if not laenge:
        return
    s = 0.0
    while s < laenge:
        e = min(s + 0.9 * M, laenge)
        d.line([(p[0] + (q[0] - p[0]) * s / laenge, p[1] + (q[1] - p[1]) * s / laenge),
                (p[0] + (q[0] - p[0]) * e / laenge, p[1] + (q[1] - p[1]) * e / laenge)], fill=farbe, width=breite)
        s += 1.5 * M


def main(ausgabe, pfade):
    setze_sprache("en")          # das Blatt zeigt nur englische Namen
    halter = types.SimpleNamespace()
    halter._dict_zu_element = lambda d: A.CadApp._dict_zu_element(halter, d)
    bloecke = []
    for p in pfade:
        d = block_laden(p, halter._dict_zu_element)
        varianten = [(n, zeichne(els)) for n, els in d.variante_liste()]
        k = [kasten(t) for _n, t in varianten]
        rahmen = (min(a[0] for a in k) - 2, min(a[1] for a in k) - 2,
                  max(a[2] for a in k) + 2, max(a[3] for a in k) + 2)
        bloecke.append((d.name, os.path.splitext(os.path.basename(p))[0], varianten, rahmen))
    breite = 0
    hoehe = 0
    masse = []
    for _n, _f, v, r in bloecke:
        zw = max(int((r[2] - r[0]) * M), 300)
        zh = int((r[3] - r[1]) * M) + 26
        spalten = min(SPALTEN, len(v))
        zeilen = math.ceil(len(v) / SPALTEN)
        masse.append((zw, zh, spalten, zeilen))
        breite = max(breite, zw * spalten)
        hoehe += 40 + zh * zeilen
    bild = Image.new("RGB", (max(breite, 900), hoehe), "white")
    d = ImageDraw.Draw(bild)
    y0 = 0
    for (name, datei, varianten, r), (zw, zh, spalten, zeilen) in zip(bloecke, masse):
        d.rectangle([0, y0, bild.width, y0 + 39], fill="#222222")
        d.text((10, y0 + 9), "%s  (%d)" % (datei, len(varianten)), fill="white", font=schrift(18))
        y0 += 40
        for i, (vn, (linien, flaechen, texte, pins)) in enumerate(varianten):
            ox, oy = (i % SPALTEN) * zw, y0 + (i // SPALTEN) * zh

            def t(p, ox=ox, oy=oy):
                return (ox + (p[0] - r[0]) * M, oy + 26 + (r[3] - p[1]) * M)
            d.rectangle([ox, oy, ox + zw - 1, oy + zh - 1], outline="#bbbbbb")
            d.text((ox + 6, oy + 5), "%d. %s" % (i + 1, variantenanzeige(vn)), fill="black", font=schrift(14))
            gx = math.ceil(r[0] / 2.5) * 2.5
            while gx <= r[2]:
                gy = math.ceil(r[1] / 2.5) * 2.5
                while gy <= r[3]:
                    d.point(t((gx, gy)), fill="#999999")
                    gy += 2.5
                gx += 2.5
            for zug, strich in linien:
                for a, b in zip(zug, zug[1:]):
                    if strich:
                        strichlinie(d, t(a), t(b), "#1a3fb0", 3)
                    else:
                        d.line([t(a), t(b)], fill="#1a3fb0", width=3)
            for f in flaechen:
                d.polygon([t(p) for p in f], fill="#1a3fb0")
            for x, y, s, h, anker in texte:
                d.text(t((x, y)), s, fill="#1a3fb0" if anker == "mm" else "#888888", font=schrift(h * M), anchor=anker)
            for x, y, n in pins:
                px, py = t((x, y))
                d.ellipse([px - 5, py - 5, px + 5, py + 5], outline="#d00000", width=2)
                d.text((px + 7, py), n, fill="#d00000", font=schrift(13), anchor="lm")
        y0 += zh * zeilen
    bild.save(ausgabe)
    print("wrote", ausgabe, bild.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
