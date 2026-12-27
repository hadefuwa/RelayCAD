"""The side bar and the block browser collapse to a strip instead of disappearing."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub                                                  # noqa: E402,F401
from relaycad.ui import blockleiste as B                      # noqa: E402

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1


class Teil:
    """A widget as far as packing goes."""
    def __init__(self, *a, **kw):
        self.da, self.seite, self.knopf = False, None, None
    def pack(self, **kw):
        self.da = True
    def pack_forget(self):
        self.da = False
    def destroy(self):
        self.da = False
    def winfo_manager(self):
        return "pack" if self.da else ""
    def winfo_ismapped(self):
        return self.da


class Leiste(Teil):
    breite, hoehe_baum, hoehe_vorschau = 300, 160, 200
    def wurzeln_pruefen(self):
        pass
    def andocken(self, seite, vor):
        self.seite, self.da = seite, True
    def abdocken(self):
        self.da = False


class Var:
    wert = ""
    def set(self, w):
        self.wert = w
    def get(self):
        return self.wert


cfg = {}
B.Streifen = Teil
B.lade_konfiguration = lambda: dict(cfg)
B.speichere_konfiguration = lambda c: cfg.update(c)


class App(B.BlockleisteMixin):
    root, _tab_leiste, ws = None, None, "elektro"
    def __init__(self):
        self._blockleiste_seite_var = Var()
        self._blockleiste = Leiste()
    def _zeichenflaeche(self):
        return None
    def _eplan(self):
        return True
    def _ws_aktiv(self):
        return self.ws


a = App()
a._blockleiste_wiederherstellen()
st = lambda: a._blockleiste_streifen is not None and a._blockleiste_streifen.da
check(st() and not a._blockleiste_offen(), "nothing saved: a strip, not an empty edge")
a._blockleiste.winfo_ismapped = lambda: False      # just packed: not on screen yet
a.blockleiste_ausklappen()
check(not st(), "no strip beside the browser that is about to appear")
del a._blockleiste.winfo_ismapped
a.blockleiste_ausklappen()
check(a._blockleiste_offen() and a._blockleiste.seite == "rechts" and not st(), "expanded on the right")
a.blockleiste_setzen("")
check(st() and not a._blockleiste_offen(), "collapsed: the strip stays")
a.blockleiste_setzen("links")
a.blockleiste_setzen("")
a.blockleiste_ausklappen()
check(a._blockleiste.seite == "links", "expands on the side it was on")
a.ws = "3d"
a.blockleiste_arbeitsbereich_anwenden()
check(not st() and not a._blockleiste_offen(), "no browser and no strip on the 3D tab")
a.ws = "elektro"
a.blockleiste_arbeitsbereich_anwenden()
check(a._blockleiste_offen() and not st(), "back on the schematic tab as it was")
print("test_streifen OK (%d Pruefungen)" % ok)
