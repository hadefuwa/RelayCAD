# -*- coding: utf-8 -*-
"""Elektrische Variantenbloecke nach IEC 60617: Befehlsgeraete (tastend und rastend, je Schliesser und
Oeffner), Naeherungs- und Lichtsensoren (PNP/NPN, je Schliesser und Oeffner) und Drehstrommotoren mit
Anbauten. Vom Projektstamm:

    python tools/make_electrical_variants.py

Was andere Anschluesse oder eine andere Funktion hat, ist ein eigener Block; die Varianten aendern nur
das Aussehen. Kontakte wie in make_symbols.py (contact_pole).
"""
import variantenbau as vb
import make_symbols as ms

C02, C05, C15 = "02 Contacts and switches", "05 Motors and drives", "15 Sensors and field devices"


# ---------------------------------------------------------------- Betaetigungskoepfe
# Jeder Kopf zeichnet ab x = -5 nach links und liefert den linken Rand.
def k_hand(z):
    z.line(-5.0, -1.5, -5.0, 1.5)
    return -5.0


def k_druck(z):
    z.poly([(-3.8, 1.6), (-5.0, 1.6), (-5.0, -1.6), (-3.8, -1.6)])
    return -5.0


def k_zug(z):
    z.poly([(-6.2, 1.6), (-5.0, 1.6), (-5.0, -1.6), (-6.2, -1.6)])
    return -6.2


def k_dreh(z):
    z.poly([(-3.8, 1.6), (-5.0, 1.6), (-5.0, -1.6), (-6.2, -1.6)])
    return -6.2


def k_pilz(z):
    z.line(-5.0, -2.5, -5.0, 2.5)
    z.arc(-5.0, 0, 2.5, 90, 270)
    return -7.5


def k_schluessel(z):
    z.poly([(-6.5, 1.5), (-5.0, 1.5), (-5.0, -1.5), (-6.5, -1.5)])
    z.line(-5.0, 0, -7.8, 0)
    z.circle(-9.0, 0, 1.2)
    z.line(-10.2, 0, -12.5, 0)
    z.line(-12.5, 0, -12.5, 1.2)
    z.line(-11.5, 0, -11.5, 1.2)
    return -12.5


def k_hebel(z):
    z.line(-5.0, 0, -6.0, 0)
    z.line(-6.0, 0, -8.6, 3.0)
    z.circle(-9.2, 3.7, 0.9)
    return -10.1


def k_fuss(z):
    z.line(-5.0, 0, -6.5, 0)
    z.poly([(-6.5, 0), (-8.5, -2.2), (-11.0, -0.6)])
    return -11.0


def k_rolle(z):
    z.circle(-6.3, 0, 1.3)
    return -7.6


def k_stoessel(z):
    z.poly([(-5.0, 0.9), (-7.2, 0.9), (-7.2, -0.9), (-5.0, -0.9)], closed=True)
    z.arc(-7.2, 0, 0.9, 90, 270)
    return -8.1


def befehlsgeraet(kopf, oeffner, rastend):
    def zeichnen(z):
        namen = ("21", "22") if oeffner else ("13", "14")
        ms.contact_pole(z, 0.0, namen[0], namen[1], oeffner)
        angriff = 0.83 if oeffner else -1.25
        z.line(angriff, 0, -5.0, 0, dash=True)
        if rastend:                                   # Rastung: Kerbe an der Wirkverbindung
            z.poly([(-3.6, 0), (-2.9, -1.2), (-2.2, 0)])
        lo = kopf(z)
        z.maske(lo - 1.5, ind="-S", rolle="haupt")
    return zeichnen


TASTEND = [
    ("Drucktaster", k_druck), ("Pilztaster", k_pilz), ("Drehtaster", k_dreh), ("Schlüsseltaster", k_schluessel),
    ("Handbetätigt", k_hand), ("Zugtaster", k_zug), ("Hebeltaster", k_hebel), ("Fußtaster", k_fuss),
    ("Rollentaster", k_rolle), ("Stößeltaster", k_stoessel),
]
RASTEND = [
    ("Drehschalter", k_dreh), ("Schlüsselschalter", k_schluessel), ("Pilzschalter", k_pilz),
    ("Druckschalter", k_druck), ("Handbetätigt", k_hand), ("Zugschalter", k_zug), ("Hebelschalter", k_hebel),
    ("Fußschalter", k_fuss),
]


def koepfe(liste, oeffner, rastend):
    return [(n, befehlsgeraet(k, oeffner, rastend)) for n, k in liste]


# ---------------------------------------------------------------- Sensoren
MX, MY = -3.2, 1.3                       # Mitte der Raute


def _raute(z):
    z.poly([(MX, MY + 3.0), (MX + 3.0, MY), (MX, MY - 3.0), (MX - 3.0, MY)], closed=True)


def n_allgemein(z):
    _raute(z)


def n_induktiv(z):
    _raute(z)
    for i in (-1, 0, 1):
        z.arc(MX + 1.0 * i, MY - 0.3, 0.5, 0, 180)


