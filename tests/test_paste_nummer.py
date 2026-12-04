"""Pasted / duplicated devices are renumbered (K1 -> K2) when their designation is already used."""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.electrical import nummerierung as NUM

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def geraet(ind, rolle="haupt", x=0.0, y=0.0):
    maske = types.SimpleNamespace(rolle=rolle, einpolig=False)
    return types.SimpleNamespace(typ="block", attribute={"IND": ind}, x=x, y=y, geraet_maske=lambda: maske)


def ind(e): return e.attribute["IND"]


alt = [geraet("Q1", y=230), geraet("K1", "haupt", y=180), geraet("K1", "hilfs", y=170), geraet("M1", y=130)]
neu = [geraet("Q1", y=230, x=80), geraet("K1", "haupt", y=180, x=80), geraet("K1", "hilfs", y=170, x=80), geraet("M1", y=130, x=80)]
abb = NUM.kopien_umnummerieren(neu, [(0, alt + neu)])
check([ind(e) for e in neu] == ["Q2", "K2", "K2", "M2"], "kopierter Stromkreis: Q2 K2 K2 M2 (Hilfsteil folgt dem Hauptsymbol)")
check([ind(e) for e in alt] == ["Q1", "K1", "K1", "M1"], "Original bleibt unveraendert")
check(abb == {"Q1": "Q2", "K1": "K2", "M1": "M2"}, "Zuordnung alt -> neu")
neu2 = [geraet("Q1", y=230, x=160)]
NUM.kopien_umnummerieren(neu2, [(0, alt + neu + neu2)])
check(ind(neu2[0]) == "Q3", "naechste freie Nummer nach der hoechsten (Q3)")
# a lone auxiliary contact copied next to its coil keeps its designation
kontakt = [geraet("K1", "hilfs", y=100)]
check(NUM.kopien_umnummerieren(kontakt, [(0, alt + kontakt)]) == {} and ind(kontakt[0]) == "K1", "einzelner Kontakt behaelt K1")
# numbers on other sheets count too
fremd = [geraet("F7", y=10)]
neu3 = [geraet("F1", y=20)]
fremd2 = [geraet("F1", y=5)]
NUM.kopien_umnummerieren(neu3, [(0, fremd2 + neu3), (1, fremd)])
check(ind(neu3[0]) == "F8", "hoechste Nummer anderer Blaetter zaehlt (F8)")
# prefix-only designations are left alone (the numbering command handles them)
a = [geraet("-K")]; n = [geraet("-K")]
check(NUM.kopien_umnummerieren(n, [(0, a + n)]) == {} and ind(n[0]) == "-K", "ohne Nummer: unveraendert")
# prefix with dash keeps the dash
a = [geraet("-K3")]; n = [geraet("-K3")]
NUM.kopien_umnummerieren(n, [(0, a + n)])
check(ind(n[0]) == "-K4", "-K3 -> -K4")
# free designation: no change
n = [geraet("K9")]
check(NUM.kopien_umnummerieren(n, [(0, alt + n)]) == {} and ind(n[0]) == "K9", "freie Nummer bleibt")
print("OK     test_paste_nummer - OK (%d Pruefungen)" % ok)
