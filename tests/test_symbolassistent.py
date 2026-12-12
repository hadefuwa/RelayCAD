"""A8 symbol wizard: pins around a drawn body and a rectangle device from pin lists; the result is saved as a block,
loaded and net-traced like every library symbol."""
import os
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as I
I.SPRACHE["aktuell"] = "en"
import relaycad.ui.app as A
from relaycad.electrical import symbolassistent as SA
from relaycad.electrical.logic import anschlusspunkte
from relaycad.model.blocks import block_laden, block_speichern
from relaycad.model.core import (BlockDefinition, BlockReferenz, ElektroMaske, Leitung, Linie, Rechteck,
                                 Verbindungspunkt, vp_tags_eindeutig)
from relaycad_skin import drahtnummern

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)

check(SA.namen_lesen("A1, A2;A3") == ["A1", "A2", "A3"] and SA.namen_lesen("1 2 3") == ["1", "2", "3"]
      and SA.namen_lesen("") == [] and SA.namen_lesen(None) == [] and SA.namen_lesen("L+") == ["L+"], "names")
for von, bis, n in ((-5, 5, 1), (-5, 5, 2), (-10, 10, 3), (-2.5, 2.5, 3), (-10, 10, 4), (0, 7.5, 2), (-3, 3, 5)):
    p = SA.positionen(von, bis, n)
    check(len(p) == n and all(abs(v / 2.5 - round(v / 2.5)) < 1e-9 for v in p), "positions on the grid %s" % ((von, bis, n),))
    check(all(b - a >= 2.5 - 1e-9 for a, b in zip(p, p[1:])), "positions are apart %s" % ((von, bis, n),))
    check(n == 1 or abs((p[0] + p[-1]) / 2.0 - round((von + bis) / 2.0 / 2.5) * 2.5) < 1e-9, "centred %s" % ((von, bis, n),))

# body drawn by the user: a rectangle off the grid, pins around it
bbox = (-6.3, -4.1, 6.9, 5.2)
el = SA.geraet_um_koerper(bbox, oben=["A1", "A2"], unten=["B1"], links=["1", "2", "3"], rechts=["X"], ind="-U", rolle="hilfs")
vps = [e for e in el if isinstance(e, Verbindungspunkt)]
check([v.wert for v in vps] == ["A1", "A2", "B1", "1", "2", "3", "X"], "pins in the order given")
check(all(abs(v.x / 2.5 - round(v.x / 2.5)) < 1e-9 and abs(v.y / 2.5 - round(v.y / 2.5)) < 1e-9 for v in vps), "pins on the grid")
check(len({v.tag for v in vps}) == 7, "unique tags")
check({v.richtungen[0] for v in vps if v.wert in ("A1", "A2")} == {90} and vps[2].richtungen == [270]
      and vps[3].richtungen == [180] and vps[6].richtungen == [0], "pins point outward")
check(all(v.y > 5.2 for v in vps[:2]) and vps[2].y < -4.1 and vps[3].x < -6.3 and vps[6].x > 6.9, "pins are outside the body")
mk = [e for e in el if isinstance(e, ElektroMaske)]
check(len(mk) == 1 and mk[0].rolle == "hilfs" and mk[0].werte["IND"] == "-U", "mask with role and prefix")
check(SA.maske_erzeugen(bbox, "-K", "nonsense").rolle == "haupt", "unknown role falls back to main")
check(SA.pins_erzeugen(bbox) == [], "no pins asked: nothing")

# rectangle device from the pin lists
dev = SA.rechteck_geraet(oben=["A1", "A2"], unten=["B1"], links=["1", "2", "3", "4"], rechts=["X"], beschriftung="PSU", ind="-G")
rect = [e for e in dev if isinstance(e, Rechteck)][0]
check(rect.x2 - rect.x1 >= 15 and rect.y2 - rect.y1 >= 25, "body grows with the pin counts")
check(len([e for e in dev if isinstance(e, Verbindungspunkt)]) == 8, "all pins")

# the wizard moves the new elements to the middle of the view: every element type must move
vor = [(round(getattr(e, "x", getattr(e, "x1", 0)), 3), round(getattr(e, "y", getattr(e, "y1", 0)), 3)) for e in dev]
for e in dev:
    e.verschieben(50.0, -20.0)
nach = [(round(getattr(e, "x", getattr(e, "x1", 0)), 3), round(getattr(e, "y", getattr(e, "y1", 0)), 3)) for e in dev]
check(all(abs(b[0] - a[0] - 50.0) < 1e-6 and abs(b[1] - a[1] + 20.0) < 1e-6 for a, b in zip(vor, nach)), "every element moves")
for e in dev:
    e.verschieben(-50.0, 20.0)

# save as block, load, wire every pin, trace the nets
vp_tags_eindeutig(dev)
pfad = os.path.join(tempfile.mkdtemp(), "psu.relayblock")
block_speichern(pfad, BlockDefinition("Netzteil Test", (0.0, 0.0), dev))
d = block_laden(pfad, holder._dict_zu_element)
ref = BlockReferenz(100.0, 100.0, d.name, d.elemente)
ref.setze_attribute({"IND": "-G1"})
P = [(a.name.replace("Pin ", "", 1), round(a.x, 3), round(a.y, 3)) for a in anschlusspunkte([ref])]
check(sorted(n for n, _x, _y in P) == sorted(["A1", "A2", "B1", "1", "2", "3", "4", "X"]), "block keeps every pin: %s" % P)
check(all(abs((x - 100.0) / 2.5 - round((x - 100.0) / 2.5)) < 1e-6 and abs((y - 100.0) / 2.5 - round((y - 100.0) / 2.5)) < 1e-6
          for _n, x, y in P), "placed pins stay on the grid")
check(ref.geraet_maske() is not None and ref.geraet_maske().rolle == "haupt", "device mask survives the file")
wires = []
for n, x, y in P:
    dx, dy = (0, 10) if y > 105 else ((0, -10) if y < 95 else ((10, 0) if x > 100 else (-10, 0)))
    wires.append(Leitung(x, y, x + dx, y + dy))
nets = drahtnummern.netze([ref] + wires)
beruehrt = {pn for n in nets for pn in n["pins"]}
check({"-G1:" + n for n, _x, _y in P} <= beruehrt, "a wire at every pin reaches it")
by = {}
for i, n in enumerate(nets):
    for pn in n["pins"]:
        by[pn] = i
check(len({by["-G1:" + n] for n, _x, _y in P}) == len(P), "each pin is on its own net")

# no pin lists at all: still a valid body with a mask
leer = SA.rechteck_geraet()
check(len(leer) == 2 and isinstance(leer[0], Rechteck) and isinstance(leer[1], ElektroMaske), "empty wizard: box and mask")
print("OK (%d Pruefungen)" % ok)
