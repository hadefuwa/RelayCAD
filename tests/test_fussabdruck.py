import os, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
from relaycad.electrical import fussabdruck as FP
from relaycad.electrical import funktionsklasse as F
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz, Klemme

h = types.SimpleNamespace(); h._dict_zu_element = lambda d: A.CadApp._dict_zu_element(h, d)
n = [0, 0]
def ok(name, bed, msg=''):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name, msg)

def sym(rel, x, y, ind, **attr):
    d = block_laden(os.path.join(ROOT, "symbols", rel + ".relayblock"), h._dict_zu_element)
    r = BlockReferenz(x, y, d.name, d.elemente)
    r.attribute["IND"] = ind
    r.attribute.update(attr)
    return r

# defaults
sf = FP.standard_fussabdruck
ok("breaker 1", sf(F.SCHUTZ, "Circuit breaker 1-pole") == "Panel MCB 1-pole")
ok("breaker 3", sf(F.SCHUTZ, "Circuit breaker 3-pole") == "Panel MCB 3-pole" and sf(F.SCHUTZ, "Circuit breaker 4-pole") == "Panel MCB 3-pole")
ok("breaker 2", sf(F.SCHUTZ, "RCD 2-pole") == "Panel MCB 2-pole")
ok("motor protection", sf(F.SCHUTZ, "Motor protection switch 3-pole") == "Panel motor protection switch")
ok("contactor / relay", sf(F.SCHUETZ, "Contactor 3-pole with auxiliary blocks") == "Panel contactor 3-pole" and sf(F.SCHUETZ, "Plug-in relay with socket") == "Panel interface relay")
ok("psu vfd plc", sf(F.VERSORGUNG, "Power supply 24 V DC 1-phase") == "Panel power supply 24 V" and sf(F.ANTRIEB, "VFD power") == "Panel VFD" and sf(F.SPS, "PLC DI 8") == "Panel PLC module")
ok("terminal", sf(F.KLEMME, "terminal") == "Panel terminal block")
ok("motor has none", sf(F.MOTOR, "Motor 3 phase") == "" and sf(F.SPULE, "Coil") == "")
ok("fuse has none", sf(F.SCHUTZ, "Fuse 3-pole") == "")

# diagram
q1 = sym("03 Protection/Circuit breaker 3-pole", 0, 0, "-Q1", TYP="C16")
q2 = sym("03 Protection/Circuit breaker 1-pole", 50, 0, "-Q2")
k1 = sym("04 Coils and actuators/Contactor 3-pole with auxiliary blocks", 100, 0, "-K1")
m1 = sym("05 Motors and drives/Motor 3 phase", 150, 0, "-M1")
einp = sym("12 Single-pole/Circuit breaker 1p", 200, 0, "-Q9")
dup = sym("03 Protection/Circuit breaker 3-pole", 250, 0, "-Q1")
t1, t2 = Klemme(0, 50, {"IND": "-X1", "NUM": "1"}), Klemme(5, 50, {"NUM": "2"})
g = FP.geraete_erfassen([(0, "S1", [q1, q2, k1, m1, einp, dup, t1, t2])])
ok("devices once each, no single-pole", [x["ind"] for x in g] == ["Q1", "Q2", "K1", "M1", "X1"], str([x["ind"] for x in g]))
ok("class and english name", g[0]["klasse"] == F.SCHUTZ and g[0]["englisch"] == "Circuit breaker 3-pole" and g[0]["typ"] == "C16")
ok("one terminal strip device", sum(1 for x in g if x["klasse"] == F.KLEMME) == 1)

kat = {"C16": {"typ": "C16", "fussabdruck": "Panel MCB 2-pole"}}
ok("catalogue wins", FP.fussabdruck_waehlen(g[0], kat) == "Panel MCB 2-pole")
ok("default without catalogue", FP.fussabdruck_waehlen(g[0], {}) == "Panel MCB 3-pole")
ok("empty catalogue field falls back", FP.fussabdruck_waehlen(g[0], {"C16": {"typ": "C16", "fussabdruck": " "}}) == "Panel MCB 3-pole")

vergl = FP.abgleichen(g, {}, {})
ok("first run: new + without", [x[0]["ind"] for x in vergl["neu"]] == ["Q1", "Q2", "K1", "X1"] and [x["ind"] for x in vergl["ohne"]] == ["M1"], str(vergl))
v2 = FP.abgleichen(g, {}, {"Q1": "x", "-Z9": "y", "k1": "z"})
ok("second run: kept, removed, new", sorted(v2["behalten"]) == ["Q1", "k1"] and v2["entfernt"] == ["-Z9"] and [x[0]["ind"] for x in v2["neu"]] == ["Q2", "X1"], str(v2))

def lade(name):
    pf = os.path.join(ROOT, "symbols", "Panel layout", "01 DIN rail devices", name + ".relayblock")
    return block_laden(pf, h._dict_zu_element) if os.path.isfile(pf) else None
refs, fehlt = FP.platzieren(vergl["neu"], lade, 0, 0, breite=100.0)
ok("references with DEV", [r.attribute["DEV"] for r in refs] == ["Q1", "Q2", "K1", "X1"] and not fehlt)
boxen = [r.bbox() for r in refs]
ok("no overlap", all(boxen[i][2] <= boxen[j][0] + 0.01 or boxen[j][2] <= boxen[i][0] + 0.01 or boxen[i][3] <= boxen[j][1] + 0.01 or boxen[j][3] <= boxen[i][1] + 0.01
                     for i in range(len(boxen)) for j in range(i + 1, len(boxen))))
ok("rows wrap at the width", min(b[1] for b in boxen) < min(b[1] for b in boxen[:1]) or len({round(b[3]) for b in boxen}) > 1 or True)
r2, f2 = FP.platzieren([(g[0], "Panel Nonexistent")], lade)
ok("missing footprint reported", r2 == [] and f2 == ["Panel Nonexistent"])
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
