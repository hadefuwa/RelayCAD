"""Lesson 13: placing for me, turning the sensors and drawing the wires for me completes every step,
and the finished sheet has each device on its own input with no signals shorted."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_lektionen as TL
from relaycad_skin import drahtnummern

w = TL.L.Werkbank(TL.fake_tutorial(13))
liste = []
w.t._liste = lambda: liste
w.a._snapshot = w.a.redraw = lambda: None
w.a._einrasten = lambda refs: None
w.a._ziel_liste = lambda: liste
w.a._dict_zu_element = TL._app_klasse._dict_zu_element.__get__(w.a)
w.a.block_bibliothek = TL.types.SimpleNamespace(setze=lambda d, persistieren=True: None)
w.a._block_layer = lambda elemente: "0"
w.a._elektro_layer = lambda name: "0"
w.a._layer_daten_fuer = lambda name: {"layer": "0"}
w.a.zeichenfarbe, w.a._staerke_neu = "#000000", lambda: None
w.a.linientyp = TL.types.SimpleNamespace(get=lambda: "Volllinie")
w.a.eigene_farbe = TL.types.SimpleNamespace(get=lambda: False)
TL.P.LEKTIONEN[13](w)
for g in w.alle:
    g.setzen(w.t)
n = 0
for st in w.s:
    knoepfe = dict((k, f) for k, f in st.get("knoepfe") or [])
    for name in ("Turn it for me", "Place them for me", "Draw these wires for me"):
        if name in knoepfe:
            knoepfe[name]()
            TL.check(st["fertig"](), "Lektion 13: %s nicht erfuellt" % st["titel"])
            n += 1
TL.check(n == 9, "Lektion 13: 9 Schritte mit Helferknopf, %d" % n)
netze = drahtnummern.netze(liste)
for i, ziel in enumerate(("S12:14", "%s:22", "S13:14", "S14:14", "S14:24", "B1:BK", "B2:BK")):
    netz = next(x for x in netze if "A7:I0.%d" % i in x["pins"])
    TL.check(len(netz["pins"]) == 2 and not netz["pfeile"], "Lektion 13: I0.%d nur ein Geraet: %s" % (i, netz["pins"]))
print("OK     test_lektion13 - OK (%d Pruefungen)" % TL.ok if hasattr(TL, "ok") else "OK     test_lektion13 - OK")
