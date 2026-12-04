"""Interface style (EPLAN style / classic), page types and the device navigator."""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
from relaycad.common import i18n as I
from relaycad.model.core import ElektroMaske, Linie, Koordinatenfeld, Rechteck, Layout, Viewport

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

class V:
    def __init__(s, v): s.v = v
    def get(s): return s.v
    def set(s, v): s.v = v

CadApp = A.CadApp

# ---- the style decides the view names -------------------------------------------------
a = types.SimpleNamespace(stil="eplan")
a._eplan = lambda: CadApp._eplan(a)
I.SPRACHE["aktuell"] = "en"
check(CadApp._modell_text(a) == "Page", "EPLAN-Stil: Ansicht heisst Seite/Page")
a.stil = "klassisch"
check(CadApp._modell_text(a) == "Model", "klassisch: Ansicht heisst Modell/Model")
check(CadApp._modell_text(a, menue=True) == "Model", "klassisch: Menue heisst Modell/Model")
check(CadApp._eplan(types.SimpleNamespace()) is True, "ohne Angabe: EPLAN-Stil ist der Standard")
for lang in ("de", "en", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    for k in ("menu.stil", "menu.stil.eplan", "menu.stil.klassisch", "msg.stil.eplan", "msg.stil.klassisch",
              "layout.switcher.modell.klassisch", "menu.ansicht.modell.klassisch", "sb.geraete",
              "sb.geraete.ind", "sb.geraete.typ", "sb.geraete.hinweis", "msg.blattart.vorgabe"):
        check(I.tr(k) != k, "%s fehlt in %s" % (k, lang))
I.SPRACHE["aktuell"] = "en"

# ---- switching saves the style and refreshes the interface ---------------------------
gespeichert = {}
A.lade_konfiguration = lambda: dict(gespeichert)
A.speichere_konfiguration = lambda d: (gespeichert.clear(), gespeichert.update(d))
log = []
b = types.SimpleNamespace(stil="eplan", _stil_var=V("eplan"), status=types.SimpleNamespace(set=log.append),
                          _retranslate_ui=lambda: log.append("ui"), _ansicht_beschriften=lambda: log.append("bar"),
                          _statusbar_neu=lambda: None, blockleiste_arbeitsbereich_anwenden=lambda: None)
CadApp.stil_wechseln(b, "klassisch")
check(b.stil == "klassisch" and gespeichert.get("ui_stil") == "klassisch", "Stil wird gespeichert")
check("ui" in log and "bar" in log, "Oberflaeche wird neu aufgebaut")
n = len(log)
CadApp.stil_wechseln(b, "klassisch")
check(len(log) == n, "gleicher Stil: nichts passiert")
CadApp.stil_wechseln(b, "unsinn")
check(b.stil == "klassisch", "unbekannter Stil wird ignoriert")
CadApp.stil_wechseln(b, "eplan")
check(b.stil == "eplan" and gespeichert["ui_stil"] == "eplan", "zurueck in den EPLAN-Stil")

# ---- page types -----------------------------------------------------------------------
sk = CadApp._art_schluessel
check(sk("") == "schaltplan" and sk("Circuit diagram") == "schaltplan" and sk("Schaltplan") == "schaltplan",
      "Standardart = Schaltplan")
check(sk("Panel layout") == "gestell" and sk("Gestellansicht") == "gestell" and sk("Vista de bastidor") == "gestell",
      "Gestellansicht in allen Sprachen")
check(sk("Overview") == "uebersicht" and sk("Übersicht") == "uebersicht", "Uebersicht")
check(sk("Layout") == "layout" and sk("Anything else") == "sonstige", "Layout / sonstige")
c = types.SimpleNamespace(raster_mm=V(5.0), fang_mm=V(5.0), redraw=lambda: None,
                          status=types.SimpleNamespace(set=lambda t: None))
c._art_schluessel = CadApp._art_schluessel
c.ART_VORGABEN = CadApp.ART_VORGABEN
check(CadApp._blatt_art_anwenden(c, "Panel layout") is True and c.raster_mm.v == 10.0 and c.fang_mm.v == 10.0,
      "Gestellansicht: Raster und Fang 10 mm")
CadApp._blatt_art_anwenden(c, "")
check(c.raster_mm.v == 5.0, "Schaltplan: Raster 5 mm")
check(CadApp._blatt_art_anwenden(c, "Custom") is False and c.raster_mm.v == 5.0, "eigene Art aendert nichts")

# a new sheet carries the coordinate grid only when the current sheet is a circuit diagram
lay = Layout("Layout1", "A3 (420x297)", "#000000")
lay.elemente = [Rechteck(5, 5, 415, 292), Viewport(10, 10, 100, 80, 0, 0, 1.0)]
d = types.SimpleNamespace(einheit=V("mm"), massstab=V("1:1"), layout_format="A3 (420x297)", layers={},
                          raster_mm=5.0, fang_mm=5.0, _zahl=lambda x, dflt: x, layout_elemente=lay.elemente,
                          elemente=[Koordinatenfeld(0, 0)], _standard_layers=lambda vorlage=False: {})
mit = CadApp._leere_zeichnung_daten(d, True, True, True)
ohne = CadApp._leere_zeichnung_daten(d, True, True, False)
check(len(mit["elemente"]) == 1, "Schaltplan: Koordinatenraster wird uebernommen")
check(ohne["elemente"] == [] and len(ohne["layouts"][0]["elemente"]) == 1,
      "Gestellansicht: Rahmen ja, Raster nein")

# ---- device navigator --------------------------------------------------------------------
def maske(ind, typ=""):
    m = ElektroMaske(0, 0)
    m.werte = {"IND": ind, "TYP": typ}
    return m
e = types.SimpleNamespace(elemente=[maske("K10", "Contactor"), Linie(0, 0, 1, 1), maske("K2", "TYP"), maske("-F1"), maske("")])
liste = CadApp.geraete_liste(e)
check([x[0] for x in liste] == ["-F1", "K2", "K10"], "Geraete natuerlich sortiert, ohne Kennzeichen/Linien: %s" % [x[0] for x in liste])
check(liste[2][1] == "Contactor", "Typ wird angezeigt")
f = types.SimpleNamespace(elemente=[], auswahl=[], view={"zoom": 2.0, "ox": 0.0, "oy": 0.0},
                          canvas=types.SimpleNamespace(winfo_width=lambda: 1000, winfo_height=lambda: 600),
                          redraw=lambda: None, _ist_layout=lambda: False)
g = Linie(100, 50, 140, 70)
f.elemente = [g]
CadApp.geraet_anzeigen(f, g)
check(f.auswahl == [g], "Geraet wird ausgewaehlt")
check(abs(f.view["ox"] + 120 * 2.0 - 500) < 1e-6 and abs(f.view["oy"] - 60 * 2.0 - 300) < 1e-6,
      "Geraet liegt in der Mitte des Zeichenbereichs")
CadApp.geraet_anzeigen(f, Linie(0, 0, 1, 1))
check(f.auswahl == [g], "unbekanntes Element wird ignoriert")

print("OK     test_stil - OK (%d Pruefungen)" % ok)
