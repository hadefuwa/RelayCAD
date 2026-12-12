import os, sys, tempfile, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model import konfiguration as K, systeme as S

n = [0, 0]
def ok(name, bed):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name)

# ---- configurations
d = {}
k = K.lesen(d)
ok("empty", k == {"optionen": [], "konfigurationen": {}, "aktiv": "", "blaetter": {}})
k["optionen"] = ["Cooling", "Conv2", "Cooling", " "]
k["konfigurationen"] = {"Basic": ["Cooling", "Ghost"], "Full": ["Cooling", "Conv2"]}
k["blaetter"] = {"b2.cadjson": "Conv2", "b3.cadjson": "Cooling", "b4.cadjson": "Nope"}
k["aktiv"] = "Basic"
K.schreiben(d, k)
k = K.lesen(d)
ok("normalized", k["optionen"] == ["Cooling", "Conv2"] and k["konfigurationen"]["Basic"] == ["Cooling"])
ok("unknown option dropped from sheets", "b4.cadjson" not in k["blaetter"])
dateien = ["b1.cadjson", "b2.cadjson", "b3.cadjson", "b4.cadjson"]
ok("active config filters", K.aktive_blaetter(k, dateien) == [0, 2, 3])
k["aktiv"] = "Full"
ok("full keeps all", K.aktive_blaetter(k, dateien) == [0, 1, 2, 3])
k["aktiv"] = ""
ok("no config keeps all", K.aktive_blaetter(k, dateien) == [0, 1, 2, 3])
k["aktiv"] = "Basic"
ok("unknown active reset", K.lesen({"konfiguration": {"optionen": ["A"], "konfigurationen": {}, "aktiv": "X"}})["aktiv"] == "")
ok("compare", K.vergleich(k, "Basic", "Full") == ([], ["Conv2"]))
K.option_entfernen(k, "Cooling")
ok("remove option everywhere", k["optionen"] == ["Conv2"] and k["konfigurationen"]["Basic"] == [] and "b3.cadjson" not in k["blaetter"])

# ---- systems
blatt = {"elemente": [{"typ": "text", "inhalt": "Motor {POWER} kW", "x": 0},
                      {"typ": "block", "block_name": "Motor", "attribute": {"IND": "-M{N}", "TYP": "x"},
                       "elemente": [{"typ": "maske", "werte": {"IND": "-M{N}"}}, {"typ": "text", "inhalt": "{N}"}]},
                      {"typ": "linie", "layer": "{POWER}"}]}
ok("placeholders found", S.platzhalter(blatt) == ["N", "POWER"])
neu = S.ersetzen(blatt, {"N": "3", "POWER": "7.5"})
ok("text replaced", neu["elemente"][0]["inhalt"] == "Motor 7.5 kW")
ok("attributes replaced", neu["elemente"][1]["attribute"]["IND"] == "-M3")
ok("nested replaced", neu["elemente"][1]["elemente"][0]["werte"]["IND"] == "-M3" and neu["elemente"][1]["elemente"][1]["inhalt"] == "3")
ok("structure fields untouched", neu["elemente"][2]["layer"] == "{POWER}")
ok("original untouched", blatt["elemente"][0]["inhalt"] == "Motor {POWER} kW")
ok("unknown stays", S.ersetzen(blatt, {})["elemente"][0]["inhalt"] == "Motor {POWER} kW")
with tempfile.TemporaryDirectory() as t:
    p = S.speichern(t, "Motor feeder", [("Feeder {N}", blatt)], {"POWER": "4", "N": "1"}, "A feeder")
    ok("saved", os.path.basename(p) == "Motor feeder.relaysystem")
    try: S.speichern(t, "Motor feeder", [("x", blatt)]); ok("no overwrite", False)
    except S.SystemFehler: ok("no overwrite raises", True)
    try: S.speichern(t, "x", []); ok("empty raises", False)
    except S.SystemFehler: ok("empty raises", True)
    s = S.laden(p)
    ok("loaded", s["name"] == "Motor feeder" and s["parameter"] == {"POWER": "4", "N": "1"})
    b = S.einfuegen(s, {"N": "2"})
    ok("defaults and given values", b[0][0] == "Feeder 2" and b[0][1]["elemente"][0]["inhalt"] == "Motor 4 kW")
    ok("empty value keeps default", S.einfuegen(s, {"N": ""})[0][0] == "Feeder 1")
    t2 = os.path.join(t, "proj"); os.makedirs(t2)
    S.speichern(t2, "Motor feeder", [("Project one", blatt)])
    lst = S.auflisten(t, t2, os.path.join(t, "nix"))
    ok("project folder wins on equal names", len(lst) == 1 and lst[0]["pfad"].startswith(t2))
    open(os.path.join(t, "bad.relaysystem"), "w").write("{}")
    ok("bad file ignored", len(S.auflisten(t)) == 1)
    try: S.laden(os.path.join(t, "bad.relaysystem")); ok("bad raises", False)
    except S.SystemFehler: ok("bad raises", True)
    S.loeschen(p)
    ok("deleted", not os.path.exists(p))
# the list and CSV exports follow the active configuration too (they filter with _konfig_filtern)
import types
from relaycad.ui.systeme_ui import SystemeMixin
h = types.SimpleNamespace(projekt=types.SimpleNamespace(daten=d, blaetter=[types.SimpleNamespace(datei=f) for f in dateien]))
h._konfig_indizes = lambda ind: SystemeMixin._konfig_indizes(h, ind)
infos = ["i0", "i1", "i2", "i3"]
d["konfiguration"]["aktiv"] = "Basic"
ok("export filter keeps the active sheets and their numbers", SystemeMixin._konfig_filtern(h, infos, [0, 1, 2, 3]) == (["i0", "i2", "i3"], [0, 2, 3]))
d["konfiguration"]["aktiv"] = ""
ok("export filter without configuration keeps all", SystemeMixin._konfig_filtern(h, infos, [0, 1, 2, 3]) == (infos, [0, 1, 2, 3]))
ok("export filter passes a read error on", SystemeMixin._konfig_filtern(h, None, None) == (None, None))
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
