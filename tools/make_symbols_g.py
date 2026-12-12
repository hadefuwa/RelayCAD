# -*- coding: utf-8 -*-
"""Phase G symbols: hydraulic and pneumatic (fluid power) after ISO 1219-1, drawn by hand, IEC only.

ADDITIVE like make_symbols_a.py: never deletes a folder, never overwrites an existing file, and registers every
symbol written in tools/drawn_symbols.json (tests/test_imported_symbols.py then places, wires and net-traces it).
Run from the project root:

    python tools/make_symbols_g.py

Conventions as in make_symbols.py: vertical, pins on the 2.5 mm grid at +-7.5 mm, line weight 0.35 mm, block
name in German, file name in English. Valves are drawn as a row of 10 x 5 mm position boxes; the box that holds
the ports (the rest position) always spans x = 0 .. 10, so the ports sit at x = 2.5, 5 or 7.5. Pneumatic energy
is a hollow triangle, hydraulic a filled one. Port letters follow ISO 5599 / 1219: P pressure, A/B work,
R/S/T exhaust and tank (pins are never named OUT, which the electrical rule check reads as an output).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import make_symbols as ms                       # noqa: E402  (only its Sym class is used)
from relaycad.model.core import ElektroMaske, Schraffur    # noqa: E402
from relaycad.model.blocks import block_speichern, vorschlag_dateiname   # noqa: E402
from relaycad.model.core import BlockDefinition, vp_tags_eindeutig       # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "symbols")
REGISTER = os.path.join(HERE, "drawn_symbols.json")
FLUID = "16 Fluid power"
NEW = []


class S(ms.Sym):
    def mask(self, x, y, rolle="haupt", ind="-Q"):
        self.el.append(ElektroMaske(x, y, {"IND": ind, "MAN": "MAN", "TYP": "TYP", "PER": "PER"},
                                    rolle=rolle, staerke=None, **ms.STYLE))

    def fill(self, pts):
        self.el.append(Schraffur([tuple(p) for p in pts], muster="solid", staerke=None, **ms.STYLE))


def sym(name, de):
    s = S(name, FLUID, de)
    NEW.append(s)
    return s


def save(s):
    path = os.path.join(OUT, s.category, vorschlag_dateiname(s.name))
    if os.path.exists(path):
        print("skip (exists):", os.path.relpath(path, OUT))
        return None
    vp_tags_eindeutig(s.el)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    block_speichern(path, BlockDefinition(s.de, (0.0, 0.0), s.el))
    return "%s/%s" % (s.category, os.path.basename(path))


# ---------------------------------------------------------------- building blocks
def arrowhead(s, x, y, ang, h=1.2):
    """Open arrow head at (x, y) pointing along angle `ang` (degrees)."""
    for d in (150, -150):
        a = math.radians(ang + d)
        s.line(x, y, x + h * math.cos(a), y + h * math.sin(a))


def arrow(s, x1, y1, x2, y2, h=1.2):
    s.line(x1, y1, x2, y2)
    arrowhead(s, x2, y2, math.degrees(math.atan2(y2 - y1, x2 - x1)), h)


def triangle(s, cx, cy, size, up, hydraulic):
    """Energy triangle (hollow = pneumatic, filled = hydraulic), apex up or down."""
    d = 1 if up else -1
    pts = [(cx - size, cy - d * size * 0.8), (cx + size, cy - d * size * 0.8), (cx, cy + d * size * 0.8)]
    if hydraulic:
        s.fill(pts)
    s.poly(pts, closed=True)


def zigzag(s, x1, y1, x2, y2, n=4, amp=1.0):
    """Spring: zig-zag line from (x1, y1) to (x2, y2)."""
    dx, dy = x2 - x1, y2 - y1
    l = math.hypot(dx, dy)
    nx, ny = -dy / l, dx / l
    pts = [(x1, y1)]
    for i in range(1, 2 * n):
        t = i / (2.0 * n)
        side = amp if i % 2 else -amp
        pts.append((x1 + dx * t + nx * side, y1 + dy * t + ny * side))
    pts.append((x2, y2))
    s.poly(pts)


def diamond(s, r=3.5):
    s.poly([(0, r), (r, 0), (0, -r), (-r, 0)], closed=True)


# ---------------------------------------------------------------- valve construction
def solenoid(s, xe):
    """Solenoid actuator left of the valve edge xe: box with a diagonal. -> left edge."""
    s.rect(xe - 4.0, -2.5, xe, 2.5)
    s.line(xe - 4.0, -2.5, xe, 2.5)
    return xe - 4.0


def spring(s, xe):
    zigzag(s, xe, 0, xe + 5.0, 0, n=4, amp=1.0)
    return xe + 5.0


def solenoid_r(s, xe):
    """Solenoid actuator right of the valve edge xe. -> right edge."""
    s.rect(xe, -2.5, xe + 4.0, 2.5)
    s.line(xe, 2.5, xe + 4.0, -2.5)
    return xe + 4.0


def push(s, xe):
    s.line(xe, 0, xe - 2.0, 0)
    s.line(xe - 2.0, -2.0, xe - 2.0, 2.0)
    s.line(xe - 2.0, 2.0, xe - 4.0, 2.0)
    s.line(xe - 2.0, -2.0, xe - 4.0, -2.0)
    return xe - 4.0


def roller(s, xe):
    s.line(xe, 0, xe - 1.5, 0)
    s.circle(xe - 2.7, 0, 1.2)
    return xe - 3.9


def valve(name, de, boxes, ports, left=None, right=None, rest=1, mask_y=-5.0):
    """boxes: per position box a list of items ("flow", xa, sa, xb, sb) / ("stop", x, s) with x in 0..10 inside the
    box and s = +1 (top edge) or -1 (bottom edge); box `rest` spans x = 0..10. ports: [(name, x, +1/-1)] of the
    rest box."""
    s = sym(name, de)
    xs = []
    for i, items in enumerate(boxes):
        x0 = (i - rest) * 10.0
        s.rect(x0, -2.5, x0 + 10.0, 2.5)
        xs += [x0, x0 + 10.0]
        for it in items:
            if it[0] == "flow":
                _k, xa, sa, xb, sb = it
                arrow(s, x0 + xa, 2.5 * sa - 0.0, x0 + xb, 2.5 * sb)
            else:
                _k, x, sg = it
                s.line(x0 + x, 2.5 * sg, x0 + x, 1.2 * sg)
                s.line(x0 + x - 1.0, 1.2 * sg, x0 + x + 1.0, 1.2 * sg)
    for pname, x, sg in ports:
        s.line(x, 2.5 * sg, x, 7.5 * sg)
        s.pin(x, 7.5 * sg, pname)
    lo, hi = min(xs), max(xs)
    if left:
        lo = left(s, lo)
    if right:
        hi = right(s, hi)
    s.mask(lo - 1.0, mask_y, "haupt", "-Q")
    return s


# ---------------------------------------------------------------- supply and conditioning
for nm, de, hyd in (("Pneumatic supply", "Druckluftquelle", False), ("Hydraulic supply", "Hydraulikquelle", True)):
    s = sym(nm, de)
    s.line(0, 7.5, 0, 2.5)
    s.circle(0, 0, 2.5)
    triangle(s, 0, 0.0, 1.3, True, hyd)
    s.pin(0, 7.5, "P"); s.mask(-6.0, -5.0, "haupt", "-Q")

s = sym("Filter", "Filter")
s.line(0, 7.5, 0, 3.5); s.line(0, -3.5, 0, -7.5)
diamond(s); s.line(-3.5, 0, 3.5, 0, dash=True)
s.pin(0, 7.5, "2"); s.pin(0, -7.5, "1"); s.mask(-6.0, -5.0, "haupt", "-F")

s = sym("Pressure regulator", "Druckregler")
s.line(0, 7.5, 0, 3.0); s.line(0, -3.0, 0, -7.5)
s.rect(-3.0, -3.0, 3.0, 3.0)
arrow(s, 0, -2.0, 0, 2.0)
zigzag(s, 3.0, 0, 8.0, 0, n=4, amp=1.0)
s.pin(0, 7.5, "2"); s.pin(0, -7.5, "1"); s.mask(-6.0, -5.0, "haupt", "-Q")

s = sym("Air service unit", "Wartungseinheit")
s.line(0, 7.5, 0, 5.0); s.line(0, -5.0, 0, -7.5)
s.poly([(-5, -5), (5, -5), (5, 5), (-5, 5)], closed=True, dash=True)
s.poly([(0, 3.0), (2.0, 1.0), (0, -1.0), (-2.0, 1.0)], closed=True)
s.line(0, 1.0, 0, -1.0)
s.text(0, -3.0, "FRL", 1.6)
s.pin(0, 7.5, "2"); s.pin(0, -7.5, "1"); s.mask(-7.0, -5.0, "haupt", "-Q")

s = sym("Tank", "Behälter")
s.line(0, 7.5, 0, -1.5)
s.poly([(-5.0, 0.0), (-5.0, -5.0), (5.0, -5.0), (5.0, 0.0)])
s.pin(0, 7.5, "T"); s.mask(-7.0, -5.0, "haupt", "-T")

s = sym("Exhaust", "Entlüftung")
s.line(0, 7.5, 0, 0.0)
s.poly([(-1.8, -3.0), (1.8, -3.0), (0, 0.0)], closed=True)
s.pin(0, 7.5, "R"); s.mask(-5.0, -5.0, "haupt", "-Q")

# ---------------------------------------------------------------- pumps, compressors, motors
def machine(name, de, hyd, pump, variable=False, ind="-P"):
    s = sym(name, de)
    s.line(0, 7.5, 0, 4.0); s.line(0, -4.0, 0, -7.5)
    s.circle(0, 0, 4.0)
    triangle(s, 0, 0.0, 1.8, pump, hyd)
    if variable:
        arrow(s, -4.5, -4.5, 4.5, 4.5, h=1.0)
    s.pin(0, 7.5, "P" if pump else "A"); s.pin(0, -7.5, "S" if pump else "T"); s.mask(-6.0, -5.0, "haupt", ind)


machine("Compressor", "Verdichter", False, True)
machine("Hydraulic pump fixed", "Hydropumpe, konstant", True, True)
machine("Hydraulic pump variable", "Hydropumpe, verstellbar", True, True, variable=True)
machine("Hydraulic motor", "Hydromotor", True, False, ind="-M")
machine("Pneumatic motor", "Druckluftmotor", False, False, ind="-M")

# ---------------------------------------------------------------- cylinders
def cylinder_body(s, x1=-5.0, x2=5.0):
    s.rect(x1, -5.0, x2, 3.0)


s = sym("Single-acting cylinder", "Zylinder, einfachwirkend (Federrückstellung)")
cylinder_body(s, -3.0, 3.0)
s.line(-3.0, -2.0, 3.0, -2.0); s.line(0, -2.0, 0, 6.5)
zigzag(s, 1.8, -1.5, 1.8, 2.5, n=3, amp=0.8)
s.line(0, -5.0, 0, -7.5); s.pin(0, -7.5, "A"); s.mask(-5.0, -5.0, "haupt", "-M")

s = sym("Double-acting cylinder", "Zylinder, doppeltwirkend")
cylinder_body(s)
s.line(-5.0, -1.0, 5.0, -1.0); s.line(0, -1.0, 0, 6.5)
s.line(-2.5, -5.0, -2.5, -7.5); s.pin(-2.5, -7.5, "A")
s.line(2.5, 3.0, 2.5, 7.5); s.pin(2.5, 7.5, "B"); s.mask(-7.0, -5.0, "haupt", "-M")

s = sym("Double-acting cylinder cushioned", "Zylinder, doppeltwirkend, Endlagendämpfung")
cylinder_body(s)
s.line(-5.0, -1.0, 5.0, -1.0); s.line(0, -1.0, 0, 6.5)
s.rect(-1.0, -3.2, 1.0, -1.0); s.rect(-1.0, -1.0, 1.0, 0.6)           # cushioning plungers both ends
s.line(-2.5, -5.0, -2.5, -7.5); s.pin(-2.5, -7.5, "A")
s.line(2.5, 3.0, 2.5, 7.5); s.pin(2.5, 7.5, "B"); s.mask(-7.0, -5.0, "haupt", "-M")

s = sym("Rotary actuator", "Schwenkantrieb")
s.rect(-5.0, -5.0, 5.0, 5.0)
s.arc(0, 0, 2.5, 40, 320)
arrowhead(s, 2.5 * math.cos(math.radians(320)), 2.5 * math.sin(math.radians(320)), 50.0, 1.2)
s.line(-2.5, -5.0, -2.5, -7.5); s.pin(-2.5, -7.5, "A")
s.line(2.5, -5.0, 2.5, -7.5); s.pin(2.5, -7.5, "B"); s.mask(-7.0, -5.0, "haupt", "-M")

# ---------------------------------------------------------------- directional valves
A, B, P, R, T = "A", "B", "P", "R", "T"
NC2 = dict(boxes=[[("flow", 5, 1, 5, -1)], [("stop", 5, 1), ("stop", 5, -1)]], ports=[(P, 5, 1), (A, 5, -1)])
valve("Valve 2/2 NC solenoid spring", "Wegeventil 2/2, in Ruhe gesperrt, Magnet, Feder", left=solenoid, right=spring, **NC2)
valve("Valve 2/2 NO solenoid spring", "Wegeventil 2/2, in Ruhe offen, Magnet, Feder",
      boxes=[[("stop", 5, 1), ("stop", 5, -1)], [("flow", 5, 1, 5, -1)]], ports=[(P, 5, 1), (A, 5, -1)],
      left=solenoid, right=spring)
valve("Valve 3/2 NC solenoid spring", "Wegeventil 3/2, in Ruhe gesperrt, Magnet, Feder",
      boxes=[[("flow", 2.5, -1, 5, 1), ("stop", 7.5, -1)], [("stop", 2.5, -1), ("flow", 5, 1, 7.5, -1)]],
      ports=[(A, 5, 1), (P, 2.5, -1), (R, 7.5, -1)], left=solenoid, right=spring)
valve("Valve 3/2 NO solenoid spring", "Wegeventil 3/2, in Ruhe offen, Magnet, Feder",
      boxes=[[("stop", 2.5, -1), ("flow", 5, 1, 7.5, -1)], [("flow", 2.5, -1, 5, 1), ("stop", 7.5, -1)]],
      ports=[(A, 5, 1), (P, 2.5, -1), (R, 7.5, -1)], left=solenoid, right=spring)
valve("Valve 3/2 NC pushbutton spring", "Wegeventil 3/2, in Ruhe gesperrt, Handtaster, Feder",
      boxes=[[("flow", 2.5, -1, 5, 1), ("stop", 7.5, -1)], [("stop", 2.5, -1), ("flow", 5, 1, 7.5, -1)]],
      ports=[(A, 5, 1), (P, 2.5, -1), (R, 7.5, -1)], left=push, right=spring)
valve("Valve 3/2 NC roller lever spring", "Wegeventil 3/2, in Ruhe gesperrt, Rollenhebel, Feder",
      boxes=[[("flow", 2.5, -1, 5, 1), ("stop", 7.5, -1)], [("stop", 2.5, -1), ("flow", 5, 1, 7.5, -1)]],
      ports=[(A, 5, 1), (P, 2.5, -1), (R, 7.5, -1)], left=roller, right=spring)
FOUR = [[("flow", 2.5, -1, 2.5, 1), ("flow", 7.5, 1, 7.5, -1)], [("flow", 2.5, -1, 7.5, 1), ("flow", 2.5, 1, 7.5, -1)]]
valve("Valve 4/2 solenoid spring", "Wegeventil 4/2, Magnet, Feder", boxes=FOUR,
      ports=[(A, 2.5, 1), (B, 7.5, 1), (P, 2.5, -1), (R, 7.5, -1)], left=solenoid, right=spring)
FIVE = [[("flow", 5, -1, 2.5, 1), ("flow", 7.5, 1, 7.5, -1)], [("flow", 5, -1, 7.5, 1), ("flow", 2.5, 1, 2.5, -1)]]
FIVE_PORTS = [(A, 2.5, 1), (B, 7.5, 1), (R, 2.5, -1), (P, 5, -1), ("S", 7.5, -1)]
valve("Valve 5/2 solenoid spring", "Wegeventil 5/2, Magnet, Feder", boxes=FIVE, ports=FIVE_PORTS,
      left=solenoid, right=spring)
valve("Valve 5/2 double solenoid", "Wegeventil 5/2, zwei Magnete (Impulsventil)", boxes=FIVE, ports=FIVE_PORTS,
      left=solenoid, right=solenoid_r)
valve("Valve 5/3 closed centre solenoid spring", "Wegeventil 5/3, Mittelstellung gesperrt, Magnet, Feder",
      boxes=[[("flow", 5, -1, 7.5, 1), ("flow", 2.5, 1, 2.5, -1)],
             [("stop", 2.5, 1), ("stop", 7.5, 1), ("stop", 2.5, -1), ("stop", 5, -1), ("stop", 7.5, -1)],
             [("flow", 5, -1, 2.5, 1), ("flow", 7.5, 1, 7.5, -1)]],
      ports=FIVE_PORTS, left=solenoid, right=spring)

# ---------------------------------------------------------------- non-return, flow and pressure
s = sym("Check valve", "Rückschlagventil")
s.line(0, -7.5, 0, -3.0); s.line(0, 7.5, 0, 1.2)
s.circle(0, 0.0, 1.2)
s.poly([(-1.8, -3.0), (0, -1.2), (1.8, -3.0)])
s.pin(0, -7.5, "1"); s.pin(0, 7.5, "2"); s.mask(-5.0, -5.0, "haupt", "-Q")

s = sym("Throttle valve", "Drosselventil")
s.line(0, 7.5, 0, 1.0); s.line(0, -1.0, 0, -7.5)
s.arc(0, 4.0, 3.0, 240, 300); s.arc(0, -4.0, 3.0, 60, 120)
s.pin(0, 7.5, "2"); s.pin(0, -7.5, "1"); s.mask(-5.0, -5.0, "haupt", "-Q")

s = sym("Throttle valve adjustable", "Drosselventil, einstellbar")
s.line(0, 7.5, 0, 1.0); s.line(0, -1.0, 0, -7.5)
s.arc(0, 4.0, 3.0, 240, 300); s.arc(0, -4.0, 3.0, 60, 120)
arrow(s, -4.0, -4.5, 4.0, 4.5, h=1.0)
s.pin(0, 7.5, "2"); s.pin(0, -7.5, "1"); s.mask(-6.0, -5.0, "haupt", "-Q")

s = sym("Shuttle valve", "Wechselventil (ODER)")
s.rect(-5.0, -2.5, 5.0, 2.5)
s.circle(0, 0.0, 1.2)
s.line(-2.5, -2.5, -2.5, -7.5); s.line(2.5, -2.5, 2.5, -7.5); s.line(0, 2.5, 0, 7.5)
s.pin(-2.5, -7.5, "A"); s.pin(2.5, -7.5, "B"); s.pin(0, 7.5, "X"); s.mask(-7.0, -5.0, "haupt", "-Q")

s = sym("Dual-pressure valve", "Zweidruckventil (UND)")
s.rect(-5.0, -2.5, 5.0, 2.5)
s.poly([(-2.5, -2.5), (0, 0.0), (2.5, -2.5)])
s.line(-2.5, -2.5, -2.5, -7.5); s.line(2.5, -2.5, 2.5, -7.5); s.line(0, 2.5, 0, 7.5)
s.pin(-2.5, -7.5, "A"); s.pin(2.5, -7.5, "B"); s.pin(0, 7.5, "X"); s.mask(-7.0, -5.0, "haupt", "-Q")

s = sym("Pressure relief valve", "Druckbegrenzungsventil")
s.line(0, 7.5, 0, 3.0); s.line(0, -3.0, 0, -7.5)
s.rect(-3.0, -3.0, 3.0, 3.0)
arrow(s, -1.5, -2.5, -1.5, 2.5, h=1.0)
zigzag(s, 3.0, 0, 8.0, 0, n=4, amp=1.0)
s.pin(0, 7.5, "P"); s.pin(0, -7.5, "T"); s.mask(-6.0, -5.0, "haupt", "-Q")

s = sym("Pressure gauge", "Manometer")
s.line(0, -7.5, 0, -3.5)
s.circle(0, 0.0, 3.5)
arrow(s, 0, 0, 2.2, 2.2, h=0.9)
s.pin(0, -7.5, "P"); s.mask(-5.5, -5.0, "haupt", "-B")


# ---------------------------------------------------------------- output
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
    reg = [e for e in reg if os.path.exists(os.path.join(OUT, e["symbol"]))]
    known = {e["symbol"] for e in reg}
    reg += [w for w in written if w["symbol"] not in known]
    reg.sort(key=lambda e: e["symbol"])
    with open(REGISTER, "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False)
    print("%d new symbols written, %d registered in total" % (len(written), len(reg)))


if __name__ == "__main__":
    main()
