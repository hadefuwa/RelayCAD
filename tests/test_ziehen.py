"""Moving selected objects with the arrow keys and with click-and-drag."""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model.core import BlockReferenz, Linie
from relaycad.ui.app import CadApp

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


class Var:
    def __init__(self, v): self.v = v
    def get(self): return self.v
    def set(self, v): self.v = v


def neu(snap=True, fokus_klasse="Canvas"):
    a = types.SimpleNamespace()
    a.auswahl = []
    a._aktuelle_elemente_liste = lambda: list(a.auswahl)
    a.grid_snap, a.ortho, a.fang_mm = Var(snap), Var(False), Var(5.0)
    a.aktives_werkzeug = Var("auswahl")
    a.status = Var("")
    a._op = None
    a._move_drag = None
    a.n_snap = 0
    a._ist_layout = lambda: False
    a._zahl = lambda v, d: float(v.get())
    a._snapshot = lambda: setattr(a, "n_snap", a.n_snap + 1)
    a._einrasten = lambda objs: 0
    a._mark_dirty = lambda: None
    a.redraw = lambda: None
    a.px_to_mm = lambda x, y: (x / 2.0, y / 2.0)          # 2 px per mm
    a.root = types.SimpleNamespace(focus_get=lambda: types.SimpleNamespace(winfo_class=lambda: fokus_klasse))
    a._PFEIL_EINGABE = CadApp._PFEIL_EINGABE
    for n in ("auswahl_pfeil", "_move_ziehen", "_move_loslassen"):
        setattr(a, n, types.MethodType(getattr(CadApp, n), a))
    return a


def linie():
    return Linie(0.0, 0.0, 10.0, 0.0)


# ---- arrow keys
a = neu(); l = linie(); a.auswahl = [l]
a.auswahl_pfeil(1, 0, 1)
check(abs(l.x1 - 5.0) < 1e-9, "Pfeil rechts: ein Fangschritt (5 mm)")
a.auswahl_pfeil(0, 1, 5)
check(abs(l.y1 - 25.0) < 1e-9, "Shift+Pfeil hoch: fuenf Schritte")
a.auswahl_pfeil(-1, 0, 0)
check(abs(l.x1 - 4.0) < 1e-9, "Strg+Pfeil: 1 mm")
check(a.n_snap == 3, "jeder Schritt ist ein Undo-Schritt")
a2 = neu(snap=False); l2 = linie(); a2.auswahl = [l2]
a2.auswahl_pfeil(1, 0, 1)
check(abs(l2.x1 - 1.0) < 1e-9, "ohne Rasterfang: 1 mm")
a3 = neu(fokus_klasse="TEntry"); l3 = linie(); a3.auswahl = [l3]
a3.auswahl_pfeil(1, 0, 1)
check(l3.x1 == 0.0, "im Eingabefeld bewegen die Pfeile nichts")
a4 = neu(); a4.auswahl = []
a4.auswahl_pfeil(1, 0, 1)
check(a4.n_snap == 0, "ohne Auswahl passiert nichts")
a5 = neu(); l5 = linie(); a5.auswahl = [l5]; a5.aktives_werkzeug.set("linie")
a5.auswahl_pfeil(1, 0, 1)
check(l5.x1 == 0.0, "mit einem Zeichenwerkzeug bewegen die Pfeile nichts")

# the command line has the focus after a click: empty -> the arrows still move, typed text -> they do not
class Cmd:
    def __init__(self, text): self.text = text
    def get(self): return self.text
    def winfo_class(self): return "Entry"
a6 = neu(); l6 = linie(); a6.auswahl = [l6]
a6.entry_eingabe = Cmd("")
a6.root = types.SimpleNamespace(focus_get=lambda: a6.entry_eingabe)
a6.auswahl_pfeil(1, 0, 1)
check(abs(l6.x1 - 5.0) < 1e-9, "Fokus im leeren Befehlsfeld: Pfeile bewegen trotzdem")
a6.entry_eingabe.text = "L"
a6.auswahl_pfeil(1, 0, 1)
check(abs(l6.x1 - 5.0) < 1e-9, "Fokus im Befehlsfeld mit Text: Pfeile bewegen nichts")

