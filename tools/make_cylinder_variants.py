# -*- coding: utf-8 -*-
"""Zylinder nach ISO 1219-1 als Variantenbloecke: einfachwirkend (ein Anschluss) und doppeltwirkend
(zwei Anschluesse). Vom Projektstamm:

    python tools/make_cylinder_variants.py

Rohr und Anschluesse wie bei den vorhandenen Zylindersymbolen in make_symbols_g.py.
"""
import variantenbau as vb


# ---------------------------------------------------------------- Teile
def rohr(z, w):
    z.rect(-w, -5.0, w, 3.0)


def kolben(z, w, y):
    z.line(-w, y, w, y)


def stange(z, y, oben=6.5):
    z.line(0, y, 0, oben)


def magnetkolben(z, w, y):
    """Kolben mit Dauermagnet: doppelter Kolben, Mitte ausgefuellt."""
    z.line(-w, y - 0.6, w, y - 0.6)
    z.line(-w, y + 0.6, w, y + 0.6)
    z.flaeche([(-w + 0.6, y - 0.6), (-w + 2.0, y - 0.6), (-w + 2.0, y + 0.6), (-w + 0.6, y + 0.6)])


def daempfung(z, y, unten=True, oben=True):
    if unten:
        z.rect(-1.0, y - 2.2, 1.0, y)
    if oben:
        z.rect(-1.0, y, 1.0, y + 1.6)


def feststeller(z, y=4.6):
    """Feststelleinheit: zwei Klemmbacken an der Kolbenstange."""
    z.poly([(-1.8, y - 0.8), (-0.3, y), (-1.8, y + 0.8)], closed=True)
    z.poly([(1.8, y - 0.8), (0.3, y), (1.8, y + 0.8)], closed=True)


def wegmessung(z, w):
    """Messsystem neben dem Rohr. Liefert den linken Rand."""
    z.rect(-w - 3.0, -5.0, -w - 1.0, 3.0)
    for y in (-3.0, -1.0, 1.0):
        z.line(-w - 3.0, y, -w - 2.0, y)
    z.line(-w - 1.0, -1.0, -w, -1.0, dash=True)
    return -w - 3.0


# ---------------------------------------------------------------- doppeltwirkend
def doppelt(innen, links=-5.0, feste_b=True):
    def zeichnen(z):
        rohr(z, 5.0)
        lo = innen(z) or links
        z.anschluss("A", -2.5, -7.5, -2.5, -5.0)
        z.anschluss("B", 2.5, 7.5, 2.5, 3.0)
        z.maske(min(lo, -5.0) - 2.0, ind="-M")
    return zeichnen


def standard(z):
    kolben(z, 5.0, -1.0)
    stange(z, -1.0)


def d_daempfung(unten, oben, einstellbar=False):
    def f(z):
        standard(z)
        daempfung(z, -1.0, unten, oben)
        if einstellbar:
            z.pfeil(-3.2, -3.8, 3.2, 1.8, h=1.0)
    return f


def d_durchgehend(gedaempft=False, magnet=False):
    def f(z):
        if magnet:
            magnetkolben(z, 5.0, -1.0)
        else:
            kolben(z, 5.0, -1.0)
        z.line(0, -6.5, 0, 6.5)
        if gedaempft:
            daempfung(z, -1.0)
    return f


def d_magnet(gedaempft=False):
    def f(z):
        magnetkolben(z, 5.0, -1.0)
        stange(z, -0.4)
        if gedaempft:
            z.rect(-1.0, -3.8, 1.0, -1.6)
            z.rect(-1.0, -0.4, 1.0, 1.2)
    return f


def d_differential(z):
    kolben(z, 5.0, -1.0)
    z.poly([(-1.2, -1.0), (-1.2, 6.5), (1.2, 6.5), (1.2, -1.0)])


def d_teleskop(z):
    kolben(z, 5.0, -2.5)
    z.poly([(-1.6, -2.5), (-1.6, 4.8), (1.6, 4.8), (1.6, -2.5)])
    z.line(-1.6, 0.0, 1.6, 0.0)
    stange(z, 0.0)


def d_kolbenstangenlos(z):
    kolben(z, 5.0, -1.0)
    for x in (-6.4, 5.0):
        z.rect(x, -2.2, x + 1.4, 0.2)
    return -6.4


def d_feststeller(z):
    standard(z)
    feststeller(z)


def d_wegmessung(z):
    standard(z)
    return wegmessung(z, 5.0)


def d_fuehrung(z):
    standard(z)
    z.line(-3.5, -1.0, -3.5, 6.5)
    z.line(-3.5, 6.5, 0, 6.5)


