# -*- coding: utf-8 -*-
"""
relaycad/reports/bilder.py - the terminal, cable and plug diagrams as drawings (BSD-3-Clause, NO Tkinter).

They are drawn from the same rows as the tables of the same name (daten.klemmenplan, daten.kabelplan,
daten_listen.steckeruebersicht): the terminal strip as a row of boxes with the targets above and below, a cable
as two ends joined by its cores, a plug as its pins with what is wired to each.
"""
from relaycad.common.i18n import tr
from relaycad.model.core import Text, Linie, Rechteck, Kreis
from relaycad.reports import tabelle as TAB
from relaycad.reports.tabelle import TEXT, LINIE
from relaycad.electrical import kennzeichen as KZ

QUELLE = {"klemmenbild": "klemmen", "kabelbild": "kabel", "steckerbild": "stecker"}
TYPEN = tuple(QUELLE)


def _kurz(wert, breite, h):
    """A list or text as one line that fits `breite` mm with text of height h."""
    s = ", ".join(str(v) for v in wert) if isinstance(wert, (list, tuple)) else str(wert or "")
    n = max(3, int(breite / (0.65 * h)))
    return s if len(s) <= n else s[:n - 2] + ".."


def _ort(zeile, name):
    """The location in a heading; left out if the designation itself already says it."""
    return "" if KZ.hat_struktur(zeile.get(name)) else zeile.get("einbauort")


class _Blatt:
    """Collects the elements page by page; platz() starts a new page when a block does not fit."""

    def __init__(self, flaeche, k):
        self.x1, self.y1, self.x2, self.y2 = flaeche
        self.k = k
        self.seiten = []
        self.y = self.y1

    def platz(self, hoehe):
        """Top edge for a block `hoehe` mm high."""
        if not self.seiten or self.y - hoehe < self.y1:
            self.seiten.append([])
            self.y = self.y2
        oben = self.y
        self.y -= hoehe + 6.0 * self.k
        return oben

    def text(self, x, y, s, h=2.5, anker="mitte_links", winkel=0.0):
        if s:
            self.seiten[-1].append(Text(x, y, s, h * self.k, winkel, TAB.SCHRIFT[0], einfuegepunkt=anker, **TEXT))

    def linie(self, x1, y1, x2, y2, staerke=0.35):
        self.seiten[-1].append(Linie(x1, y1, x2, y2, staerke=staerke, **LINIE))

    def kasten(self, x1, y1, x2, y2):
        self.seiten[-1].append(Rechteck(x1, y1, x2, y2, staerke=0.5, **LINIE))

    def punkt(self, x, y):
        self.seiten[-1].append(Kreis(x, y, 0.7 * self.k, staerke=0.7, **LINIE))


def _gruppen(zeilen):
    """Rows of the same strip / cable / plug, in the order given."""
    out = []
    for z in zeilen:
        if out and out[-1][0] == z.get("_gk"):
            out[-1][1].append(z)
        else:
            out.append((z.get("_gk"), [z]))
    return out


