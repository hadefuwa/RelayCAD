"""C2 revision marker: cloud around a changed area plus a triangle with the revision index."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.electrical import revisionsmarke as R
from relaycad.model.core import Polylinie, Text

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


rev = {"rev": [{"stand": "A", "aenderung": "x"}, {"stand": "", "aenderung": ""}, {"stand": "B", "aenderung": "y"}, {}]}
check(R.letzte_revision(rev) == "B", "last filled index")
check(R.letzte_revision({}) == "" and R.letzte_revision({"rev": [{"stand": ""}]}) == "", "no revision")
bb = (10.0, 10.0, 50.0, 30.0)
m = R.marke_erzeugen(bb, "B", layer="E_X", farbe="#fff")
check([type(e) for e in m] == [Polylinie, Polylinie, Text], "cloud, triangle and letter")
w, d, t = m
x1, y1, x2, y2 = w.bbox()
check(x1 < 10 - 3 and y1 < 10 - 3 and x2 > 50 + 3 and y2 > 30 + 3, "cloud encloses the area with a margin and bulges outward")
check(w.geschlossen and len(w.punkte) > 40, "closed cloud made of scallops")
check(len(d.punkte) == 3 and d.geschlossen, "triangle")
tx1, ty1, tx2, ty2 = d.bbox()
check(tx1 >= x2 - 0.5 or ty1 >= y2 - 0.5, "triangle sits outside the cloud (upper right)")
check(t.inhalt == "B" and tx1 < t.x < tx2, "letter is inside the triangle's width")
check(all(e.layer == "E_X" for e in m), "layer passes through")
check(w.staerke == 0.35, "default line weight")
check(len(R.marke_erzeugen(bb, "")) == 2, "no revision letter: no text")
check(len(R.wolke_punkte((0, 0, 4, 4))) >= 12, "small area still gets a cloud")
print("OK (%d Pruefungen)" % ok)
