"""create_block_variant (bridge / MCP): drawn elements become named variants of a block file."""
import os
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
from relaycad.automation import _Bruecke
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockBibliothek, Kreis, Linie, Verbindungspunkt

app = types.SimpleNamespace()
app._dict_zu_element = lambda d: A.CadApp._dict_zu_element(app, d)
zeichnung = [Kreis(100.0, 50.0, 4.0), Linie(95.0, 45.0, 105.0, 55.0)]
app._ziel_liste = lambda: zeichnung
ablage = tempfile.mkdtemp()
app._block_speicherordner = lambda: ablage
app.block_bibliothek = BlockBibliothek.__new__(BlockBibliothek)
app.block_bibliothek.setze = lambda d, persistieren=True: None
b = _Bruecke(app)
n = 0


def check(c, m):
    global n
    assert c, "FEHLER: " + m
    n += 1


def make(variant, indices, **kw):
    return b.befehle["create_block_variant"](dict(block="Pump", variant=variant, indices=indices,
                                                  base_x=100, base_y=50, **kw))


def fails(*args, **kw):
    try:
        make(*args, **kw)
    except ValueError:
        return True
    return False


pins = [{"name": "P", "x": 100, "y": 57.5}, {"name": "S", "x": 100, "y": 42.5}]
r = make("Fixed", [0], pins=pins, tag="-P")
check(r["variants"] == ["Fixed"], "the first variant keeps its name: %s" % r)
r = make("Variable", [0, 1], pins=pins, tag="-P")
check(r["variants"] == ["Fixed", "Variable"], "second variant added: %s" % r)

d = block_laden(r["path"], app._dict_zu_element)
fest, verstellbar = [e for _n, e in d.variante_liste()]
check(len(verstellbar) == len(fest) + 1, "each variant has its own elements")
kreis = next(e for e in fest if isinstance(e, Kreis))
check((kreis.cx, kreis.cy) == (0.0, 0.0), "moved to the base point")
vps = [e for e in fest if isinstance(e, Verbindungspunkt)]
check([(v.wert, v.x, v.y) for v in vps] == [("P", 0.0, 7.5), ("S", 0.0, -7.5)], "pins")
check(any(getattr(e, "typ", "") == "maske" and e.werte["IND"] == "-P" for e in fest), "device tag")
check((zeichnung[0].cx, len(zeichnung)) == (100.0, 2), "drawing unchanged")

check(fails("Fixed", [0]), "an existing name is refused")
check(make("Fixed", [1], replace=True)["variants"] == ["Fixed", "Variable"], "replace=true overwrites")
check(fails("X", []) and fails("X", [7]) and fails("", [0]), "bad input is refused")
print("test_variante_mcp: %d Pruefungen bestanden" % n)
