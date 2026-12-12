# -*- coding: utf-8 -*-
"""Tests of relaycad/electrical/vorplanung.py and the pre-planning rule of the project check."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub  # noqa: F401
from relaycad.electrical import vorplanung as VP
from relaycad.electrical.pruefung import pruefe, WARNUNG, HINWEIS
from relaycad.model.core import ElektroMaske

n = [0, 0]
def ok(name, bed):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name)

ok("normalize strips dash", VP.normalisieren({"ind": " -K1 ", "typ": " Rel "}) == {"ind": "K1", "typ": "Rel", "funktion": "", "symbol": ""})
ok("normalize empty", VP.normalisieren({"ind": " "}) is None and VP.normalisieren("x") is None)
d = {}
VP.plan_schreiben(d, [{"ind": "K1"}, {"ind": "k1"}, {"ind": ""}, {"ind": "Q1", "typ": "Breaker"}])
ok("write keeps all valid", len(d["vorplanung"]) == 3)
ok("read drops duplicates", [e["ind"] for e in VP.plan_lesen(d)] == ["K1", "Q1"])
ok("read of nothing", VP.plan_lesen(None) == [] and VP.plan_lesen({}) == [])
ok("ids", VP.ids_erzeugen("K", 3, 4) == ["K4", "K5", "K6"])

csv_text = "ind;typ;funktion;symbol\nK1;Contactor;Main;Contactor 3-pole\n-Q1;Breaker;;\nK1;dup;;\n"
plan = VP.aus_csv(csv_text)
ok("csv import", [e["ind"] for e in plan] == ["K1", "Q1"] and plan[0]["symbol"] == "Contactor 3-pole")
ok("csv without header", [e["ind"] for e in VP.aus_csv("M1,Motor,Pump\nM2,Motor,Fan\n")] == ["M1", "M2"])
ok("csv tab + bom", [e["ind"] for e in VP.aus_csv("﻿Device\tType\nF1\tFuse\n")] == ["F1"])
ok("csv column order", VP.aus_csv("type;device\nFuse;F9\n")[0] == {"ind": "F9", "typ": "Fuse", "funktion": "", "symbol": ""})
ok("csv empty", VP.aus_csv("") == [])
ok("csv roundtrip", VP.aus_csv(VP.nach_csv(plan)) == plan)

def gerat(ind, rolle="haupt"):
    return ElektroMaske(0, 0, {"IND": ind}, rolle=rolle)

blaetter = [(0, "B1", [gerat("K1"), gerat("-F7"), gerat("K9", "hilfs")]), (1, "B2", [])]
plan = [{"ind": "K1", "typ": "Contactor", "funktion": "", "symbol": ""},
        {"ind": "Q1", "typ": "Breaker", "funktion": "", "symbol": ""}]
ok("drawn ids", sorted(VP.zeichnet_geraete(blaetter)) == ["f7", "k1"])
offen, fertig, ungeplant = VP.status(plan, blaetter)
ok("status open", [e["ind"] for e in offen] == ["Q1"])
ok("status drawn", [e["ind"] for e in fertig] == ["K1"])
ok("status unplanned", ungeplant == ["F7"])
ok("no plan, no findings", VP.befunde_texte([], blaetter) == [])
b = pruefe(blaetter, vorplanung=plan)
w = [x for x in b if x.stufe == WARNUNG and "Q1" in x.text]
h = [x for x in b if x.stufe == HINWEIS and "F7" in x.text]
ok("check: planned but undrawn warns", len(w) == 1)
ok("check: drawn but unplanned hints", len(h) == 1)
ok("check: nothing without plan", not [x for x in pruefe(blaetter) if "Q1" in x.text or "F7" in x.text])

import tempfile
with tempfile.TemporaryDirectory() as t:
    os.makedirs(os.path.join(t, "A", "B"))
    f = os.path.join(t, "A", "B", "Contactor  3-pole.relayblock")
    open(f, "w").write("{}")
    ok("symbol_pfad finds", VP.symbol_pfad("contactor 3-pole", t) == f)
    ok("symbol_pfad miss", VP.symbol_pfad("nope", t) == "" and VP.symbol_pfad("", t) == "")
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
