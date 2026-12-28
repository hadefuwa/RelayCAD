# -*- coding: utf-8 -*-
"""Wegeventile nach ISO 1219-1 als Variantenbloecke: 2/2, 3/2 (je in Ruhe gesperrt / offen), 4/2, 5/2,
4/3 und 5/3. Vom Projektstamm:

    python tools/make_valve_variants.py

Aufbau wie in make_symbols_g.py: eine Reihe von 10 x 5 mm grossen Stellungsfeldern, die Anschluesse sitzen
am Feld der Ruhestellung (x = 0 .. 10). Die Betaetigungen haben keinen eigenen Steueranschluss, damit alle
Varianten eines Blocks dieselben Anschluesse behalten.
"""
import variantenbau as vb

H = 2.5                                    # halbe Feldhoehe


# ---------------------------------------------------------------- Betaetigungen
# Jede zeichnet ab der Ventilkante x0 nach aussen (s = -1 links, +1 rechts) und liefert ihre Breite.
# u ist der Abstand von der Kante.
class Seite:
    def __init__(self, z, x0, s):
        self.z, self.x0, self.s = z, x0, s

    def x(self, u):
        return self.x0 + self.s * u

    def linie(self, u1, v1, u2, v2, strich=False):
        self.z.line(self.x(u1), v1, self.x(u2), v2, dash=strich)

    def zug(self, punkte, geschlossen=False):
        self.z.poly([(self.x(u), v) for u, v in punkte], closed=geschlossen)

    def kasten(self, u1, u2, v=H):
        self.zug([(u1, -v), (u2, -v), (u2, v), (u1, v)], True)

    def kreis(self, u, v, r):
        self.z.circle(self.x(u), v, r)

    def dreieck(self, u_spitze, v, gefuellt=False, groesse=1.8):
        """Zeigt zum Ventil."""
        self.z.dreieck(self.x(u_spitze), v, 0.0 if self.s < 0 else 180.0, groesse, gefuellt)


def feder(a):
    a.z.feder(a.x(0), 0, a.x(5), 0, n=4, amp=1.2)
    return 5.0


def magnet(a):
    a.kasten(0, 4)
    a.linie(0, -H, 4, H)
    return 4.0


def magnet_vorgesteuert(a):
    a.kasten(0, 3.5)
    a.dreieck(0.6, 0, groesse=2.2)
    a.kasten(3.5, 7.5)
    a.linie(3.5, -H, 7.5, H)
    return 7.5


def _muskel(a, u=0.0):
    a.linie(u, 0, u + 2, 0)
    a.linie(u + 2, -2, u + 2, 2)


def handbetaetigt(a):
    _muskel(a)
    a.linie(2, 2, 3.5, 2)
    a.linie(2, -2, 3.5, -2)
    return 3.5


def magnet_hand(a):
    a.kasten(0, 4)
    a.linie(0, -H, 4, H)
    _muskel(a, 4)
    return 6.0


def druckluft(a, gefuellt=False):
    a.dreieck(0, 0, gefuellt, groesse=2.4)
    a.linie(2.4, 0, 5.5, 0, strich=True)
    return 5.5


def hydraulisch(a):
    return druckluft(a, True)


def drucktaster(a):
    a.linie(0, 0, 2.5, 0)
    a.linie(2.5, -1.8, 2.5, 1.8)
    a.z.arc(a.x(2.5), 0, 1.8, 90 if a.s < 0 else 270, 270 if a.s < 0 else 90)
    return 4.3


def pilztaster(a):
    a.linie(0, 0, 3, 0)
    a.linie(3, -2.8, 3, 2.8)
    a.z.arc(a.x(3), 0, 2.8, 90 if a.s < 0 else 270, 270 if a.s < 0 else 90)
    return 5.8


def hebel(a):
    a.linie(0, 0, 1.5, 0)
    a.linie(1.5, 0, 3.8, 3.4)
    a.kreis(4.3, 4.1, 0.9)
    return 5.2


def _raste(a, breite):
    """Rastung unter der Betaetigung: Stange mit zwei Kerben."""
    a.linie(0, -1.5, 0.8, -1.5)
    a.linie(0.8, -1.5, 0.8, -3.6)
    a.zug([(0.8, -3.6), (1.4, -3.6), (2.0, -4.5), (2.6, -3.6), (3.2, -4.5), (3.8, -3.6), (breite, -3.6)])


def hebel_rastend(a):
    b = hebel(a)
    _raste(a, b)
    return b


def pedal(a):
    a.linie(0, 0, 2, 0)
    a.zug([(2, 0), (4, -2.2), (6.5, -0.6)])
    return 6.5


def rollenhebel(a):
    a.linie(0, 0, 1.6, 0)
    a.kreis(2.9, 0, 1.3)
    return 4.2


def leerruecklauf(a):
    a.linie(0, 0, 2, 0)
    a.linie(2, -1, 2, 1)
    a.linie(2, 0, 3.6, 2.2)
    a.kreis(4.3, 3.1, 1.1)
    return 5.4


