"""Block files: a block saved with both extensions is listed once; the browser search finds blocks."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model.blocks import blockdateien

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

with tempfile.TemporaryDirectory() as d:
    for n in ("Fuse 1-pole.relayblock", "Fuse 1-pole.katieblock", "Lamp.katieblock", "Relay.relayblock"):
        open(os.path.join(d, n), "w").write("{}")
    namen = [n for n, _p in blockdateien(d)]
    check(namen == ["Fuse 1-pole.relayblock", "Lamp.katieblock", "Relay.relayblock"],
          "doppelte Bloecke (relayblock + katieblock) nur einmal: %r" % namen)

# search over all folders (the widgets are replaced by small fakes)
import types
from relaycad.ui.dialogs import BlockBrowserBasis

class FakeListe:
    def __init__(self, spalten): self.z, self.spalten = {}, spalten
    def get_children(self): return list(self.z)
    def delete(self, i): self.z.pop(i, None)
    def insert(self, _p, _e, iid=None, values=()): self.z[iid] = values
    def selection_set(self, i): self.sel = i
    def __getitem__(self, k): return self.spalten

class FakeInfo:
    text = ""
    def config(self, text=""): FakeInfo.text = text

with tempfile.TemporaryDirectory() as d:
    for ordner, namen in (("03 Protection", ["Fuse 1-pole", "Circuit breaker 3-pole"]),
                          ("02 Contacts", ["Push button", "Fuse holder"])):
        os.makedirs(os.path.join(d, ordner))
        for n in namen:
            open(os.path.join(d, ordner, n + ".relayblock"), "w").write("{}")
    b = types.SimpleNamespace(wurzeln=[("Lib", d)], liste=FakeListe(("name", "datum")), vorschau=None,
                              info=FakeInfo(), _dateien={}, _suche_idx=None,
                              _knoepfe=lambda: None)
    b._meldung = lambda text: b.info.config(text=text)
    import relaycad.ui.dialogs as D
    D.zeichne_block_vorschau = lambda *a, **k: None
    for fn in ("_suche_index_bauen", "_suche_zeigen"):
        setattr(b, fn, types.MethodType(getattr(BlockBrowserBasis, fn), b))
    b._suche_zeigen("fuse")
    namen = sorted(v[0] for v in b.liste.z.values())
    check(namen == ["Fuse 1-pole", "Fuse holder"], "Suche 'fuse' findet beide Sicherungen: %r" % namen)
    check(len(b._dateien) == 2, "Treffer sind auswaehlbar")
    b._suche_zeigen("protection breaker")
    check([v[0] for v in b.liste.z.values()] == ["Circuit breaker 3-pole"], "mehrere Suchwoerter (Name + Ordner)")
    b._suche_zeigen("xyz")
    check(not b.liste.z and "xyz" in FakeInfo.text, "kein Treffer: Hinweis")
print("OK     test_bloecke_suche - OK (%d Pruefungen)" % ok)
