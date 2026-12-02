# -*- coding: utf-8 -*-
"""Print project: a drawing sheet whose layout is empty prints its model instead of a blank page.
Also: symbol names are shown in English (stored names unchanged) and the default sheet name follows
the interface language."""
import io
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401  (installs the tkinter stand-in)
import relaycad.common.i18n as I
from relaycad.fileio.pdf import pdf_mehrseitig_erzeugen
from relaycad.model import core
from relaycad.model.blocks import anzeigename
from relaycad.model.project import Projekt
from pypdf import PdfReader

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


class _Var:
    def __init__(self, v=False):
        self.v = v

    def get(self):
        return self.v


def ctx(elemente, layout_elemente=(), bericht=None):
    lay = core.Layout("Layout1", core.Layout.STANDARD_FORMAT, "#ffffff")
    lay.elemente = list(layout_elemente)
    return types.SimpleNamespace(
        elemente=list(elemente), layers={"0": core.Layer("0", "#ffffff", 0.35)}, layouts=[lay],
        aktives_layout=0, _einh_faktor=lambda: 1.0, dezimalkomma=_Var(False), bericht=bericht)


def inhalt(pdf_bytes):
    """[(page width, bytes of drawing commands)] of every page."""
    out = []
    for p in PdfReader(io.BytesIO(pdf_bytes)).pages:
        c = p.get_contents()
        out.append((float(p.mediabox[2]), len(c.get_data()) if c is not None else 0))
    return out


linie = core.Linie(0, 0, 100, 60)

# 1. empty layout + drawing in the model -> the drawing is printed (it used to be a blank page)
pdf, skip = pdf_mehrseitig_erzeugen([("Blatt 1", ctx([linie]))], "layout", False, False)
seiten = inhalt(pdf)
check(len(seiten) == 1 and not skip, "eine Seite")
check(seiten[0][1] > 100, "Seite mit Zeichnung statt leerer Seite (%d Bytes)" % seiten[0][1])

# 2. a layout that was set up (has content) is printed as it is, not replaced by the model
leer = inhalt(pdf_mehrseitig_erzeugen([("Blatt 1", ctx([], [core.Linie(10, 10, 50, 50)]))], "layout", False, False)[0])
check(leer[0][1] > 100, "Layout mit Inhalt wird gedruckt")
modell_pdf = pdf_mehrseitig_erzeugen([("Blatt 1", ctx([linie], [core.Linie(10, 10, 50, 50)]))], "layout", False, False)[0]
nur_layout = pdf_mehrseitig_erzeugen([("Blatt 1", ctx([], [core.Linie(10, 10, 50, 50)]))], "layout", False, False)[0]
check(inhalt(modell_pdf)[0][1] == inhalt(nur_layout)[0][1], "vorhandenes Layout bleibt unveraendert")

# 3. nothing anywhere: still no crash (blank page as before)
pdf, skip = pdf_mehrseitig_erzeugen([("Leer", ctx([])), ("Blatt 2", ctx([linie]))], "layout", False, False)
check(len(inhalt(pdf)) >= 1, "leere Blaetter bringen nichts zum Absturz")

# 4. symbol names: English in the English interface, stored names untouched, German unchanged
I.SPRACHE["aktuell"] = "en"
check(anzeigename("Leitungsschutz 3pol") == "Circuit breaker 3-pole", "Leitungsschutz -> Circuit breaker")
check(anzeigename("3 Schließer") == "NO contact 3-pole", "Schliesser -> NO contact")
check(anzeigename("Eigener Block") == "Eigener Block", "unbekannter Name bleibt")
I.SPRACHE["aktuell"] = "de"
check(anzeigename("Leitungsschutz 3pol") == "Leitungsschutz 3pol", "Deutsch bleibt deutsch")

# 5. default sheet name follows the language
for lang, wort in (("en", "Sheet"), ("de", "Blatt"), ("es", "Hoja"), ("fr", "Feuille")):
    I.SPRACHE["aktuell"] = lang
    check(I.tr("blatt.name") == wort, "blatt.name in " + lang)
p = Projekt("T", ".")
check(p.neuer_blattname(I.tr("blatt.name")) == "Feuille 1", "Blattname im Projekt")
check(p.neuer_blattname() == "Blatt 1", "Standard bleibt Blatt (Modell ohne Sprache)")
I.SPRACHE["aktuell"] = "en"

print("OK     test_pdf_leer - OK (%d Pruefungen)" % ok)
