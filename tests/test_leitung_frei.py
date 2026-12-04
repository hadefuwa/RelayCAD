"""Free (manual) wire tool: grid-snapped points, no connection points needed."""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model.core import Leitung, Verbindung
from relaycad.ui.app import CadApp, ELEKTRO_WERKZEUGE

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


class Var:
    def __init__(self, v): self.v = v
    def get(self): return self.v
    def set(self, v): self.v = v


a = types.SimpleNamespace()
a.elemente = []
a.letzter_punkt = None
a.status = Var("")
a._ist_layout = lambda: False
a._snapshot = lambda: None
a._ziel_liste = lambda: a.elemente
a._elektro_layer = lambda n: "E"
a._clear_temp = lambda: None
a.view = {"zoom": 1.0}
for _n in ("_frei_ende_auf_leitung", "_frei_t_verbindung"):
    setattr(a, _n, getattr(CadApp, _n).__get__(a))
a.redraw = lambda: None
klick = lambda x, y: CadApp._leitung_frei_klick(a, x, y)

check("leitung_frei" in ELEKTRO_WERKZEUGE, "Werkzeug registriert")
klick(10.0, 10.0)
check(a.elemente == [] and a.letzter_punkt == (10.0, 10.0), "erster Klick setzt nur den Startpunkt")
klick(10.0, 40.0)
check(len(a.elemente) == 1 and isinstance(a.elemente[0], Leitung), "zweiter Klick erzeugt eine Leitung")
l = a.elemente[0]
check((l.x1, l.y1, l.x2, l.y2) == (10.0, 10.0, 10.0, 40.0) and l.layer == "E", "Leitung ohne Anschlusspunkte, richtige Koordinaten")
klick(35.0, 40.0)
check(len(a.elemente) == 2 and (a.elemente[1].x1, a.elemente[1].y1) == (10.0, 40.0), "Linienzug: naechstes Segment startet am letzten Punkt")
klick(35.0, 40.0)
check(len(a.elemente) == 2, "gleicher Punkt erzeugt nichts")
a.letzter_punkt = None                    # ESC ends the chain
klick(0.0, 0.0)
check(len(a.elemente) == 2 and a.letzter_punkt == (0.0, 0.0), "nach ESC beginnt eine neue Kette")
a._ist_layout = lambda: True
klick(5.0, 5.0)
check(len(a.elemente) == 2, "im Layout keine Leitung")
# a wire that ends on another wire: it splits it and gets a junction (T-piece)
a._ist_layout = lambda: False
b = a.elemente
b.clear(); a.letzter_punkt = None
b.append(Leitung(0.0, 0.0, 100.0, 0.0, layer="E"))         # horizontal bus
klick(40.5, 30.0); klick(40.5, 0.3)                           # drop that ends a little beside the bus
check(sum(isinstance(e, Leitung) for e in b) == 3, "Sammelschiene geteilt: 2 Teile + neue Leitung")
v = [e for e in b if isinstance(e, Verbindung)]
check(len(v) == 1 and v[0].punkt and sorted(v[0].arme) == [0, 90, 180], "T-Verbindung mit Punkt (Arme 0/90/180)")
check(abs(v[0].x - 40.5) < 1e-6 and abs(v[0].y) < 1e-6, "Verbindung auf der Sammelschiene")
neu = [e for e in b if isinstance(e, Leitung) and abs(e.x1 - e.x2) < 1e-6 and abs(e.y1 - e.y2) > 1][0]
check(abs(neu.x2 - 40.5) < 1e-6 and abs(neu.y2) < 1e-6, "neue Leitung endet genau auf der Sammelschiene")
n = len(b)
a.letzter_punkt = None
klick(40.5, 30.0); klick(40.5, 0.0)                           # second drop onto the same point: no second junction
check(sum(isinstance(e, Verbindung) for e in b) == 1, "keine zweite Verbindung am selben Punkt")
b.clear(); a.letzter_punkt = None
klick(0.0, 0.0); klick(30.0, 0.0); klick(30.0, 30.0)
check(not any(isinstance(e, Verbindung) for e in b), "Linienzug ohne Treffer: keine Verbindung")
print("OK     test_leitung_frei - OK (%d Pruefungen)" % ok)
