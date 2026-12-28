# -*- coding: utf-8 -*-
"""Druck-, Strom- und Sperrventile nach ISO 1219-1 als Variantenbloecke. Vom Projektstamm:

    python tools/make_pressure_flow_variants.py

Druckventile: Quadrat 6 x 6 mm mit Pfeil (versetzt = in Ruhe gesperrt, in Flucht = in Ruhe offen),
Steuerleitung gestrichelt links, Feder rechts. Steueranschluesse gibt es nur dort als Verbindungspunkt,
wo das Ventil als Ganzes einen dritten Anschluss hat (Senkbremsventil, entsperrbares Rueckschlagventil).
"""
import variantenbau as vb


# ---------------------------------------------------------------- Teile
def behaelter(z, x, y):
    z.poly([(x - 1.2, y), (x - 1.2, y - 1.4), (x + 1.2, y - 1.4), (x + 1.2, y)])


def leckoel(z):
    """Leckoel aus der Federkammer in den Behaelter."""
    z.poly([(3.0, -2.0), (4.5, -2.0), (4.5, -4.3)], dash=True)
    behaelter(z, 4.5, -2.9)


def verstellpfeil(z, x0):
    z.pfeil(x0, -2.6, x0 + 4.0, 2.6, h=1.0)


def feder(z, x0=3.0, einstellbar=True):
    z.feder(x0, 0, x0 + 5.0, 0, n=4, amp=1.0)
    if einstellbar:
        verstellpfeil(z, x0 + 0.5)
    return x0 + 5.0


def magnet(z, x0, proportional=False):
    z.rect(x0, -2.5, x0 + 4.0, 2.5)
    z.line(x0, 2.5, x0 + 4.0, -2.5)
    if proportional:
        z.pfeil(x0 - 0.3, -3.3, x0 + 4.3, 3.3, h=1.0)
    return x0 + 4.0


def vorstufe(z):
    """Vorsteuerstufe zwischen Ventil und Feder."""
    z.rect(3.0, -2.0, 6.0, 2.0)
    z.dreieck(3.4, 0, 180.0, 2.0)
    return 6.0


def kugelventil(z, x, federbelastet=False, y=0.0):
    """Rueckschlagventil auf einer Leitung bei x: frei von unten nach oben. Leitung von y-2,2 bis y+0,84."""
    z.circle(x, y - 0.36, 1.2)
    z.poly([(x - 1.9, y), (x, y - 2.2), (x + 1.9, y)])
    if federbelastet:
        z.feder(x, y + 0.84, x, y + 3.2, n=3, amp=0.8)


def umgehung(z, x=11.0):
    """Rueckschlagventil parallel zum Ventil, rechts daneben (frei vom unteren zum oberen Anschluss)."""
    z.poly([(0, -5.0), (x, -5.0), (x, -2.2)])
    z.poly([(x, 0.84), (x, 5.0), (0, 5.0)])
    kugelventil(z, x)
    z.dot(0, -5.0, 0.45)
    z.dot(0, 5.0, 0.45)


# ---------------------------------------------------------------- Druckventile
def druckventil(oben, unten, pfeil_x, innen, abwaerts=True, links=-6.0, steuerung="eingang"):
    """steuerung: woher die Steuerleitung kommt ("eingang" oben, "ausgang" oben, None)."""
    def zeichnen(z):
        z.rect(-3.0, -3.0, 3.0, 3.0)
        z.line(0, 3.0, 0, 7.5)
        z.line(0, -3.0, 0, -7.5)
        z.pin(0, 7.5, oben)
        z.pin(0, -7.5, unten)
        if abwaerts:
            z.pfeil(pfeil_x, 2.6, pfeil_x, -2.6, h=1.0)
        else:
            z.pfeil(pfeil_x, -2.6, pfeil_x, 2.6, h=1.0)
        if steuerung:
            z.poly([(0, 5.0), (-5.0, 5.0), (-5.0, 0), (-3.0, 0)], dash=True)
        lo = innen(z) or links
        z.maske(lo - 1.0)
    return zeichnen


def fremd(z):
    """Zusaetzliche Fremdsteuerleitung (ohne eigenen Anschluss)."""
    z.line(-3.0, -1.8, -7.0, -1.8, dash=True)
    z.dreieck(-7.0, -1.8, 0.0, 1.6)
    return -8.6


def begrenzer(innen):
    return druckventil("P", "T", -1.5, innen)


def b_fest(z):
    feder(z, einstellbar=False)


def b_einstellbar(z):
    feder(z)


def b_vorgesteuert(einstellbar):
    def f(z):
        feder(z, vorstufe(z), einstellbar)
    return f


def b_fremd(z):
    feder(z)
    return fremd(z)


def b_leckoel(z):
    feder(z)
    leckoel(z)


