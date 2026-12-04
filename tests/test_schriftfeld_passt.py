"""Title block: a value wider than its cell is made smaller so it stays inside the cell."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model import titleblock as T
from relaycad.model.core import pdf_textbreite, CAD_VERSALHOEHE

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

b = T.make_block("t", T.default_elements("en"), 297, 210)
lang = {"TITLE": "Project2 - Terminal diagram - long", "DRAWN": "Hamed Adefuwa",
        "SHEET": "Terminal diagram - Schematic", "PROJECT": "Project2", "SCALE": "1:1", "PAGE": "6"}
b.attribute.update(lang)
b._cache = None
texte = {e.inhalt: e for e in b.aufgeloest() if e.typ == "text" and e.inhalt in lang.values()}
zellen = {"TITLE": 68.5, "DRAWN": 38.5, "SHEET": 68.5}          # free width in mm (cell - margins)
for tag, frei in zellen.items():
    e = texte[lang[tag]]
    w = pdf_textbreite(e.inhalt, e.hoehe / CAD_VERSALHOEHE)
    check(w <= frei, "%s passt in die Zelle (%.1f <= %.1f)" % (tag, w, frei))
    check(e.hoehe < 4.0, "%s ist kleiner geworden" % tag)
    check(e.hoehe >= 1.5, "%s nicht kleiner als 1,5 mm" % tag)
for tag in ("PROJECT", "SCALE", "PAGE"):
    check(texte[lang[tag]].hoehe == 4.0, "%s kurz: Schrift bleibt 4 mm" % tag)

# template without a vertical line between two fields: the next field on the row ends the cell
from relaycad.model import core as C
ad1 = C.AttributDefinition(-119.0, 15.0, None, 2.5, 0.0, "Arial", "unten_links", tag="DRAWN_DATE", prompt="d", wert="")
ad2 = C.AttributDefinition(-104.0, 15.0, None, 2.5, 0.0, "Arial", "unten_links", tag="TITLE1", prompt="t", wert="")
b2 = T.make_block("t2", [C.Rechteck(-287, 0, 0, 25), ad1, ad2], 297, 210)
b2.attribute.update({"DRAWN_DATE": "02/12/2026"})
b2._cache = None
d = [e for e in b2.aufgeloest() if e.typ == "text" and e.inhalt == "02/12/2026"][0]
check(d.hoehe < 2.5, "Datum ohne Trennlinie wird bis zum naechsten Feld verkleinert")
check(pdf_textbreite(d.inhalt, d.hoehe / CAD_VERSALHOEHE) <= 13.0, "Datum bleibt vor dem Titelfeld")
print("OK     test_schriftfeld_passt - OK (%d Pruefungen)" % ok)
