"""The busbar tap connects its three pins inside (attribute BRIDGE): wires on any two of them are one
net, also when the tap is rotated or mirrored. A symbol without BRIDGE keeps its pins separate."""
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz, Leitung
from relaycad.electrical.logic import verbindungspunkte
from relaycad_skin import drahtnummern

holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)
n = [0, 0]


def ok(name, bed):
    n[0] += 1
    if not bed:
        n[1] += 1
        print("FAIL", name)


def nets_of(rel, **kw):
    d = block_laden(os.path.join(ROOT, "symbols", rel), holder._dict_zu_element)
    ref = BlockReferenz(100, 100, d.name, d.elemente, **kw)
    ref.setze_attribute({"IND": "-X1"})
    # one short wire away from every pin
    wires = [Leitung(v.x, v.y, v.x + (v.x - 100) * 4, v.y + (v.y - 100) * 4) for v in verbindungspunkte([ref])]
    return drahtnummern.netze([ref] + wires)


for kw in ({}, {"winkel": 90}, {"winkel": 180}):
    nets = nets_of("01 Connections/Busbar tap.relayblock", **kw)
    ok("busbar tap is one net %s" % kw, len(nets) == 1 and nets[0]["pins"] == ["-X1:1", "-X1:2", "-X1:3"])

def old_tap():
    """A tap as stored before the attribute existed: no BRIDGE anywhere."""
    d = block_laden(os.path.join(ROOT, "symbols", "01 Connections/Busbar tap.relayblock"), holder._dict_zu_element)
    elements = [e for e in d.elemente if getattr(e, "tag", "") != "BRIDGE"]
    ref = BlockReferenz(100, 100, d.name, elements)
    ref.setze_attribute({"IND": "-X1"})
    wires = [Leitung(v.x, v.y, v.x + (v.x - 100) * 4, v.y + (v.y - 100) * 4) for v in verbindungspunkte([ref])]
    return ref, drahtnummern.netze([ref] + wires)


ref, nets = old_tap()
ok("old tap has no attribute", "BRIDGE" not in ref.attribute)
ok("old tap is one net too", len(nets) == 1)
ok("coil pins stay separate", len(nets_of("04 Coils and actuators/Coil.relayblock")) == 2)
print("%d checks, %d failed" % tuple(n))
sys.exit(1 if n[1] else 0)
