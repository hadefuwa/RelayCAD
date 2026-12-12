import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from relaycad.electrical import plattenbelegung as PB

n = [0, 0]
def ok(name, bed, msg=""):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name, msg)

t = lambda i, b, h, g="A": {"id": i, "b": b, "h": h, "gruppe": g}
r = PB.anordnen([t("Q1", 18, 90), t("Q2", 18, 90), t("K1", 45, 85)], 499, 1496)
ok("all placed", not r["nicht_platziert"] and len(r["positionen"]) == 3)
ok("first rail under the duct", r["positionen"]["Q1"] == (0.0, 40.0))
ok("same rail, left to right", r["positionen"]["Q2"][1] == 40.0 and r["positionen"]["Q2"][0] == 18 + PB.ABSTAND)
ok("one rail", len(r["reihen"]) == 1)

# 20 percent spare: usable width of a 100 mm plate is 80
r = PB.anordnen([t("a", 40, 20), t("b", 40, 20), t("c", 40, 20)], 100, 400)
ok("wraps at 80 percent", r["reihen"] == [["a", "b"], ["c"]] or r["reihen"] == [["a"], ["b"], ["c"]], str(r["reihen"]))
ok("a (40) + b (40) + gap (5) = 85 > 80: one per rail", r["reihen"] == [["a"], ["b"], ["c"]], str(r["reihen"]))
ok("ducts between rails", r["positionen"]["b"][1] == 40 + 20 + 40 and r["positionen"]["c"][1] == 40 + 2 * (20 + 40))

# groups stay together
r = PB.anordnen([t("a1", 30, 50, "A"), t("a2", 30, 50, "A"), t("b1", 30, 50, "B"), t("b2", 30, 50, "B")], 150, 600)
ok("group B starts a new rail when it does not fit the rest", r["reihen"] == [["a1", "a2"], ["b1", "b2"]], str(r["reihen"]))
r = PB.anordnen([t("a1", 30, 50, "A"), t("b1", 30, 50, "B")], 220, 600)
ok("two small groups share a rail", r["reihen"] == [["a1", "b1"]], str(r["reihen"]))
r = PB.anordnen([t("a1", 60, 50, "A"), t("b1", 60, 50, "B"), t("b2", 60, 50, "B")], 220, 600)
ok("group moves to a fresh rail rather than split", r["reihen"] == [["a1"], ["b1", "b2"]], str(r["reihen"]))
r = PB.anordnen([t(str(i), 60, 50, "A") for i in range(6)], 220, 600)
ok("a group wider than a rail is split", len(r["reihen"]) == 3 and not r["nicht_platziert"], str(r["reihen"]))

# nothing fits / too big
r = PB.anordnen([t("big", 600, 100)], 499, 1496)
ok("too wide is reported", r["nicht_platziert"] == ["big"] and not r["positionen"])
r = PB.anordnen([t("tall", 50, 1500)], 499, 1496)
ok("too tall is reported", r["nicht_platziert"] == ["tall"])
r = PB.anordnen([t(str(i), 100, 100, str(i)) for i in range(20)], 200, 400)
ok("rails beyond the plate height are reported", len(r["nicht_platziert"]) > 0 and len(r["positionen"]) + len(r["nicht_platziert"]) == 20, str(r))
ok("everything placed is inside the plate", all(x + 100 <= 200 and y + 100 <= 400 for x, y in r["positionen"].values()))
ok("deterministic", PB.anordnen([t(str(i), 100, 100, str(i)) for i in range(20)], 200, 400) == r)
ok("empty", PB.anordnen([], 499, 1496) == {"positionen": {}, "nicht_platziert": [], "reihen": [], "frei": 1.0})
ok("free share", 0.0 <= PB.anordnen([t("a", 50, 50)], 100, 100)["frei"] <= 1.0)
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
