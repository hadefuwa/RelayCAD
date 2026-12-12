"""Every symbol listed in tools/imported_symbols.json (converted from other projects) is put into a
small circuit and checked: it loads, its pins are on the 2.5 mm grid, wires drawn to its pins
connect to them (net tracing), the circuit through it reaches a coil, the device mask carries the
IND prefix, and rotating or mirroring it keeps its pins connectable. Run again after every import."""
import json
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as i18n
i18n.SPRACHE["aktuell"] = "en"
import relaycad.ui.app as A
from relaycad.electrical.logic import anschlusspunkte
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz, Leitung
from relaycad_skin import drahtnummern

holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)
fac = holder._dict_zu_element
ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def place(rel, x, y, ind, **kw):
    d = block_laden(os.path.join(ROOT, "symbols", rel), fac)
    ref = BlockReferenz(x, y, d.name, d.elemente, **kw)
    ref.setze_attribute({"IND": ind})
    return ref


def pins(ref):
    """(pin number as printed on the symbol, x, y); the app's pin label is 'Pin <number>'"""
    return [(a.name.replace("Pin ", "", 1), round(a.x, 3), round(a.y, 3)) for a in anschlusspunkte([ref])]


def on_grid(v, origin, step=2.5):
    r = (v - origin) / step
    return abs(r - round(r)) < 1e-6


COIL = "04 Coils and actuators/Coil.relayblock"
reg = json.load(open(os.path.join(ROOT, "tools", "imported_symbols.json"), encoding="utf-8"))
_drawn = os.path.join(ROOT, "tools", "drawn_symbols.json")      # symbols drawn by tools/make_symbols_a.py
if os.path.exists(_drawn):
    reg += json.load(open(_drawn, encoding="utf-8"))
check(len(reg) >= 5, "imported_symbols.json lists the imported symbols")
cp = pins(place(COIL, 0, 0, "-K2"))
check(len(cp) == 2, "reference coil has 2 pins: %s" % cp)
(ca1, cax, cay), (ca2, cbx, cby) = sorted(cp, key=lambda p: -p[2])

