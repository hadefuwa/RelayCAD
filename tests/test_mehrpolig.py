"""Single-line to multi-line (B3): a feeder of single-pole symbols becomes the multi-pole power circuit."""
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
from relaycad.electrical import mehrpolig as MP
from relaycad.electrical.logic import anschlusspunkte
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz, Leitung

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)
fac = holder._dict_zu_element
SYM = os.path.join(ROOT, "symbols")
lade = lambda pfad: block_laden(pfad, fac)
tab = MP.tabelle(SYM)
check(len(tab) == len(MP.ZUORDNUNG), "every mapped pair exists in the library (%d of %d)" % (len(tab), len(MP.ZUORDNUNG)))
check(all(os.path.isfile(p) for p in tab.values()), "paths exist")


def ein(stamm, x, y, ind, **attr):
    d = block_laden(os.path.join(SYM, "12 Single-pole", stamm + ".relayblock"), fac)
    r = BlockReferenz(x, y, d.name, d.elemente)
    r.attribute["IND"] = ind
    r.attribute.update(attr)
    return r


def pins(ref):
    return [(round(a.x, 3), round(a.y, 3)) for a in anschlusspunkte([ref])]


def feeder(x, ind_q, ind_f, ind_m, ober_y=100):
    q = ein("Circuit breaker 1p", x, ober_y, ind_q, TYP="C16")
    f = ein("Motor protection switch 1p", x, ober_y - 40, ind_f, TYP="MS 4")
    m = ein("Motor 3 phase 1p", x, ober_y - 80, ind_m, MAN="Siemens")
    ws = []
    for a, b in ((q, f), (f, m)):
        lo = min(pins(a), key=lambda p: p[1])
        hi = max(pins(b), key=lambda p: p[1])
        ws.append(Leitung(lo[0], lo[1], hi[0], hi[1]))
    return [q, f, m] + ws


sheet = feeder(0, "-Q1", "-Q2", "-M1") + feeder(100, "-Q3", "-Q4", "-M2")
neu, rep = MP.multi_line_erzeugen(sheet, tab, lade)
check(rep["feeders"] == 2 and rep["devices"] == 6, "two feeders of three devices: %s" % rep)
check(rep["wires"] == 12 and not rep["skipped"], "3 poles x 2 joints x 2 feeders: %s" % rep)
refs = [e for e in neu if isinstance(e, BlockReferenz)]
check([r.attribute["IND"] for r in refs] == ["-Q1", "-Q2", "-M1", "-Q3", "-Q4", "-M2"], "names kept, order top to bottom")
check(refs[0].attribute["TYP"] == "C16" and refs[2].attribute["MAN"] == "Siemens", "values kept")
check(refs[0].block_name != sheet[0].block_name, "multi-pole symbols are used")
check(len(pins(refs[0])) == 6 and len(pins(refs[2])) == 3, "3 poles breaker, 3 phases motor")
check(refs[0].y > refs[1].y > refs[2].y, "stacked downward")
check(refs[3].x > refs[0].x, "second feeder to the right")
check(all(not r.geraet_maske() or not getattr(r.geraet_maske(), "einpolig", False) for r in refs), "multi-line devices are no single-pole copies")

# the wires touch the pins of both devices
punkte = {p for r in refs for p in pins(r)}
leitungen = [e for e in neu if isinstance(e, Leitung)]
check(all((round(w.x1, 3), round(w.y1, 3)) in punkte and (round(w.x2, 3), round(w.y2, 3)) in punkte for w in leitungen),
      "every wire ends on pins")

# the nets of the new sheet connect breaker to motor
from relaycad_skin import drahtnummern
nets = drahtnummern.netze(neu)
check(len(nets) == 12, "12 separate nets (3 per joint x 4 joints): %d" % len(nets))
check(all(len(n["pins"]) == 2 for n in nets), "each net joins two pins")

# devices not in the table are ignored; empty sheet gives nothing
check(MP.multi_line_erzeugen([], tab, lade)[0] == [], "empty sheet")
check(MP.multi_line_erzeugen([Leitung(0, 0, 5, 5)], tab, lade)[1]["devices"] == 0, "no single-pole symbols")
# a mismatch of pole counts is reported and not wired
rcd = ein("RCD 1p", 200, 100, "-F1")
mot = ein("Motor 3 phase 1p", 200, 60, "-M3")
w = Leitung(*min(pins(rcd), key=lambda p: p[1]), *max(pins(mot), key=lambda p: p[1]))
neu2, rep2 = MP.multi_line_erzeugen([rcd, mot, w], tab, lade)
check(rep2["devices"] == 2 and rep2["wires"] == 0 and len(rep2["skipped"]) == 1, "RCD (4 poles) to motor (3): reported, not wired: %s" % rep2)
# a missing block is reported
neu3, rep3 = MP.multi_line_erzeugen(sheet[:3], tab, lambda p: None)
check(rep3["devices"] == 0 and len(rep3["skipped"]) == 3, "missing blocks reported")
print("test_mehrpolig OK", ok)
