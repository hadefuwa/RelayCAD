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

# wire jumps: a horizontal wire crossing a vertical one gets an arc, not at a junction dot
import relaycad.electrical.logic as L2
waag = core.Leitung(70, 175, 35, 175)
senk = core.Leitung(40, 165, 40, 178)
L2.draht_spruenge([waag, senk])
check(waag.spruenge == [40] and not senk.spruenge, f"Sprung: {waag.spruenge}")
pts = waag.zeichenpunkte()
check(pts[0] == (35, 175) and pts[-1] == (70, 175) and max(y for _x, y in pts) > 176, "Bogen nach oben")
check("spruenge" not in waag.to_dict(), "Sprung wird nicht gespeichert")
punkt = core.Verbindung(40, 175, arme=[0, 90, 180, 270], punkt=True)
L2.draht_spruenge([waag, senk, punkt])
check(not waag.spruenge, "mit Punkt kein Sprung")
L2.SPRUENGE["an"] = False
L2.draht_spruenge([waag, senk])
check(not waag.spruenge, "abgeschaltet")
L2.SPRUENGE["an"] = True

# a wire drawn right to the centre of a junction is connected in the connection data
from relaycad.reports.netz import Netz
dot = core.Verbindung(30, 185, arme=[0, 90, 270], punkt=True)
hoch = core.Leitung(30, 187.5, 30, 200)
quer = core.Leitung(70, 185, 30, 185)
netz = Netz.aufbauen([(0, [dot, hoch, quer])])
ende = lambda x, y: next(n for n in netz.knoten if abs(n.x - x) < .1 and abs(n.y - y) < .1)
gesehen, stapel = set(), [ende(70, 185)]
while stapel:
    n = stapel.pop()
    if id(n) not in gesehen:
        gesehen.add(id(n))
        stapel.extend(k.b if k.a is n else k.a for k in n.kanten)
check(id(ende(30, 200)) in gesehen, "Leitung bis zur Punktmitte ist verbunden")
print("wires ok:", ok)

# wire numbering: the same junction-centre rule
import relaycad_skin.drahtnummern as DN
netze = DN.netze([dot, hoch, quer])
check(len(netze) == 1, f"Drahtnummern: ein Netz, {len(netze)}")
print("numbers ok:", ok)

# wire numbers sit in the line, which is broken around them; older offset labels are still read
draht = core.Leitung(0, 100, 40, 100)
nummer = core.Text(20, 100, "L1", hoehe=2.0, einfuegepunkt="mitte_zentriert", layer="WIRE_NO")
L2.draht_spruenge([draht, nummer])
stuecke = draht.zeichenstrecken()
check(len(stuecke) == 2 and stuecke[0][-1][0] < 20 < stuecke[1][0][0], f"Luecke: {stuecke}")
check("luecken" not in draht.to_dict(), "Luecke wird nicht gespeichert")
alt = core.Text(20, 100.8, "7", hoehe=2.0, einfuegepunkt="unten_zentriert", layer="WIRE_NO")
check(DN._bisherige_namen([{"segmente": [draht]}], [alt]) == {0: "7"}, "alte Nummer bleibt")
check(DN._anker(draht)[:2] == (20.0, 100.0), "Nummer mittig auf der Leitung")
print("labels ok:", ok)

# locked wire numbers: kept (even when dragged a little) and never given to another wire
class NApp:
    def __init__(self, els): self.els, self.layers = els, {}
    def _ziel_liste(self): return self.els
    def _snapshot(self): pass
    def redraw(self): pass
w1, w2 = core.Leitung(0, 100, 40, 100), core.Leitung(0, 80, 40, 80)
na = NApp([w1, w2])
DN.nummerieren(na)
marke = lambda y: next(e for e in na.els if isinstance(e, core.Text) and abs(e.y - y) < 5)
unten = marke(80)
unten.inhalt = "1"                      # the number the upper wire has now
check(DN.sperren(na, [unten], True) == 1 and unten.fest, "sperren")
unten.y = 77.0                          # dragged off the line: only the number is locked
DN.nummerieren(na)
neu = marke(80)
check(neu.inhalt == "1" and neu.fest and abs(neu.y - 80) < 0.1, "Nummer bleibt, Lage wird neu gesetzt")
check(marke(100).inhalt != "1", f"gesperrte Nummer wird uebersprungen: {marke(100).inhalt}")
check(sum(1 for e in na.els if isinstance(e, core.Text)) == 2, "keine doppelte Beschriftung")
neu.inhalt = "99"                       # edited while locked, then locked again
DN.sperren(na, [neu], True)
DN.nummerieren(na)
check(marke(80).inhalt == "99", "neue Nummer gesperrt")
unten = marke(80)
check(unten.to_dict()["fest"] is True and "fest" not in marke(100).to_dict(), "nur gesperrt gespeichert")
check(DN.sperren(na, [unten], False) == 1 and not unten.fest, "entsperren")
print("lock ok:", ok)

# a wire number never sits on a crossing (jump): it moves along the wire and is still recognised
waag = core.Leitung(0, 100, 40, 100)
senk = core.Leitung(20, 80, 20, 120)          # crosses both in the middle
na = NApp([waag, senk])
DN.nummerieren(na)
marken = [e for e in na.els if isinstance(e, core.Text)]
for m in marken:
    x1, y1, x2, y2 = m.bbox()
    check(not (x1 - 1.25 < 20 < x2 + 1.25 and y1 - 1.25 < 100 < y2 + 1.25), f"Nummer auf Kreuzung: {m.x},{m.y}")
check(len(marken) == 2, f"beide Leitungen nummeriert: {len(marken)}")
vorher = sorted((m.inhalt, m.x, m.y) for m in marken)
marken[0].inhalt = "55"
DN.nummerieren(na)
check("55" in [e.inhalt for e in na.els if isinstance(e, core.Text)], "verschobene Nummer wird wiedererkannt")
print("crossing ok:", ok)