DOPPELT = [
    ("Ohne Dämpfung", doppelt(standard)),
    ("Dämpfung kolbenseitig", doppelt(d_daempfung(True, False))),
    ("Dämpfung stangenseitig", doppelt(d_daempfung(False, True))),
    ("Dämpfung beidseitig", doppelt(d_daempfung(True, True))),
    ("Dämpfung beidseitig, einstellbar", doppelt(d_daempfung(True, True, True))),
    ("Durchgehende Kolbenstange", doppelt(d_durchgehend())),
    ("Durchgehende Kolbenstange, gedämpft", doppelt(d_durchgehend(gedaempft=True))),
    ("Durchgehende Kolbenstange, mit Magnetkolben", doppelt(d_durchgehend(magnet=True))),
    ("Mit Magnetkolben", doppelt(d_magnet())),
    ("Mit Magnetkolben, gedämpft", doppelt(d_magnet(True))),
    ("Differentialzylinder", doppelt(d_differential)),
    ("Teleskopzylinder", doppelt(d_teleskop)),
    ("Kolbenstangenlos", doppelt(d_kolbenstangenlos)),
    ("Mit Feststelleinheit", doppelt(d_feststeller)),
    ("Mit Wegmesssystem", doppelt(d_wegmessung)),
    ("Mit Führung", doppelt(d_fuehrung)),
]


# ---------------------------------------------------------------- einfachwirkend
def einfach(innen, stangenseitig=False):
    def zeichnen(z):
        rohr(z, 3.0)
        lo = innen(z) or -3.0
        if stangenseitig:                # Feder faehrt aus: Luft auf der Stangenseite
            z.poly([(3.0, 1.8), (5.0, 1.8), (5.0, -6.0), (0, -6.0), (0, -7.5)])
            z.pin(0, -7.5, "A")
        else:
            z.anschluss("A", 0, -7.5, 0, -5.0)
        z.maske(min(lo, -3.0) - 2.0, ind="-M")
    return zeichnen


def rueckfeder(z, unten=-1.5):
    z.feder(1.7, unten, 1.7, 2.7, n=3, amp=0.8)


def e_rueck(z):
    kolben(z, 3.0, -2.0)
    stange(z, -2.0)
    rueckfeder(z)


def e_ausfahrend(z):
    kolben(z, 3.0, 0.0)
    stange(z, 0.0)
    z.feder(1.7, -4.8, 1.7, -0.2, n=3, amp=0.8)


def e_ohne_feder(z):
    kolben(z, 3.0, -2.0)
    stange(z, -2.0)


def e_rueck_gedaempft(z):
    e_rueck(z)
    z.rect(-0.8, -3.8, 0.8, -2.0)


def e_rueck_magnet(z):
    magnetkolben(z, 3.0, -2.0)
    stange(z, -1.4)
    rueckfeder(z, -1.2)


def e_ausfahrend_magnet(z):
    magnetkolben(z, 3.0, 0.0)
    stange(z, 0.6)
    z.feder(1.7, -4.8, 1.7, -0.8, n=3, amp=0.8)


def e_plunger(z):
    z.poly([(-1.3, -3.0), (-1.3, 6.5), (1.3, 6.5), (1.3, -3.0)], closed=True)


def e_teleskop(z):
    kolben(z, 3.0, -2.5)
    z.poly([(-2.0, -2.5), (-2.0, 4.8), (2.0, 4.8), (2.0, -2.5)])
    z.line(-2.0, -0.5, 2.0, -0.5)
    stange(z, -0.5)


def e_membran(z):
    z.arc(0, 1.75, 4.75, 230.8, 309.2)
    stange(z, -3.0)
    rueckfeder(z, -2.4)


def e_feststeller(z):
    e_rueck(z)
    feststeller(z)


def e_wegmessung(z):
    e_rueck(z)
    return wegmessung(z, 3.0)


EINFACH = [
    ("Federrückstellung", einfach(e_rueck)),
    ("Feder ausfahrend", einfach(e_ausfahrend, True)),
    ("Rückstellung durch äußere Kraft", einfach(e_ohne_feder)),
    ("Federrückstellung, gedämpft", einfach(e_rueck_gedaempft)),
    ("Federrückstellung, mit Magnetkolben", einfach(e_rueck_magnet)),
    ("Feder ausfahrend, mit Magnetkolben", einfach(e_ausfahrend_magnet, True)),
    ("Plungerzylinder", einfach(e_plunger)),
    ("Teleskopzylinder", einfach(e_teleskop)),
    ("Membranzylinder, Federrückstellung", einfach(e_membran)),
    ("Federrückstellung, mit Feststelleinheit", einfach(e_feststeller)),
    ("Federrückstellung, mit Wegmesssystem", einfach(e_wegmessung)),
]

BLOECKE = [
    ("Cylinder single-acting", "Zylinder einfachwirkend", EINFACH, ["A"]),
    ("Cylinder double-acting", "Zylinder doppeltwirkend", DOPPELT, ["A", "B"]),
]


def main():
    for datei, deutsch, varianten, _pins in BLOECKE:
        vb.speichern(vb.FLUID, datei, deutsch, varianten)


if __name__ == "__main__":
    main()
