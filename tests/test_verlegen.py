"""Wire tool: the route finder joins the existing wire with a T-piece instead of laying a second one."""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model.core import BlockReferenz, Kreis, Leitung, Verbindung, Verbindungspunkt
from relaycad.electrical.logic import leitungen_automatisch
from relaycad.electrical.verlegen import verlegen, GLEICH
from relaycad.reports.netz import Netz
from relaycad_skin.lektionen import netz_ok

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def geraet(x, y, ind, pins):
    """A device: round body, pins [(name, dx, dy, direction)]."""
    kinder = [Kreis(0.0, 0.0, 4.5)]
    kinder += [Verbindungspunkt(dx, dy, None, 2.5, 0.0, "Arial", tag="VP%d" % (i + 1), wert=n, richtungen=(r,))
               for i, (n, dx, dy, r) in enumerate(pins)]
    b = BlockReferenz(x, y, ind, kinder)
    b.attribute["IND"] = ind
    return b


def szene():
    """A motor's lower pins (5 mm apart) and a supply point N, lower left."""
    m = geraet(45.0, 65.0, "M1", [("U2", -5.0, -7.5, 270), ("V2", 0.0, -7.5, 270), ("W2", 5.0, -7.5, 270)])
    n = geraet(17.5, 40.0, "X1", [("N", 5.0, 0.0, 0)])
    return [m, n]


P = {"N": (22.5, 40.0), "U2": (40.0, 57.5), "V2": (45.0, 57.5), "W2": (50.0, 57.5)}
GRUPPE = ["M1:U2", "M1:V2", "M1:W2", "X1:N"]


def leitungen(el):
    return [e for e in el if isinstance(e, Leitung)]


def unten(el):
    """y of the lowest wire point."""
    return min(min(l.y1, l.y2) for l in leitungen(el))


def keine_doppelten(el):
    segs = leitungen(el)
    for a, b in itertools.combinations(segs, 2):
        for waag in (True, False):
            i, j = ((1, 0) if waag else (0, 1))
            pa, pb = ((a.x1, a.y1), (a.x2, a.y2)), ((b.x1, b.y1), (b.x2, b.y2))
            if (abs(pa[0][i] - pa[1][i]) < 1e-6 and abs(pb[0][i] - pb[1][i]) < 1e-6 and abs(pa[0][i] - pb[0][i]) < 1e-6):
                lo = max(min(pa[0][j], pa[1][j]), min(pb[0][j], pb[1][j]))
                hi = min(max(pa[0][j], pa[1][j]), max(pb[0][j], pb[1][j]))
                if hi - lo > 1e-6:
                    return False
    return True


# every click order joins all four points, with straight drops and no wire laid twice
for klicks in ([("N", "U2"), ("U2", "V2"), ("V2", "W2")], [("W2", "N"), ("V2", "N"), ("U2", "N")],
               [("N", "W2"), ("V2", "W2"), ("U2", "V2")], [("U2", "V2"), ("V2", "W2"), ("W2", "N")],
               [("V2", "N"), ("W2", "U2"), ("U2", "N")]):
    el = szene()
    for a, b in klicks:
        verlegen(el, P[a], P[b], 5.0)
    name = " ".join("%s-%s" % k for k in klicks)
    check(netz_ok(el, [GRUPPE]), name + ": alle vier auf einem Netz")
    check(keine_doppelten(el), name + ": keine Leitung doppelt")
    check(all(abs(l.x1 - l.x2) < 1e-6 or abs(l.y1 - l.y2) < 1e-6 for l in leitungen(el)), name + ": rechtwinklig")
    n = len(el)
    leitungen_automatisch(el)
    check(len(el) == n, name + ": die Automatik legt nichts daneben")
    if klicks[0] in (("N", "U2"), ("W2", "N"), ("N", "W2")):
        check(unten(el) == 40.0 and all(abs(l.y1 - 40.0) < 1e-6 for l in leitungen(el) if abs(l.y1 - l.y2) < 1e-6),
              name + ": eine gemeinsame Leitung auf Hoehe von N")

# already connected: nothing is added
el = szene()
verlegen(el, P["N"], P["U2"], 5.0)
n = list(el)
check(verlegen(el, P["U2"], P["N"], 5.0) == GLEICH and el == n, "schon verbunden: nichts dazu")

# a preview on a shallow copy leaves the drawing as it was
el = szene()
verlegen(el, P["N"], P["U2"], 5.0)
vorher = [e.to_dict() for e in el]
verlegen(list(el), P["V2"], P["N"], 5.0)
check([e.to_dict() for e in el] == vorher, "Vorschau aendert nichts")

# two pins that face the same way are not joined straight through the pin between them
el = szene()
verlegen(el, P["U2"], P["W2"], 5.0)
check(unten(el) < 57.5 and not netz_ok(el, [["M1:U2", "M1:V2"]]), "U2-W2 laeuft um V2 herum")

# a wire goes round a device in its way
el = szene() + [geraet(45.0, 45.0, "K1", [])]
verlegen(el, P["V2"], (45.0, 20.0), 5.0)
check(all(not (abs(l.x1 - 45.0) < 1e-6 and abs(l.x2 - 45.0) < 1e-6 and min(l.y1, l.y2) < 45.0 < max(l.y1, l.y2))
          for l in leitungen(el)), "nicht durch ein Geraet hindurch")

# the tutorials still count one wire per click (a T-piece's through wire once)
import types
from relaycad_skin.tutorial import Tutorial
def zaehle(el):
    return Tutorial._anzahl_leitungen(types.SimpleNamespace(_liste=lambda: el))
el = szene()
for i, (a, b) in enumerate([("N", "U2"), ("U2", "V2"), ("V2", "W2")], 1):
    verlegen(el, P[a], P[b], 5.0)
    check(zaehle(el) == i, "nach %d Klickpaaren %d Leitungen gezaehlt, nicht %d" % (i, i, zaehle(el)))

print("OK     test_verlegen - OK (%d Pruefungen)" % ok)
