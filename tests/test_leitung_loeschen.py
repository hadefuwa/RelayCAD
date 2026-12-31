"""A wire that drew itself stays deleted until one of its two symbols is moved."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
from relaycad.electrical import logic as L
from relaycad.model.core import BlockReferenz, Klemme, Leitung, Verbindungspunkt

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def pin(y, richtung):
    return Verbindungspunkt(0.0, y, "P", 2.0, 0.0, "Arial", tag="VP1", prompt="Pin 1", wert="P", sichtbar=True,
                            layer="0", farbe="#c29bff", eig_farbe=False, staerke=0.25, radius=0.5,
                            richtungen=[richtung])


def leitungen(els):
    return [e for e in els if isinstance(e, Leitung)]


oben = BlockReferenz(50.0, 100.0, "A", [pin(0.0, 270)])
unten = BlockReferenz(50.0, 60.0, "B", [pin(0.0, 90)])
els = [oben, unten]
L.leitungen_automatisch(els)
check(len(leitungen(els)) == 1, "facing pins are wired")


def loeschen():
    w = leitungen(els)[0]
    L.auto_leitungen_sperren(els, [w])
    els.remove(w)
    L.leitungen_automatisch(els)


loeschen()
L.leitungen_automatisch(els)
check(not leitungen(els), "a deleted wire stays deleted")

# survives saving and loading
h = type("H", (), {})()
h._dict_zu_element = lambda d: A.CadApp._dict_zu_element(h, d)
neu = [h._dict_zu_element(e.to_dict()) for e in els]
L.leitungen_automatisch(neu)
check(len(neu) == 2 and not leitungen(neu), "still deleted after reload")

unten.verschieben(20.0, 0.0)
L.leitungen_automatisch(els)
unten.verschieben(-20.0, 0.0)
L.leitungen_automatisch(els)
check(len(leitungen(els)) == 1, "moving a symbol away and back wires it again")

loeschen()
els.append(Leitung(50.0, 100.0, 50.0, 60.0))        # drawn again by hand
L.leitungen_automatisch(els)
check(len(leitungen(els)) == 1 and L.SPERRE not in oben.attribute and L.SPERRE not in unten.attribute,
      "a hand-drawn wire is kept and clears the note")

# two terminals: the note goes into the terminal values and survives reload
k = [Klemme(10.0, 100.0), Klemme(10.0, 60.0)]
L.leitungen_automatisch(k)
check(len(leitungen(k)) == 1, "terminals are wired")
if leitungen(k):
    w = leitungen(k)[0]
    L.auto_leitungen_sperren(k, [w])
    k.remove(w)
    neu = [h._dict_zu_element(e.to_dict()) for e in k]
    L.leitungen_automatisch(neu)
    check(not leitungen(neu), "terminals: still deleted after reload")
print("OK     test_leitung_loeschen - OK (%d Pruefungen)" % ok)
