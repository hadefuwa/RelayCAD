"""Terminal, cable and plug diagrams as drawings."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub                                                        # noqa: E402,F401
from relaycad.model.core import Text, Rechteck, ZEICHNUNGSFORMATE   # noqa: E402
from relaycad.reports import bilder as B                            # noqa: E402
from relaycad.reports import seiten as S                            # noqa: E402
from relaycad.electrical import klemmenleiste as KL                 # noqa: E402

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1


flaeche = (20.0, 40.0, 280.0, 195.0)
def innen(seiten):
    for el in (e for s in seiten for e in s):
        x1, y1, x2, y2 = el.bbox()
        if x1 < flaeche[0] - 1 or x2 > flaeche[2] + 1 or y1 < flaeche[1] - 1 or y2 > flaeche[3] + 1:
            return (type(el).__name__, el.bbox())
    return None

texte = lambda s: [e.inhalt for p in s for e in p if isinstance(e, Text)]
kl = [{"_gk": "a", "leiste": "-X1", "num": str(i), "oben": ["-K1:%d" % i], "unten": ["-M1:U"]} for i in range(1, 41)]
s = B.seiten("klemmenbild", kl, flaeche)
check(sum(isinstance(e, Rechteck) for p in s for e in p) == 40 and len(s) >= 1, "one box per terminal")
check("-X1" in texte(s) and "-K1:1" in texte(s) and innen(s) is None, "names inside the sheet: %s" % (innen(s),))
ka = [{"_gk": "w", "cab": "-W1", "typ": "NYM 3x1.5", "ader": str(i), "von": ["-X1:%d" % i], "nach": ["-M1:U"]}
      for i in range(1, 61)]
s = B.seiten("kabelbild", ka, flaeche)
check(len(s) > 1 and "-X1:60" in texte(s) and innen(s) is None, "a long cable runs over several pages: %s" % (innen(s),))
st = [{"_gk": "x", "stecker": "-X5", "pin": str(i), "ziele": ["-B1:4"] if i % 2 else []} for i in range(1, 9)]
s = B.seiten("steckerbild", st, flaeche)
check("-X5" in texte(s) and texte(s).count("-B1:4") == 4 and innen(s) is None, str(innen(s)))
check(len(B.seiten("kabelbild", [], flaeche)) == 1, "nothing to draw: one page saying so")

klemmen = KL.leiste_erzeugen(["L1", "N", "PE"], "-X1", 0.0, 0.0)
vorne, hinten = S.berichte_erzeugen([S.BlattInfo("1", klemmen)], "P", {}, {"klemmenbild", "steckerbild"}, None, "en")
check([p.typ for p in hinten] == ["klemmenbild", "steckerbild"], str([p.typ for p in hinten]))
check("klemmenbild" not in S.tabellen_fuer_export([(0, klemmen)], lambda i: i + 1), "no table export of drawings")
print("test_bilder OK (%d Pruefungen)" % ok)
