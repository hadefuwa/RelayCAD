# -*- coding: utf-8 -*-
"""Aufbereitung nach ISO 1219-1 als Variantenbloecke: Filter, Druckspeicher, Kuehler, Vorwaermer und
Aufbereitungseinheit. Vom Projektstamm:

    python tools/make_conditioning_variants.py

Die Aufbereitungseinheit zeigt ihre Glieder uebereinander und braucht deshalb Anschluesse bei +-15.
"""
import variantenbau as vb

R = 3.5


def raute(z, y=0.0, r=R):
    z.poly([(0, y + r), (r, y), (0, y - r), (-r, y)], closed=True)


def behaelter(z, x, y):
    z.poly([(x - 1.2, y), (x - 1.2, y - 1.4), (x + 1.2, y - 1.4), (x + 1.2, y)])


def rueckschlag(z, x, y, feder=True):
    """Rueckschlagventil, frei von unten nach oben; belegt y-1,7 bis y+0,7 (mit Feder bis y+2,6)."""
    z.circle(x, y, 0.9)
    z.poly([(x - 1.4, y), (x, y - 1.7), (x + 1.4, y)])
    if feder:
        z.feder(x, y + 0.9, x, y + 2.6, n=2, amp=0.6)


def manometer(z, x, y, r=1.6):
    z.circle(x, y, r)
    z.pfeil(x, y, x + 0.62 * r, y + 0.62 * r, h=0.6)


# ---------------------------------------------------------------- Filter
def filter_block(innen=None, abscheider=False, ablass=None, links=-5.0):
    def zeichnen(z):
        z.anschluss("2", 0, 7.5, 0, R)
        z.anschluss("1", 0, -7.5, 0, -R)
        raute(z)
        if abscheider:
            z.line(-1.75, -1.75, 1.75, -1.75)
        else:
            z.line(-R, 0, R, 0, dash=True)
        if ablass:
            z.poly([(1.75, -1.75), (3.5, -3.5), (3.5, -5.5)])
            if ablass == "hand":
                z.line(2.5, -5.5, 4.5, -5.5)
                z.line(3.5, -5.5, 3.5, -6.5)
                z.line(2.8, -6.5, 4.2, -6.5)
            else:
                z.poly([(2.4, -5.5), (4.6, -5.5), (3.5, -7.0)], closed=True)
                z.circle(3.5, -5.9, 0.4)
        lo = innen(z) if innen else None
        z.maske((lo or links) - 1.0, ind="-F")
    return zeichnen


def anzeige_optisch(z):
    z.line(2.6, 0.9, 5.2, 0.9, dash=True)
    z.circle(6.7, 0.9, 1.5)
    z.line(5.65, -0.15, 7.75, 1.95)
    z.line(5.65, 1.95, 7.75, -0.15)


def anzeige_elektrisch(z, s=1.0):
    """Kasten mit Schliesser neben der Raute; s = -1 links."""
    z.line(2.6 * s, 0.9, 5.0 * s, 0.9, dash=True)
    z.rect(min(5.0 * s, 9.0 * s), -1.6, max(5.0 * s, 9.0 * s), 3.4)
    m = 7.0 * s
    z.line(m, -1.6, m, 0.0)
    z.line(m, 0.0, m - 1.2, 2.0)
    z.line(m, 1.8, m, 3.4)
    return -9.0 if s < 0 else None


def differenzdruck(z):
    z.poly([(0, 5.5), (6.5, 5.5), (6.5, 1.6)], dash=True)
    z.poly([(0, -5.5), (6.5, -5.5), (6.5, -1.6)], dash=True)
    manometer(z, 6.5, 0)


def umgehung(z):
    z.poly([(0, -5.5), (7.0, -5.5), (7.0, -1.7)])
    z.poly([(7.0, 2.6), (7.0, 5.5), (0, 5.5)])
    rueckschlag(z, 7.0, 0.0)
    z.dot(0, -5.5, 0.45)
    z.dot(0, 5.5, 0.45)


def umgehung_anzeige(z):
    umgehung(z)
    return anzeige_elektrisch(z, -1.0)


