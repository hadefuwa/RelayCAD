"""Lessons place their devices on an A4 page, whatever sheet is open when they start."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.dirname(HIER))
import test_lektionen as TL
from relaycad_skin import lektionen as L, lektionen_plc as P

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1

def orte(nr, groesse):
    t = TL.fake_tutorial(nr)
    t.app._blatt_groesse = lambda: groesse
    alle = []
    alt = L.Werkbank.__init__
    def neu(self, tt):
        alt(self, tt)
        alle.append(self)
    L.Werkbank.__init__ = neu
    try:
        L.schritte_fuer(t, nr)
    finally:
        L.Werkbank.__init__ = alt
    return [(g.ind, g.x, g.y, g.rahmen()) for g in alle[0].alle]

for nr in sorted(P.LEKTIONEN):
    a4 = orte(nr, (297.0, 210.0))
    check(orte(nr, (420.0, 297.0)) == a4, "Lektion %d: gleiche Orte auf A3" % nr)
    b, h = (594, 420) if nr == 17 else (297, 210)      # 17: a 500 mm rail, the lesson grows the sheet first
    aussen = [(o[0], o[3]) for o in a4 if not (o[3][0] >= 0 and o[3][1] >= 0 and o[3][2] <= b and o[3][3] <= h)]
    check(not aussen, "Lektion %d: ausserhalb des Blatts: %s" % (nr, aussen))
print("OK     test_lektion_blattgroesse - OK (%d Pruefungen)" % ok)