def n_kapazitiv(z):
    _raute(z)
    z.line(MX - 1.4, MY + 0.5, MX + 1.4, MY + 0.5)
    z.line(MX - 1.4, MY - 0.5, MX + 1.4, MY - 0.5)


def n_magnetisch(z):
    _raute(z)
    z.poly([(MX - 1.5, MY + 0.6), (MX + 1.5, MY + 0.6), (MX + 1.5, MY - 0.6), (MX - 1.5, MY - 0.6)], closed=True)
    z.flaeche([(MX - 1.5, MY + 0.6), (MX, MY + 0.6), (MX, MY - 0.6), (MX - 1.5, MY - 0.6)])


def n_ultraschall(z):
    _raute(z)
    for r in (0.6, 1.3, 2.0):
        z.arc(MX - 1.2, MY, r, 310, 50)


def o_taster(z):
    _raute(z)
    z.pfeil(MX - 1.4, MY + 0.6, MX + 1.4, MY + 0.6, h=0.8)
    z.pfeil(MX + 1.4, MY - 0.6, MX - 1.4, MY - 0.6, h=0.8)


def o_schranke(z):
    o_taster(z)
    z.line(MX + 3.4, MY - 1.8, MX + 3.4, MY + 1.8)
    z.line(MX + 3.4, MY + 1.8, MX + 4.0, MY + 1.2)
    z.line(MX + 3.4, MY - 1.2, MX + 4.0, MY - 1.8)


def o_empfaenger(z):
    _raute(z)
    z.pfeil(MX - 3.7, MY + 2.6, MX - 1.6, MY + 0.6, h=0.8)
    z.pfeil(MX - 3.7, MY + 0.6, MX - 1.6, MY - 1.4, h=0.8)


PRINZIP = [
    ("Induktiv", n_induktiv), ("Kapazitiv", n_kapazitiv), ("Magnetisch", n_magnetisch),
    ("Ultraschall", n_ultraschall), ("Lichttaster", o_taster), ("Reflexionslichtschranke", o_schranke),
    ("Einweglichtschranke, Empfänger", o_empfaenger), ("Näherung, allgemein", n_allgemein),
]


def sensor(prinzip, art, oeffner):
    def zeichnen(z):
        z.rect(-7.5, -5.0, 7.5, 5.0)
        for name, x in (("BN", -5.0), ("BK", 0.0), ("BU", 5.0)):
            z.line(x, 5.0, x, 7.5)
            z.pin(x, 7.5, name, winkel=90.0, text_dx=-1.8)
        prinzip(z)
        k = 4.0                                   # Kontaktzeichen rechts
        z.line(k, 3.8, k, 2.4)
        z.line(k, 0.0, k, -1.2)
        if oeffner:
            z.line(k, 0.0, k + 1.2, 2.9)
            z.line(k, 2.4, k + 1.7, 2.4)
        else:
            z.line(k, 0.0, k - 1.3, 2.4)
        z.text(0, -3.2, art, 1.8)
        z.maske(-8.5, ind="-B")
    return zeichnen


def sensoren(art, oeffner):
    return [(n, sensor(p, art, oeffner)) for n, p in PRINZIP]


# ---------------------------------------------------------------- Drehstrommotoren
def motor(bremse=False, geber=False, luefter=False, handlueftung=False, adern_bremse=False, adern_luefter=False):
    def zeichnen(z):
        z.circle(0, 0, 7.5)
        z.text(0, 1.5, "M", 3.0)
        z.text(0, -2.5, "3~", 2.2)
        z.anschluss("U1", -5.0, 10.0, -5.0, 5.590169943749475)
        z.anschluss("V1", 0.0, 10.0, 0.0, 7.5)
        z.anschluss("W1", 5.0, 10.0, 5.0, 5.590169943749475)
        z.poly([(-10.0, 10.0), (-10.0, 3.7416573867739413), (-6.5, 3.7416573867739413)])
        z.pin(-10.0, 10.0, "PE")
        lo = -10.0
        if bremse:
            z.rect(9.0, -2.5, 16.0, 2.5)
            z.line(7.5, 0, 9.0, 0)
            z.text(12.5, 0, "B", 2.0)
        if handlueftung:
            z.line(12.5, -2.5, 12.5, -4.0)
            z.line(12.5, -4.0, 15.0, -6.0)
            z.circle(15.6, -6.5, 0.8)
        if adern_bremse:
            z.anschluss("BD1", 10.0, 10.0, 10.0, 2.5)
            z.anschluss("BD2", 15.0, 10.0, 15.0, 2.5)
        if geber:
            z.line(0, -7.5, 0, -9.0)
            z.rect(-4.0, -14.0, 4.0, -9.0)
            z.poly([(-3.0, -12.5), (-2.0, -12.5), (-2.0, -10.5), (-0.5, -10.5), (-0.5, -12.5),
                    (1.0, -12.5), (1.0, -10.5), (2.5, -10.5), (2.5, -12.5), (3.0, -12.5)])
        if luefter:
            z.circle(-17.5, 0, 3.5)
            z.poly([(-17.5, 0), (-18.6, 2.2), (-16.4, 2.2)], closed=True)
            z.poly([(-17.5, 0), (-18.6, -2.2), (-16.4, -2.2)], closed=True)
            z.line(-14.0, 0, -7.5, 0, dash=True)
            lo = -21.0
        if adern_luefter:
            z.anschluss("F1", -20.0, 10.0, -20.0, 2.449489742783178)
            z.anschluss("F2", -15.0, 10.0, -15.0, 2.449489742783178)
        z.maske(lo - 1.0, -7.0, ind="-M")
    return zeichnen


