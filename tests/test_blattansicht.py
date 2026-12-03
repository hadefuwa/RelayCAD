"""Page view of the model: the sheet is a page of the chosen size, what lies outside is faded and
not printed; exports keep the chosen sheet size."""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
from relaycad.fileio import pdf as P
from relaycad.fileio.dxf_projekt import DxfSeite
from relaycad.model.core import Layout, Linie, Viewport, Layer, ZEICHNUNGSFORMATE

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

class V:
    def __init__(s, v): s.v = v
    def get(s): return s.v

def ctx(fmt, elemente, blatt=True, lay_elemente=()):
    lay = Layout("Layout1", fmt, "#000000")
    lay.elemente = list(lay_elemente)
    return types.SimpleNamespace(elemente=list(elemente), layers={"0": Layer("0", "#000000", 0.35, True)},
                                 layouts=[lay], aktives_layout=0, _einh_faktor=lambda: 1.0,
                                 dezimalkomma=V(False), blatt_modus=blatt, bericht=None,
                                 layout_format=fmt)

innen = Linie(10, 10, 50, 50)
aussen = Linie(500, 500, 600, 600)             # completely outside an A3 page (420 x 297)
quer = Linie(400, 100, 450, 100)               # crosses the right edge

for fmt in ZEICHNUNGSFORMATE:
    b, h = ZEICHNUNGSFORMATE[fmt]
    s = P.pdf_seite_erzeugen(ctx(fmt, [innen]), "modell", True, False)
    check((s.b, s.h) == (float(b), float(h)), "Seitengroesse = gewaehltes Blatt %s" % fmt)

# page view: content outside the page is not printed, the page is cut at its edge
c = ctx("A3 (420x297)", [innen, aussen, quer])
s = P.pdf_seite_erzeugen(c, "modell", True, False)
check(any("re W n" in op for op in s.ops), "Seite wird am Blattrand beschnitten")
n_linien = sum(1 for op in s.ops if " l " in op or op.endswith(" S") or " S " in op)
check(n_linien == 2, "Linie ausserhalb wird nicht gedruckt (%d Linien)" % n_linien)
s_ohne = P.pdf_seite_erzeugen(ctx("A3 (420x297)", [innen, quer]), "modell", True, False)
check(len(s.ops) == len(s_ohne.ops), "ausserhalb liegender Inhalt aendert die Seite nicht")

# the same through the layout route (sheet print / project print)
s2 = P.pdf_seite_erzeugen(c, "layout", True, False)
check((s2.b, s2.h) == (420.0, 297.0) and len(s2.ops) == len(s.ops), "Blattdruck = gleiche Seite")

# an empty page still prints (page size kept, no error)
s3 = P.pdf_seite_erzeugen(ctx("A4 (297x210)", []), "modell", True, False)
check((s3.b, s3.h) == (297.0, 210.0), "leeres Blatt wird gedruckt")

# frame / title block of the layout are printed on top
rahmen = Linie(5, 5, 415, 5)
s4 = P.pdf_seite_erzeugen(ctx("A3 (420x297)", [innen], lay_elemente=[rahmen]), "modell", True, False)
check(len(s4.ops) > len(P.pdf_seite_erzeugen(ctx("A3 (420x297)", [innen]), "modell", True, False).ops),
      "Rahmen des Layouts kommt mit aufs Blatt")

# DXF sheet: same clip, same size
d = P.pdf_seite_erzeugen(c, "layout", True, False, seite_klasse=DxfSeite)
check((d.b, d.h) == (420.0, 297.0), "DXF-Blatt hat die gewaehlte Groesse")

# page view off: the old behaviour (model fitted onto the sheet) is unchanged
a_aus = P.pdf_seite_erzeugen(ctx("A3 (420x297)", [innen, quer], blatt=False), "modell", True, False)
check(not any("re W n" in op for op in a_aus.ops), "ohne Blattansicht wie bisher")

# a layout with a viewport is composed on paper as before
vp = Viewport(10, 10, 100, 80, 0, 0, 1.0)
cv = ctx("A3 (420x297)", [innen], lay_elemente=[vp])
check(not P.blatt_modus_aktiv(cv), "Layout mit Viewport bleibt Papierlayout")
cb = ctx("A3 (420x297)", [innen]); cb.bericht = "kabel"
check(not P.blatt_modus_aktiv(cb), "Berichtsblaetter bleiben Layout")

