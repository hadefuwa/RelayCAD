"""B7: a plug connector drawn in parts (for example on two sheets, each showing other pins) is no duplicate."""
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
from relaycad.electrical.pruefung import pruefe
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)


def stecker(ind, pins, x=0):
    d = block_laden(os.path.join(ROOT, "symbols", "01 Connections", "Fieldbus connector M12.relayblock"), holder._dict_zu_element)
    r = BlockReferenz(x, 0, d.name, d.elemente)
    r.setze_attribute({"IND": ind, **{"VP%d" % (i + 1): p for i, p in enumerate(pins)}})
    return r


def doppelt(blaetter):
    return [b for b in pruefe(blaetter, netz_regeln=()) if "exists" in b.text and "times" in b.text]


check(doppelt([(0, "S1", [stecker("-X5", ["1", "2"])]), (1, "S2", [stecker("-X5", ["3", "4"])])]) == [], "two parts with other pins")
check(len(doppelt([(0, "S1", [stecker("-X5", ["1", "2"])]), (1, "S2", [stecker("-X5", ["2", "3"])])])) == 2, "a pin shown twice is a duplicate")
check(len(doppelt([(0, "S1", [stecker("-X5", ["1", "2"])]), (1, "S2", [stecker("-X5", ["1", "2"])])])) == 2, "the same connector twice")
d = block_laden(os.path.join(ROOT, "symbols", "04 Coils and actuators", "Coil.relayblock"), holder._dict_zu_element)
k1, k2 = (BlockReferenz(0, 0, d.name, d.elemente) for _ in range(2))
k1.setze_attribute({"IND": "-K1", "VP1": "A1", "VP2": "A2"})
k2.setze_attribute({"IND": "-K1", "VP1": "B1", "VP2": "B2"})
check(len(doppelt([(0, "S1", [k1]), (1, "S2", [k2])])) == 2, "a coil drawn twice stays a duplicate whatever its pins")
print("OK (%d Pruefungen)" % ok)