def magnet(z):
    z.flaeche([(-1.0, -2.2), (1.0, -2.2), (1.0, -1.4), (-1.0, -1.4)])


FILTER = [
    ("Ohne Ablass", filter_block()),
    ("Ablass von Hand", filter_block(ablass="hand")),
    ("Automatischer Ablass", filter_block(ablass="auto")),
    ("Wasserabscheider, Ablass von Hand", filter_block(abscheider=True, ablass="hand")),
    ("Wasserabscheider, automatischer Ablass", filter_block(abscheider=True, ablass="auto")),
    ("Mit Verschmutzungsanzeige", filter_block(anzeige_optisch)),
    ("Mit elektrischer Verschmutzungsanzeige", filter_block(anzeige_elektrisch)),
    ("Mit Differenzdruckanzeige", filter_block(differenzdruck)),
    ("Mit Umgehungsventil", filter_block(umgehung)),
    ("Mit Umgehungsventil und elektrischer Verschmutzungsanzeige", filter_block(umgehung_anzeige)),
    ("Mit Magnetabscheider", filter_block(magnet)),
]


# ---------------------------------------------------------------- Druckspeicher
def speicher(innen=None):
    def zeichnen(z):
        z.arc(0, 4.0, 3.0, 0, 180)
        z.arc(0, -1.5, 3.0, 180, 360)
        z.line(-3.0, -1.5, -3.0, 4.0)
        z.line(3.0, -1.5, 3.0, 4.0)
        z.anschluss("P", 0, -7.5, 0, -4.5)
        if innen:
            innen(z)
        z.maske(-6.0, ind="-C")
    return zeichnen


def gas(z, y=4.2):
    z.dreieck(0, y - 1.0, 270.0, 2.0)


def s_gas(z):
    z.line(-3.0, 1.0, 3.0, 1.0)
    gas(z)


def s_blase(z):
    z.line(0, 7.0, 0, 6.0)
    z.poly([(0, 6.0), (-2.2, 5.2), (-2.3, 2.2), (-1.3, 0.6), (0, 0.2), (1.3, 0.6), (2.3, 2.2), (2.2, 5.2)],
           closed=True)
    gas(z, 4.4)


def s_membran(z):
    z.arc(0, 4.6, 4.6, 229.3, 310.7)
    gas(z)


def s_kolben(z):
    z.line(-3.0, 0.6, 3.0, 0.6)
    z.line(-3.0, 1.6, 3.0, 1.6)
    gas(z, 4.8)


def s_feder(z):
    z.line(-3.0, 1.0, 3.0, 1.0)
    z.feder(0, 1.0, 0, 7.0, n=4, amp=1.4)


def s_gewicht(z):
    z.line(-3.0, 1.0, 3.0, 1.0)
    z.line(0, 1.0, 0, 3.0)
    z.rect(-2.0, 3.0, 2.0, 5.5)
    z.flaeche([(-2.0, 3.0), (2.0, 3.0), (2.0, 5.5), (-2.0, 5.5)])


def s_flasche(z):
    s_gas(z)
    z.poly([(0, 7.0), (0, 8.5), (7.0, 8.5), (7.0, 6.0)])
    z.arc(7.0, 4.5, 1.5, 0, 180)
    z.arc(7.0, 0.0, 1.5, 180, 360)
    z.line(5.5, 0.0, 5.5, 4.5)
    z.line(8.5, 0.0, 8.5, 4.5)
    z.dreieck(7.0, 1.6, 270.0, 1.6)


def s_absperr(z):
    s_gas(z)
    z.poly([(-0.7, -5.3), (0.7, -5.3), (-0.7, -6.7), (0.7, -6.7)], closed=True)      # Absperrventil
    z.line(0, -4.9, 3.0, -4.9)                                                        # Entlastung zum Behaelter
    z.poly([(3.0, -4.2), (3.0, -5.6), (4.4, -4.2), (4.4, -5.6)], closed=True)
    z.poly([(4.4, -4.9), (6.0, -4.9), (6.0, -6.6)])
    behaelter(z, 6.0, -5.8)
    z.dot(0, -4.9, 0.45)


