# -*- coding: utf-8 -*-
"""The library block "Hydraulic pump": one block with 15 pump variants after ISO 1219-1.

ADDITIVE like make_symbols_g.py: never overwrites an existing file, registers the symbol in
tools/drawn_symbols.json. Run from the project root:

    python tools/make_pump_variants.py

Variant names are stored in German like all library names; the dialog shows them translated
(i18n keys "var.<name>"). Drawn with a circle of radius 10 and scaled by 0.4 to the size of the other
machines (radius 4, pins at +-7.5 mm).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import make_symbols as ms                       # noqa: E402  (only its Sym class is used)
from relaycad.model.core import (BlockDefinition, ElektroMaske, Schraffur, Linie, Kreis,  # noqa: E402
                                 Polylinie, Text, Verbindungspunkt, vp_tags_eindeutig)
from relaycad.model.blocks import block_speichern, vorschlag_dateiname   # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "symbols")
REGISTER = os.path.join(HERE, "drawn_symbols.json")
FLUID = "16 Fluid power"
END = 18.75                     # end of the port lines (7.5 mm after scaling)
SCALE = 0.4


def scale(el):
    if isinstance(el, Linie):
        el.x1, el.y1, el.x2, el.y2 = (v * SCALE for v in (el.x1, el.y1, el.x2, el.y2))
    elif isinstance(el, Kreis):
        el.cx, el.cy, el.r = el.cx * SCALE, el.cy * SCALE, el.r * SCALE
    elif isinstance(el, (Polylinie, Schraffur)):
        el.punkte = [(x * SCALE, y * SCALE) for x, y in el.punkte]
    elif isinstance(el, (Text, Verbindungspunkt, ElektroMaske)):
        el.x, el.y = el.x * SCALE, el.y * SCALE
        if isinstance(el, Text):
            el.hoehe *= SCALE


R = 10.0


class S(ms.Sym):
    def __init__(self):
        super().__init__("Hydraulic pump", FLUID, "Hydropumpe")

    def fill(self, pts):
        self.el.append(Schraffur(list(pts), muster="solid", staerke=None, **ms.STYLE))

    def triangle(self, x, up=True, inward=False, hydraulic=True):
        """Energy triangle touching the circle at the top (up) or bottom."""
        d = 1 if up else -1
        apex, base = (R, R - 5.0) if not inward else (R - 5.0, R)
        half = 3.5
        if inward:
            base = math.sqrt(R * R - half * half)       # base corners stay inside the circle
        pts = [(x - half, d * base), (x + half, d * base), (x, d * apex)]
        if hydraulic:
            self.fill(pts)
        self.poly(pts, closed=True)

    def head(self, x, y, ang, h=2.8):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        bx, by = x - h * ux, y - h * uy
        pts = [(x, y), (bx - 0.36 * h * uy, by + 0.36 * h * ux), (bx + 0.36 * h * uy, by - 0.36 * h * ux)]
        self.fill(pts)
        self.poly(pts, closed=True)

    def adjust(self, x=0.0):
        """The slanted arrow: variable displacement."""
        self.line(x - 12.5, -12.5, x + 12.5, 12.5)
        self.head(x + 12.5, 12.5, 45.0)

    def body(self, x=0.0, top="P", bottom="S"):
        self.circle(x, 0, R)
        self.line(x, R, x, END)
        self.line(x, -R, x, -END)
        self.pin(x, END, top)
        self.pin(x, -END, bottom)

    def shaft(self, x1, x2):
        self.line(x1, 1.2, x2, 1.2)
        self.line(x1, -1.2, x2, -1.2)

    def drain(self):
        a = R * math.cos(math.radians(45))
        self.poly([(a, -a), (12.5, -a), (12.5, -END)], dash=True)
        self.pin(12.5, -END, "L")

    def mask(self, x=-15.0, y=0.0):
        self.el.append(ElektroMaske(x, y, {"IND": "-P", "MAN": "MAN", "TYP": "TYP", "PER": "PER"},
                                    rolle="haupt", staerke=None, **ms.STYLE))

    def controller(self, load_sensing=False):
        """Control unit at the tail of the arrow, piloted from the pressure line."""
        self.poly([(-21.0, -18.0), (-12.5, -18.0), (-12.5, -10.0), (-21.0, -10.0)], closed=True)
        self.line(-16.75, -16.5, -16.75, -11.5)
        self.head(-16.75, -11.5, 90.0, h=2.0)
        self.poly([(0, 13.0), (-32.0, 13.0), (-32.0, -14.0), (-21.0, -14.0)], dash=True)
        self.dot(0, 13.0, 0.7)
        zig = [(-19.0, -18.0)]
        for i in range(1, 6):
            zig.append((-19.0 + (1.4 if i % 2 else -1.4) + 0.0, -18.0 - i * 1.1))
        zig.append((-19.0, -24.6))
        self.poly(zig)
        self.line(-21.5, -24.6, -16.5, -20.6)          # spring is adjustable
        self.head(-16.5, -20.6, 38.7, h=1.8)
        if load_sensing:
            self.poly([(-14.5, -18.0), (-14.5, -25.0), (-6.25, -25.0)], dash=True)
            self.pin(-6.25, -25.0, "X")


def simple(adjust=False, reversible=False, drain=False):
    def draw(s):
        s.body(top="B" if reversible else "P", bottom="A" if reversible else "S")
        s.triangle(0, True)
        if reversible:
            s.triangle(0, False)
        if adjust:
            s.adjust()
        if drain:
            s.drain()
        s.shaft(-18.0, -R * math.cos(math.asin(1.2 / R)))
        s.mask()
    return draw


def controlled(load_sensing):
    def draw(s):
        s.body()
        s.triangle(0, True)
        s.adjust()
        s.controller(load_sensing)
        s.drain()
        s.shaft(-18.0, -R * math.cos(math.asin(1.2 / R)))
        s.mask()
    return draw


def pump_motor(adjust):
    def draw(s):
        s.body(top="A", bottom="B")
        s.triangle(0, True)
        s.triangle(0, False, inward=True)
        if adjust:
            s.adjust()
        s.shaft(-18.0, -R * math.cos(math.asin(1.2 / R)))
        s.mask()
    return draw


def electric(adjust):
    def draw(s):
        s.body()
        s.triangle(0, True)
        if adjust:
            s.adjust()
        s.shaft(-18.0, -R * math.cos(math.asin(1.2 / R)))
        s.circle(-25.0, 0, 7.0)
        s.text(-25.0, 0, "M", 5.0)
        s.mask()
    return draw


def hand(s):
    s.body()
    s.triangle(0, True)
    x = -R * math.cos(math.asin(1.2 / R))
    s.shaft(-17.0, x)
    s.line(-17.0, -3.0, -17.0, 3.0)                    # lever
    s.line(-17.0, 0.0, -23.0, 7.0)
    s.circle(-23.9, 8.05, 1.4)
    s.mask()


def double(s):
    s.body(0.0, "P1", "S1")
    s.triangle(0, True)
    s.body(31.25, "P2", "S2")
    s.triangle(31.25, True)
    x = R * math.cos(math.asin(1.2 / R))
    s.shaft(-18.0, -x)
    s.shaft(x, 31.25 - x)
    s.mask()


def compressor(s):
    s.body(top="2", bottom="1")
    s.triangle(0, True, hydraulic=False)
    s.shaft(-18.0, -R * math.cos(math.asin(1.2 / R)))
    s.mask()


VARIANTS = [
    ("Konstant", simple()),
    ("Verstellbar", simple(adjust=True)),
    ("Konstant, zwei Förderrichtungen", simple(reversible=True)),
    ("Verstellbar, zwei Förderrichtungen", simple(adjust=True, reversible=True)),
    ("Konstant, mit Leckölanschluss", simple(drain=True)),
    ("Verstellbar, mit Leckölanschluss", simple(adjust=True, drain=True)),
    ("Verstellbar, druckgeregelt", controlled(False)),
    ("Verstellbar, Load-Sensing", controlled(True)),
    ("Pumpe-Motor, konstant", pump_motor(False)),
    ("Pumpe-Motor, verstellbar", pump_motor(True)),
    ("Mit Elektromotor, konstant", electric(False)),
    ("Mit Elektromotor, verstellbar", electric(True)),
    ("Handpumpe", hand),
    ("Doppelpumpe, gemeinsame Welle", double),
    ("Verdichter (pneumatisch)", compressor),
]

def variant(fn):
    s = S()
    fn(s)
    for el in s.el:
        scale(el)
    vp_tags_eindeutig(s.el)
    return s.el


def main():
    name = vorschlag_dateiname("Hydraulic pump")
    path = os.path.join(OUT, FLUID, name)
    if os.path.exists(path):
        print("skip (exists):", name)
        return
    variants = [(n, variant(fn)) for n, fn in VARIANTS]
    block_speichern(path, BlockDefinition("Hydropumpe", (0.0, 0.0), variants[0][1], variants))
    with open(REGISTER, encoding="utf-8") as f:
        reg = json.load(f)
    reg.append({"symbol": "%s/%s" % (FLUID, name)})
    with open(REGISTER, "w", encoding="utf-8", newline="\n") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False)
    print("wrote", path)


if __name__ == "__main__":
    main()
