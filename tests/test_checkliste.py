"""The workshop wiring checklist."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub                                                        # noqa: E402,F401
from relaycad.model.core import Linie                               # noqa: E402
from relaycad.reports import seiten as S                            # noqa: E402
from relaycad.electrical import klemmenleiste as KL                 # noqa: E402

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1


el = KL.leiste_erzeugen(["1", "2"], "-X1", 0.0, 0.0, abstand=20.0)
a, b = el[0], el[1]
el.append(Linie(a.x, a.y + 2.5, b.x, b.y + 2.5, layer="E-Leitung"))
netz = S.netz_aufbauen([(0, el)])
z = S.listen_zeilen("checkliste", [(0, el)], lambda i: i + 1, netz)
check(all(r["erledigt"] == "" and r["geprueft"] == "" for r in z), "the tick columns are empty")
check([r["pos"] for r in z] == [str(i + 1) for i in range(len(z))], "numbered")
vl = S.listen_zeilen("verbindungen", [(0, el)], lambda i: i + 1, netz)
check(sum(1 for r in z if r["von"]) == len(vl), "every connection of the connection list: %d" % len(vl))
vorne, hinten = S.berichte_erzeugen([S.BlattInfo("1", el)], "P", {}, {"checkliste"}, None, "en")
check([p.typ for p in hinten] == ["checkliste"], "a documentation sheet")
check("checkliste" in S.tabellen_fuer_export([(0, el)], lambda i: i + 1), "and a table export")
print("test_checkliste OK (%d Pruefungen)" % ok)
