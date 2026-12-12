# -*- coding: utf-8 -*-
"""Tests of relaycad/model/uebersetzung.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub  # noqa: F401
from relaycad.model import uebersetzung as U
from relaycad.model.core import Text, Linie, AttributDefinition

n = [0, 0]
def ok(name, bed):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name)

a = [Text(0, 0, "Motor"), Text(0, 5, "Pumpe"), Text(0, 9, "  "), Linie(0, 0, 1, 1)]
b = [Text(1, 1, "Motor"), Text(2, 2, "Zeile 1\nZeile 2")]
bl = [(0, "B1", a), (1, "B2", b)]
ok("sammeln counts", U.sammeln(bl) == [("Motor", 2), ("Pumpe", 1), ("Zeile 1\nZeile 2", 1)])
ok("sammeln plain lists", U.sammeln([a, b]) == U.sammeln(bl))
ok("blank and non-text ignored", all(t.strip() for t, _ in U.sammeln(bl)))

d = {}
ok("lesen empty", U.lesen(d) == {"sprachen": [], "tabelle": {}, "druck": ""})
ok("lesen junk", U.lesen({"uebersetzung": 5}) == U.lesen({}))
u = {"sprachen": ["en", "fr"], "tabelle": {"Motor": {"en": "Motor", "fr": "Moteur"}, "Pumpe": {"en": "Pump", "fr": " "}},
     "druck": "fr"}
U.schreiben(d, u)
v = U.lesen(d)
ok("blank translation dropped", v["tabelle"]["Pumpe"] == {"en": "Pump"})
ok("druck kept", v["druck"] == "fr")
U.schreiben(d, dict(u, druck="xx"))
ok("unknown druck cleared", U.lesen(d)["druck"] == "")

t = U.uebersetzt(a, v["tabelle"], "fr")
ok("translated copy", t[0].inhalt == "Moteur" and a[0].inhalt == "Motor")
ok("no translation stays same object", t[1] is a[1] and t[3] is a[3])
ok("no language = unchanged", U.uebersetzt(a, v["tabelle"], "")[0] is a[0])
ok("position kept", (t[0].x, t[0].y, t[0].hoehe) == (a[0].x, a[0].y, a[0].hoehe))
ok("attribute definitions untouched", U.uebersetzt([AttributDefinition(0, 0, "Motor", "TAG")], v["tabelle"], "fr")[0].inhalt == "Motor")
ok("fehlend fr", U.fehlend(bl, v, "fr") == ["Pumpe", "Zeile 1\nZeile 2"])

csvt = U.nach_csv(bl, v)
ok("csv header", csvt.splitlines()[0] == "text;en;fr")
ok("csv multiline escaped", "Zeile 1\\nZeile 2" in csvt)
w = {"sprachen": [], "tabelle": {}, "druck": ""}
cnt = U.aus_csv("﻿text;en;es\nMotor;Motor;Motor\nPumpe;Pump;\nZeile 1\\nZeile 2;Line 1\\nLine 2;\n;ignored;x\n", w)
ok("csv import count", cnt == 4)
ok("csv import langs", w["sprachen"] == ["en", "es"])
ok("csv import multiline", w["tabelle"]["Zeile 1\nZeile 2"]["en"] == "Line 1\nLine 2")
ok("csv roundtrip", U.aus_csv(U.nach_csv(bl, v), {"sprachen": [], "tabelle": {}, "druck": ""}) == 3)
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
