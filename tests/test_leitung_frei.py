"""Free (manual) wire tool: grid-snapped points, no connection points needed."""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model.core import Leitung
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
print("OK     test_leitung_frei - OK (%d Pruefungen)" % ok)
