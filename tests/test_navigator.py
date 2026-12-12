import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub  # noqa: F401
from relaycad.electrical import navigator as NV
from relaycad.model.core import ElektroMaske, Klemme, Kabel, BlockReferenz, Rechteck

n = [0, 0]
def ok(name, bed):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name)

k1 = ElektroMaske(10, 20, {"IND": "K10", "TYP": "LC1D09"}, rolle="haupt")
k2 = ElektroMaske(30, 20, {"IND": "K2", "TYP": ""}, rolle="haupt")
hilf = ElektroMaske(50, 20, {"IND": "K10", "TYP": ""}, rolle="hilfs")
x5 = ElektroMaske(70, 20, {"IND": "-X5", "TYP": "M12 connector"}, rolle="haupt")
t1 = Klemme(0, 0, {"IND": "-X1", "NUM": "2", "TYP": "SAK 4"})
t2 = Klemme(5, 0, {"NUM": "10"})
t3 = Klemme(10, 0, {"NUM": "1"})
w1 = Kabel(0, 40, {"CAB": "W1", "TYP": "LiYCY 4x1"})
einpol = ElektroMaske(0, 0, {"IND": "K99"}, rolle="haupt", einpolig=True)
leer = ElektroMaske(0, 0, {"IND": ""}, rolle="haupt")
bl = [(0, "S1", [k1, k2, hilf, einpol, leer, Rechteck(0, 0, 1, 1)]), (1, "S2", [t1, t2, t3, w1, x5])]
e = NV.eintraege(bl)
names = [(x["art"], x["name"]) for x in e]
ok("devices first, natural order", names[:2] == [("device", "K2"), ("device", "K10")])
ok("single-pole copies and auxiliary parts skipped", ("device", "K99") not in names and sum(1 for a, nm in names if nm == "K10") == 1)
ok("empty designation skipped", all(x["name"] for x in e))
ok("connector kind", ("connector", "-X5") in names)
ok("terminals with strip", ("terminal", "-X1:2") in names and ("terminal", "-X1:1") in names and ("terminal", "-X1:10") in names)
ok("terminal order natural", [nm for a, nm in names if a == "terminal"] == ["-X1:1", "-X1:2", "-X1:10"])
ok("cable", ("cable", "W1") in names)
ok("info = type", [x["info"] for x in e if x["name"] == "K10"] == ["LC1D09"] and [x["info"] for x in e if x["name"] == "W1"] == ["LiYCY 4x1"])
ok("sheet and position", [(x["blatt"], x["x"], x["y"]) for x in e if x["name"] == "K10"] == [(0, 10.0, 20.0)])
ok("filter by kind", {x["art"] for x in NV.suchen(e, arten=(NV.KABEL,))} == {"cable"})
ok("filter by text", [x["name"] for x in NV.suchen(e, "lc1d")] == ["K10"])
ok("filter words are anded", [x["name"] for x in NV.suchen(e, "x1 sak")] == ["-X1:2"] and NV.suchen(e, "x1 nope") == [])
ok("filter by sheet name", len(NV.suchen(e, "s2")) == 5)
ok("empty text = everything", len(NV.suchen(e)) == len(e))
ok("empty project", NV.eintraege([]) == [])
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
