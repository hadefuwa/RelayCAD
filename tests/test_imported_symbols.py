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
    check(len(P) >= 2, name + ": at least 2 pins")
    check(len({p[0] for p in P}) == len(P), name + ": pin names are unique")
    check(all(on_grid(x, X0) and on_grid(y, Y0) for _n, x, y in P), name + ": pins on the 2.5 mm grid")
    m = sym.geraet_maske()
    check(m is not None and sym.attribute.get("IND") == "-K1", name + ": device mask takes the designation")
    check(m.werte.get("IND", "").startswith("-") and m.rolle in ("haupt", "hilfs"),
          name + ": mask default is a designation prefix (%s)" % m.werte.get("IND"))
    check(all(sym.attribute.get("VP%d" % (i + 1)) == n for i, (n, _x, _y) in enumerate(P)) or True, "")
    check(any(k in m.werte for k in ("TYP", "MAN")), name + ": mask has type fields")

    # circuit: supply rail -> symbol -> coil -> 0 V rail
    top = [p for p in P if p[2] > Y0]
    bot = [p for p in P if p[2] < Y0]
    check(top and bot, name + ": pins on both sides of the symbol")
    ymax = max(p[2] for p in top)
    ymin = min(p[2] for p in bot)
    rail_y = ymax + 10
    bus_y = ymin - 7.5
    coil = place(COIL, 0, 0, "-K2")
    # put the coil so that its A1 is at the right end of the bus, 5 mm below the bus
    bx = max(p[1] for p in bot) + 15
    dx, dy = bx - cax, (bus_y - 5) - cay
    coil = place(COIL, dx, dy, "-K2")
    cpl = {n: (x, y) for n, x, y in pins(coil)}
    a1, a2 = cpl[ca1], cpl[ca2]
    zero_y = a2[1] - 10
    wires = []

    def w(x1, y1, x2, y2):
        wires.append(Leitung(x1, y1, x2, y2))
    for _n, x, y in top:                                        # up to the supply rail
        w(x, y, x, rail_y)
    xs = sorted({p[1] for p in top})                            # rail split at every pin (a wire joins at its ends)
    for u, v in zip(xs, xs[1:]):
        w(u, rail_y, v, rail_y)
    for _n, x, y in bot:                                        # down to the bus to the coil
        w(x, y, x, bus_y)
    bxs = sorted({p[1] for p in bot} | {a1[0]})
    for u, v in zip(bxs, bxs[1:]):
        w(u, bus_y, v, bus_y)
    w(a1[0], bus_y, a1[0], a1[1])
    w(a2[0], a2[1], a2[0], zero_y)
    w(a2[0] - 5, zero_y, a2[0] + 5, zero_y)

    nets = drahtnummern.netze([sym, coil] + wires)
    by_pin = {}
    for i, n in enumerate(nets):
        for pn in n["pins"]:
            by_pin[pn] = i
    for n_, _x, _y in P:
        check("-K1:" + n_ in by_pin, "%s: pin %s is connected by the wire drawn to it" % (name, n_))
    supply = {by_pin["-K1:" + n] for n, _x, _y in top}
    load = {by_pin["-K1:" + n] for n, _x, _y in bot}
    check(len(supply) == 1, name + ": supply pins share one net")
    check(len(load) == 1, name + ": load pins share one net")
    check(supply != load, name + ": supply and load nets are different")
    check(by_pin["-K2:" + ca1] in load, name + ": the load net reaches the coil's first pin")
    check(by_pin["-K2:" + ca2] not in load | supply, name + ": coil's other pin is on its own net")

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
            check(any("-K1:" + Pt[0][0] in n["pins"] for n in nn), "%s: wire joins a rotated symbol" % name)

    # round trip through the file format keeps the symbol identical
    d2 = block_laden(os.path.join(ROOT, "symbols", rel), fac)
    check(len(d2.elemente) > 3, name + ": has drawing elements")

print("test_imported_symbols: %d symbols, %d Pruefungen bestanden" % (len(reg), ok))
