# -*- coding: utf-8 -*-
"""Hydro- und Druckluftmotoren, Kompressor und Vakuumpumpe nach ISO 1219-1 als Variantenbloecke.
Vom Projektstamm:

    python tools/make_motor_air_variants.py

Groesse wie die vorhandenen Maschinen (Kreis mit Radius 4, Anschluesse bei +-7,5).
"""
import math

import variantenbau as vb

R = 4.0
WELLE = -math.sqrt(R * R - 0.6 * 0.6)


# ---------------------------------------------------------------- Teile
def welle(z, bis=-9.0):
    z.line(bis, 0.6, WELLE, 0.6)
    z.line(bis, -0.6, WELLE, -0.6)


def verstellung(z):
    z.pfeil(-5.0, -5.0, 5.0, 5.0, h=1.1)


def drehrichtung(z, beide):
    """Bogenpfeil um die Welle."""
    z.arc(-8.0, 0, 2.6, 115, 245)
    z.spitze(-8.0 + 2.6 * math.cos(math.radians(245)), 2.6 * math.sin(math.radians(245)), 335.0, 1.0)
    if beide:
        z.spitze(-8.0 + 2.6 * math.cos(math.radians(115)), 2.6 * math.sin(math.radians(115)), 25.0, 1.0)


def bremse(z, x=-11.0):
    """Haltebremse am Wellenende: Scheibe und zwei Backen."""
    z.line(x, -1.6, x, 1.6)
    z.poly([(x + 0.6, 2.4), (x - 0.6, 2.4), (x - 0.6, 1.6), (x + 0.6, 1.6)], closed=True)
    z.poly([(x + 0.6, -2.4), (x - 0.6, -2.4), (x - 0.6, -1.6), (x + 0.6, -1.6)], closed=True)
    z.line(x - 1.8, 0, x, 0)
    z.line(x - 0.6, 0.0, x + 2.0, 0.0)


def getriebe(z, x=-13.0):
    z.rect(x, -2.0, x + 4.0, 2.0)
    z.circle(x + 1.3, 0, 0.9)
    z.circle(x + 2.9, 0, 0.7)


def leckoel(z):
    z.poly([(2.83, -2.83), (6.0, -2.83), (6.0, -5.6)], dash=True)
    z.poly([(4.8, -4.6), (4.8, -6.0), (7.2, -6.0), (7.2, -4.6)])


# ---------------------------------------------------------------- Motoren
def motor(hydraulisch, verstellbar=False, beide=False, zusatz=None):
    def zeichnen(z):
        z.circle(0, 0, R)
        z.anschluss("A", 0, 7.5, 0, R)
        z.anschluss("B", 0, -7.5, 0, -R)
        z.dreieck(0, R - 2.0, 270.0, 2.0, hydraulisch)
        if beide:
            z.dreieck(0, -R + 2.0, 90.0, 2.0, hydraulisch)
        lo = -11.0
        ende = -10.6
        if zusatz == "bremse":
            welle(z, -9.0)
            bremse(z, -11.0)
            lo = -13.0
        elif zusatz == "getriebe":
            welle(z, -9.0)
            getriebe(z, -13.0)
            z.line(-15.0, 0, -13.0, 0)
            lo = -15.0
        else:
            welle(z)
            drehrichtung(z, beide)
            lo = ende
        if verstellbar:
            verstellung(z)
        if zusatz == "lecköl":
            leckoel(z)
        if zusatz == "regler":
            verstellung(z)
            z.rect(5.0, 3.0, 9.0, 7.0)
            z.pfeil(7.0, 4.0, 7.0, 6.2, h=0.8)
            z.line(0, 5.5, 5.0, 5.5, dash=True)
            z.dot(0, 5.5, 0.45)
        z.maske(min(lo, -5.0) - 1.0, ind="-M")
    return zeichnen


def motoren(h):
    liste = []
    for art, verst in (("Konstant", False), ("Verstellbar", True)):
        for text, beide in (("eine Drehrichtung", False), ("zwei Drehrichtungen", True)):
            liste.append(("%s, %s" % (art, text), motor(h, verst, beide)))
    return liste


HYDRO = motoren(True)
HYDRO += [("%s, mit Leckölanschluss" % n, motor(True, v, b, "lecköl"))
          for n, v, b in (("Konstant, eine Drehrichtung", False, False),
                          ("Konstant, zwei Drehrichtungen", False, True),
                          ("Verstellbar, eine Drehrichtung", True, False),
                          ("Verstellbar, zwei Drehrichtungen", True, True))]
HYDRO += [("Konstant, mit Haltebremse", motor(True, zusatz="bremse")),
          ("Konstant, mit Getriebe", motor(True, zusatz="getriebe")),
          ("Verstellbar, druckgeregelt", motor(True, zusatz="regler"))]

DRUCKLUFT = motoren(False)
DRUCKLUFT += [("Konstant, mit Haltebremse", motor(False, zusatz="bremse")),
              ("Konstant, mit Getriebe", motor(False, zusatz="getriebe"))]


