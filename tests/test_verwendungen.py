import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.electrical.logic as L
import relaycad.model.core as core

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

# live sheet: a free main mask K1, a free auxiliary mask K1 and one K2
a = core.ElektroMaske(0, 0, {"IND": "-K1"}, rolle="haupt")
b = core.ElektroMaske(50, 0, {"IND": "-K1"}, rolle="hilfs")
c = core.ElektroMaske(90, 0, {"IND": "-K2"}, rolle="haupt")
els = [c, a, b]
v = L.verwendungen_live(els, 2, "-K1")
check(len(v) == 2 and {e["index"] for e in v} == {1, 2}, f"live: {v}")
check(all(e["blatt"] == 2 for e in v) and v[0]["element"] in (a, b), "live: Blatt/Element")
check(L.verwendungen_live(els, 2, "-K9") == [], "live: unbekannt")

# stored sheet (JSON): block with coil pins, block contact, another device
dd = {"elemente": [
    {"typ": "linie"},
    {"typ": "block", "x": 0, "y": 0, "attribute": {"IND": "-K1", "A1": "A1"},
     "elemente": [{"typ": "maske", "rolle": "hilfs"},
                  {"typ": "vpunkt", "tag": "A1", "wert": "A1"}]},
    {"typ": "block", "x": 0, "y": 0, "attribute": {"IND": "-K1"},
     "elemente": [{"typ": "maske", "rolle": "hilfs"},
                  {"typ": "vpunkt", "tag": "X", "wert": "13"},
                  {"typ": "vpunkt", "tag": "Y", "wert": "14"}]},
    {"typ": "block", "x": 0, "y": 0, "attribute": {"IND": "-K1"},
     "elemente": [{"typ": "maske", "rolle": "hilfs", "einpolig": True}]},
    {"typ": "maske", "werte": {"IND": "-K2"}, "rolle": "haupt"},
]}
r = L.verwendungen_aus_blattdaten(dd, 0, "-K1")
check([e["index"] for e in r] == [1, 2], f"Blattdatei Indizes: {r}")
check([e["art"] for e in r] == ["spule", "schliesser"], f"Blattdatei Art: {r}")
check(L.verwendungen_aus_blattdaten(None, 0, "-K1") == [], "kein dict")
print("test_verwendungen ok:", ok)

# context-menu helper on the app: only a single device with a designation qualifies
import types
from unittest.mock import MagicMock
import relaycad.ui.app as A
t = A.CadApp.__new__(A.CadApp)
t._ist_layout = lambda: False
t.auswahl = [a]
w = t._verwendungs_geraet()
check(w is not None and w[1] == "-K1", f"Menue: Geraet {w}")
t.auswahl = [a, b]
check(t._verwendungs_geraet() is None, "Menue: nur ein Geraet")
t.auswahl = [core.ElektroMaske(0, 0, {"IND": ""})]
check(t._verwendungs_geraet() is None, "Menue: ohne Kennzeichen kein Eintrag")
print("app ok:", ok)

# dialog jump: must not touch tk.EventType (missing in the Tk emulation), switches sheet, selects
import relaycad.ui.dialogs as D
sprung = []
class FApp:
    projekt = types.SimpleNamespace(aktiv=0)
    elemente = ["e0", "e1", "e2"]
    def blatt_wechseln(self, i):
        self.projekt.aktiv = i; return True
    def _ist_layout(self): return False
    def zu_element_springen(self, el): sprung.append(el)
fa = FApp()
fake = types.SimpleNamespace(
    app=fa, _eintraege=[{"blatt": 1, "index": 2}],
    tree=types.SimpleNamespace(identify_row=lambda y: "", selection=lambda: ("0",)))
D.VerwendungenDialog.springen(fake, types.SimpleNamespace(y=0, type="2"))
check(sprung == ["e2"] and fa.projekt.aktiv == 1, f"Sprung: {sprung}")
print("dialog ok:", ok)

# changing the Display of a placed device must redraw it (resolved-children cache)
import json
pfad = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "symbols", "04 Coils and actuators", "Coil.relayblock")
with open(pfad, encoding="utf-8") as fh:
    blk = json.load(fh)["block"]
ref = A.CadApp._dict_zu_element(t, {"typ": "block", "x": 0, "y": 0, "block_name": blk["name"],
                                    "elemente": blk["elemente"], "attribute": {"IND": "K1"}})
spiegel = lambda: next(e for e in ref.aufgeloest() if isinstance(e, core.ElektroMaske)).spiegel
ref.geraet_maske().spiegel = "liste"
check(spiegel() == "liste", "Anzeige: Liste")
ref.geraet_maske().spiegel = "unten"
check(spiegel() == "unten", "Anzeige: Kontaktspiegel wird sofort neu gezeichnet")
print("cache ok:", ok)
