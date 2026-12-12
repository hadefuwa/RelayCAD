"""D1 rule 5: coils and contacts that do not pair up."""
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as I
I.SPRACHE["aktuell"] = "en"
import relaycad.ui.app as A
from relaycad.electrical import potentiale as P
from relaycad.electrical.pruefung import pruefe, WARNUNG
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)


def place(rel, ind, x=0):
    d = block_laden(os.path.join(ROOT, "symbols", rel), holder._dict_zu_element)
    r = BlockReferenz(x, 0, d.name, d.elemente)
    r.setze_attribute({"IND": ind} if ind else {})
    return r


coil = lambda ind, x=0: place("04 Coils and actuators/Coil.relayblock", ind, x)
no = lambda ind, x=0: place("02 Contacts and switches/NO contact.relayblock", ind, x)
button = lambda ind, x=0: place("02 Contacts and switches/NO contact.relayblock", ind, x)


def b(blaetter, eo=None):
    return [x for x in pruefe(blaetter, eo, netz_regeln=(P.REGEL_SPULE,)) if "no coil or driving" in x.text or "has no contact" in x.text]


check(b([(0, "S1", [coil("K1"), no("K1", 50)])]) == [], "coil and contact pair up")
r = b([(0, "S1", [no("K9")])])
check(len(r) == 1 and "K9" in r[0].text and r[0].stufe == WARNUNG, "contact without a coil")
r = b([(0, "S1", [coil("K2")])])
check(len(r) == 1 and "Coil K2" in r[0].text, "coil without a contact")
check(b([(0, "S1", [coil("K1")]), (1, "S2", [no("k1")])]) == [], "pairs across sheets, any case")
check(len(b([(0, "S1", [coil("K1")]), (1, "S2", [no("K1")])], {0: "A", 1: "B"})) == 2, "other installation location: no pair")
check(b([(0, "S1", [no("")])]) == [], "no identifier: not judged")
cz = place("13 Drives and starters/Overload relay 3-pole.relayblock", "F2")
ct = place("13 Drives and starters/Overload relay contact NC.relayblock", "F2", 40) \
    if os.path.exists(os.path.join(ROOT, "symbols", "13 Drives and starters", "Overload relay contact NC.relayblock")) else None
if ct is not None:
    check(b([(0, "S1", [cz, ct])]) == [], "overload relay contact pairs with the relay")
check([x for x in pruefe([(0, "S1", [no("K9")])], netz_regeln=()) if "no coil or driving" in x.text] == [], "rule can be switched off")
check(b([(0, "S1", [coil("Y1")])]) == [], "a valve coil without contact is fine (only relay coils K are checked)")
fl = place("16 Fluid power/Valve 5_2 solenoid spring.relayblock", "Y1")
check(b([(0, "S1", [fl, coil("Y1", 60)])]) == [], "fluid valve and its coil pair")
check(P.REGEL_SPULE in P.ALLE_REGELN, "on by default")
print("OK (%d Pruefungen)" % ok)