# ---------------------------------------------------------------- Verdichter und Vakuumpumpe
def antrieb(z, zeichen="M", eckig=False, verstellbar=False, x=-12.0):
    welle(z, x + 3.0)
    if eckig:
        z.rect(x - 3.0, -3.0, x + 3.0, 3.0)
    else:
        z.circle(x, 0, 3.0)
    z.text(x, 0, zeichen, 2.2)
    if verstellbar:
        z.pfeil(x - 3.6, -3.6, x + 3.6, 3.6, h=1.0)
    return x - (3.6 if verstellbar else 3.0)


def filterzeichen(z, y):
    z.poly([(0, y + 1.5), (1.5, y), (0, y - 1.5), (-1.5, y)], closed=True)
    z.line(-1.5, y, 1.5, y, dash=True)


def maschine(motor_art=None, verstellbar=False, zweistufig=False, filter_=False, rueckschlag=False,
             schalldaempfer=False, ind="-P"):
    def zeichnen(z):
        z.pin(0, 7.5, "2")
        z.pin(0, -7.5, "1")
        if zweistufig:
            for y in (3.0, -3.0):
                z.circle(0, y, 2.4)
                z.dreieck(0, y + 2.4, 90.0, 1.5)
            z.line(0, 5.4, 0, 7.5)
            z.line(0, -5.4, 0, -7.5)
            z.line(0, 0.6, 0, -0.6)
            rand = -2.4
        else:
            z.circle(0, 0, R)
            z.dreieck(0, R, 90.0, 2.0)
            z.line(0, R, 0, 7.5)
            rand = -R
            if filter_:
                z.line(0, -R, 0, -4.2)
                filterzeichen(z, -5.7)
                z.line(0, -7.2, 0, -7.5)
            elif rueckschlag:
                z.line(0, -R, 0, -4.5)
                z.circle(0, -5.4, 0.9)
                z.poly([(-1.4, -5.4), (0, -7.0), (1.4, -5.4)])
                z.line(0, -7.0, 0, -7.5)
            else:
                z.line(0, -R, 0, -7.5)
        if schalldaempfer:
            z.line(0, 5.5, 3.0, 5.5)
            z.rect(3.0, 4.3, 6.0, 6.7)
            z.line(4.0, 4.3, 4.0, 6.7, dash=True)
            z.line(5.0, 4.3, 5.0, 6.7, dash=True)
            z.dot(0, 5.5, 0.45)
        if motor_art:
            if zweistufig:                      # gemeinsame Welle beider Stufen
                z.line(-6.0, 3.0, -2.4, 3.0)
                z.line(-6.0, -3.0, -2.4, -3.0)
                z.line(-6.0, -3.0, -6.0, 3.0)
                z.line(-9.0, 0, -6.0, 0)
                z.circle(-12.0, 0, 3.0)
                z.text(-12.0, 0, "M", 2.2)
                rand = -15.0
            else:
                rand = antrieb(z, "M", motor_art == "verbrennung", verstellbar)
        else:
            if not zweistufig:
                welle(z)
                rand = -9.0
            if verstellbar:
                z.pfeil(-5.0, -5.0, 5.0, 5.0, h=1.1)
                rand = -9.0
        z.maske(rand - 1.0, ind=ind)
    return zeichnen


VERDICHTER = [
    ("Konstant", maschine()),
    ("Verstellbar", maschine(verstellbar=True)),
    ("Mit Elektromotor", maschine("elektro")),
    ("Mit Elektromotor, drehzahlgeregelt", maschine("elektro", verstellbar=True)),
    ("Mit Verbrennungsmotor", maschine("verbrennung")),
    ("Zweistufig", maschine(zweistufig=True)),
    ("Zweistufig, mit Elektromotor", maschine("elektro", zweistufig=True)),
    ("Mit Ansaugfilter", maschine(filter_=True)),
    ("Mit Elektromotor und Ansaugfilter", maschine("elektro", filter_=True)),
]

VAKUUM = [
    ("Konstant", maschine()),
    ("Mit Elektromotor", maschine("elektro")),
    ("Mit Ansaugfilter", maschine(filter_=True)),
    ("Mit Elektromotor und Ansaugfilter", maschine("elektro", filter_=True)),
    ("Mit Elektromotor und Rückschlagventil", maschine("elektro", rueckschlag=True)),
    ("Mit Elektromotor und Schalldämpfer", maschine("elektro", schalldaempfer=True)),
    ("Zweistufig, mit Elektromotor", maschine("elektro", zweistufig=True)),
]

BLOECKE = [
    ("Motor hydraulic", "Motor, hydraulisch", HYDRO, ["A", "B"]),
    ("Motor pneumatic", "Motor, pneumatisch", DRUCKLUFT, ["A", "B"]),
    ("Air compressor", "Kompressor", VERDICHTER, ["1", "2"]),
    ("Vacuum pump", "Vakuumpumpe", VAKUUM, ["1", "2"]),
]


def main():
    for datei, deutsch, varianten, _pins in BLOECKE:
        vb.speichern(vb.FLUID, datei, deutsch, varianten)


if __name__ == "__main__":
    main()
