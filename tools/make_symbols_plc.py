# -*- coding: utf-8 -*-
"""Generator for the PLC-controls symbol pack (symbols/13 .. 15 and symbols/Panel layout).

Adds symbols for 24 V control panels: drives and starters, motor protection and safety relays,
sensors and field devices, and DIN-rail footprints for panel layout drawings. Unlike
make_symbols.py this script NEVER deletes anything: it only writes its own files, so it is safe to
run in a repository whose library has been edited by hand.

    PYTHONPATH=. python tools/make_symbols_plc.py

Conventions as in the rest of the library: vertical orientation, 5 mm pin pitch, line weight
0.35 mm, text height 2 mm, one electrical mask per device (main device, or auxiliary device for
contacts and control-terminal blocks that belong to a main device with the same IND). Each file is
named in English; the name stored inside is German, like the rest of the library (the interface
shows the English file name unless the interface language is German).

Panel-layout footprints are plain 2D blocks without pins (like the floor-plan symbols): a rectangle
in real millimetres, a kind label and the attribute DEV for the designation. Their sizes are
typical, generic values: scale or edit them to match the part you use.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools import make_symbols as MS                                   # noqa: E402
from relaycad.model.core import (AttributDefinition, Verbindungspunkt,  # noqa: E402
                                 BlockDefinition, vp_tags_eindeutig)
from relaycad.model.blocks import block_speichern, vorschlag_dateiname  # noqa: E402

OUT = MS.OUT
ANTRIEBE = "13 Drives and starters"
RELAIS = "14 Relays and monitoring"
SENSOREN = "15 Sensors and field devices"
SCHRANK = os.path.join("Panel layout", "01 DIN rail devices")

SYMS = []


class S(MS.Sym):
    def pinr(self, x, y, name, richtung, rot=False):
        """Pin with an explicit wire direction (90 up, 270 down, 0 right, 180 left). rot=True
        writes the label along the wire (vertical), for rows of pins too close for horizontal text."""
        if rot and richtung in (90, 270):
            self.pin(x, y, name, winkel=float(richtung), text_dx=-1.8)
        else:
            self.pin(x, y, name)
        [v for v in self.el if isinstance(v, Verbindungspunkt)][-1].richtungen = [richtung]

    def kopf(self, kind, x=-5.0):
        """Actuator to the left of the first pole, joined by a dashed line."""
        self.line(-1.25, 0, x + 1.2, 0, dash=True)
        if kind == "roller":
            self.circle(x, 0, 1.2)
        elif kind == "pressure":
            self.rect(x - 2.0, -1.6, x + 2.0, 1.6)
            self.text(x, 0.0, "p", 2.0)
        elif kind == "rotary":
            self.line(x, -1.5, x, 1.5)
            self.line(x, 1.5, x - 1.5, 1.5)
            self.line(x, -1.5, x - 1.5, -1.5)

    def maske(self, x, y, rolle="haupt"):
        self.mask(x, y, rolle)


def neu(name, kategorie, de):
    s = S(name, kategorie, de)
    SYMS.append(s)
    return s


def box(s, x1, x2, y=6.0, text=None, th=3.0, tx=None, ty=0.0):
    s.rect(x1, -y, x2, y)
    if text:
        s.text((x1 + x2) / 2.0 if tx is None else tx, ty, text, th)


def top_pins(s, xs, names, y=6.0, ya=7.5, rot=False):
    for x, n in zip(xs, names):
        s.line(x, y, x, ya)
        s.pinr(x, ya, n, 90, rot)


def bottom_pins(s, xs, names, y=6.0, ya=7.5, rot=False):
    for x, n in zip(xs, names):
        s.line(x, -y, x, -ya)
        s.pinr(x, -ya, n, 270, rot)


def spread(n, pitch=5.0, mitte=0.0):
    return [mitte + (i - (n - 1) / 2.0) * pitch for i in range(n)]


# ===============================================================
# 13 Drives and starters
# ===============================================================
s = neu("VFD power", ANTRIEBE, "Frequenzumrichter Leistungsteil")
box(s, -7.5, 12.5, text="VFD", tx=2.5)
top_pins(s, (-5, 0, 5), ("L1", "L2", "L3"), rot=True)
bottom_pins(s, (-5, 0, 5, 10), ("U", "V", "W", "PE"), rot=True)
s.text(0.0, -3.8, "3~  ->  3~", 1.8)
s.maske(-8.5, -6.0)

s = neu("VFD control terminals", ANTRIEBE, "Frequenzumrichter Steuerklemmen")
box(s, -12.5, 12.5, text="VFD control")
top_pins(s, spread(5), ("24V", "DI1", "DI2", "DI3", "DCOM"), rot=True)
bottom_pins(s, spread(5), ("AI1", "AGND", "AO1", "RO1", "RO2"), rot=True)
s.maske(-13.5, -6.0, "hilfs")

s = neu("Soft starter power", ANTRIEBE, "Sanftstarter Leistungsteil")
box(s, -7.5, 7.5, text="SS")
top_pins(s, (-5, 0, 5), ("L1", "L2", "L3"), rot=True)
bottom_pins(s, (-5, 0, 5), ("T1", "T2", "T3"), rot=True)
s.text(0.0, -3.8, "soft start", 1.8)
s.maske(-8.5, -6.0)

s = neu("Soft starter control terminals", ANTRIEBE, "Sanftstarter Steuerklemmen")
box(s, -12.5, 12.5, text="SS control")
top_pins(s, spread(5), ("A1", "START", "STOP", "COM", "RESET"), rot=True)
bottom_pins(s, spread(5), ("A2", "13", "14", "95", "96"), rot=True)
s.maske(-13.5, -6.0, "hilfs")

s = neu("Overload relay 3-pole", ANTRIEBE, "Überlastrelais 3-polig")
for i in range(3):
    x = 5.0 * i
    s.line(x, 7.5, x, 3.0)
    s.rect(x - 1.5, 3.0, x + 1.5, -3.0)
    s.line(x, -3.0, x, -7.5)
    s.pinr(x, 7.5, str(2 * i + 1), 90)
    s.pinr(x, -7.5, str(2 * i + 2), 270)
s.line(-1.25, 0, -5.0, 0, dash=True)
s.line(-5.0, -2.0, -5.0, 2.0)
s.line(-5.0, 2.0, -3.0, 2.0)
s.maske(-8.0, -5.0)

s = neu("Overload relay contact NC", ANTRIEBE, "Überlastrelais Öffner")
MS.poles(s, 1, ["95", "96"], nc=True)
s.line(-1.25, 0, -4.0, 0, dash=True)
s.line(-4.0, -1.5, -4.0, 1.5)
s.maske(-5.0, -5.0, "hilfs")

s = neu("Overload relay contact NO", ANTRIEBE, "Überlastrelais Schließer")
MS.poles(s, 1, ["97", "98"])
s.line(-1.25, 0, -4.0, 0, dash=True)
s.line(-4.0, -1.5, -4.0, 1.5)
s.maske(-5.0, -5.0, "hilfs")

# ===============================================================
# 14 Relays and monitoring
# ===============================================================
s = neu("Thermistor relay (PTC)", RELAIS, "Thermistor-Motorschutzrelais")
box(s, -7.5, 7.5, text="PTC")
top_pins(s, (-5, 5), ("A1", "T1"))
bottom_pins(s, (-5, 5), ("A2", "T2"))
s.maske(-8.5, -6.0)

s = neu("Thermistor relay contact", RELAIS, "Thermistor-Motorschutzrelais Wechsler")
s.line(0, -7.5, 0, -2.5)
s.line(0, 7.5, 0, 2.5)
s.line(5, 7.5, 5, 2.5)
s.line(0, -2.5, 2.0, 3.5)
s.line(0, 2.5, 3.0, 2.5)
s.pinr(0, -7.5, "95", 270); s.pinr(0, 7.5, "96", 90); s.pinr(5, 7.5, "98", 90)
s.line(-1.25, 0, -4.0, 0, dash=True)
s.line(-4.0, -1.5, -4.0, 1.5)
s.maske(-5.0, -5.0, "hilfs")

s = neu("Safety relay 2-channel", RELAIS, "Sicherheitsrelais 2-kanalig")
box(s, -17.5, 17.5, text="SAFETY 2ch")
top_pins(s, spread(7), ("A1", "S11", "S12", "S21", "S22", "S33", "S34"), rot=True)
bottom_pins(s, (-15.0,), ("A2",))
s.maske(-18.5, -6.0)

s = neu("Safety relay contact NO", RELAIS, "Sicherheitsrelais Freigabekontakt")
MS.poles(s, 1, ["13", "14"])
s.line(-1.25, 0, -4.0, 0, dash=True)
s.line(-4.0, -1.5, -4.0, 1.5)
s.line(-4.0, 1.5, -5.5, 1.5)
s.line(-4.0, -1.5, -5.5, -1.5)
s.maske(-6.5, -5.0, "hilfs")

# ===============================================================
# 15 Sensors and field devices
# ===============================================================
def sensor3(name, de, symbol, typ):
    s = neu(name, SENSOREN, de)
    box(s, -7.5, 7.5, y=5.0)
    top_pins(s, (-5, 0, 5), ("BN", "BK", "BU"), y=5.0, rot=True)
    symbol(s)
    s.text(0.0, -2.8, typ, 1.8)
    s.maske(-8.5, -5.0)
    return s


def induktiv(s):
    s.poly([(0, 3.8), (2.2, 1.6), (0, -0.6), (-2.2, 1.6)], closed=True)


def optisch(s):
    s.circle(-1.5, 1.6, 1.4)
    s.line(0.3, 2.6, 3.0, 3.6)
    s.line(0.3, 1.6, 3.0, 1.6)
    s.line(0.3, 0.6, 3.0, -0.4)


sensor3("Proximity sensor PNP", "Näherungsschalter PNP", induktiv, "PNP")
sensor3("Proximity sensor NPN", "Näherungsschalter NPN", induktiv, "NPN")
sensor3("Photoelectric sensor PNP", "Optischer Sensor PNP", optisch, "PNP")

s = neu("PTC thermistor", SENSOREN, "PTC-Kaltleiter")
s.line(0, 7.5, 0, 4.0)
s.rect(-1.5, 4.0, 1.5, -4.0)
s.line(0, -4.0, 0, -7.5)
s.line(-3.0, -4.5, 3.0, 4.5)
s.text(4.5, 0.0, "PTC", 2.0, "mitte_links")
s.pinr(0, 7.5, "T1", 90); s.pinr(0, -7.5, "T2", 270)
s.maske(-4.0, -5.0)

s = neu("Limit switch NO", SENSOREN, "Positionsschalter Schließer")
MS.poles(s, 1, ["13", "14"])
s.kopf("roller")
s.maske(-8.0, -5.0)

s = neu("Limit switch NC", SENSOREN, "Positionsschalter Öffner")
MS.poles(s, 1, ["11", "12"], nc=True)
s.kopf("roller")
s.maske(-8.0, -5.0)

s = neu("Pressure switch NO", SENSOREN, "Druckschalter Schließer")
MS.poles(s, 1, ["13", "14"])
s.kopf("pressure", -7.0)
s.maske(-11.0, -5.0)

s = neu("Pressure switch NC", SENSOREN, "Druckschalter Öffner")
MS.poles(s, 1, ["11", "12"], nc=True)
s.kopf("pressure", -7.0)
s.maske(-11.0, -5.0)

s = neu("Selector switch 3-position", SENSOREN, "Wahlschalter Hand-0-Auto")
MS.poles(s, 2, ["13", "14", "23", "24"])
s.kopf("rotary")
s.text(0.0, 11.5, "H", 2.0)
s.text(5.0, 11.5, "A", 2.0)
s.maske(-9.0, -5.0)

s = neu("Transmitter 2-wire 4-20 mA", SENSOREN, "Messumformer 2-Leiter 4-20 mA")
s.line(0, 7.5, 0, 4.0)
s.rect(-6.0, 4.0, 6.0, -4.0)
s.line(0, -4.0, 0, -7.5)
s.text(0.0, 0.0, "4-20 mA", 2.0)
s.pinr(0, 7.5, "+", 90); s.pinr(0, -7.5, "-", 270)
s.maske(-7.0, -4.0)

s = neu("Transmitter 3-wire", SENSOREN, "Messumformer 3-Leiter")
box(s, -7.5, 7.5, y=5.0, text="TX", th=2.5)
top_pins(s, (-5, 5), ("L+", "OUT"), y=5.0)
bottom_pins(s, (-5,), ("M",), y=5.0)
s.text(2.0, -2.6, "0-10 V", 1.6)
s.maske(-8.5, -5.0)


# ===============================================================
# Panel layout footprints (front view, real millimetres, origin = centre of the device)
# ===============================================================
class Fuss(MS.Sym):
    def feld(self, tag, wert, x, y, sichtbar=True, h=2.5, prompt=None):
        self.el.append(AttributDefinition(x, y, None, h, 0.0, "Arial", "mitte_zentriert", tag=tag,
                                          prompt=prompt or tag, wert=wert, sichtbar=sichtbar,
                                          staerke=None, **MS.STYLE))


def fuss(name, de, b, h, art, dev="-F"):
    s = Fuss(name, SCHRANK, de)
    SYMS.append(s)
    s.rect(-b / 2.0, -h / 2.0, b / 2.0, h / 2.0)
    s.text(0.0, 0.0, art, 3.0 if b >= 30 else 2.5)
    s.feld("DEV", dev, 0.0, h / 2.0 - 7.0, True, 3.5, "Designation")
    s.feld("TYP", "", 0.0, 0.0, False, 2.0, "Type")
    s.feld("MAN", "", 0.0, 0.0, False, 2.0, "Manufacturer")
    return s


s = Fuss("DIN rail 500 mm", SCHRANK, "Hutschiene 35 mm (500 mm)")
SYMS.append(s)
s.rect(-250.0, -17.5, 250.0, 17.5)
s.line(-250.0, 0.0, 250.0, 0.0, dash=True)
s.feld("DEV", "", 0.0, 22.0, True, 2.5, "Label")

fuss("Panel MCB 1-pole", "Schaltschrank LS 1-polig", 17.5, 90.0, "1P", "-F")
fuss("Panel MCB 2-pole", "Schaltschrank LS 2-polig", 35.0, 90.0, "MCB 2P", "-F")
fuss("Panel MCB 3-pole", "Schaltschrank LS 3-polig", 52.5, 90.0, "MCB 3P", "-F")
fuss("Panel motor protection switch", "Schaltschrank Motorschutzschalter", 45.0, 90.0, "MPCB", "-Q")
fuss("Panel contactor 3-pole", "Schaltschrank Schütz 3-polig", 45.0, 85.0, "K 3P", "-K")
fuss("Panel interface relay", "Schaltschrank Koppelrelais", 15.5, 80.0, "R", "-K")
fuss("Panel power supply 24 V", "Schaltschrank Netzteil 24 V", 60.0, 125.0, "24 V DC", "-G")
fuss("Panel PLC module", "Schaltschrank SPS-Baugruppe", 45.0, 100.0, "PLC", "-A")
fuss("Panel terminal block", "Schaltschrank Reihenklemme", 6.2, 42.0, "X", "-X")
fuss("Panel VFD", "Schaltschrank Frequenzumrichter", 90.0, 190.0, "VFD", "-T")


# ===============================================================
def speichern(s):
    vp_tags_eindeutig(s.el)
    d = BlockDefinition(s.de, (0.0, 0.0), s.el)
    ordner = os.path.join(OUT, s.category)
    os.makedirs(ordner, exist_ok=True)
    block_speichern(os.path.join(ordner, vorschlag_dateiname(s.name)), d)
    return d


def main():
    vorhanden = set()
    for wurzel, _d, dateien in os.walk(OUT):
        for f in dateien:
            if f.endswith(".relayblock"):
                import json
                try:
                    vorhanden.add(json.load(open(os.path.join(wurzel, f), encoding="utf-8"))["block"]["name"])
                except (OSError, ValueError, KeyError):
                    pass
    namen = set()
    for s in SYMS:
        assert s.de not in namen, "duplicate name inside the pack: " + s.de
        namen.add(s.de)
        pfad = os.path.join(OUT, s.category, vorschlag_dateiname(s.name))
        if not os.path.exists(pfad):               # a name taken by ANOTHER file would clash
            assert s.de not in vorhanden, "name already used in the library: " + s.de
        speichern(s)
    print(len(SYMS), "symbols written to", OUT)


if __name__ == "__main__":
    main()