# canvas: page rectangle, grid only on the page, fade outside
class Cv:
    def __init__(s): s.items = []
    def delete(s, *a): pass
    def winfo_width(s): return 1200
    def winfo_height(s): return 700
    def create_line(s, *a, **k): s.items.append(("line", a, k))
    def create_oval(s, *a, **k): s.items.append(("oval", a, k))
    def create_rectangle(s, *a, **k): s.items.append(("rect", a, k))
    def tag_lower(s, *a): pass
    def tag_raise(s, *a): pass

def zeichne(blatt, zoom=1.0, ox=100.0, oy=500.0):
    app = types.SimpleNamespace(canvas=Cv(), raster_sichtbar=V(True), raster_punktiert=V(False),
                                view={"zoom": zoom, "ox": ox, "oy": oy}, bg_modell="#120a1f",
                                raster_mm=5.0, raster_farbe=None, _blatt_farbe="#ffffff",
                                layout_format="A3 (420x297)", _ist_layout=lambda: False)
    app._blatt_modell = lambda: blatt
    app._zahl = lambda x, d: x
    app._raster_farben = lambda: A.CadApp._raster_farben(app)
    app._blatt_groesse = lambda: A.CadApp._blatt_groesse(app)
    app._blatt_umgebung = lambda: A.CadApp._blatt_umgebung(app)
    app.mm_to_px = lambda x, y: A.CadApp.mm_to_px(app, x, y)
    app._blatt_px = lambda: A.CadApp._blatt_px(app)
    app._blatt_schleier = lambda bl: A.CadApp._blatt_schleier(app, bl)
    A.CadApp._zeichne_raster(app)
    return app.canvas.items

items = zeichne(True)
seiten = [i for i in items if i[0] == "rect" and i[2].get("fill") == "#ffffff"]
check(len(seiten) == 1, "Blatt wird als weisse Flaeche gezeichnet")
x1, y1, x2, y2 = seiten[0][1]
check(abs((x2 - x1) - 420.0) < 1e-6 and abs((y2 - y1) - 297.0) < 1e-6, "Blatt ist 420 x 297 mm gross")
for k, a, kw in items:
    if k == "line":
        check(x1 - 1 <= a[0] <= x2 + 1 and x1 - 1 <= a[2] <= x2 + 1 and y1 - 1 <= a[1] <= y2 + 1
              and y1 - 1 <= a[3] <= y2 + 1, "Raster nur auf dem Blatt")
schleier = [i for i in items if i[0] == "rect" and i[2].get("stipple")]
check(len(schleier) == 4, "Rand ausserhalb wird abgedunkelt (%d Flaechen)" % len(schleier))
check(not [i for i in zeichne(False) if i[0] == "rect"], "ohne Blattansicht keine Flaeche")

# a new sheet takes over the frame / title block and the coordinate grid of the current sheet
from relaycad.model.core import Koordinatenfeld, Rechteck, Layout as _Lay
rahmen = Rechteck(5, 5, 415, 292)
vp2 = Viewport(10, 10, 100, 80, 0, 0, 1.0)
lay = _Lay("Layout1", "A3 (420x297)", "#000000")
lay.elemente = [rahmen, vp2]
alt = types.SimpleNamespace(
    einheit=V("mm"), massstab=V("1:1"), layout_format="A3 (420x297)", layers={}, raster_mm=5.0,
    fang_mm=5.0, _zahl=lambda x, d: x, layout_elemente=lay.elemente,
    _standard_layers=lambda vorlage=False: {},
    elemente=[Linie(0, 0, 10, 10), Koordinatenfeld(0, 0)])
neu = A.CadApp._leere_zeichnung_daten(alt, True, True)
check(len(neu["layouts"][0]["elemente"]) == 1, "neues Blatt: Rahmen uebernommen, Viewport nicht")
check([e["typ"] for e in neu["elemente"]] == ["koordinatenfeld"], "neues Blatt: Koordinatenraster uebernommen")
check(A.CadApp._leere_zeichnung_daten(alt, True)["elemente"] == [], "ohne Wunsch bleibt das Blatt leer")
check(A.CadApp._leere_zeichnung_daten(alt, False, True)["layouts"][0]["elemente"] == [],
      "erstes Blatt uebernimmt nichts")

# sheet list: type column shows the type, drawing sheets show the default, report sheets nothing
from relaycad.ui.sidebar import Seitenleiste as _SB
B = types.SimpleNamespace
check(_SB._art(B(art="Panel layout", bericht=None)) == "Panel layout", "Blattart wird angezeigt")
check(_SB._art(B(art="", bericht=None)) != "", "Zeichnungsblatt zeigt die Standardart")
check(_SB._art(B(art="", bericht="stueckliste")) == "", "Berichtsblatt zeigt keine Art")

print("OK     test_blattansicht - OK (%d Pruefungen)" % ok)
