# -*- coding: utf-8 -*-
"""
relaycad/electrical/symbolassistent.py - symbol wizard (A8 of docs/FEATURE_PLAN.md; NO Tkinter).

Draw the body of a device once; the wizard puts the pins on the 2.5 mm grid around it (a stub line and a connection
point with its name, pointing outward) and adds the electrical mask. Or it builds a complete rectangle device from
the pin lists alone. The result is a list of elements that goes through the normal "create device block" flow,
so the symbol ends up as a .relayblock file like every other one.
"""
import math

from relaycad.model.core import ElektroMaske, Linie, Rechteck, Text, Verbindungspunkt

RASTER = 2.5
STUB = 5.0
SEITEN = ("oben", "unten", "links", "rechts")
_RICHTUNG = {"oben": 90, "unten": 270, "links": 180, "rechts": 0}


def namen_lesen(text):
    """'A1, A2' / 'A1;A2' / 'A1 A2' -> ['A1', 'A2']; empty -> []."""
    t = str(text or "").replace(";", ",").replace("\n", ",")
    teile = [p.strip() for p in t.split(",")] if "," in t else str(text or "").split()
    return [p for p in teile if p]


def _auf_raster(v, auf=True):
    return (math.ceil(v / RASTER - 1e-9) if auf else math.floor(v / RASTER + 1e-9)) * RASTER


def positionen(von, bis, n):
    """n pin positions along an edge from `von` to `bis`, on the grid, centred on the edge and evenly spaced (at least
    2.5 mm apart; a row of an even count is spaced in 5 mm steps so that both halves stay on the grid)."""
    if n <= 0:
        return []
    mitte = round((von + bis) / 2.0 / RASTER) * RASTER
    schritt = RASTER if n % 2 else 2 * RASTER
    ab = max(schritt, round((bis - von) / (n + 1) / schritt) * schritt)
    start = mitte - ab * (n - 1) / 2.0
    return [round(start + i * ab, 6) for i in range(n)]


def pins_erzeugen(bbox, oben=(), unten=(), links=(), rechts=(), stub=STUB, **stil):
    """-> [Linie, Verbindungspunkt, ...] for the pins around bbox = (x1, y1, x2, y2). The pin tip is `stub` mm outside
    the grid-snapped edge. Pins are named in the order given (left to right, bottom to top)."""
    x1, y1, x2, y2 = bbox
    gx1, gy1, gx2, gy2 = _auf_raster(x1, False), _auf_raster(y1, False), _auf_raster(x2, True), _auf_raster(y2, True)
    out, nr = [], 0
    spezifikation = (("oben", oben), ("unten", unten), ("links", links), ("rechts", rechts))
    for seite, namen in spezifikation:
        namen = list(namen)
        if seite in ("oben", "unten"):
            pos = positionen(gx1, gx2, len(namen))
        else:
            pos = positionen(gy1, gy2, len(namen))
        for name, p in zip(namen, pos):
            nr += 1
            if seite == "oben":
                a, b = (p, gy2), (p, gy2 + stub)
            elif seite == "unten":
                a, b = (p, gy1), (p, gy1 - stub)
            elif seite == "links":
                a, b = (gx1, p), (gx1 - stub, p)
            else:
                a, b = (gx2, p), (gx2 + stub, p)
            out.append(Linie(a[0], a[1], b[0], b[1], staerke=0.35, **stil))
            out.append(Verbindungspunkt(b[0], b[1], name, 2.0, 0.0, "Arial", None, tag="VP%d" % nr,
                                        prompt="Pin %d" % nr, wert=name, sichtbar=True, radius=0.5,
                                        richtungen=[_RICHTUNG[seite]], staerke=0.25, **stil))
    return out


def maske_erzeugen(bbox, ind="-K", rolle="haupt", **stil):
    """The electrical mask left of the symbol, anchored at its lower right corner like the library symbols."""
    x1, y1 = bbox[0], bbox[1]
    return ElektroMaske(_auf_raster(x1, False) - STUB - 1.0, _auf_raster(y1, False),
                        {"IND": ind, "MAN": "MAN", "TYP": "TYP", "PER": "PER"},
                        rolle=rolle if rolle in ("haupt", "hilfs") else "haupt", staerke=None, **stil)


def geraet_um_koerper(bbox, oben=(), unten=(), links=(), rechts=(), ind="-K", rolle="haupt", **stil):
    """Pins and mask for a body the user drew inside bbox."""
    return pins_erzeugen(bbox, oben, unten, links, rechts, **stil) + [maske_erzeugen(bbox, ind, rolle, **stil)]


def rechteck_geraet(oben=(), unten=(), links=(), rechts=(), beschriftung="", ind="-A", rolle="haupt", **stil):
    """A rectangle device drawn from the pin lists alone, centred on the origin. Width and height follow the pin
    counts (5 mm per pin, at least 10 mm). -> list of elements."""
    breite = max(10.0, 5.0 * max(len(oben), len(unten)) + 5.0)
    hoehe = max(10.0, 5.0 * max(len(links), len(rechts)) + 5.0)
    breite = _auf_raster(breite, True)
    hoehe = _auf_raster(hoehe, True)
    bbox = (-breite / 2.0, -hoehe / 2.0, breite / 2.0, hoehe / 2.0)
    bbox = tuple(_auf_raster(v, True) if abs(v - round(v / RASTER) * RASTER) > 1e-9 else v for v in bbox)
    out = [Rechteck(bbox[0], bbox[1], bbox[2], bbox[3], staerke=0.35, **stil)]
    if str(beschriftung or "").strip():
        out.append(Text(0.0, 0.0, str(beschriftung).strip(), 2.5, 0.0, "Arial", "mitte_zentriert", staerke=None, **stil))
    return out + geraet_um_koerper(bbox, oben, unten, links, rechts, ind, rolle, **stil)
