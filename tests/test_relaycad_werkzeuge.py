"""Tools added while redrawing a real project in RelayCAD: slashed terminals, arrows
showing only their target, styled wires against automatic duplicates, covered rails,
wire names from arrow texts and light colours in the PDF."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model.core import (Klemme, Kreis, Linie, Leitung, Querverweis, Text,
                                 LEITUNG_FARBE)
from relaycad.electrical import logic as L

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


# --- terminal "schraeg": IEC circle with a diagonal stroke -------------------
k = Klemme(0, 0, {"IND": "X0", "NUM": "1"}, darstellung="schraeg")
el = k.aufgeloest()
check(any(isinstance(e, Kreis) and abs(e.r - 1.5) < 1e-9 for e in el), "Kreis 3 mm")
check(any(isinstance(e, Linie) for e in el), "Schraegstrich")
check(k.anschluss_oben() == (0.0, 1.5) and k.anschluss_unten() == (0.0, -1.5),
      "Anschluesse am Kreisrand")
texte = {e.inhalt for e in el if isinstance(e, Text)}
check({"X0", "1"} <= texte, "IND und NUM beschriftet")
check(k.to_dict().get("darstellung") == "schraeg", "Darstellung gespeichert")

# --- cross reference without its identifier ----------------------------------
q = Querverweis(0, 0, "L1a", "abgehend", 270, name_sichtbar=False)
check(not any(isinstance(e, Text) and e.inhalt == "L1a" for e in q.aufgeloest()),
      "Kennung ausgeblendet")
q2 = Querverweis(0, 0, "L1a", "abgehend", 270)
check(any(isinstance(e, Text) and e.inhalt == "L1a" for e in q2.aufgeloest()),
      "Standard zeigt Kennung")
check("name_sichtbar" not in q2.to_dict(), "Standard: Datei unveraendert")
check(q.to_dict().get("name_sichtbar") is False, "ausgeblendet wird gespeichert")
check(Querverweis(**{k: v for k, v in q.to_dict().items() if k != "typ"}).name_sichtbar is False,
      "laedt wieder")

# --- styled wire wins over the automatic duplicate ---------------------------
auto = Leitung(0, 0, 0, 10, auto=True)
schwarz = Leitung(0, 0, 0, 10, farbe="#111111", staerke=0.6)
check(L._gestylt(schwarz) and not L._gestylt(auto), "gestylt erkannt")
vorhanden, weg = {"k": auto}, []
L._behalten(vorhanden, "k", schwarz, weg)
check(vorhanden["k"] is schwarz and weg == [auto], "gestylte Leitung bleibt")
vorhanden, weg = {"k": schwarz}, []
L._behalten(vorhanden, "k", Leitung(0, 0, 0, 10), weg)
check(vorhanden["k"] is schwarz and len(weg) == 1, "ungestylte Kopie faellt weg")

# --- a rail drawn in segments covers the automatic piece ---------------------
stuecke = [Leitung(0, 0, 0, 40), Leitung(0, 40, 0, 100)]
check(L._abgedeckt(0, 0, 0, 100, stuecke), "Schiene in Stuecken deckt ab")
check(not L._abgedeckt(0, 0, 0, 120, stuecke), "Luecke am Ende")
check(not L._abgedeckt(0, 0, 0, 100, [Leitung(0, 0, 0, 40), Leitung(0, 45, 0, 100)]),
      "Luecke in der Mitte")
check(L._abgedeckt(0, 5, 50, 5, [Leitung(0, 5, 50, 5)]), "waagerecht")

# --- wire names from arrow texts ---------------------------------------------
from relaycad_skin import drahtnummern as D
import inspect
check("nur_benannt" in inspect.signature(D.nummerieren).parameters, "Option nur_benannt")

# --- PDF colours on the white sheet ------------------------------------------
import relaycad_skin
relaycad_skin._pdf_patchen()
from relaycad.fileio import pdf
t = Text(0, 0, "PSU1", farbe="#fefefe", eig_farbe=True)
check(pdf._pdf_farbe(t, {}, True) == "#fefefe", "gewaehltes Weiss bleibt weiss")
gelb = Text(0, 0, "SR1", farbe="#ffff00", eig_farbe=True)
check(pdf._pdf_farbe(gelb, {}, True) == "#ffff00", "Gelb bleibt gelb")
w = Text(0, 0, "x", farbe="#ffffff", eig_farbe=True)
check(pdf._pdf_farbe(w, {}, True) == "#000000", "Upstream-Weiss wird schwarz")
check(pdf._pdf_farbe(gelb, {}, False) == "#000000", "Schwarzdruck")
check(LEITUNG_FARBE.startswith("#"), "Leitungsfarbe")

print(f"test_relaycad_werkzeuge - OK ({ok} Pruefungen)")
