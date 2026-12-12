"""D1 rule 3: a device rated for another voltage than the supply potential on its net."""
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
from relaycad.electrical.logic import anschlusspunkte
from relaycad.electrical.pruefung import pruefe, WARNUNG
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz, Leitung, Querverweis
from relaycad.reports.daten_listen import katalog_dict

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)


def coil(typ):
    d = block_laden(os.path.join(ROOT, "symbols", "04 Coils and actuators", "Coil.relayblock"), holder._dict_zu_element)
    r = BlockReferenz(0, 0, d.name, d.elemente)
    r.setze_attribute({"IND": "K1", "TYP": typ})
    return r


def mit_potential(ref, pot):
    p = anschlusspunkte([ref])[0]
    x, y = round(p.x, 3), round(p.y, 3)
    return [ref, Leitung(x, y, x, y - 20), Querverweis(x, y - 20, pot, "eingehend", 0)]


def befund(els, kat):
    return [b for b in pruefe([(0, "S1", els)], katalog=katalog_dict(kat)) if "rated voltage" in b.text]


kat24 = [{"typ": "C24", "spannung": "24 V DC"}]
kat230 = [{"typ": "C230", "spannung": "230 V AC"}]
check(P.REGEL_SPANNUNG in P.ALLE_REGELN, "rule is on by default")
check(P.potential_spannung("+24V") == (24.0, "DC") and P.potential_spannung("230VAC") == (230.0, "AC")
      and P.potential_spannung("24V") == (24.0, "") and P.potential_spannung("L1") is None
      and P.potential_spannung("0V") is None, "voltage of a potential")
check(len(befund(mit_potential(coil("C24"), "+24V"), kat24)) == 0, "24 V DC coil on +24V is fine")
b = befund(mit_potential(coil("C230"), "+24V"), kat230)
check(len(b) == 1 and "K1" in b[0].text and "+24V" in b[0].text and b[0].stufe == WARNUNG, "230 V coil on +24V")
check(len(befund(mit_potential(coil("C24"), "230VAC"), kat24)) == 1, "24 V coil on 230 V")
check(len(befund(mit_potential(coil("C24"), "24VAC"), kat24)) == 1, "DC rating on an AC net")
check(len(befund(mit_potential(coil("C24"), "24V"), kat24)) == 0, "net without AC/DC is judged by number only")
check(len(befund(mit_potential(coil("C24"), "L1"), kat24)) == 0, "mains phases carry no number: not judged")
check(len(befund(mit_potential(coil("X"), "+24V"), kat24)) == 0, "type not in the catalogue: skipped")
check(len(befund(mit_potential(coil("C24"), "+24V"), [{"typ": "C24"}])) == 0, "no rating: skipped")
check(len(befund(mit_potential(coil("C24"), "+24V"), [{"typ": "C24", "spannung": "26 V"}])) == 0, "within tolerance")
check(len(befund(mit_potential(coil("C230"), "+24V"), [])) == 0, "empty catalogue: skipped")
check(not [b for b in pruefe([(0, "S1", mit_potential(coil("C230"), "+24V"))], katalog=katalog_dict(kat230),
                             netz_regeln=(P.REGEL_KURZSCHLUSS,)) if "rated voltage" in b.text], "rule can be switched off")
print("OK (%d Pruefungen)" % ok)
