"""Duct fill, drill data and heat map of a panel layout."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub                                                        # noqa: E402,F401
from relaycad.electrical import plattenbericht as PL                # noqa: E402

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1


def teil(dev, x, y):
    return {"dev": dev, "x1": x, "y1": y, "x2": x + 45.0, "y2": y + 80.0}


teile = [teil("Q1", 0, 0), teil("K1", 60, 0), teil("M1", 0, -150), teil("A1", 0, -300)]
r = PL.reihen(teile)
check([[t["dev"] for t in z["teile"]] for z in r] == [["Q1", "K1"], ["M1"], ["A1"]], "three rails, top first")
drahte = [{"von": "-Q1:2", "nach": "-K1:1", "querschnitt": 1.5}, {"von": "-K1:2", "nach": "-A1:1", "querschnitt": 2.5},
          {"von": "-K1:3", "nach": "-X9:1", "querschnitt": 1.5}]
f = {z["kanal"]: z for z in PL.kanalfuellung(teile, drahte)}
check((f[1]["adern"], f[2]["adern"], f[3]["adern"], f[0]["adern"]) == (2, 0, 1, 1), str(f))
check(not f[1]["zu_voll"], "two wires do not fill a duct")
voll = PL.kanalfuellung(teile, drahte[:1] * 300)
check(voll[0]["zu_voll"], "300 wires do")
h = PL.bohrungen(teile)
check(all(x["x"] > 0 and x["y"] > 0 for x in h) and {x["d"] for x in h} == {PL.LOCH_SCHIENE, PL.LOCH_KANAL}, "holes")
breit = PL.bohrungen([teil("Q1", 0, 0), teil("K1", 900, 0)])
xs = sorted(x["x"] for x in breit if x["teil"] == "rail 1")
check(max(b - a for a, b in zip(xs, xs[1:])) <= PL.TEILUNG + 0.2, "no span longer than the pitch: %s" % xs)
g = PL.gcode(h)
check(g.count("M0 (fit drill") == 2 and g.count("G1 Z-4.0") == len(h) and "CHECK" in g.splitlines()[0], "program")
check(PL.bohr_csv(h).count("\n") == len(h) + 1, "drill list")
check(PL.waermefarbe(None, 10) == "#8a8a8a" and PL.waermefarbe(0, 10) == "#00c840"
      and PL.waermefarbe(10, 10) == "#ff0040", "colours")
print("test_plattenbericht OK (%d Pruefungen)" % ok)