SPEICHER = [
    ("Gasdruck, allgemein", speicher(s_gas)),
    ("Blasenspeicher", speicher(s_blase)),
    ("Membranspeicher", speicher(s_membran)),
    ("Kolbenspeicher", speicher(s_kolben)),
    ("Federbelasteter Speicher", speicher(s_feder)),
    ("Gewichtsbelasteter Speicher", speicher(s_gewicht)),
    ("Ohne Angabe der Belastung", speicher()),
    ("Mit nachgeschalteter Gasflasche", speicher(s_flasche)),
    ("Gasdruck, mit Absperr- und Entlastungsventil", speicher(s_absperr)),
]


# ---------------------------------------------------------------- Kuehler und Vorwaermer
def waermetauscher(innen, links=-6.0):
    def zeichnen(z):
        z.anschluss("2", 0, 7.5, 0, R)
        z.anschluss("1", 0, -7.5, 0, -R)
        raute(z)
        lo = innen(z) or links
        z.maske(lo - 1.0, ind="-E")
    return zeichnen


def hinaus(z):
    z.pfeil(-0.6, 0, -5.5, 0)
    z.pfeil(0.6, 0, 5.5, 0)


def hinein(z):
    z.pfeil(-5.5, 0, -0.6, 0)
    z.pfeil(5.5, 0, 0.6, 0)


def k_leitungen(z):
    """Kuehlmittel im Gegenstrom: oben von links nach rechts, unten zurueck."""
    z.line(-6.5, 1.0, 2.5, 1.0)
    z.pfeil(2.5, 1.0, 6.5, 1.0)
    z.line(6.5, -1.0, -2.5, -1.0)
    z.pfeil(-2.5, -1.0, -6.5, -1.0)
    return -6.5


def k_fluessig(z):
    hinaus(z)
    z.dreieck(-5.5, 0, 180.0, 1.8, True)
    z.dreieck(5.5, 0, 0.0, 1.8, True)


def k_luft(z):
    hinaus(z)
    z.dreieck(-5.5, 0, 180.0, 1.8)
    z.dreieck(5.5, 0, 0.0, 1.8)


def k_luefter(z):
    hinaus(z)
    z.circle(-9.5, 0, 2.2)
    z.text(-9.5, 0, "M", 2.0)
    z.line(-7.3, 0, -6.5, 0)
    z.poly([(-6.5, 0), (-7.0, 2.4), (-6.0, 2.4)], closed=True)
    z.poly([(-6.5, 0), (-7.0, -2.4), (-6.0, -2.4)], closed=True)
    return -11.7


KUEHLER = [
    ("Ohne Angabe des Kühlmittels", waermetauscher(hinaus)),
    ("Mit Kühlmittelleitungen", waermetauscher(k_leitungen)),
    ("Flüssigkeitsgekühlt", waermetauscher(k_fluessig)),
    ("Luftgekühlt", waermetauscher(k_luft)),
    ("Luftgekühlt, mit Gebläse", waermetauscher(k_luefter)),
]


def h_fluessig(z):
    hinein(z)
    z.dreieck(-3.5, 0, 0.0, 1.6, True)
    z.dreieck(3.5, 0, 180.0, 1.6, True)


def h_gas(z):
    hinein(z)
    z.dreieck(-3.5, 0, 0.0, 1.6)
    z.dreieck(3.5, 0, 180.0, 1.6)


def h_elektrisch(z):
    hinein(z)
    z.rect(5.5, -2.5, 7.5, 2.5)


def h_thermostat(z):
    h_elektrisch(z)
    z.line(7.5, 0, 9.0, 0, dash=True)
    z.circle(10.6, 0, 1.6)
    z.text(10.6, 0, "t°", 1.6)


HEIZER = [
    ("Ohne Angabe des Heizmittels", waermetauscher(hinein)),
    ("Flüssigkeitsbeheizt", waermetauscher(h_fluessig)),
    ("Gasbeheizt", waermetauscher(h_gas)),
    ("Elektrisch beheizt", waermetauscher(h_elektrisch)),
    ("Elektrisch beheizt, temperaturgeregelt", waermetauscher(h_thermostat)),
]


