"""The colour of one wire spreads to everything connected to it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.electrical import logic as L
from relaycad.model.core import Leitung, Verbindung

t = Verbindung(50.0, 0.0, arme=[0, 180, 90], punkt=True)
arm = {d: (x, y) for x, y, d in t.anschluesse()}
links = Leitung(0.0, 0.0, *arm[180])
rechts = Leitung(*arm[0], 100.0, 0.0)
hoch = Leitung(*arm[90], 50.0, 40.0)
ecke = Leitung(100.0, 0.0, 100.0, 30.0)
fremd = Leitung(0.0, 80.0, 100.0, 80.0)
els = [t, links, rechts, hoch, ecke, fremd]
rot = fremd.farbe
links.farbe, links.eig_farbe = "#000000", True
assert L.netz_farbe(els, [links]) == 4, "junction, branch, continuation and corner follow"
assert all(e.farbe == "#000000" for e in (t, rechts, hoch, ecke)), "all black"
assert fremd.farbe == rot, "an unconnected wire keeps its colour"
print("OK     test_leitung_farbe - OK (3 Pruefungen)")
