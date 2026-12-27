"""Project check: unconnected pins and wire ends that only seem connected."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import stub                                                          # noqa: E402,F401
from relaycad.electrical import potentiale as P                      # noqa: E402
from relaycad.model.core import BlockReferenz, Leitung, Verbindungspunkt  # noqa: E402

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1


def kontakt(ind, x, y, a="13", b="14"):
    return BlockReferenz(x, y, "K", [Verbindungspunkt(0, 0, tag="VP1", wert=a), Verbindungspunkt(0, -15, tag="VP2", wert=b)],
                         attribute={"IND": ind})


S1, K1 = kontakt("-S1", 0, 100), kontakt("-K1", 40, 100)
oben, unten = Leitung(0, 100, 0, 130), Leitung(0, 85, 0, 60)
ende = [kontakt("-H1", 0, 145, "X1", "X2"), kontakt("-H2", 0, 60, "X1", "X2")]
grund = [S1, oben, unten] + ende
befunde = lambda els: P.offen_befunde(els)

check(not [b for b in befunde(grund) if b[1].get("ind") == "-S1"], "a wired device is fine: %s" % befunde(grund))
r = befunde(grund + [K1])
check([b for b in r if b[1] == {"ind": "-K1", "pins": "13, 14"}], "a device without wires: %s" % r)
# the branch ends on the main wire without a junction
r = befunde(grund + [K1, Leitung(40, 100, 40, 115), Leitung(40, 115, 0, 115)])
check([b for b in r if b[0] == "lose" and b[2] == (0, 115)], "loose end reported: %s" % r)
check([b for b in r if b[0] == P.REGEL_OFFEN and b[1]["ind"] == "-K1"], "its pin reaches nothing: %s" % r)
check(befunde([S1, K1]) == [], "a sheet without wires is left alone")
check(P.REGEL_OFFEN in P.ALLE_REGELN and P.STUFE["lose"] == "warnung", "on by default, as a warning")
check(not [x for x in P.netz_befunde(grund + [K1], (P.REGEL_KURZSCHLUSS,)) if x[0] == P.REGEL_OFFEN], "can be off")

from relaycad.electrical.pruefung import pruefe                      # noqa: E402
texte = [b.text for b in pruefe([(0, "S1", grund + [K1])], netz_regeln=(P.REGEL_OFFEN,))]
check(any("-K1" in t and "13, 14" in t for t in texte), "in the project check: %s" % texte)
print("test_offen OK (%d Pruefungen)" % ok)
