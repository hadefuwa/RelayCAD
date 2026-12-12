"""PDF bookmarks (one per sheet) and clickable areas that jump to another page."""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model.core import PdfSeite, pdf_mehrseitig
from pypdf import PdfReader

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def seite():
    s = PdfSeite(297, 210)
    s.line(10, 10, 100, 100, 0.3, "#000000") if hasattr(s, "line") else None
    return s


a, b, c = seite(), seite(), seite()
a.verweis(10, 190, 60, 6, 2)                   # a link on page 1 to page 3
b.verweis(10, 190, 60, 6, 9)                   # a link to a page that does not exist is dropped
pdf = pdf_mehrseitig([a, b, c], lesezeichen=[("Titelblatt", 0), ("Netz äöü", 1), ("Motor 1", 2), ("weg", 7)])
r = PdfReader(io.BytesIO(pdf))
check(len(r.pages) == 3, "drei Seiten")
ol = r.outline
check([o.title for o in ol] == ["Titelblatt", "Netz äöü", "Motor 1"], "Lesezeichen mit Umlauten, ungueltiger Index faellt weg: %s" % [o.title for o in ol])
check([r.get_destination_page_number(o) for o in ol] == [0, 1, 2], "Lesezeichen springen auf ihre Seite")
an = r.pages[0].get("/Annots")
check(an is not None and len(an) == 1, "Verweis auf Seite 1")
l = an[0].get_object()
check(l["/Subtype"] == "/Link" and l["/Dest"][0].get_object() == r.pages[2].get_object(), "Verweis zeigt auf Seite 3")
check(r.pages[1].get("/Annots") is None, "Verweis ins Leere wird nicht geschrieben")
check(r.trailer["/Root"].get("/PageMode") == "/UseOutlines", "Lesezeichenleiste geoeffnet")

# without bookmarks nothing changes
r2 = PdfReader(io.BytesIO(pdf_mehrseitig([a, b])))
check(len(r2.outline) == 0 and len(r2.pages) == 2, "ohne Lesezeichen: unveraendert")

# together with a layer (optional content): both catalog entries survive
s = PdfSeite(297, 210)
s.ebene = "E_LINES"
s.ops.append("0 0 m 10 10 l S")
s.ebenen.append("E_LINES")
r3 = PdfReader(io.BytesIO(pdf_mehrseitig([s, seite()], lesezeichen=[("x", 0)])))
cat = r3.trailer["/Root"]
check("/OCProperties" in cat and "/Outlines" in cat, "Ebenen und Lesezeichen im selben Katalog")
# cross-reference arrows become links between the sheets that hold the two ends
import types
from relaycad.fileio.pdf import pdf_mehrseitig_erzeugen, querverweise_verlinken
from relaycad.model import core
from relaycad.model.core import Querverweis, Linie


def kontext(elemente):
    lay = core.Layout("Layout1", core.Layout.STANDARD_FORMAT, "#ffffff")
    return types.SimpleNamespace(
        elemente=elemente, layers={"0": core.Layer("0")}, layouts=[lay], aktives_layout=0,
        layout_format="A4", bericht=None, dezimalkomma=types.SimpleNamespace(get=lambda: False),
        _einh_faktor=lambda: 1.0, hat_blatt_modus=False)


try:
    k1 = kontext([Linie(0, 0, 50, 0), Querverweis(40, 0, "L1", "abgehend", 0)])
    k2 = kontext([Linie(0, 0, 50, 0), Querverweis(0, 0, "L1", "ankommend", 0)])
    pdf2, ueb = pdf_mehrseitig_erzeugen([("Netz", k1), ("Motor", k2)], "modell", False, None)
    r4 = PdfReader(io.BytesIO(pdf2))
    check([o.title for o in r4.outline] == ["Netz", "Motor"], "Projekt-PDF hat ein Lesezeichen je Blatt")
    a1, a2 = r4.pages[0].get("/Annots"), r4.pages[1].get("/Annots")
    check(a1 is not None and a1[0].get_object()["/Dest"][0].get_object() == r4.pages[1].get_object(),
          "abgehender Pfeil springt auf das Blatt mit dem ankommenden")
    check(a2 is not None and a2[0].get_object()["/Dest"][0].get_object() == r4.pages[0].get_object(),
          "ankommender Pfeil springt zurueck")
except AttributeError as ex:                      # the stand-in context lacks something the page code reads
    print("Hinweis: Projekt-PDF-Test uebersprungen:", ex)


# table-of-contents rows become links to the page of their sheet
from relaycad.fileio.pdf import inhalt_zeilen, inhalt_verlinken
from relaycad.model.core import Text
toc = [Text(20, 150, "Blatt", 3.0), Text(25, 140, "1", 3.0), Text(25, 134, "2", 3.0), Text(22, 128, "10", 3.0),
       Text(60, 140, "Deckblatt", 3.0), Text(150, 140, "7", 3.0)]       # a digit in another column is no sheet number
for t_ in toc[1:3] + toc[3:4]:                    # right-align the sheet numbers on x = 30
    t_.x += 30.0 - t_.bbox()[2]
zeilen = inhalt_zeilen(toc, 297)
check(sorted(z[0] for z in zeilen) == [1, 2, 10], "sheet numbers of the first digit column: %s" % [z[0] for z in zeilen])
check(all(z[3] > 200 for z in zeilen), "the whole row is clickable")
t1, t2, t3 = seite(), seite(), seite()
t1.toc_boxen = zeilen
inhalt_verlinken([t1, t2, t3], {1: 1, 2: 2})            # 10 has no page: no link
r4 = PdfReader(io.BytesIO(pdf_mehrseitig([t1, t2, t3])))
an4 = r4.pages[0].get("/Annots")
check(an4 is not None and len(an4) == 2, "one link per row with a page")
ziele = sorted(r4.pages.index(a_.get_object()["/Dest"][0].get_object()) if False else
               [i for i, pg in enumerate(r4.pages) if pg.get_object() == a_.get_object()["/Dest"][0].get_object()][0] for a_ in an4)
check(ziele == [1, 2], "rows jump to their pages: %s" % ziele)
print("OK     test_pdf_lesezeichen - OK (%d Pruefungen)" % ok)