def stoessel(a):
    a.zug([(0, 0.9), (2.5, 0.9), (2.5, -0.9), (0, -0.9)])
    a.z.arc(a.x(2.5), 0, 0.9, 90 if a.s < 0 else 270, 270 if a.s < 0 else 90)
    return 3.4


def druckluft_federzentriert(a):
    return _zentriert(a, druckluft)


def hydraulisch_federzentriert(a):
    return _zentriert(a, hydraulisch)


def _zentriert(a, betaetigung):
    """Zentrierfeder an der Kante, dahinter die Betaetigung."""
    feder(a)
    return 5.0 + betaetigung(Seite(a.z, a.x(5.0), a.s))


def magnet_zentriert(a):
    return _zentriert(a, magnet)


def vorgesteuert_zentriert(a):
    return _zentriert(a, magnet_vorgesteuert)


def hebel_zentriert(a):
    b = _zentriert(a, hebel)
    return b


# ---------------------------------------------------------------- Stellungsfelder
def durchfluss(xa, sa, xb, sb):
    """Pfeil von (xa, Rand sa) nach (xb, Rand sb); sa/sb = +1 oben, -1 unten."""
    return lambda z, x0: z.pfeil(x0 + xa, H * sa, x0 + xb, H * sb)


def gesperrt(x, s):
    def f(z, x0):
        z.line(x0 + x, H * s, x0 + x, 1.2 * s)
        z.line(x0 + x - 1.0, 1.2 * s, x0 + x + 1.0, 1.2 * s)
    return f


def strecke(*punkte, **kw):
    """Verbindung ohne Pfeil (Mittelstellungen)."""
    def f(z, x0):
        z.poly([(x0 + x, y) for x, y in punkte])
    return f


def knoten(x, y):
    return lambda z, x0: z.dot(x0 + x, y, 0.45)


def ventil(felder, ruhe, anschluesse, links, rechts):
    """felder: je Stellung eine Liste von Teilen; Feld `ruhe` liegt bei x = 0 .. 10."""
    def zeichnen(z):
        xs = []
        for i, teile in enumerate(felder):
            x0 = (i - ruhe) * 10.0
            z.rect(x0, -H, x0 + 10.0, H)
            xs += [x0, x0 + 10.0]
            for t in teile:
                t(z, x0)
        for name, x, s in anschluesse:
            z.anschluss(name, x, 7.5 * s, x, H * s)
        lo, hi = min(xs), max(xs)
        breite = links(Seite(z, lo, -1))
        rechts(Seite(z, hi, 1))
        z.maske(lo - breite - 1.0)
    return zeichnen


# Zweistellungsventile: (Name, links, rechts)
ZWEI = [
    ("Magnet, Federrückstellung", magnet, feder),
    ("Magnet mit Handhilfsbetätigung, Federrückstellung", magnet_hand, feder),
    ("Magnet vorgesteuert, Federrückstellung", magnet_vorgesteuert, feder),
    ("Magnet, beidseitig", magnet, magnet),
    ("Magnet vorgesteuert, beidseitig", magnet_vorgesteuert, magnet_vorgesteuert),
    ("Druckluft, Federrückstellung", druckluft, feder),
    ("Druckluft, beidseitig", druckluft, druckluft),
    ("Hydraulisch, Federrückstellung", hydraulisch, feder),
    ("Handbetätigt, Federrückstellung", handbetaetigt, feder),
    ("Drucktaster, Federrückstellung", drucktaster, feder),
    ("Pilztaster, Federrückstellung", pilztaster, feder),
    ("Hebel, Federrückstellung", hebel, feder),
    ("Hebel, rastend", hebel_rastend, lambda a: 0.0),
    ("Pedal, Federrückstellung", pedal, feder),
    ("Rollenhebel, Federrückstellung", rollenhebel, feder),
    ("Rollenhebel mit Leerrücklauf, Federrückstellung", leerruecklauf, feder),
    ("Stößel, Federrückstellung", stoessel, feder),
]

P2 = [("P", 5, 1), ("A", 5, -1)]                       # wie die vorhandenen 2/2-Symbole
AUF2 = [durchfluss(5, 1, 5, -1)]
ZU2 = [gesperrt(5, 1), gesperrt(5, -1)]
P3 = [("A", 5, 1), ("P", 2.5, -1), ("R", 7.5, -1)]
AUF3 = [durchfluss(2.5, -1, 5, 1), gesperrt(7.5, -1)]
ZU3 = [gesperrt(2.5, -1), durchfluss(5, 1, 7.5, -1)]
P4 = [("A", 2.5, 1), ("B", 7.5, 1), ("P", 2.5, -1), ("R", 7.5, -1)]
PARALLEL = [durchfluss(2.5, -1, 2.5, 1), durchfluss(7.5, 1, 7.5, -1)]
KREUZ = [durchfluss(2.5, -1, 7.5, 1), durchfluss(2.5, 1, 7.5, -1)]
P5 = [("A", 2.5, 1), ("B", 7.5, 1), ("R", 2.5, -1), ("P", 5, -1), ("S", 7.5, -1)]
F5_A = [durchfluss(5, -1, 2.5, 1), durchfluss(7.5, 1, 7.5, -1)]        # P -> A, B -> S
F5_B = [durchfluss(5, -1, 7.5, 1), durchfluss(2.5, 1, 2.5, -1)]        # P -> B, A -> R

