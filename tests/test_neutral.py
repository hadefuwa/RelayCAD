import os, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
from relaycad.electrical.logic import anschlusspunkte
from relaycad.fileio import neutral as NE
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz, Leitung, Klemme, Querverweis

h = types.SimpleNamespace(); h._dict_zu_element = lambda d: A.CadApp._dict_zu_element(h, d)
n = [0, 0]
def ok(name, bed, msg=""):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name, msg)

def sym(rel, x, y, ind, **attr):
    d = block_laden(os.path.join(ROOT, "symbols", rel + ".relayblock"), h._dict_zu_element)
    r = BlockReferenz(x, y, d.name, d.elemente)
    r.attribute["IND"] = ind
    r.attribute.update(attr)
    return r

def pin(ref, wert):
    from relaycad.electrical.logic import verbindungspunkte
    for vp in verbindungspunkte([ref]):
        if str(vp.wert) == wert:
            return round(vp.x, 3), round(vp.y, 3)
    raise KeyError(wert)

q = sym("03 Protection/Circuit breaker 3-pole", 0, 0, "-Q1", TYP="C16", MAN="ACME")
k = sym("04 Coils and actuators/Relay coil", 100, 0, "-K1")
m = sym("05 Motors and drives/Motor 3 phase", 0, -100, "-M1")
w1 = Leitung(*pin(q, "2"), *pin(m, "U1"))
t1, t2 = Klemme(200, 0, {"IND": "-X1", "NUM": "1", "TYP": "SAK 4"}), Klemme(205, 0, {"NUM": "2"})
p1 = pin(q, "1")
w0 = Leitung(p1[0], p1[1], p1[0], p1[1] + 10)
pf = Querverweis(p1[0], p1[1] + 10, "L1", "abgehend", 0)
blaetter = [(0, "S1", [q, k, m, w1, w0, t1, t2, pf])]
xml = NE.exportieren(blaetter, "Test")
ok("xml header", xml.startswith('<?xml version="1.0" encoding="utf-8"?>\n<relaycad-netlist version="1" project="Test">'))
d = NE.lesen(xml)
ok("devices read back", sorted(d["devices"]) == ["K1", "M1", "Q1"], str(sorted(d["devices"])))
ok("device data", d["devices"]["Q1"]["type"] == "C16" and d["devices"]["Q1"]["manufacturer"] == "ACME" and d["devices"]["Q1"]["class"] == "protection" and d["devices"]["M1"]["class"] == "motor")
ok("pins of a breaker", {"1", "2"} <= set(d["devices"]["Q1"]["pins"]) and len(d["devices"]["Q1"]["pins"]) >= 6, str(d["devices"]["Q1"]["pins"]))
ok("strip with two terminals", d["terminals"] == {"X1": [("1", "SAK 4"), ("2", "")]} or d["terminals"].get("X1") == [("1", "SAK 4"), ("2", "")], str(d["terminals"]))
ok("net joins breaker pin 2 and motor U1", any(set(x["pins"]) == {"Q1:2", "M1:U1"} for x in d["nets"]), str(d["nets"]))
ok("net named after its potential", any(x["name"] == "L1" for x in d["nets"]), str(d["nets"]))
ok("round trip: same", NE.gleich(NE.vergleichen(d, NE.lesen(xml))))

# differences
d2 = NE.lesen(xml)
del d2["devices"]["K1"]
d2["devices"]["Z9"] = {"class": "", "type": "", "manufacturer": "", "sheet": "1", "pins": ["1"]}
d2["devices"]["Q1"]["pins"].remove("3")
d2["terminals"]["X1"] = [("1", "SAK 4"), ("3", "")]
d2["nets"] = [x for x in d2["nets"] if set(x["pins"]) != {"Q1:2", "M1:U1"}] + [{"name": "x", "sheet": "1", "pins": ["Q1:2", "M1:V1"]}]
v = NE.vergleichen(d, d2)
ok("only in a / only in b", v["geraete_nur_a"] == ["K1"] and v["geraete_nur_b"] == ["Z9"])
ok("pin difference", v["pins"] == {"Q1": (["3"], [])})
ok("terminal difference", v["klemmen"] == {"X1": (["2"], ["3"])})
ok("net differences", v["netze_nur_a"] == [["M1:U1", "Q1:2"]] and v["netze_nur_b"] == [["M1:V1", "Q1:2"]], str(v))
ok("not equal", not NE.gleich(v))
ok("single-pin nets ignored", NE.gleich(NE.vergleichen({"devices": {}, "terminals": {}, "nets": [{"pins": ["A:1"]}]}, {"devices": {}, "terminals": {}, "nets": []})))
for bad in ("<x/>", "not xml", ""):
    try: NE.lesen(bad); ok("bad raises", False)
    except NE.NeutralFehler: ok("bad raises", True)
ok("empty project", NE.lesen(NE.exportieren([]))["devices"] == {})
ok("single-pole copies are not exported", "Q9" not in NE.exportieren([(0, "S", [sym("12 Single-pole/Circuit breaker 1p", 0, 0, "-Q9")])]))
kn = NE.kicad_netzliste(NE.lesen(NE.exportieren(blaetter, 'Anl "1"')))
ok("kicad header", kn.startswith('(export (version "E")'))
ok("kicad component", '(comp (ref "Q1")' in kn and '"ACME"' in kn)
ok("kicad net node", '(node (ref "Q1") (pin "2"))' in kn and '(node (ref "M1") (pin "U1"))' in kn)
ok("kicad quoting", '"Anl \\"1\\""' in kn, kn[:200])
ok("kicad parens balanced", kn.count("(") == kn.count(")"))
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
