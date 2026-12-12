# -*- coding: utf-8 -*-
"""Phase A symbols (A1 contacts and switches, A2 protection, A3 coils and relays), drawn by hand.

Unlike make_symbols.py this script is ADDITIVE: it never deletes a folder and never overwrites an
existing file (a symbol whose file already exists is skipped and reported). Run from the project root:

    python tools/make_symbols_a.py

Every symbol written is listed in tools/drawn_symbols.json, which tests/test_imported_symbols.py
reads next to tools/imported_symbols.json, so each one is placed in a circuit, wired and net-traced.
Conventions are those of make_symbols.py: vertical, 5 mm pole pitch, pins at +-7.5 mm on the
2.5 mm grid, block name in German, file name in English.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import make_symbols as ms                      # noqa: E402  (only its Sym class and helpers are used)
from make_symbols import contact_pole, gang, head, fuse_pole, two_pin   # noqa: E402
from relaycad.model.core import ElektroMaske    # noqa: E402
from relaycad.model.blocks import block_speichern, vorschlag_dateiname  # noqa: E402
from relaycad.model.core import BlockDefinition, vp_tags_eindeutig      # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "symbols")
REGISTER = os.path.join(HERE, "drawn_symbols.json")

C02, C03, C04 = "02 Contacts and switches", "03 Protection", "04 Coils and actuators"
C14, C15 = "14 Relays and monitoring", "15 Sensors and field devices"

NEW = []


class S(ms.Sym):
    """ms.Sym with a mask whose IND carries the device letter (-K, -S, -Q ...)."""

    def mask(self, x, y, rolle="haupt", ind="-K"):
        self.el.append(ElektroMaske(x, y, {"IND": ind, "MAN": "MAN", "TYP": "TYP", "PER": "PER"},
                                    rolle=rolle, staerke=None, **ms.STYLE))


def sym(name, category, de):
    s = S(name, category, de)
    s.de = de
    NEW.append(s)
    return s


def cross(s, x):
    s.line(x - 1.0, 4.5, x + 1.0, 6.5)
    s.line(x - 1.0, 6.5, x + 1.0, 4.5)


def save(s):
    path = os.path.join(OUT, s.category, vorschlag_dateiname(s.name))
    if os.path.exists(path):
        print("skip (exists):", os.path.relpath(path, OUT))
        return None
    vp_tags_eindeutig(s.el)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    block_speichern(path, BlockDefinition(s.de, (0.0, 0.0), s.el))
    return "%s/%s" % (s.category, os.path.basename(path))


# ===============================================================
# A1 Contacts and switches
# ===============================================================
# 2-pole changeover: two changeover poles side by side, gang line between them.
s = sym("Changeover contact 2-pole", C02, "Wechsler 2-polig")
for i in range(2):
    x = 5.0 * i * 2.0                         # pole pitch 10 mm: each pole is 5 mm wide
    s.line(x, -7.5, x, -2.5); s.line(x, 7.5, x, 2.5); s.line(x + 5, 7.5, x + 5, 2.5)
    s.line(x, -2.5, x + 2.0, 3.5); s.line(x, 2.5, x + 3.0, 2.5)
    s.pin(x, -7.5, str(11 + 10 * i)); s.pin(x, 7.5, str(12 + 10 * i)); s.pin(x + 5, 7.5, str(14 + 10 * i))
s.line(-1.25, 0, 8.75, 0, dash=True)
s.mask(-4.0, -5.0, "hilfs", "-K")

# load-break switch: switch with the disconnector bar on the blade
s = sym("Load-break switch 1-pole", C02, "Lastschalter 1-polig")
contact_pole(s, 0, "1", "2")
s.line(-1.5, -1.0, 1.5, -1.0)                # bar across the blade marks "switch-disconnector"
head(s, 0, "hand"); s.mask(-8.0, -5.0, "haupt", "-Q")

s = sym("Load-break switch 3-pole", C02, "Lastschalter 3-polig")
for i in range(3):
    contact_pole(s, 5.0 * i, str(2 * i + 1), str(2 * i + 2))
    s.line(5.0 * i - 1.5, -1.0, 5.0 * i + 1.5, -1.0)
gang(s, 0, 10); head(s, 0, "hand"); s.mask(-8.0, -5.0, "haupt", "-Q")

# key switch: switch with a key symbol (a circle with a stem) on the actuator
def key_head(s):
    head(s, 0, "hand")
    s.circle(-9.0, 0, 1.2); s.line(-10.2, 0, -12.5, 0)
    s.line(-12.5, 0, -12.5, 1.2); s.line(-11.5, 0, -11.5, 1.2)


s = sym("Key switch NO", C02, "Schlüsselschalter, Schließer")
contact_pole(s, 0, "13", "14")
key_head(s); s.mask(-14.0, -5.0, "hilfs", "-S")

s = sym("Key switch NC", C02, "Schlüsselschalter, Öffner")
contact_pole(s, 0, "21", "22", nc=True)
key_head(s); s.mask(-14.0, -5.0, "hilfs", "-S")

# foot switch: contact with a foot (pedal) symbol: a small triangle-ish "boot" on the actuator
def foot_head(s):
    s.line(-1.25, 0, -5.0, 0, dash=True)
    s.poly([(-5.0, -2.0), (-5.0, 2.0), (-8.0, 2.0)], closed=False)
    s.line(-5.0, -2.0, -8.0, 2.0)


s = sym("Foot switch NO", C02, "Fußschalter, Schließer")
contact_pole(s, 0, "13", "14"); foot_head(s); s.mask(-10.0, -5.0, "hilfs", "-S")
s = sym("Foot switch NC", C02, "Fußschalter, Öffner")
contact_pole(s, 0, "21", "22", nc=True); foot_head(s); s.mask(-10.0, -5.0, "hilfs", "-S")

# pull-cord switch: contact with a pull actuator (a line ending in an arrow pointing down)
def pull_head(s):
    s.line(-1.25, 0, -5.0, 0, dash=True)
    s.line(-5.0, 0, -5.0, 4.0)
    s.poly([(-6.0, 2.5), (-5.0, 4.0), (-4.0, 2.5)])


s = sym("Pull-cord switch NO", C02, "Zugschalter, Schließer")
contact_pole(s, 0, "13", "14"); pull_head(s); s.mask(-8.0, -5.0, "hilfs", "-S")
s = sym("Pull-cord switch NC", C02, "Zugschalter, Öffner")
contact_pole(s, 0, "21", "22", nc=True); pull_head(s); s.mask(-8.0, -5.0, "hilfs", "-S")

# level and flow switches: contact with the actuator marked by a letter in a box
def letter_switch(name, de, letter, nc):
    s = sym(name, C15, de)
    contact_pole(s, 0, "21" if nc else "13", "22" if nc else "14", nc=nc)
    s.line(-1.25, 0, -3.0, 0, dash=True)
    s.rect(-8.0, -2.5, -3.0, 2.5); s.text(-5.5, 0, letter, 2.5)
    s.mask(-10.0, -5.0, "hilfs", "-B")


letter_switch("Level switch NO", "Füllstandsschalter, Schließer", "L", False)
letter_switch("Level switch NC", "Füllstandsschalter, Öffner", "L", True)
letter_switch("Flow switch NO", "Strömungswächter, Schließer", "F", False)
letter_switch("Flow switch NC", "Strömungswächter, Öffner", "F", True)

# ===============================================================
# A2 Protection
# ===============================================================
def mccb(s, n):
    for i in range(n):
        x = 5.0 * i
        contact_pole(s, x, str(2 * i + 1), str(2 * i + 2)); cross(s, x)
        s.rect(x - 1.5, -4.0, x + 1.5, -6.5)       # thermal release block on the incoming side
    gang(s, 0, 5.0 * (n - 1)); head(s, 0, "hand")


s = sym("Moulded-case breaker 3-pole", C03, "Kompaktleistungsschalter 3-polig")
mccb(s, 3); s.mask(-8.0, -5.0, "haupt", "-Q")

s = sym("Moulded-case breaker 4-pole", C03, "Kompaktleistungsschalter 4-polig")
mccb(s, 4); s.mask(-8.0, -5.0, "haupt", "-Q")

def tm_breaker(s, n):
    for i in range(n):
        x = 5.0 * i
        contact_pole(s, x, str(2 * i + 1), str(2 * i + 2)); cross(s, x)
        s.rect(x - 1.5, -3.5, x + 1.5, -6.0)        # thermal element (rectangle)
        s.line(x - 1.5, -4.75, x + 1.5, -4.75)
    gang(s, 0, 5.0 * (n - 1)); head(s, 0, "hand")


s = sym("Thermal-magnetic breaker 1-pole", C03, "Leitungsschutzschalter thermisch-magnetisch 1-polig")
tm_breaker(s, 1); s.mask(-8.0, -5.0, "haupt", "-F")
s = sym("Thermal-magnetic breaker 3-pole", C03, "Leitungsschutzschalter thermisch-magnetisch 3-polig")
tm_breaker(s, 3); s.mask(-8.0, -5.0, "haupt", "-F")

s = sym("Arc-fault protection 1-pole", C03, "Brandschutzschalter (AFDD) 1-polig")
contact_pole(s, 0, "1", "2"); cross(s, 0); head(s, 0, "hand")
# lightning-bolt zigzag marks the arc detection
s.poly([(2.5, -1.5), (4.5, -3.0), (3.0, -3.5), (5.0, -5.0)])
s.mask(-8.0, -5.0, "haupt", "-F")

s = sym("Fuse switch-disconnector 3-pole", C03, "Sicherungslasttrennschalter 3-polig")
for i in range(3):
    x = 5.0 * i
    s.line(x, 7.5, x, 3.0); s.line(x, -7.5, x, -3.5)
    s.rect(x - 1.5, -3.5, x + 1.5, 2.5)
    s.line(x - 2.5, 4.0, x + 0.0, 4.0)
    s.pin(x, 7.5, str(2 * i + 1)); s.pin(x, -7.5, str(2 * i + 2))
gang(s, 0, 10); head(s, 0, "hand"); s.mask(-8.0, -5.0, "haupt", "-Q")

s = sym("Fuse switch-disconnector 4-pole", C03, "Sicherungslasttrennschalter 4-polig")
for i in range(4):
    x = 5.0 * i
    s.line(x, 7.5, x, 3.0); s.line(x, -7.5, x, -3.5)
    s.rect(x - 1.5, -3.5, x + 1.5, 2.5)
    s.line(x - 2.5, 4.0, x + 0.0, 4.0)
    s.pin(x, 7.5, str(2 * i + 1)); s.pin(x, -7.5, str(2 * i + 2))
gang(s, 0, 15); head(s, 0, "hand"); s.mask(-8.0, -5.0, "haupt", "-Q")

s = sym("Motor protection switch trip contact NC", C03, "Motorschutzschalter Hilfskontakt Öffner (Auslösemeldung)")
contact_pole(s, 0, "95", "96", nc=True)
s.poly([(-5.0, 1.0), (-3.0, 1.0), (-3.0, -3.0), (-5.0, -3.0)])
s.line(-1.25, 0, -3.0, 0, dash=True)
s.mask(-6.0, -5.0, "hilfs", "-Q")

s = sym("Motor protection switch trip contact NO", C03, "Motorschutzschalter Hilfskontakt Schließer (Auslösemeldung)")
contact_pole(s, 0, "97", "98")
s.poly([(-5.0, 1.0), (-3.0, 1.0), (-3.0, -3.0), (-5.0, -3.0)])
s.line(-1.25, 0, -3.0, 0, dash=True)
s.mask(-6.0, -5.0, "hilfs", "-Q")

# ===============================================================
# A3 Coils and relays
# ===============================================================
def coil_body(s, h=5.0, w=3.5):
    s.line(0, 7.5, 0, h); s.line(0, -h, 0, -7.5)
    s.rect(-w, -h, w, h)


s = sym("Relay coil", C04, "Relaisspule")
coil_body(s); s.pin(0, 7.5, "A1"); s.pin(0, -7.5, "A2")
s.text(0, 0, "K", 2.5)                          # the letter tells relay coil from contactor coil
s.mask(-4.5, -5.0, "haupt", "-K")

s = sym("Latching relay coil", C04, "Stromstoßrelais / bistabiles Relais, Spule")
coil_body(s); s.line(-3.5, 2.0, 3.5, 2.0)        # second winding bar: set/reset
s.pin(0, 7.5, "A1"); s.pin(0, -7.5, "A2"); s.mask(-4.5, -5.0, "haupt", "-K")

s = sym("Latching relay coil 2 windings", C04, "Bistabiles Relais, Spule mit 2 Wicklungen (Set/Reset)")
s.line(-2.5, 7.5, -2.5, 5.0); s.line(-2.5, -5.0, -2.5, -7.5)
s.line(2.5, 7.5, 2.5, 5.0); s.line(2.5, -5.0, 2.5, -7.5)
s.rect(-5.0, -5.0, 5.0, 5.0); s.line(0, -5.0, 0, 5.0)
s.pin(-2.5, 7.5, "A1"); s.pin(-2.5, -7.5, "A2"); s.pin(2.5, 7.5, "B1"); s.pin(2.5, -7.5, "B2")
s.mask(-6.0, -5.0, "haupt", "-K")

s = sym("Solid-state relay", C04, "Halbleiterrelais")
s.line(-2.5, 7.5, -2.5, 5.0); s.line(2.5, 7.5, 2.5, 5.0)
s.line(-2.5, -5.0, -2.5, -7.5); s.line(2.5, -5.0, 2.5, -7.5)
s.rect(-5.0, -5.0, 5.0, 5.0)
s.line(-5.0, 0, 5.0, 0, dash=True)
s.poly([(-3.5, 2.5), (-1.5, 2.5), (-2.5, 1.0)], closed=True)  # LED on the input side
s.poly([(1.0, -1.0), (4.0, -1.0), (4.0, -3.0)])               # semiconductor switch on the output side
s.pin(-2.5, 7.5, "A1"); s.pin(2.5, 7.5, "A2"); s.pin(-2.5, -7.5, "1"); s.pin(2.5, -7.5, "2")
s.mask(-6.0, -5.0, "haupt", "-K")

s = sym("Solenoid", C04, "Hubmagnet")
s.line(0, 7.5, 0, 5.0); s.line(0, -5.0, 0, -7.5)
s.rect(-3.5, -5.0, 3.5, 5.0)
s.line(-3.5, 2.0, 3.5, 2.0)
s.line(-3.5, -2.0, 3.5, -2.0)
s.line(0, -2.0, 0, -4.0)
s.pin(0, 7.5, "1"); s.pin(0, -7.5, "2"); s.mask(-4.5, -5.0, "haupt", "-Y")

s = sym("Brake coil", C04, "Bremsspule")
coil_body(s)
s.line(-3.5, 5.0, 3.5, -5.0)
s.circle(0, 0, 1.2)
s.pin(0, 7.5, "BR+"); s.pin(0, -7.5, "BR-"); s.mask(-4.5, -5.0, "haupt", "-Y")

s = sym("Contactor 3-pole with auxiliary blocks", C04, "Schütz 3-polig mit Hilfsschalterblock")
for i in range(3):
    contact_pole(s, 5.0 * i, str(2 * i + 1), str(2 * i + 2))
gang(s, 0, 10)
s.line(-1.25, 0, -5.0, 0, dash=True)
s.rect(-8.5, -2.5, -5.0, 2.5); s.text(-6.75, 0, "A", 2.0)
s.mask(-10.0, -5.0, "haupt", "-K")

s = sym("Plug-in relay with socket", C14, "Steckrelais mit Sockel")
# coil on the left, one changeover on the right, socket pin numbers 14 / 11 / 12 / A1 / A2 (11-pin base style)
s.rect(-7.5, -5.0, -2.5, 5.0); s.text(-5.0, 0, "K", 2.5)
s.line(-5.0, 5.0, -5.0, 7.5); s.line(-5.0, -5.0, -5.0, -7.5)
s.pin(-5.0, 7.5, "A1"); s.pin(-5.0, -7.5, "A2")
s.line(5.0, -7.5, 5.0, -2.5); s.line(5.0, 7.5, 5.0, 2.5); s.line(10.0, 7.5, 10.0, 2.5)
s.line(5.0, -2.5, 7.0, 3.5); s.line(5.0, 2.5, 8.0, 2.5)
s.pin(5.0, -7.5, "11"); s.pin(5.0, 7.5, "12"); s.pin(10.0, 7.5, "14")
s.line(-2.5, 0, 3.0, 0, dash=True)
s.mask(-9.0, -5.0, "haupt", "-K")


# ===============================================================
# A4 Motors, drives and sources
# ===============================================================
C05, C08, C09, C11, C01 = ("05 Motors and drives", "08 Sources and transformers", "09 Measuring",
                           "11 Installation", "01 Connections")
C06 = "06 Passive components"


def machine(name, de, label, sub, r=7.5, pins=("U1", "V1", "W1"), mask="-M", extra=None, ytop=10.0):
    s = sym(name, C05, de)
    s.circle(0, 0, r)
    s.text(0, 1.5, label, 3.0)
    if sub:
        s.text(0, -2.5, sub, 2.2)
    n = len(pins)
    for i, nm in enumerate(pins):
        x = (i - (n - 1) / 2.0) * 5.0
        y0 = math.sqrt(r ** 2 - x ** 2)
        s.line(x, ytop, x, y0)
        s.pin(x, ytop, nm)
    if extra:
        extra(s)
    s.mask(-r - 1.0, -r + 0.5, "haupt", mask)
    return s


machine("Servo motor", "Servomotor", "SM", "3~")
machine("Stepper motor", "Schrittmotor", "SM", "step", pins=("A+", "A-", "B+", "B-"), r=9.0)


def brake_ext(s):
    s.rect(8.0, -2.5, 12.5, 2.5)
    s.line(7.5, 0, 8.0, 0)
    s.text(10.25, 0, "B", 2.0)


machine("Brake motor 3-phase", "Bremsmotor 3-phasig", "M", "3~", extra=brake_ext)

s = sym("Two-speed motor (Dahlander)", C05, "Dahlander-Motor (zwei Drehzahlen)")
s.circle(0, 0, 8.5)
s.text(0, 2.0, "M", 3.0); s.text(0, -2.0, "3~ 2Y", 2.2)
for x, nm in ((-5.0, "1U"), (0.0, "1V"), (5.0, "1W")):
    s.line(x, 10.0, x, math.sqrt(8.5 ** 2 - x ** 2)); s.pin(x, 10.0, nm)
for x, nm in ((-5.0, "2U"), (0.0, "2V"), (5.0, "2W")):
    s.line(x, -10.0, x, -math.sqrt(8.5 ** 2 - x ** 2)); s.pin(x, -10.0, nm)
s.mask(-10.0, -7.0, "haupt", "-M")

s = sym("Generator 1 phase", C05, "Generator einphasig")
s.circle(0, 0, 6.0); s.text(0, 1.5, "G", 3.5); s.text(0, -2.5, "1~", 2.2)
for x, nm in ((-2.5, "U1"), (2.5, "U2")):
    s.line(x, 10.0, x, math.sqrt(36 - x * x)); s.pin(x, 10.0, nm)
s.mask(-7.0, -6.0, "haupt", "-G")

s = sym("UPS", C08, "USV (unterbrechungsfreie Stromversorgung)")
s.rect(-7.5, -5.0, 7.5, 5.0)
s.text(0, 1.5, "UPS", 2.8)
s.line(-7.5, -1.0, 7.5, -1.0, dash=True)
s.line(-3.0, 5.0, -3.0, 7.5); s.line(3.0, 5.0, 3.0, 7.5)
s.line(-3.0, -5.0, -3.0, -7.5); s.line(3.0, -5.0, 3.0, -7.5)
s.pin(-2.5, 7.5, "L"); s.pin(2.5, 7.5, "N"); s.pin(-2.5, -7.5, "L'"); s.pin(2.5, -7.5, "N'")
s.mask(-8.5, -5.0, "haupt", "-G")

s = sym("Rectifier", C08, "Gleichrichter (Netzteil-Block)")
s.rect(-5.0, -5.0, 5.0, 5.0); s.line(-5.0, -5.0, 5.0, 5.0)
s.text(-2.5, 2.5, "~", 2.5); s.text(2.5, -2.5, "=", 2.5)
s.line(-2.5, 5.0, -2.5, 7.5); s.line(2.5, 5.0, 2.5, 7.5)
s.line(-2.5, -5.0, -2.5, -7.5); s.line(2.5, -5.0, 2.5, -7.5)
s.pin(-2.5, 7.5, "L1"); s.pin(2.5, 7.5, "L2"); s.pin(-2.5, -7.5, "+"); s.pin(2.5, -7.5, "-")
s.mask(-6.0, -5.0, "haupt", "-T")

s = sym("Transformer 3-phase Dyn", C08, "Drehstromtransformator Dyn")
for i in range(3):
    x = 10.0 * i
    s.line(x, 12.5, x, 7.5); s.line(x, -7.5, x, -12.5)
    s.circle(x, 4.0, 3.5); s.circle(x, -4.0, 3.5)
    s.pin(x, 12.5, "1U%d" % (i + 1)); s.pin(x, -12.5, "2U%d" % (i + 1))
s.text(-3.0, 0, "D", 2.0); s.text(-3.0, -8.0, "yn", 2.0)
s.mask(-5.0, -10.0, "haupt", "-T")

s = sym("Power supply 24 V DC 1-phase", C08, "Netzteil 24 V DC einphasig")
s.rect(-7.5, -5.0, 7.5, 5.0); s.line(-7.5, -5.0, 7.5, 5.0)
s.text(-3.5, 2.5, "~", 3.0); s.text(3.5, -2.5, "24V", 2.2)
s.line(-2.5, 5.0, -2.5, 7.5); s.line(2.5, 5.0, 2.5, 7.5)
s.line(-2.5, -5.0, -2.5, -7.5); s.line(2.5, -5.0, 2.5, -7.5)
s.pin(-2.5, 7.5, "L"); s.pin(2.5, 7.5, "N"); s.pin(-2.5, -7.5, "+24V"); s.pin(2.5, -7.5, "0V")
s.mask(-8.5, -5.0, "haupt", "-G")

s = sym("Power supply 24 V DC 3-phase", C08, "Netzteil 24 V DC dreiphasig")
s.rect(-10.0, -5.0, 10.0, 5.0); s.line(-10.0, -5.0, 10.0, 5.0)
s.text(-5.0, 2.5, "3~", 2.5); s.text(5.0, -2.5, "24V", 2.2)
for x, nm in ((-5.0, "L1"), (0.0, "L2"), (5.0, "L3")):
    s.line(x, 5.0, x, 7.5); s.pin(x, 7.5, nm)
for x, nm in ((-2.5, "+24V"), (2.5, "0V")):
    s.line(x, -5.0, x, -7.5); s.pin(x, -7.5, nm)
s.mask(-11.0, -5.0, "haupt", "-G")

# ===============================================================
# A5 Measuring and signalling
# ===============================================================
s = sym("Shunt", C09, "Messwiderstand (Shunt)")
s.line(0, 7.5, 0, 4.0); s.line(0, -4.0, 0, -7.5)
s.rect(-1.5, -4.0, 1.5, 4.0)
s.line(1.5, 2.0, 4.0, 2.0); s.line(1.5, -2.0, 4.0, -2.0)
s.pin(0, 7.5, "1"); s.pin(0, -7.5, "2"); s.mask(-3.5, -5.0, "haupt", "-R")


def lamp(name, de, code):
    s = sym(name, C04, de)
    s.line(0, 7.5, 0, 3.5); s.line(0, -3.5, 0, -7.5)
    s.circle(0, 0, 3.5)
    r = 3.5 * math.cos(math.radians(45))
    s.line(-r, -r, r, r); s.line(-r, r, r, -r)
    s.text(6.0, 0, code, 2.0)
    s.pin(0, 7.5, "X1"); s.pin(0, -7.5, "X2"); s.mask(-4.5, -5.0, "haupt", "-H")


lamp("Indicator lamp red", "Meldeleuchte rot (RD)", "RD")
lamp("Indicator lamp green", "Meldeleuchte grün (GN)", "GN")
lamp("Indicator lamp yellow", "Meldeleuchte gelb (YE)", "YE")
lamp("Indicator lamp blue", "Meldeleuchte blau (BU)", "BU")
lamp("Indicator lamp white", "Meldeleuchte weiß (WH)", "WH")

s = sym("Beacon", C04, "Signalleuchte (Rundumleuchte)")
s.line(0, 7.5, 0, 3.5); s.line(0, -3.5, 0, -7.5)
s.circle(0, 0, 3.5)
r = 3.5 * math.cos(math.radians(45))
s.line(-r, -r, r, r); s.line(-r, r, r, -r)
for a in (0, 90, 180, 270):
    s.line(5.0 * math.cos(math.radians(a)), 5.0 * math.sin(math.radians(a)),
           6.5 * math.cos(math.radians(a)), 6.5 * math.sin(math.radians(a)))
s.pin(0, 7.5, "X1"); s.pin(0, -7.5, "X2"); s.mask(-8.0, -5.0, "haupt", "-H")

s = sym("Panel siren", C04, "Sirene (Schaltplan)")
s.line(0, 7.5, 0, 4.0); s.line(0, -4.0, 0, -7.5)
s.poly([(-3.5, 4.0), (3.5, 4.0), (3.5, -1.0), (0, -4.0), (-3.5, -1.0)], closed=True)
s.arc(0, 0, 6.0, 300, 60)
s.pin(0, 7.5, "1"); s.pin(0, -7.5, "2"); s.mask(-4.5, -5.0, "haupt", "-H")

s = sym("Display", C09, "Anzeige (Display)")
s.line(0, 7.5, 0, 5.0); s.line(0, -5.0, 0, -7.5)
s.rect(-5.0, -5.0, 5.0, 5.0); s.text(0, 0, "888", 2.5)
s.pin(0, 7.5, "+"); s.pin(0, -7.5, "-"); s.mask(-6.0, -5.0, "haupt", "-P")

s = sym("Illuminated push-button NO", C02, "Leuchttaster, Schließer")
contact_pole(s, 0, "13", "14"); head(s, 0, "push")
s.line(-8.0, -1.5, -8.0, 1.5)
s.circle(-9.5, 0, 1.5)
s.line(-9.5 - 1.06, -1.06, -9.5 + 1.06, 1.06); s.line(-9.5 - 1.06, 1.06, -9.5 + 1.06, -1.06)
s.line(-8.0, 0, -5.0, 0, dash=True)
s.mask(-12.0, -5.0, "hilfs", "-S")

# ===============================================================
# A6 Sensors, safety and communication
# ===============================================================
def sensor3(name, de, c, mask="-B", body=None):
    """Three-wire sensor in a box: +, - on the top and bottom pins, signal on the right."""
    s = sym(name, c, de)
    s.rect(-5.0, -5.0, 5.0, 5.0)
    if body:
        body(s)
    s.line(0, 5.0, 0, 7.5); s.line(0, -5.0, 0, -7.5); s.line(5.0, 0, 7.5, 0)
    s.pin(0, 7.5, "L+"); s.pin(0, -7.5, "L-"); s.pin(7.5, 0, "OUT", winkel=0.0)
    s.mask(-6.0, -5.0, "haupt", mask)
    return s


def b_pt100(s):
    s.rect(-2.0, -2.5, 2.0, 2.5); s.text(0, 0, "PT", 1.8)
    s.line(-3.5, -3.5, 3.5, 3.5)


def b_flow(s):
    s.text(0, 0, "Q", 3.0)


def b_enc(s):
    s.circle(0, 0, 3.0); s.line(-3.0, 0, 3.0, 0); s.line(0, -3.0, 0, 3.0)


def b_ind(s):
    s.poly([(-3.0, 3.0), (3.0, 3.0), (3.0, -3.0), (-3.0, -3.0)], closed=True)
    s.line(-3.0, 0, 3.0, 0)


def b_cap(s):
    s.line(-3.0, 1.0, 3.0, 1.0); s.line(-3.0, -1.0, 3.0, -1.0)


def b_us(s):
    s.arc(0, 0, 2.0, 300, 60); s.arc(0, 0, 3.5, 300, 60)


sensor3("PT100 sensor", "Temperatursensor Pt100", C15, "-B", b_pt100)
sensor3("Flow sensor", "Durchflusssensor", C15, "-B", b_flow)
sensor3("Encoder", "Drehgeber", C15, "-B", b_enc)
sensor3("Inductive sensor 3-wire", "Induktiver Sensor 3-Draht", C15, "-B", b_ind)
sensor3("Capacitive sensor 3-wire", "Kapazitiver Sensor 3-Draht", C15, "-B", b_cap)
sensor3("Ultrasonic sensor", "Ultraschallsensor", C15, "-B", b_us)
sensor3("Level sensor", "Füllstandssensor", C15, "-B", lambda s: s.text(0, 0, "L", 3.0))

s = sym("Thermocouple type K", C15, "Thermoelement Typ K")
s.line(0, 7.5, 0, 2.0); s.line(0, -2.0, 0, -7.5)
s.poly([(-3.0, 2.0), (0, -2.0), (3.0, 2.0)])
s.text(5.0, 0, "K", 2.2)
s.pin(0, 7.5, "+"); s.pin(0, -7.5, "-"); s.mask(-4.5, -5.0, "haupt", "-B")

# safety
s = sym("Light curtain", C14, "Lichtvorhang (Sicherheit)")
s.rect(-7.5, -5.0, 7.5, 5.0)
for x in (-5.0, -2.5, 0, 2.5, 5.0):
    s.line(x, -3.0, x, 3.0, dash=True)
s.text(0, 0, "", 1.0)
s.line(-2.5, 5.0, -2.5, 7.5); s.line(2.5, 5.0, 2.5, 7.5)
s.line(-2.5, -5.0, -2.5, -7.5); s.line(2.5, -5.0, 2.5, -7.5)
s.pin(-2.5, 7.5, "L+"); s.pin(2.5, 7.5, "L-"); s.pin(-2.5, -7.5, "OSSD1"); s.pin(2.5, -7.5, "OSSD2")
s.mask(-8.5, -5.0, "haupt", "-B")

s = sym("Safety door switch 2-channel", C14, "Sicherheits-Türschalter 2-kanalig")
for i, (a, b) in enumerate((("11", "12"), ("21", "22"))):
    x = 5.0 * i
    contact_pole(s, x, a, b, nc=True)
gang(s, 0, 5.0)
s.line(-1.25, 0, -5.0, 0, dash=True)
s.poly([(-5.0, 2.0), (-5.0, -2.0), (-8.0, -2.0), (-8.0, 2.0)], closed=True)
s.mask(-10.0, -5.0, "haupt", "-S")

s = sym("Two-hand control", C14, "Zweihandbedienung")
for i, (a, b) in enumerate((("13", "14"), ("23", "24"))):
    x = 5.0 * i
    contact_pole(s, x, a, b)
gang(s, 0, 5.0)
s.line(-1.25, 0, -5.0, 0, dash=True)
s.line(-5.0, -1.5, -5.0, 1.5); s.line(-8.0, -1.5, -8.0, 1.5); s.line(-5.0, 0, -8.0, 0, dash=True)
s.mask(-10.0, -5.0, "haupt", "-S")

s = sym("Safety PLC", C14, "Sicherheitssteuerung")
s.rect(-10.0, -5.0, 10.0, 5.0)
s.text(0, 0, "F-CPU", 2.5)
for x, nm in ((-5.0, "L+"), (5.0, "M")):
    s.line(x, -5.0, x, -7.5); s.pin(x, -7.5, nm)
for x, nm in ((-5.0, "F-DI"), (5.0, "F-DO")):
    s.line(x, 5.0, x, 7.5); s.pin(x, 7.5, nm)
s.mask(-11.0, -5.0, "haupt", "-A")

# communication
s = sym("Ethernet switch", C14, "Ethernet-Switch")
s.rect(-10.0, -5.0, 10.0, 5.0); s.text(0, 0, "SW", 2.5)
for i in range(4):
    x = -7.5 + 5.0 * i
    s.line(x, 5.0, x, 7.5); s.pin(x, 7.5, "P%d" % (i + 1))
s.line(0, -5.0, 0, -7.5); s.pin(0, -7.5, "24V")
s.mask(-11.0, -5.0, "haupt", "-A")


def conn(name, de, n, pins_text):
    s = sym(name, C01, de)
    s.circle(0, 0, 3.0); s.text(0, 0, str(n), 2.0)
    s.line(0, 3.0, 0, 5.0); s.line(0, -3.0, 0, -5.0)
    s.pin(0, 5.0, "1"); s.pin(0, -5.0, "2")
    s.mask(-4.5, -5.0, "haupt", "-X")


conn("Fieldbus connector M8", "Feldbus-Steckverbinder M8", 8, "")
conn("Fieldbus connector M12", "Feldbus-Steckverbinder M12", 12, "")
conn("Fieldbus connector RJ45", "Feldbus-Steckverbinder RJ45", 45, "")

# ===============================================================
# A7 Installation and panel parts
# ===============================================================
def inst(name, de, mask, body, pins=("1", "2")):
    s = sym(name, C11, de)
    s.line(0, 7.5, 0, 3.5); s.line(0, -3.5, 0, -7.5)
    body(s)
    s.pin(0, 7.5, pins[0]); s.pin(0, -7.5, pins[1]); s.mask(-4.5, -5.0, "haupt", mask)
    return s


def sw_body(s):
    s.circle(0, 3.5 - 3.5, 0.5)
    s.line(0, 3.5, 0, 0)
    s.line(0, 0, 2.5, -3.5)


inst("One-way switch", "Ausschalter", "-S", lambda s: (s.line(0, 3.5, 0, 0), s.line(0, 0, 2.5, -3.0), s.line(0, -3.0, 0, -3.5)))
inst("Two-way switch", "Wechselschalter", "-S", lambda s: (s.line(0, 3.5, 0, 0), s.line(0, 0, 2.5, -3.0), s.line(0, -3.0, 0, -3.5), s.line(2.5, 0, 4.0, 0)))
inst("Dimmer", "Dimmer", "-S", lambda s: (s.rect(-3.0, -3.0, 3.0, 3.0), s.line(-3.0, -3.0, 3.0, 3.0), s.text(0, 0, "", 1)))
inst("Emergency lighting", "Notbeleuchtung", "-E", lambda s: (s.circle(0, 0, 3.0), s.line(-2.1, -2.1, 2.1, 2.1), s.line(-2.1, 2.1, 2.1, -2.1), s.rect(-4.0, -4.0, 4.0, 4.0)))
inst("Data outlet", "Datendose", "-X", lambda s: (s.rect(-3.0, -3.0, 3.0, 3.0), s.text(0, 0, "D", 2.5)))
inst("Distribution board", "Verteiler", "-A", lambda s: (s.rect(-4.0, -3.5, 4.0, 3.5), s.line(-4.0, 3.5, 4.0, -3.5), s.line(-4.0, -3.5, 4.0, 3.5)))

s = sym("Fuse terminal", C01, "Sicherungsklemme")
s.line(0, 7.5, 0, 5.0); s.line(0, -5.0, 0, -7.5)
s.rect(-2.0, -5.0, 2.0, 5.0); s.line(0, -4.0, 0, 4.0)
s.circle(0, 5.0, 0.6); s.circle(0, -5.0, 0.6)
s.pin(0, 7.5, "1"); s.pin(0, -7.5, "2"); s.mask(-3.5, -5.0, "haupt", "-X")

s = sym("Ground terminal", C01, "Schutzleiterklemme")
s.line(0, 7.5, 0, 3.0); s.line(0, -3.0, 0, -7.5)
s.rect(-2.0, -3.0, 2.0, 3.0)
s.line(-3.0, 0, 3.0, 0); s.line(-2.0, -1.2, 2.0, -1.2); s.line(-1.0, -2.4, 1.0, -2.4)
s.pin(0, 7.5, "PE1"); s.pin(0, -7.5, "PE2"); s.mask(-3.5, -5.0, "haupt", "-X")

s = sym("Double-deck terminal", C01, "Doppelstockklemme")
s.line(-2.5, 7.5, -2.5, 3.0); s.line(2.5, 7.5, 2.5, 3.0)
s.line(-2.5, -3.0, -2.5, -7.5); s.line(2.5, -3.0, 2.5, -7.5)
s.rect(-5.0, -3.0, 5.0, 3.0); s.line(-5.0, 0, 5.0, 0)
s.pin(-2.5, 7.5, "1"); s.pin(2.5, 7.5, "2"); s.pin(-2.5, -7.5, "3"); s.pin(2.5, -7.5, "4")
s.mask(-6.0, -5.0, "haupt", "-X")

s = sym("Cable gland", C01, "Kabelverschraubung")
s.line(0, 7.5, 0, 3.0); s.line(0, -3.0, 0, -7.5)
s.rect(-3.0, -3.0, 3.0, 3.0); s.line(-3.0, -1.0, 3.0, -1.0); s.line(-3.0, 1.0, 3.0, 1.0)
s.pin(0, 7.5, "1"); s.pin(0, -7.5, "2"); s.mask(-4.5, -5.0, "haupt", "-X")

s = sym("Fan", C05, "Lüfter")
s.line(0, 7.5, 0, 5.0); s.line(0, -5.0, 0, -7.5)
s.circle(0, 0, 5.0)
for a in (90, 210, 330):
    s.line(0, 0, 4.0 * math.cos(math.radians(a)), 4.0 * math.sin(math.radians(a)))
s.pin(0, 7.5, "1"); s.pin(0, -7.5, "2"); s.mask(-6.5, -5.0, "haupt", "-E")

s = sym("Filter fan", C05, "Filterlüfter")
s.line(0, 7.5, 0, 5.0); s.line(0, -5.0, 0, -7.5)
s.circle(0, 0, 5.0)
for a in (90, 210, 330):
    s.line(0, 0, 4.0 * math.cos(math.radians(a)), 4.0 * math.sin(math.radians(a)))
s.rect(-6.5, -6.5, 6.5, -5.2)
s.pin(0, 7.5, "1"); s.pin(0, -7.5, "2"); s.mask(-8.0, -5.0, "haupt", "-E")

s = sym("Cabinet heater", C05, "Schaltschrankheizung")
s.line(0, 7.5, 0, 5.0); s.line(0, -5.0, 0, -7.5)
s.rect(-3.0, -5.0, 3.0, 5.0)
s.poly([(-3.0, 3.0), (-1.5, 1.5), (0, 3.0), (1.5, 1.5), (3.0, 3.0)])
s.poly([(-3.0, 0.0), (-1.5, -1.5), (0, 0.0), (1.5, -1.5), (3.0, 0.0)])
s.pin(0, 7.5, "1"); s.pin(0, -7.5, "2"); s.mask(-4.5, -5.0, "haupt", "-E")

s = sym("Cabinet thermostat NC", C15, "Schaltschrank-Thermostat, Öffner")
contact_pole(s, 0, "11", "12", nc=True)
s.line(-1.25, 0, -3.0, 0, dash=True)
s.poly([(-3.0, 3.0), (-6.0, 3.0), (-3.0, -3.0), (-6.0, -3.0)])
s.text(-4.5, 0, "ϑ", 2.0)
s.mask(-8.0, -5.0, "hilfs", "-B")

s = sym("Cabinet light", C11, "Schaltschrankleuchte")
s.line(0, 7.5, 0, 3.5); s.line(0, -3.5, 0, -7.5)
s.circle(0, 0, 3.5)
r = 3.5 * math.cos(math.radians(45))
s.line(-r, -r, r, r); s.line(-r, r, r, -r)
s.rect(-5.0, -5.0, 5.0, 5.0)
s.pin(0, 7.5, "1"); s.pin(0, -7.5, "2"); s.mask(-6.0, -5.0, "haupt", "-E")


def main():
    written = []
    seen = set()
    for s in NEW:
        assert s.name not in seen, s.name
        seen.add(s.name)
        rel = save(s)
        if rel:
            written.append({"symbol": rel, "source": "drawn for RelayCAD", "licence": "own work"})
    reg = []
    if os.path.exists(REGISTER):
        reg = json.load(open(REGISTER, encoding="utf-8"))
    reg = [e for e in reg if os.path.exists(os.path.join(OUT, e["symbol"]))]    # drop entries of deleted files
    known = {e["symbol"] for e in reg}
    reg += [w for w in written if w["symbol"] not in known]
    reg.sort(key=lambda e: e["symbol"])
    with open(REGISTER, "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False)
    print("%d new symbols written, %d registered in total" % (len(written), len(reg)))


if __name__ == "__main__":
    main()