# ---- click and drag
def ev(x, y): return types.SimpleNamespace(x=x, y=y)

b = neu(); l = linie(); b.auswahl = [l]
b._move_drag = {"objekte": [l], "start_px": (100, 100), "start_mm": (50.0, 50.0), "dx": 0.0, "dy": 0.0,
                "aktiv": False, "abwaehlen": l}
b._move_ziehen(ev(102, 101))
check(not b._move_drag["aktiv"] and l.x1 == 0.0, "kleine Mausbewegung ist noch ein Klick")
b._move_ziehen(ev(140, 100))                # 20 mm to the right
check(abs(l.x1 - 20.0) < 1e-9 and b.n_snap == 1, "Ziehen verschiebt das Objekt (Rasterfang), ein Undo-Schritt")
b._move_ziehen(ev(160, 100))                # now 30 mm
check(abs(l.x1 - 30.0) < 1e-9, "weiteres Ziehen verschiebt weiter (nicht doppelt)")
b._move_loslassen()
check(l in b.auswahl and b._move_drag is None, "nach dem Ziehen bleibt das Objekt gewaehlt")

c = neu(); l = linie(); c.auswahl = [l]
c._move_drag = {"objekte": [l], "start_px": (100, 100), "start_mm": (50.0, 50.0), "dx": 0.0, "dy": 0.0,
                "aktiv": False, "abwaehlen": l}
c._move_loslassen()
check(l not in c.auswahl, "ein Klick ohne Ziehen waehlt ein gewaehltes Objekt ab (wie bisher)")

d = neu(); d.ortho.set(True); l = linie(); d.auswahl = [l]
d._move_drag = {"objekte": [l], "start_px": (0, 0), "start_mm": (0.0, 0.0), "dx": 0.0, "dy": 0.0,
                "aktiv": False, "abwaehlen": None}
d._move_ziehen(ev(60, 20))                   # 30 mm right, 10 mm up
check(abs(l.x1 - 30.0) < 1e-9 and abs(l.y1) < 1e-9, "Ortho: nur die staerkere Achse")

# an off-grid symbol lands on the grid when dragged; lines dragged with it keep their distance to it
def ziehe(a, objekte, gegriffen, x, y):
    a.auswahl = list(objekte)
    a._move_drag = {"objekte": list(objekte), "start_px": (0, 0), "start_mm": (0.0, 0.0), "dx": 0.0, "dy": 0.0,
                    "aktiv": False, "abwaehlen": None, "gegriffen": gegriffen}
    a._move_ziehen(ev(x, y))
    a._move_loslassen()

e = neu(); m = BlockReferenz(44.0, 65.0, "Motor", []); l = linie()
ziehe(e, [l, m], m, 10, 0)                   # 5 mm right
check((m.x, m.y) == (50.0, 65.0), "Symbol neben dem Raster rastet beim Ziehen ein")
check(abs(l.x1 - 6.0) < 1e-9 and abs(l.y1) < 1e-9, "die Auswahl bleibt zueinander gleich")
e2 = neu(); m = BlockReferenz(44.0, 65.0, "Motor", [])
ziehe(e2, [m], m, 6, 0)                      # a small drag of 3 mm
check((m.x, m.y) == (45.0, 65.0), "schon ein kleiner Zug bringt das Symbol aufs Raster")
e3 = neu(); e3.ortho.set(True); m = BlockReferenz(44.0, 64.0, "Motor", [])
ziehe(e3, [m], m, 10, 0)
check((m.x, m.y) == (50.0, 64.0), "Ortho: die gesperrte Achse bleibt, wie sie ist")
e4 = neu(snap=False); m = BlockReferenz(44.0, 65.0, "Motor", [])
ziehe(e4, [m], m, 10, 0)
check((m.x, m.y) == (49.0, 65.0), "ohne Rasterfang wird nichts eingerastet")

print("OK     test_ziehen - OK (%d Pruefungen)" % ok)
