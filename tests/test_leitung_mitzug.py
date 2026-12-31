"""Wires stay connected to a symbol that is moved."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.electrical import logic as L
from relaycad.model.core import BlockReferenz, Leitung, Verbindungspunkt

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def pin(y, richtung):
    return Verbindungspunkt(0.0, y, "P", 2.0, 0.0, "Arial", tag="VP1", prompt="Pin 1", wert="P", sichtbar=True,
                            layer="0", farbe="#c29bff", eig_farbe=False, staerke=0.25, radius=0.5,
                            richtungen=[richtung])


def w(els):
    return sorted(tuple(sorted([(round(l.x1, 2), round(l.y1, 2)), (round(l.x2, 2), round(l.y2, 2))]))
                  for l in els if isinstance(l, Leitung))


oben = BlockReferenz(50.0, 100.0, "A", [pin(0.0, 270)])
unten = BlockReferenz(50.0, 60.0, "B", [pin(0.0, 90)])
els = [oben, unten]
L.leitungen_automatisch(els)


def schieben(obj, dx, dy, schritte=1):
    zug = L.Mitzug(els, [obj])
    for n in range(1, schritte + 1):
        obj.verschieben(dx / schritte, dy / schritte)
        zug.anwenden(dx * n / schritte, dy * n / schritte)
        L.leitungen_automatisch(els)
    zug.fertig()
    L.leitungen_automatisch(els)


schieben(unten, 20.0, 0.0, schritte=4)
check(w(els) == [((50.0, 80.0), (50.0, 100.0)), ((50.0, 80.0), (70.0, 80.0)), ((70.0, 60.0), (70.0, 80.0))],
      "moved sideways: the wire bends and stays connected: %r" % w(els))
schieben(unten, 10.0, 0.0)
check(len(w(els)) == 3 and ((50.0, 80.0), (80.0, 80.0)) in w(els), "moving again adds no pieces: %r" % w(els))
schieben(unten, -30.0, 0.0)
check(w(els) == [((50.0, 60.0), (50.0, 100.0))], "moved back: one straight wire: %r" % w(els))
schieben(unten, 0.0, -20.0)
check(w(els) == [((50.0, 40.0), (50.0, 100.0))], "moved along the wire: just longer: %r" % w(els))
schieben(oben, 15.0, 5.0)
check(any((65.0, 105.0) in s for s in w(els)) and any((50.0, 40.0) in s for s in w(els)),
      "moving the other symbol keeps both ends: %r" % w(els))
print("OK     test_leitung_mitzug - OK (%d Pruefungen)" % ok)