# ---------------------------------------------------------------- Aufbereitungseinheit
def einheit(filter_=True, regler=True, oeler=True, mano=False, auto=False, absperr=False):
    def zeichnen(z):
        z.pin(0, 15.0, "2")
        z.pin(0, -15.0, "1")
        belegt = []                                    # (unten, oben) der Glieder auf der Leitung
        z.poly([(-6.0, -12.5), (9.0, -12.5), (9.0, 12.5), (-6.0, 12.5)], closed=True, dash=True)
        if absperr:
            z.poly([(-0.9, -10.4), (0.9, -10.4), (-0.9, -12.0), (0.9, -12.0)], closed=True)
            belegt.append((-12.0, -10.4))
        if filter_:
            raute(z, -7.0, 2.5)
            z.line(-2.5, -7.0, 2.5, -7.0, dash=True)
            z.poly([(1.25, -8.25), (3.0, -10.0)])
            if auto:
                z.poly([(2.2, -10.0), (3.8, -10.0), (3.0, -11.2)], closed=True)
            else:
                z.line(2.2, -10.0, 3.8, -10.0)
            belegt.append((-9.5, -4.5))
        if regler:
            z.rect(-2.5, -2.5, 2.5, 2.5)
            z.pfeil(0, -2.5, 0, 2.5, h=1.0)
            z.feder(2.5, 0, 6.5, 0, n=4, amp=0.9)
            z.pfeil(3.0, -2.2, 6.4, 2.2, h=0.9)
            z.poly([(0, 3.5), (-4.0, 3.5), (-4.0, 0), (-2.5, 0)], dash=True)
            belegt.append((-2.5, 2.5))
        if oeler:
            raute(z, 7.0, 2.5)
            z.line(0, 9.5, 0, 7.0)
            belegt.append((4.5, 9.5))
        if mano:
            z.line(0, 3.5, 3.8, 3.5)
            manometer(z, 5.2, 4.0, 1.5)
            z.dot(0, 3.5, 0.45)
        y = -15.0
        for unten, oben in belegt:
            z.line(0, y, 0, unten)
            y = oben
        z.line(0, y, 0, 15.0)
        z.maske(-7.0)
    return zeichnen


def vereinfacht(oeler=True, mano=False):
    def zeichnen(z):
        z.anschluss("2", 0, 15.0, 0, 5.0)
        z.anschluss("1", 0, -15.0, 0, -5.0)
        z.rect(-5.0, -5.0, 5.0, 5.0)
        raute(z, 0, 3.0)
        z.line(-3.0, 0, 3.0, 0, dash=True)
        if oeler:
            z.line(0, 3.0, 0, 0.8)
        if mano:
            z.line(5.0, 0, 5.8, 0)
            manometer(z, 7.4, 0)
        z.maske(-6.0)
    return zeichnen


EINHEIT = [
    ("Filter, Druckregler, Öler", einheit()),
    ("Filter, Druckregler, Öler, Manometer", einheit(mano=True)),
    ("Filter, Druckregler", einheit(oeler=False)),
    ("Filter, Druckregler, Manometer", einheit(oeler=False, mano=True)),
    ("Filter mit automatischem Ablass, Druckregler, Öler, Manometer", einheit(mano=True, auto=True)),
    ("Absperrventil, Filter, Druckregler, Öler, Manometer", einheit(mano=True, absperr=True)),
    ("Vereinfachte Darstellung", vereinfacht()),
    ("Vereinfachte Darstellung, mit Manometer", vereinfacht(mano=True)),
    ("Vereinfachte Darstellung, ohne Öler", vereinfacht(oeler=False)),
]

BLOECKE = [
    ("Fluid filter", "Filter, Aufbereitung", FILTER, ["1", "2"]),
    ("Accumulator", "Druckspeicher", SPEICHER, ["P"]),
    ("Fluid cooler", "Fluidkühler", KUEHLER, ["1", "2"]),
    ("Fluid heater", "Fluidvorwärmer", HEIZER, ["1", "2"]),
    ("Air preparation unit", "Aufbereitungseinheit", EINHEIT, ["1", "2"]),
]


def main():
    for datei, deutsch, varianten, _pins in BLOECKE:
        vb.speichern(vb.FLUID, datei, deutsch, varianten)


if __name__ == "__main__":
    main()
