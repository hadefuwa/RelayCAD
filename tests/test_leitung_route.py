"""Wire tool: right-angle routing between two connection points."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model.core import Leitung, Verbindung, Verbindungspunkt
from relaycad.electrical.logic import leitung_route, vollstaendige_leitungen

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def pfad(els):
    """All wire segments (wires + corner arms) as (x1, y1, x2, y2)."""
    out = []
    for e in els:
        if isinstance(e, Leitung):
            out.append((e.x1, e.y1, e.x2, e.y2))
        else:
            out.extend((l.x1, l.y1, l.x2, l.y2) for l in e.aufgeloest())
    return out


def rechtwinklig(segs):
    return all(abs(a - c) < 1e-6 or abs(b - d) < 1e-6 for a, b, c, d in segs)


def zusammenhaengend(segs, p1, p2):
    """The segments form one chain from p1 to p2 (flood fill over shared end points)."""
    pts = {(round(a, 4), round(b, 4)) for a, b, c, d in segs} | {(round(c, 4), round(d, 4)) for a, b, c, d in segs}
    start = (round(p1[0], 4), round(p1[1], 4))
    ziel = (round(p2[0], 4), round(p2[1], 4))
    gesehen, offen = {start}, [start]
    while offen:
        p = offen.pop()
        for a, b, c, d in segs:
            u, v = (round(a, 4), round(b, 4)), (round(c, 4), round(d, 4))
            for q, r in ((u, v), (v, u)):
                if q == p and r not in gesehen:
                    gesehen.add(r); offen.append(r)
    return ziel in gesehen and start in pts


def pruefe(x1, y1, x2, y2, name, ecken=None):
    els = leitung_route(x1, y1, x2, y2, 5.0)
    segs = pfad(els)
    check(rechtwinklig(segs), name + ": nur waagerecht/senkrecht")
    check(zusammenhaengend(segs, (x1, y1), (x2, y2)), name + ": durchgehende Verbindung von Pin zu Pin")
    # both pins as connection points: every wire must count as "connected at both ends"
    anker = [Verbindungspunkt(x1, y1), Verbindungspunkt(x2, y2)]
    liste = anker + els
    leit = [e for e in els if isinstance(e, Leitung)]
    check(all(id(l) in vollstaendige_leitungen(liste) for l in leit), name + ": alle Leitungen haben an beiden Enden Gegenstellen")
    if ecken is not None:
        check(sum(isinstance(e, Verbindung) for e in els) == ecken, name + ": %d Ecken" % ecken)
    return els


# the lesson case: pin 4 (bottom of the breaker) to N of the supply, 6 mm to the right and 30 mm lower
els = pruefe(100.0, 80.0, 106.0, 50.0, "Z senkrecht", ecken=2)
ecken = [e for e in els if isinstance(e, Verbindung)]
check(all(abs(e.y % 5.0) < 1e-6 or abs(e.y % 5.0 - 5.0) < 1e-6 for e in ecken), "waagerechter Lauf liegt auf einer Rasterlinie")
pruefe(100.0, 80.0, 70.0, 88.0, "Z waagerecht", ecken=2)
pruefe(100.0, 80.0, 70.0, 83.0, "Z waagerecht, kleiner Versatz", ecken=2)
pruefe(100.0, 80.0, 100.0, 50.0, "gerade senkrecht", ecken=0)
pruefe(100.0, 80.0, 130.0, 80.0, "gerade waagerecht", ecken=0)
pruefe(100.0, 80.0, 102.0, 50.0, "Z mit 2 mm Versatz (Pins aus dem Beispiel)", ecken=2)
pruefe(100.0, 80.0, 104.0, 76.0, "Z mit kurzen Armen (4 x 4 mm)", ecken=2)
e = leitung_route(100.0, 80.0, 100.4, 79.6, 5.0)
check(len(e) == 1 and isinstance(e[0], Leitung), "zu nah: eine gerade Leitung")
pruefe(100.0, 80.0, 94.0, 50.0, "Z nach links", ecken=2)

# the tutorials count a routed wire once (however many pieces it has), straight wires one each
import types
from relaycad_skin.tutorial import Tutorial
def zaehle(els):
    t = types.SimpleNamespace(_liste=lambda: els)
    return Tutorial._anzahl_leitungen(t)
check(zaehle(leitung_route(100.0, 80.0, 106.0, 50.0, 5.0)) == 1, "Z-Leitung zaehlt als eine")
check(zaehle(leitung_route(100.0, 80.0, 104.0, 76.0, 5.0)) == 1, "L-Leitung zaehlt als eine")
check(zaehle(leitung_route(100.0, 80.0, 105.0, 50.0, 5.0)) == 1, "Z mit 5 mm (Pfeilenden fallen zusammen) zaehlt als eine")
gesamt = (leitung_route(100.0, 80.0, 106.0, 50.0, 5.0) + leitung_route(0.0, 80.0, 0.0, 50.0, 5.0)
          + leitung_route(40.0, 80.0, 50.0, 40.0, 5.0))
check(zaehle(gesamt) == 3, "drei Leitungen (Z, gerade, Z) zaehlen als drei")
# tight offsets: nothing sticks out beyond the two pins
for (a, b, c, d) in [(100.0, 80.0, 102.0, 50.0), (100.0, 80.0, 101.4, 50.0), (100.0, 80.0, 104.0, 50.0), (100.0, 80.0, 70.0, 82.0)]:
    segs = pfad(leitung_route(a, b, c, d, 5.0))
    xs = [v for s_ in segs for v in (s_[0], s_[2])]; ys = [v for s_ in segs for v in (s_[1], s_[3])]
    check(min(xs) >= min(a, c) - 1e-6 and max(xs) <= max(a, c) + 1e-6 and min(ys) >= min(b, d) - 1e-6 and max(ys) <= max(b, d) + 1e-6,
          "kein Ueberstand bei kleinem Versatz %s" % ((a, b, c, d),))
check(all(abs(l.x1 - l.x2) + abs(l.y1 - l.y2) > 1e-6 for l in leitung_route(100.0, 80.0, 102.0, 50.0, 5.0) if isinstance(l, Leitung)), "keine Leitung mit Laenge 0")
from relaycad.model.core import Verbindung as _V
_v = _V(0, 0, arme=[0, 90], punkt=False, arm=1.0)
check(abs(_v.anschluesse()[0][0] - 1.0) < 1e-9 and "arm" in _v.to_dict() and "arm" not in _V(0, 0, arme=[0, 90]).to_dict(), "arm-Laenge je Verbindung, nur gespeichert wenn gesetzt")
print("OK     test_leitung_route - OK (%d Pruefungen)" % ok)
