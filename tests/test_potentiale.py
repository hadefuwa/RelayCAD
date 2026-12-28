"""Net rules of the project check (D1, first two rules): a net that joins two supply potentials, and
several outputs driving one net. Built from real symbols and cross-reference arrows."""
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as I
import relaycad.ui.app as A
from relaycad.electrical import potentiale as P
from relaycad.electrical.logic import anschlusspunkte
from relaycad.electrical.pruefung import pruefe
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz, Leitung, Querverweis

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)
fac = holder._dict_zu_element


def place(rel, x, y, ind):
    d = block_laden(os.path.join(ROOT, "symbols", rel), fac)
    ref = BlockReferenz(x, y, d.name, d.elemente)
    ref.setze_attribute({"IND": ind})
    return ref


def pin(ref, name):
    for a in anschlusspunkte([ref]):
        if a.name.replace("Pin ", "", 1) == name:
            return round(a.x, 3), round(a.y, 3)
    raise KeyError(name)


def pfeil(text, x, y):
    """A cross-reference arrow whose base point sits at (x, y); returns it and its tip."""
    q = Querverweis(x, y, text, "abgehend", 0)
    return q, q.spitze_punkt()


# --- potential names
check(P.potential("L1") == "L1" and P.potential(" +24V ") == "+24V" and P.potential("0V") == "0V", "Potentialnamen")
check(P.potential("PE") == "PE" and P.potential("N") == "N" and P.potential("24 V") == "24V", "weitere Namen")
check(P.potential("A1") is None and P.potential("Pumpe") is None and P.potential("") is None, "keine Potentiale")
check(P.ist_ausgang("Q0.3") and P.ist_ausgang("OUT") and not P.ist_ausgang("I0.0") and not P.ist_ausgang("A1"), "Ausgangspins")

# --- rule 1: L1 and N on one net
q1, tip1 = pfeil("L1", 50, 50)
q2, tip2 = pfeil("N", 50, 20)
draht = Leitung(q1.basis_punkt()[0], q1.basis_punkt()[1], q2.basis_punkt()[0], q2.basis_punkt()[1])
kurz = [q1, q2, draht]
bef = P.netz_befunde(kurz)
check(len(bef) == 1 and bef[0][0] == P.REGEL_KURZSCHLUSS, "L1 und N im Netz: %s" % bef)
check(bef[0][1]["alle"] == "L1, N", "beide Potentiale genannt")

# the same potential twice is fine; two separate nets are fine
qa, _ = pfeil("L1", 50, 50)
qb, _ = pfeil("L1", 50, 20)
gleich = [qa, qb, Leitung(*qa.basis_punkt(), *qb.basis_punkt())]
check(P.netz_befunde(gleich) == [], "gleiches Potential zweimal: kein Befund")
qc, _ = pfeil("L1", 100, 50)
qd, _ = pfeil("N", 100, 20)
getrennt = [qc, qd, Leitung(qc.basis_punkt()[0], qc.basis_punkt()[1], qc.basis_punkt()[0] + 5, qc.basis_punkt()[1]),
            Leitung(qd.basis_punkt()[0], qd.basis_punkt()[1], qd.basis_punkt()[0] + 5, qd.basis_punkt()[1])]
check(P.netz_befunde(getrennt) == [], "zwei getrennte Netze: kein Befund")
qx, _ = pfeil("A1", 50, 50)
qy, _ = pfeil("B2", 50, 20)
check(P.netz_befunde([qx, qy, Leitung(*qx.basis_punkt(), *qy.basis_punkt())]) == [], "Verweisnamen sind keine Potentiale")

# the circuits below are deliberately half wired: leave the unconnected-pin rule (tests/test_offen.py) out
_alle = P.netz_befunde
P.netz_befunde = lambda els, regeln=tuple(r for r in P.ALLE_REGELN if r != P.REGEL_OFFEN), katalog=None, blatt=("", ""): _alle(els, regeln, katalog, blatt)

# --- rule 2: two PLC outputs on one net
d1 = place("10 PLC/PLC channel DO.relayblock", 0, 0, "-A1")
d2 = place("10 PLC/PLC channel DO.relayblock", 20, 0, "-A2")
a, b = pin(d1, "Q0.0"), pin(d2, "Q0.0")
bruecke = Leitung(a[0], a[1], b[0], b[1])
bef = P.netz_befunde([d1, d2, bruecke])
check(len(bef) == 1 and bef[0][0] == P.REGEL_AUSGANG, "zwei Ausgaenge auf einem Netz: %s" % bef)
check("-A1:Q0.0" in bef[0][1]["pins"] and "-A2:Q0.0" in bef[0][1]["pins"], "beide Pins genannt")
# one output to a load is fine
last = place("04 Coils and actuators/Coil.relayblock", 20, 30, "-K1")
c1 = pin(last, "A1")
check(P.netz_befunde([d1, last, Leitung(a[0], a[1], a[0], c1[1]), Leitung(a[0], c1[1], c1[0], c1[1])]) == [],
      "ein Ausgang an einer Spule: kein Befund")

# --- inside the project check, switchable
I.SPRACHE["aktuell"] = "en"
f = pruefe([(0, "Blatt", kurz)])
check(any("short circuit" in x.text and x.stufe == "fehler" for x in f), "Projektpruefung meldet den Kurzschluss: %s" % f)
f = pruefe([(0, "Blatt", [d1, d2, bruecke])])
check(any("outputs drive the same net" in x.text for x in f), "Projektpruefung meldet doppelte Ausgaenge")
check(not [x for x in pruefe([(0, "Blatt", kurz)], netz_regeln=()) if "short circuit" in x.text], "abschaltbar")
check(not [x for x in pruefe([(0, "Blatt", kurz)], netz_regeln=(P.REGEL_AUSGANG,)) if "short circuit" in x.text],
      "einzeln abschaltbar")
for lang in ("de", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    check(I.tr("pr.netz.kurzschluss", alle="L1, N") != "pr.netz.kurzschluss", "Text in " + lang)
I.SPRACHE["aktuell"] = "en"
print("OK     test_potentiale - OK (%d Pruefungen)" % ok)