# Mittelstellungen 4/3
MITTE4 = [
    ("Mitte gesperrt", [gesperrt(2.5, 1), gesperrt(7.5, 1), gesperrt(2.5, -1), gesperrt(7.5, -1)]),
    ("Mitte offen (Umlauf)", [strecke((2.5, H), (2.5, -H)), strecke((7.5, H), (7.5, -H)),
                              strecke((2.5, 0), (7.5, 0)), knoten(2.5, 0), knoten(7.5, 0)]),
    ("Schwimmstellung", [gesperrt(2.5, -1), strecke((2.5, H), (2.5, 0), (7.5, 0), (7.5, -H)),
                         strecke((7.5, H), (7.5, 0)), knoten(7.5, 0)]),
    ("Pumpenumlauf (P nach R)", [gesperrt(2.5, 1), gesperrt(7.5, 1),
                                 strecke((2.5, -H), (2.5, -0.6), (7.5, -0.6), (7.5, -H))]),
    ("Differentialschaltung (P nach A und B)", [gesperrt(7.5, -1), strecke((2.5, -H), (2.5, H)),
                                                strecke((2.5, 0), (7.5, 0), (7.5, H)), knoten(2.5, 0)]),
]
MITTE5 = [
    ("Mitte gesperrt", [gesperrt(2.5, 1), gesperrt(7.5, 1), gesperrt(2.5, -1), gesperrt(5, -1),
                        gesperrt(7.5, -1)]),
    ("Mitte entlüftet", [gesperrt(5, -1), strecke((2.5, H), (2.5, -H)), strecke((7.5, H), (7.5, -H))]),
    ("Mitte belüftet", [gesperrt(2.5, -1), gesperrt(7.5, -1), strecke((5, -H), (5, -0.4)),
                        strecke((2.5, H), (5, -0.4), (7.5, H)), knoten(5, -0.4)]),
]
BETAETIGUNG4 = [
    ("Magnet", magnet_zentriert, magnet_zentriert),
    ("Hebel", hebel_zentriert, feder),
    ("hydraulisch", hydraulisch_federzentriert, hydraulisch_federzentriert),
]
BETAETIGUNG5 = [
    ("Magnet", magnet_zentriert, magnet_zentriert),
    ("Magnet vorgesteuert", vorgesteuert_zentriert, vorgesteuert_zentriert),
    ("Druckluft", druckluft_federzentriert, druckluft_federzentriert),
    ("Hebel", hebel_zentriert, feder),
    ("Hebel rastend", lambda a: hebel_rastend(a), lambda a: 0.0),
]


def zwei(schalt, ruhe, anschluesse):
    return [(n, ventil([schalt, ruhe], 1, anschluesse, li, re)) for n, li, re in ZWEI]


def drei(mitten, betaetigungen, links, rechts, anschluesse):
    return [("%s, %s" % (m, b), ventil([links, mitte, rechts], 1, anschluesse, li, re))
            for m, mitte in mitten for b, li, re in betaetigungen]


# (Dateiname, deutscher Blockname, Varianten, Anschluesse)
BLOECKE = [
    ("Directional valve 2_2 normally closed", "Wegeventil 2/2, Grundstellung gesperrt",
     zwei(AUF2, ZU2, P2), ["P", "A"]),
    ("Directional valve 2_2 normally open", "Wegeventil 2/2, Grundstellung offen",
     zwei(ZU2, AUF2, P2), ["P", "A"]),
    ("Directional valve 3_2 normally closed", "Wegeventil 3/2, Grundstellung gesperrt",
     zwei(AUF3, ZU3, P3), ["A", "P", "R"]),
    ("Directional valve 3_2 normally open", "Wegeventil 3/2, Grundstellung offen",
     zwei(ZU3, AUF3, P3), ["A", "P", "R"]),
    ("Directional valve 4_2", "Wegeventil 4/2", zwei(PARALLEL, KREUZ, P4), ["A", "B", "P", "R"]),
    ("Directional valve 5_2", "Wegeventil 5/2", zwei(F5_A, F5_B, P5), ["A", "B", "R", "P", "S"]),
    ("Directional valve 4_3", "Wegeventil 4/3",
     drei(MITTE4, BETAETIGUNG4, PARALLEL, KREUZ, P4), ["A", "B", "P", "R"]),
    ("Directional valve 5_3", "Wegeventil 5/3",
     drei(MITTE5, BETAETIGUNG5, F5_A, F5_B, P5), ["A", "B", "R", "P", "S"]),
]


def main():
    for datei, deutsch, varianten, _pins in BLOECKE:
        vb.speichern(vb.FLUID, datei, deutsch, varianten)


if __name__ == "__main__":
    main()
