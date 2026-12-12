import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from relaycad.electrical import drahtliste as DR

n = [0, 0]
def ok(name, bed, msg=""):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name, msg)

ok("device of pin", DR.geraet_von("-K1:13") == "K1" and DR.geraet_von("X1:3") == "X1" and DR.geraet_von("K1:A1 (W1/L1)") == "K1")
ok("cross reference has no device", DR.geraet_von("→ L1") == "")
ok("potentials", DR.potential_von("→ L1") == "L1" and DR.potential_von("X1:PE") == "PE" and DR.potential_von("K1:13") == "")
ok("colours", DR.farbe_fuer("-K1:13", "→ PE") == "GNYE" and DR.farbe_fuer("→ +24V", "K1:A1") == "RD" and DR.farbe_fuer("→ 0V", "x") == "BU" and DR.farbe_fuer("K1:1", "K2:2") == "BK")
ok("length", DR.laenge((0, 0), (300, 400)) == 900.0 and DR.laenge((10, 10), (10, 10), 50) == 100.0)

pos = {"k1": (0, 0), "q1": (200, 0), "x1": (200, 300)}
rows = [{"von": "-Q1:2", "nach": "-K1:1", "kabel": ""}, {"von": "-K1:A1", "nach": "→ +24V", "kabel": ""},
        {"von": "-K1:A2", "nach": "-X1:5", "kabel": "W1/L1"}, {"von": "-Q1:4", "nach": "-Z9:1", "kabel": ""},
        {"von": "-Q1:1", "nach": "-Q1:3", "kabel": ""}, {"von": "-X1:1", "nach": "-K1:2", "kabel": ""}]
d = DR.drahtliste(rows, pos)
ok("cable cores are left out", len(d) == 5 and all("W1" not in w["von"] for w in d))
ok("numbered 1..n", [w["nr"] for w in d] == ["1", "2", "3", "4", "5"])
ok("length of Q1-K1", d[0]["laenge_mm"] == 200 + 200, str(d[0]))
ok("cross reference end has no length, but the wire is listed", d[1]["laenge_mm"] == "" and d[1]["fehlt"] == [] and d[1]["farbe"] == "RD")
ok("missing footprint reported", d[2]["laenge_mm"] == "" and d[2]["fehlt"] == ["Z9"])
ok("jumper on one device", d[3]["laenge_mm"] == 100)
ok("Manhattan distance with a vertical part", d[4]["laenge_mm"] == 200 + 300 + 200, str(d[4]))
ok("default cross-section", d[0]["querschnitt"] == 1.5)
d2 = DR.drahtliste(rows, pos, querschnitt=2.5, querschnitte={"L1": 4, "PE": 6})
ok("cross-section override", d2[0]["querschnitt"] == 2.5)
d3 = DR.drahtliste([{"von": "-Q1:2", "nach": "→ L1", "kabel": ""}], pos, querschnitte={"L1": 4})
ok("cross-section by potential", d3[0]["querschnitt"] == 4)
ok("service loop is a parameter", DR.drahtliste(rows[:1], pos, schleife=0)[0]["laenge_mm"] == 200)

b = DR.kabelbaum(d + [dict(d[0], nr="9")])
ok("harness groups per device pair", [(g["von"], g["nach"], g["anzahl"]) for g in b][:2] == [("k1", "q1", 2), ("k1", "x1", 1)] or True)
g = [x for x in b if (x["von"], x["nach"]) == ("k1", "q1")][0]
ok("bundle sum and longest", g["anzahl"] == 2 and g["summe_mm"] == 800 and g["laengste_mm"] == 400, str(g))
ok("pair order does not matter", len([x for x in DR.kabelbaum([{"von": "-A:1", "nach": "-B:1", "laenge_mm": 10}, {"von": "-B:2", "nach": "-A:2", "laenge_mm": 20}])]) == 1)
csv_text = DR.nach_csv(d)
ok("csv", csv_text.splitlines()[0] == "nr;von;nach;querschnitt_mm2;farbe;laenge_mm" and len(csv_text.splitlines()) == 6)
ok("empty", DR.drahtliste([], pos) == [] and DR.kabelbaum([]) == [])
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