ANBAUTEN = [
    ("Ohne Anbauten", motor()),
    ("Mit Bremse", motor(bremse=True)),
    ("Mit Drehgeber", motor(geber=True)),
    ("Mit Fremdlüfter", motor(luefter=True)),
    ("Mit Bremse und Drehgeber", motor(bremse=True, geber=True)),
    ("Mit Bremse und Fremdlüfter", motor(bremse=True, luefter=True)),
    ("Mit Drehgeber und Fremdlüfter", motor(geber=True, luefter=True)),
    ("Mit Bremse, Drehgeber und Fremdlüfter", motor(bremse=True, geber=True, luefter=True)),
]


def _verdrahtet(bremsadern, luefteradern):
    def m(**kw):
        return motor(bremse=kw.pop("bremse", False) or bremsadern, luefter=kw.pop("luefter", False) or luefteradern,
                     adern_bremse=bremsadern, adern_luefter=luefteradern, **kw)
    return m


_B, _F, _BF = _verdrahtet(True, False), _verdrahtet(False, True), _verdrahtet(True, True)
MIT_BREMSE = [
    ("Mit Bremse", _B()),
    ("Mit Bremse und Handlüftung", _B(handlueftung=True)),
    ("Mit Bremse und Drehgeber", _B(geber=True)),
    ("Mit Bremse und Fremdlüfter", _B(luefter=True)),
    ("Mit Bremse, Drehgeber und Fremdlüfter", _B(geber=True, luefter=True)),
]
MIT_LUEFTER = [
    ("Mit Fremdlüfter", _F()),
    ("Mit Bremse und Fremdlüfter", _F(bremse=True)),
    ("Mit Drehgeber und Fremdlüfter", _F(geber=True)),
    ("Mit Bremse, Drehgeber und Fremdlüfter", _F(bremse=True, geber=True)),
]
MIT_BEIDEM = [
    ("Mit Bremse und Fremdlüfter", _BF()),
    ("Mit Bremse und Handlüftung", _BF(handlueftung=True)),
    ("Mit Bremse, Drehgeber und Fremdlüfter", _BF(geber=True)),
]

DREI = ["U1", "V1", "W1", "PE"]
SENSOR_PINS = ["BN", "BK", "BU"]
# (Ordner, Dateiname, deutscher Blockname, Varianten, Anschluesse)
BLOECKE = [
    (C02, "Push-button with head NO", "Befehlstaster, Schließer", koepfe(TASTEND, False, False), ["13", "14"]),
    (C02, "Push-button with head NC", "Befehlstaster, Öffner", koepfe(TASTEND, True, False), ["21", "22"]),
    (C02, "Latching switch with head NO", "Befehlsschalter, Schließer", koepfe(RASTEND, False, True), ["13", "14"]),
    (C02, "Latching switch with head NC", "Befehlsschalter, Öffner", koepfe(RASTEND, True, True), ["21", "22"]),
    (C15, "Sensor PNP NO", "Sensor PNP, Schließer", sensoren("PNP", False), SENSOR_PINS),
    (C15, "Sensor PNP NC", "Sensor PNP, Öffner", sensoren("PNP", True), SENSOR_PINS),
    (C15, "Sensor NPN NO", "Sensor NPN, Schließer", sensoren("NPN", False), SENSOR_PINS),
    (C15, "Sensor NPN NC", "Sensor NPN, Öffner", sensoren("NPN", True), SENSOR_PINS),
    (C05, "Motor 3-phase add-ons", "Drehstrommotor mit Anbauten", ANBAUTEN, DREI),
    (C05, "Motor 3-phase wired brake", "Drehstrommotor mit Bremsanschlüssen", MIT_BREMSE, DREI + ["BD1", "BD2"]),
    (C05, "Motor 3-phase wired fan", "Drehstrommotor mit Lüfteranschlüssen", MIT_LUEFTER, DREI + ["F1", "F2"]),
    (C05, "Motor 3-phase wired brake and fan", "Drehstrommotor mit Brems- und Lüfteranschlüssen", MIT_BEIDEM,
     DREI + ["BD1", "BD2", "F1", "F2"]),
]


def main():
    for ordner, datei, deutsch, varianten, _pins in BLOECKE:
        vb.speichern(ordner, datei, deutsch, varianten)


if __name__ == "__main__":
    main()