def b_entlastung(z):
    magnet(z, feder(z, einstellbar=False))


def b_proportional(z):
    z.feder(3.0, 0, 8.0, 0, n=4, amp=1.0)
    magnet(z, 8.0, True)


def b_proportional_vor(z):
    x = vorstufe(z)
    z.feder(x, 0, x + 5.0, 0, n=4, amp=1.0)
    magnet(z, x + 5.0, True)


BEGRENZUNG = [
    ("Einstellbar", begrenzer(b_einstellbar)),
    ("Fest eingestellt", begrenzer(b_fest)),
    ("Vorgesteuert, einstellbar", begrenzer(b_vorgesteuert(True))),
    ("Vorgesteuert, fest eingestellt", begrenzer(b_vorgesteuert(False))),
    ("Einstellbar, mit Fremdsteuerung", begrenzer(b_fremd)),
    ("Einstellbar, mit Leckölanschluss", begrenzer(b_leckoel)),
    ("Mit Magnetentlastung", begrenzer(b_entlastung)),
    ("Proportional verstellbar", begrenzer(b_proportional)),
    ("Proportional verstellbar, vorgesteuert", begrenzer(b_proportional_vor)),
]


def minderer(innen, links=-6.0):
    return druckventil("2", "1", 0.0, innen, abwaerts=False, links=links)


def m_entlastend(z):
    feder(z)
    z.poly([(-3.0, -1.2), (-5.0, -2.0), (-3.6, -3.4)], closed=True)


def m_rueckschlag(z):
    feder(z)
    umgehung(z)


def m_manometer(z):
    feder(z)
    z.line(0, 5.0, 3.5, 5.0)
    z.circle(5.3, 5.0, 1.8)
    z.pfeil(5.3, 5.0, 6.4, 6.1, h=0.6)
    z.dot(0, 5.0, 0.45)


MINDERUNG = [
    ("Einstellbar", minderer(b_einstellbar)),
    ("Fest eingestellt", minderer(b_fest)),
    ("Vorgesteuert, einstellbar", minderer(b_vorgesteuert(True))),
    ("Einstellbar, mit Sekundärentlüftung", minderer(m_entlastend)),
    ("Einstellbar, mit Leckölanschluss", minderer(b_leckoel)),
    ("Einstellbar, mit Rückschlagventil", minderer(m_rueckschlag)),
    ("Einstellbar, mit Manometer", minderer(m_manometer)),
    ("Proportional verstellbar", minderer(b_proportional)),
]


def folge(innen, links=-6.0):
    def alles(z):
        return innen(z)
    return druckventil("P", "A", -1.5, alles, links=links)


def s_einstellbar(z):
    feder(z)
    leckoel(z)


def s_fest(z):
    feder(z, einstellbar=False)
    leckoel(z)


def s_rueckschlag(z):
    s_einstellbar(z)
    umgehung(z)


def s_fremd(z):
    s_einstellbar(z)
    return fremd(z)


def s_fremd_rueckschlag(z):
    s_rueckschlag(z)
    return fremd(z)


def s_vorgesteuert(z):
    feder(z, vorstufe(z))
    leckoel(z)


ZUSCHALTUNG = [
    ("Einstellbar", folge(s_einstellbar)),
    ("Fest eingestellt", folge(s_fest)),
    ("Einstellbar, mit Rückschlagventil", folge(s_rueckschlag)),
    ("Einstellbar, mit Fremdsteuerung", folge(s_fremd)),
    ("Mit Fremdsteuerung und Rückschlagventil", folge(s_fremd_rueckschlag)),
    ("Vorgesteuert, einstellbar", folge(s_vorgesteuert)),
]


def senkbremse(intern=False, rueckschlag=True, einstellbar=True, tank=False):
    def zeichnen(z):
        z.rect(-3.0, -3.0, 3.0, 3.0)
        z.anschluss("A", 0, 7.5, 0, 3.0)
        z.anschluss("B", 0, -7.5, 0, -3.0)
        z.pfeil(-1.5, 2.6, -1.5, -2.6, h=1.0)
        z.line(-10.0, 0, -3.0, 0, dash=True)
        z.pin(-10.0, 0, "X")
        if intern:
            z.poly([(0, 5.0), (-5.0, 5.0), (-5.0, 1.8), (-3.0, 1.8)], dash=True)
            z.dot(0, 5.0, 0.45)
        feder(z, einstellbar=einstellbar)
        if tank:
            leckoel(z)
        if rueckschlag:
            umgehung(z)
        z.maske(-11.0)
    return zeichnen


