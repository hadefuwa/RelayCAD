"""C1 ratings per type: parsing what a user types, the starter catalogue, and the ratings in the parts list."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as I
import relaycad.model.core as core
from relaycad.electrical import bauteile as B
from relaycad.reports import netz as N, daten_listen as DL, seiten as S

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def near(a, b):
    return a is not None and abs(a - b) < 1e-9


check(near(B.zahl_mit_einheit("0,75 kW"), 750.0), "0,75 kW = 750 W")
check(near(B.zahl_mit_einheit("500 mA"), 0.5), "500 mA = 0.5 A")
check(near(B.zahl_mit_einheit("1.5kW"), 1500.0), "1.5kW ohne Leerzeichen")
check(near(B.zahl_mit_einheit("24 V"), 24.0) and near(B.zahl_mit_einheit("400"), 400.0), "Volt und blanke Zahl")
check(B.zahl_mit_einheit("") is None and B.zahl_mit_einheit("n/a") is None, "keine Zahl: None")
check(B.masse_lesen("90 x 18 x 58") == (90.0, 18.0, 58.0) and B.masse_lesen("45,5x90") == (45.5, 90.0, 0.0), "Masse")
check(B.masse_lesen("") is None, "keine Masse")

e = {"typ": "M1", "strom": "11 A", "leistung": "5,5 kW", "verlust": "", "spannung": "400 V", "masse": "40 x 80 x 90"}
w = B.nennwerte(e)
check(w == {"U": 400.0, "I": 11.0, "P": 5500.0, "masse": (40.0, 80.0, 90.0)}, "Nennwerte: %s" % w)
check(B.nennwerte({"typ": "X"}) == {} and B.nennwerte(None) == {}, "Eintrag ohne Werte")
n = B.normalisieren({"typ": " T ", "strom": " 6 A "})
check(n["typ"] == "T" and n["strom"] == "6 A" and all(k in n for k in B.RATING_FELDER), "normalisiert")

start = B.start_katalog()
check(len(start) >= 15 and len({s["typ"].upper() for s in start}) == len(start), "Startkatalog: eindeutige Typen")
check(all(B.nennwerte(s) for s in start), "jedes Startteil hat mindestens einen Nennwert")
check(all("U" in B.nennwerte(s) for s in start), "jedes Startteil hat eine Spannung")
motor = [s for s in start if s["typ"] == "MOTOR 2.2 kW"][0]
check(near(B.nennwerte(motor)["P"], 2200.0) and near(B.nennwerte(motor)["I"], 4.7), "Motor 2,2 kW")

# adding never changes an existing entry
vorhanden = [{"typ": "mcb c6", "strom": "99 A"}]
neu = B.katalog_ergaenzen(vorhanden, start)
check(neu[0] == {"typ": "mcb c6", "strom": "99 A"}, "vorhandener Eintrag bleibt")
check(sum(1 for x in neu if x["typ"].upper() == "MCB C6") == 1, "kein Duplikat (Gross/Klein egal)")
check(len(neu) == len(start), "alle anderen kommen dazu")

# ratings reach the parts list
VP = core.Verbindungspunkt
sym = [core.Rechteck(-5, -5, 5, 5), VP(0, 5, wert="1", tag="P1"), VP(0, -5, wert="2", tag="P2"), core.ElektroMaske(8, 0, rolle="haupt")]
b = core.BlockReferenz(40, 40, "Sym", sym)
b.attribute.update({"IND": "K1", "TYP": "CONTACTOR 9 A", "PER": ""})
bl = [(0, [core.Koordinatenfeld(0, 0, 287, 164, 6, 4), b])]
netz = N.Netz.aufbauen(bl)
sl = DL.stueckliste(bl, lambda i: i + 1, netz, start)
check(len(sl) == 1 and sl[0]["strom"] == "9 A" and sl[0]["spannung"] == "400 V" and sl[0]["leistung"] == "4 kW",
      "Stueckliste zeigt die Nennwerte: %s" % sl)
spalten = [s.key for s in S.lade_spalten("stueckliste")[0]]
check(all(k in spalten for k in ("spannung", "strom", "leistung")), "Spalten in der Stueckliste")
for lang in ("de", "en", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    check(all(I.tr(k) != k for k in ("rep.col.spannung", "rep.col.strom", "rep.col.leistung", "rep.col.verlust",
                                     "rep.col.masse", "dlg.bauteil.start")), "Texte in " + lang)
print("OK     test_bauteile - OK (%d Pruefungen)" % ok)