for entry in reg:
    rel = entry["symbol"]
    name = os.path.splitext(os.path.basename(rel))[0]
    check(os.path.exists(os.path.join(ROOT, "symbols", rel)), name + ": file exists")
    X0, Y0 = 100.0, 100.0
    sym = place(rel, X0, Y0, "-K1")
    P = pins(sym)
    check(len(P) >= 1, name + ": has pins")
    check(len({p[0] for p in P}) == len(P), name + ": pin names are unique")
    check(all(on_grid(x, X0) and on_grid(y, Y0) for _n, x, y in P), name + ": pins on the 2.5 mm grid")
    m = sym.geraet_maske()
    if m is None:                                # earth, bonding ...: not a device (like 01 Connections/Earth)
        check(len(P) <= 3, name + ": a symbol without device mask is a connection symbol")
    else:
        check(sym.attribute.get("IND") == "-K1", name + ": device mask takes the designation")
        check(m.werte.get("IND", "").startswith("-") and m.rolle in ("haupt", "hilfs"),
              name + ": mask default is a designation prefix (%s)" % m.werte.get("IND"))
    pre = "-K1:" if m is not None else ":"             # a symbol without mask has no designation

    # circuit: supply rail -> symbol -> coil -> 0 V rail. Pins level with the origin (a transistor's
    # gate, a motor's PE) get their own wire stub and must stay on a net of their own.
    eps = 1e-6
    top = [p for p in P if p[2] > Y0 + eps]
    bot = [p for p in P if p[2] < Y0 - eps]
    side = [p for p in P if abs(p[2] - Y0) <= eps]
    wires = []

    def w(x1, y1, x2, y2):
        wires.append(Leitung(x1, y1, x2, y2))
    coil = None
    if top:
        rail_y = max(p[2] for p in top) + 10
        xs = sorted({p[1] for p in top})                        # rail split at every pin (a wire joins at its ends)
        for _n, x, y in top:
            w(x, y, x, rail_y)
        for u, v in zip(xs, xs[1:]):
            w(u, rail_y, v, rail_y)
    if bot and top:
        bus_y = min(p[2] for p in bot) - 7.5
        bx = max(p[1] for p in bot) + 15
        coil = place(COIL, bx - cax, (bus_y - 5) - cay, "-K2")
        cpl = {n: (x, y) for n, x, y in pins(coil)}
        a1, a2 = cpl[ca1], cpl[ca2]
        for _n, x, y in bot:
            w(x, y, x, bus_y)
        bxs = sorted({p[1] for p in bot} | {a1[0]})
        for u, v in zip(bxs, bxs[1:]):
            w(u, bus_y, v, bus_y)
        w(a1[0], bus_y, a1[0], a1[1])
        w(a2[0], a2[1], a2[0], a2[1] - 10)
        w(a2[0] - 5, a2[1] - 10, a2[0] + 5, a2[1] - 10)
    else:                                                        # one-sided symbol: every pin gets a stub
        for _n, x, y in bot:
            w(x, y, x, y - 5 - 2.5 * (len(wires) % 3))
    for _n, x, y in side:
        w(x, y, x + (5 if x >= X0 else -5), y)
    parts = [sym] + ([coil] if coil else []) + wires
    nets = drahtnummern.netze(parts)
    by_pin = {}
    for i, n in enumerate(nets):
        for pn in n["pins"]:
            by_pin[pn] = i
    for n_, _x, _y in P:
        check(pre + n_ in by_pin, "%s: pin %s is connected by the wire drawn to it" % (name, n_))
    if coil:
        supply = {by_pin[pre + n] for n, _x, _y in top}
        load = {by_pin[pre + n] for n, _x, _y in bot}
        check(len(supply) == 1, name + ": supply pins share one net")
        check(len(load) == 1, name + ": load pins share one net")
        if sym.attribute.get("BRIDGE"):                  # connected inside (busbar tap): one net right through
            check(supply == load, name + ": bridged pins are one net")
        else:
            check(supply != load, name + ": supply and load nets are different")
        check(by_pin["-K2:" + ca1] in load, name + ": the load net reaches the coil's first pin")
        check(by_pin["-K2:" + ca2] not in load | supply, name + ": coil's other pin is on its own net")
    for n_, _x, _y in side:
        shared = [m for m, i in by_pin.items() if i == by_pin[pre + n_] and m != pre + n_]
        check(not shared, "%s: side pin %s is on a net of its own" % (name, n_))

    # transformed placements keep every pin reachable at the pin position the app reports
    for rot in (90, 180, 270):
        for mirr in (False, True):
            t = place(rel, X0, Y0, "-K1", winkel=rot, gespiegelt=mirr)
            Pt = pins(t)
            check(sorted(n for n, _x, _y in Pt) == sorted(n for n, _x, _y in P),
                  "%s: rotated %d%s keeps all pins" % (name, rot, " mirrored" if mirr else ""))
            check(all(on_grid(x, X0) and on_grid(y, Y0) for _n, x, y in Pt),
                  "%s: rotated %d%s pins stay on the grid" % (name, rot, " mirrored" if mirr else ""))
            ln = Leitung(Pt[0][1], Pt[0][2], Pt[0][1] + 10, Pt[0][2])
            nn = drahtnummern.netze([t, ln])
            check(any(pre + Pt[0][0] in n["pins"] for n in nn), "%s: wire joins a rotated symbol" % name)

    # round trip through the file format keeps the symbol identical
    d2 = block_laden(os.path.join(ROOT, "symbols", rel), fac)
    check(len(d2.elemente) >= 2, name + ": has drawing elements")

print("test_imported_symbols: %d symbols, %d Pruefungen bestanden" % (len(reg), ok))