SENKBREMSE = [
    ("Fremdgesteuert, mit Rückschlagventil", senkbremse()),
    ("Innen- und fremdgesteuert, mit Rückschlagventil", senkbremse(intern=True)),
    ("Fremdgesteuert, ohne Rückschlagventil", senkbremse(rueckschlag=False)),
    ("Innen- und fremdgesteuert, ohne Rückschlagventil", senkbremse(intern=True, rueckschlag=False)),
    ("Fremdgesteuert, mit Leckölanschluss", senkbremse(tank=True)),
    ("Fest eingestellt, mit Rückschlagventil", senkbremse(einstellbar=False)),
]


# ---------------------------------------------------------------- Stromventile
def drossel(z, x=0.0):
    z.arc(x - 0.0, 0.0 + 4.0, 3.0, 240, 300)
    z.arc(x, -4.0, 3.0, 60, 120)


def blende(z, x=0.0):
    z.poly([(x - 1.8, 1.4), (x - 0.5, 0), (x - 1.8, -1.4)])
    z.poly([(x + 1.8, 1.4), (x + 0.5, 0), (x + 1.8, -1.4)])


def strom(innen, rand=-5.0):
    def zeichnen(z):
        z.anschluss("2", 0, 7.5, 0, 1.0)
        z.anschluss("1", 0, -7.5, 0, -1.0)
        lo = innen(z) or rand
        z.maske(lo - 1.0)
    return zeichnen


def verstellt(z):
    z.pfeil(-4.0, -4.5, 4.0, 4.5, h=1.0)


def st_drossel(einstellbar):
    def f(z):
        drossel(z)
        if einstellbar:
            verstellt(z)
    return f


def st_blende(einstellbar):
    def f(z):
        blende(z)
        if einstellbar:
            verstellt(z)
    return f


def regler(z):
    """Druckwaage: Rahmen um die Drossel mit Pfeil auf der Leitung."""
    z.rect(-3.0, -5.0, 3.0, 5.0)
    z.pfeil(0, 1.4, 0, 4.4, h=0.9)


def st_regler(einstellbar=False, temperatur=False):
    def f(z):
        drossel(z)
        regler(z)
        if einstellbar:
            verstellt(z)
        if temperatur:
            z.line(1.9, -4.0, 1.9, -1.6)
            z.dot(1.9, -4.0, 0.55)
    return f


def st_rolle(z):
    z.rect(-3.0, -3.0, 3.0, 3.0)
    drossel(z)
    z.feder(3.0, 0, 8.0, 0, n=4, amp=1.0)
    z.line(-3.0, 0, -4.6, 0)
    z.circle(-5.9, 0, 1.3)
    return -7.2


def st_hand(z):
    z.rect(-3.0, -3.0, 3.0, 3.0)
    drossel(z)
    z.feder(3.0, 0, 8.0, 0, n=4, amp=1.0)
    z.poly([(-3.0, 0), (-4.5, 0), (-6.8, 3.4)])
    z.circle(-7.3, 4.1, 0.9)
    return -8.2


STROM = [
    ("Drossel, einstellbar", strom(st_drossel(True))),
    ("Drossel, fest", strom(st_drossel(False))),
    ("Blende, einstellbar", strom(st_blende(True))),
    ("Blende, fest", strom(st_blende(False))),
    ("Stromregelventil, einstellbar", strom(st_regler(True))),
    ("Stromregelventil, fest", strom(st_regler())),
    ("Stromregelventil, temperaturkompensiert", strom(st_regler(True, True))),
    ("Drossel, rollenbetätigt", strom(st_rolle)),
    ("Drossel, handbetätigt", strom(st_hand)),
]


# ---------------------------------------------------------------- Rueckschlagventile
def rueck(federbelastet=False, einstellbar=False, kapsel=False):
    def zeichnen(z):
        z.anschluss("1", 0, -7.5, 0, -2.2)
        oben = 3.2 if federbelastet else 0.84
        z.anschluss("2", 0, 7.5, 0, oben)
        kugelventil(z, 0, federbelastet)
        if einstellbar:
            z.pfeil(-2.4, 0.6, 2.4, 3.6, h=0.9)
        if kapsel:
            z.poly([(-4.0, -4.0), (4.0, -4.0), (4.0, 4.5), (-4.0, 4.5)], closed=True, dash=True)
        z.maske(-5.0)
    return zeichnen


RUECKSCHLAG = [
    ("Ohne Feder", rueck()),
    ("Federbelastet", rueck(True)),
    ("Federbelastet, einstellbar", rueck(True, True)),
    ("Ohne Feder, als Baugruppe", rueck(kapsel=True)),
    ("Federbelastet, als Baugruppe", rueck(True, kapsel=True)),
]