def _klemmenbild(b, zeilen):
    k = b.k
    bw, ziel, kh = 9.0 * k, 34.0 * k, 9.0 * k
    je = max(1, int((b.x2 - b.x1) // bw))
    for _gk, reihe in _gruppen(zeilen):
        kopf = " ".join(t for t in (_ort(reihe[0], "leiste"), reihe[0].get("leiste")) if t) or "-"
        for a in range(0, len(reihe), je):
            stueck = reihe[a:a + je]
            oben = b.platz(2 * ziel + kh + 14.0 * k)
            b.text(b.x1, oben - 3.0 * k, kopf, 3.5)
            y = oben - 8.0 * k - ziel - kh                     # lower edge of the boxes
            for i, z in enumerate(stueck):
                x = b.x1 + i * bw
                mitte = x + bw / 2.0
                b.kasten(x, y, x + bw, y + kh)
                b.text(mitte, y + kh / 2.0, _kurz(z.get("num"), bw, 2.5 * k), 2.5, "mitte_zentriert")
                if z.get("oben"):
                    b.linie(mitte, y + kh, mitte, y + kh + 4.0 * k)
                    b.text(mitte, y + kh + 5.0 * k, _kurz(z["oben"], ziel - 6.0 * k, 2.2 * k), 2.2,
                           "mitte_links", 90.0)
                if z.get("unten"):
                    b.linie(mitte, y, mitte, y - 4.0 * k)
                    b.text(mitte, y - 5.0 * k, _kurz(z["unten"], ziel - 6.0 * k, 2.2 * k), 2.2,
                           "mitte_rechts", 90.0)
                for spur, punkt, _nach_links, weiter in z.get("_bruecke") or ():
                    by = y + 1.5 * k + spur * 1.5 * k
                    if punkt:
                        b.punkt(mitte, by)
                    if weiter and i + 1 < len(stueck):
                        b.linie(mitte, by, mitte + bw, by)


def _kabelbild(b, zeilen):
    k = b.k
    zh, ende = 7.0 * k, 75.0 * k
    breite = b.x2 - b.x1
    xl, xr = b.x1 + ende, b.x2 - ende
    je = max(1, int((b.y2 - b.y1 - 16.0 * k) // zh))
    for _gk, adern in _gruppen(zeilen):
        z0 = adern[0]
        kopf = " ".join(t for t in (_ort(z0, "cab"), z0.get("cab"), z0.get("hersteller"), z0.get("typ")) if t)
        for a in range(0, len(adern), je):
            stueck = adern[a:a + je]
            oben = b.platz(10.0 * k + len(stueck) * zh)
            b.text(b.x1, oben - 3.0 * k, kopf or "-", 3.5)
            top = oben - 8.0 * k
            unten = top - len(stueck) * zh
            b.kasten(b.x1, unten, xl, top)
            b.kasten(xr, unten, b.x1 + breite, top)
            for i, z in enumerate(stueck):
                y = top - (i + 0.5) * zh
                b.text(xl - 1.5 * k, y, _kurz(z.get("von"), ende - 3.0 * k, 2.5 * k), 2.5, "mitte_rechts")
                b.text(xr + 1.5 * k, y, _kurz(z.get("nach"), ende - 3.0 * k, 2.5 * k), 2.5)
                b.linie(xl, y, xr, y)
                b.text((xl + xr) / 2.0, y + 1.8 * k, str(z.get("ader") or ""), 2.2, "mitte_zentriert")


def _steckerbild(b, zeilen):
    k = b.k
    zh, pw = 7.0 * k, 14.0 * k
    je = max(1, int((b.y2 - b.y1 - 16.0 * k) // zh))
    for _gk, pins in _gruppen(zeilen):
        kopf = " ".join(t for t in (_ort(pins[0], "stecker"), pins[0].get("stecker")) if t) or "-"
        for a in range(0, len(pins), je):
            stueck = pins[a:a + je]
            oben = b.platz(10.0 * k + len(stueck) * zh)
            b.text(b.x1, oben - 3.0 * k, kopf, 3.5)
            top = oben - 8.0 * k
            for i, z in enumerate(stueck):
                y = top - (i + 1) * zh
                b.kasten(b.x1, y, b.x1 + pw, y + zh)
                b.text(b.x1 + pw / 2.0, y + zh / 2.0, _kurz(z.get("pin"), pw, 2.5 * k), 2.5, "mitte_zentriert")
                if z.get("ziele"):
                    b.linie(b.x1 + pw, y + zh / 2.0, b.x1 + pw + 20.0 * k, y + zh / 2.0)
                    b.text(b.x1 + pw + 22.0 * k, y + zh / 2.0,
                           _kurz(z["ziele"], b.x2 - b.x1 - pw - 24.0 * k, 2.5 * k), 2.5)


_ZEICHNEN = {"klemmenbild": _klemmenbild, "kabelbild": _kabelbild, "steckerbild": _steckerbild}


def seiten(typ, zeilen, flaeche, skala=1.0):
    """-> list of pages; each page is a list of elements (as tabellen_seiten gives for tables)."""
    b = _Blatt(flaeche, skala)
    _ZEICHNEN[typ](b, zeilen)
    if not b.seiten:
        b.platz(10.0 * skala)
        b.text(b.x1, b.y2 - 4.0 * skala, tr("rep.leer"), 3.5)
    return b.seiten
