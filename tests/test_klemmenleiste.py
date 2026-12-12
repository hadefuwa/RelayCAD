# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub  # noqa: F401
from relaycad.electrical import klemmenleiste as KL
from relaycad.reports.netz import leisten_ermitteln

n = [0, 0]
def ok(name, bed):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name)

ok("entry plain", KL.eintrag("L1") == ("L1", ""))
ok("entry type", KL.eintrag("L1; SAK 4") == ("L1", "SAK 4"))
ok("entry reserve", KL.eintrag("res") == ("", "RES") and KL.eintrag("3;Spare") == ("3", "RES"))
k = KL.leiste_erzeugen(KL.VORLAGEN["power"], "-X1", 10, 20)
ok("five terminals", len(k) == 5)
ok("numbers", [t.werte["NUM"] for t in k] == ["PE", "L1", "L2", "L3", "N"])
ok("only first has IND", k[0].werte["IND"] == "-X1" and all(not t.werte["IND"] for t in k[1:]))
ok("positions", [t.x for t in k] == [10, 15, 20, 25, 30] and {t.y for t in k} == {20})
ok("strip inherited", set(leisten_ermitteln(k).values()) == {"-X1"})
ok("darstellung", all(t.darstellung == "kasten" for t in k))
k2 = KL.leiste_erzeugen(["1", "2"], "X2", 0, 0, reserve_dazu=2, nummer_ab=1)
ok("reserve appended numbered", [t.werte["NUM"] for t in k2] == ["1", "2", "3", "4"])
ok("reserve flag", [KL.ist_reserve(t) for t in k2] == [False, False, True, True])
ok("count", KL.reserve_zaehlen(k2) == (2, 4))
ok("count ignores others", KL.reserve_zaehlen(k2 + ["x"]) == (2, 4))
k3 = KL.leiste_erzeugen(["res", "res"], "X3", 0, 0)
ok("no number without start", [t.werte["NUM"] for t in k3] == ["", ""])
d = {}
KL.vorlage_speichern(d, " Mein ", ["A", "B;res", " "])
ok("save", d["klemmenvorlagen"]["Mein"] == ["A", "B;res"])
ok("vorlagen merge", "Mein" in KL.vorlagen(d) and "power" in KL.vorlagen(d))
KL.vorlage_speichern(d, "power", ["X"])
ok("own overrides builtin", KL.vorlagen(d)["power"] == ["X"] and KL.VORLAGEN["power"][0] == "PE")
for bad in (("", ["A"]), ("n", [])):
    try: KL.vorlage_speichern(d, *bad); ok("bad template", False)
    except ValueError: ok("bad template raises", True)
ok("from strip", KL.vorlage_aus_leiste(k) == ["PE", "L1", "L2", "L3", "N"])
ok("from strip with type", KL.vorlage_aus_leiste(KL.leiste_erzeugen(["1;SAK 4", "res"], "X", 0, 0)) == ["1;SAK 4", ";RES"])
ok("reserve wired", KL.reserve_belegt([{"typ": "res", "oben": ["K1"], "unten": [], "leiste": "X1", "num": "5"},
                                       {"typ": "res", "oben": [], "unten": [], "leiste": "X1", "num": "6"},
                                       {"typ": "SAK", "oben": ["Q"], "unten": [], "leiste": "X1", "num": "7"}]) == [("X1", "5")])
# ---- stacked terminals
from relaycad.model.core import Klemme
from relaycad.electrical.pruefung import pruefe
import relaycad.common.i18n as I
I.SPRACHE["aktuell"] = "en"
a, b, c = (Klemme(10, 20, {"IND": "-X1", "NUM": "3"}, darstellung="kasten"), Klemme(10, 40, {"NUM": "9"}, darstellung="kasten"),
           Klemme(50, 0, {"NUM": "7"}, darstellung="kasten"))
ok("default level", a.ebene == 1 and "ebene" not in a.to_dict())
ok("stack count", KL.ebenen_setzen([a, b], 2) == 2)
ok("levels", (a.ebene, b.ebene) == (1, 2))
ok("same spot above", b.x == a.x and b.y == a.y + 10 and b.werte["NUM"] == "3" and b.werte["IND"] == "-X1")
ok("terminal ends do not touch", abs(b.anschluss_unten()[1] - a.anschluss_oben()[1]) > 1)
dd = b.to_dict(); dd.pop("typ", None)
ok("level saved and loaded", Klemme(**dd).ebene == 2 and b.to_dict()["ebene"] == 2)
ok("level capped", Klemme(0, 0, ebene=99).ebene == Klemme.EBENEN_MAX and Klemme(0, 0, ebene="x").ebene == 1)
ok("level text", KL.ebene_text("3", 1) == "3" and KL.ebene_text("3", 2) == "3 (E2)")
dbl = [x for x in pruefe([(0, "S1", [a, b])]) if "-X1" in x.text and "more than once" in x.text]
ok("same number on two levels is no duplicate", dbl == [])
c.werte["IND"], c.werte["NUM"], c.ebene = "-X1", "3", 1
dbl2 = [x for x in pruefe([(0, "S1", [a, c])]) if "-X1" in x.text and "more than once" in x.text]
ok("same number on the same level is a duplicate", len(dbl2) == 2)
ok("box has a level mark", len([e for e in b._zusatz(True, {}) if type(e).__name__ == "Text"]) == 1
   and not [e for e in a._zusatz(True, {}) if type(e).__name__ == "Text"])
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