def entsperrbar(federbelastet=False, rahmen=True, drain=False, voroeffnung=False, dreieck=None):
    def zeichnen(z):
        z.anschluss("1", 0, -7.5, 0, -2.2)
        z.anschluss("2", 0, 7.5, 0, 3.2 if federbelastet else 0.84)
        kugelventil(z, 0, federbelastet)
        z.line(-10.0, 0, -0.6 if voroeffnung else -1.2, 0, dash=True)
        z.pin(-10.0, 0, "X")
        if voroeffnung:
            z.circle(0, -0.36, 0.6)
        if rahmen:
            z.poly([(-6.0, -5.0), (6.0, -5.0), (6.0, 5.0), (-6.0, 5.0)], closed=True, dash=True)
        if drain:
            z.poly([(1.7, -1.2), (3.5, -1.2), (3.5, -3.0)], dash=True)
            behaelter(z, 3.5, -2.4)
        if dreieck is not None:
            z.dreieck(-6.0, 0, 0.0, 1.8, dreieck)
        z.maske(-11.0)
    return zeichnen


ENTSPERRBAR = [
    ("Ohne Feder", entsperrbar()),
    ("Federbelastet", entsperrbar(True)),
    ("Federbelastet, mit Leckölanschluss", entsperrbar(True, drain=True)),
    ("Federbelastet, mit Voröffnung", entsperrbar(True, voroeffnung=True)),
    ("Hydraulisch entsperrbar", entsperrbar(True, dreieck=True)),
    ("Pneumatisch entsperrbar", entsperrbar(True, dreieck=False)),
    ("Ohne Rahmen", entsperrbar(rahmen=False)),
]


def drosselrueck(innen=None, federbelastet=False):
    def zeichnen(z):
        z.anschluss("2", 0, 7.5, 0, 4.0)
        z.anschluss("1", 0, -7.5, 0, -4.0)
        z.poly([(-3.5, 1.0), (-3.5, 4.0), (3.5, 4.0), (3.5, 3.2 if federbelastet else 0.84)])
        z.poly([(-3.5, -1.0), (-3.5, -4.0), (3.5, -4.0), (3.5, -2.2)])
        z.dot(0, 4.0, 0.45)
        z.dot(0, -4.0, 0.45)
        kugelventil(z, 3.5, federbelastet)
        z.poly([(-7.0, -5.5), (6.5, -5.5), (6.5, 5.5), (-7.0, 5.5)], closed=True, dash=True)
        if innen:
            innen(z)
        z.maske(-8.0)
    return zeichnen


def dr(form=drossel, einstellbar=True, zusatz=None):
    def f(z):
        form(z, -3.5)
        if einstellbar:
            z.pfeil(-6.2, -2.6, -0.8, 2.6, h=0.9)
        if zusatz:
            zusatz(z)
    return f


def waage(z):
    z.rect(-5.8, -2.6, -1.2, 2.6)
    z.pfeil(-3.5, 1.2, -3.5, 2.5, h=0.7)


def temperatur(z):
    z.line(-1.0, -3.2, -1.0, -1.2)
    z.dot(-1.0, -3.2, 0.5)


def rolle_dr(z):
    z.line(-4.4, 0, -8.0, 0, dash=True)
    z.circle(-9.3, 0, 1.3)


DROSSELRUECK = [
    ("Drossel, einstellbar", drosselrueck(dr())),
    ("Drossel, fest", drosselrueck(dr(einstellbar=False))),
    ("Blende, einstellbar", drosselrueck(dr(blende))),
    ("Blende, fest", drosselrueck(dr(blende, False))),
    ("Drossel, einstellbar, Rückschlagventil federbelastet", drosselrueck(dr(), True)),
    ("Drossel, einstellbar, druckkompensiert", drosselrueck(dr(zusatz=waage))),
    ("Drossel, einstellbar, temperaturkompensiert", drosselrueck(dr(zusatz=temperatur))),
    ("Drossel, rollenbetätigt", drosselrueck(dr(einstellbar=False, zusatz=rolle_dr))),
]

BLOECKE = [
    ("Relief valve", "Druckventil, Begrenzung", BEGRENZUNG, ["P", "T"]),
    ("Pressure reducing valve", "Druckventil, Minderung", MINDERUNG, ["1", "2"]),
    ("Sequence valve", "Druckventil, Zuschaltung", ZUSCHALTUNG, ["P", "A"]),
    ("Counterbalance valve", "Druckventil, Senkbremse", SENKBREMSE, ["A", "B", "X"]),
    ("Flow control valve", "Stromventil", STROM, ["1", "2"]),
    ("Non-return valve", "Sperrventil, Rückschlag", RUECKSCHLAG, ["1", "2"]),
    ("Non-return valve pilot operated", "Sperrventil, entsperrbar", ENTSPERRBAR, ["1", "2", "X"]),
    ("One-way flow control valve", "Drosselrückschlagventil", DROSSELRUECK, ["1", "2"]),
]


def main():
    for datei, deutsch, varianten, _pins in BLOECKE:
        vb.speichern(vb.FLUID, datei, deutsch, varianten)


if __name__ == "__main__":
    main()
