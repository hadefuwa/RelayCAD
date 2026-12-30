"""Manage variants: scan, filter, rename, delete, default, copy, undo, export, import."""
import json
import os
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
import relaycad.ui.variantenfenster  # noqa: F401  (imports cleanly)
from relaycad.common.i18n import TEXTE
from relaycad.model import variantenverwaltung as V
from relaycad.model.blocks import block_laden, block_speichern, symbol_ordner
from relaycad.model.core import BlockDefinition, Kreis, Linie, Verbindungspunkt

fabrik = types.SimpleNamespace()
fabrik._dict_zu_element = lambda d: A.CadApp._dict_zu_element(fabrik, d)
n = 0


def check(c, m):
    global n
    assert c, "FEHLER: " + m
    n += 1


def zeichnung(r, pin=7.5):
    return [Kreis(0.0, 0.0, r), Linie(-r, 0.0, r, 0.0), Verbindungspunkt(0.0, pin, wert="P", tag="VP1")]


wurzel = tempfile.mkdtemp()


def anlegen(rel, name, varianten):
    pfad = os.path.join(wurzel, *rel.split("/"))
    if varianten:
        d = BlockDefinition(name, (0, 0), varianten[0][1], varianten)
    else:
        d = BlockDefinition(name, (0, 0), zeichnung(3))
    return block_speichern(pfad, d)


pumpe = anlegen("Fluid/Pump.relayblock", "Pumpe", [("Fest", zeichnung(3)), ("Verstellbar", zeichnung(4))])
motor = anlegen("Fluid/Motor.relayblock", "Motor", [("Fest", zeichnung(5)), ("Verstellbar", zeichnung(6))])
ventil = anlegen("Valve.relayblock", "Ventil", None)
schalter = anlegen("Switch.relayblock", "Schalter", [("A", zeichnung(2, 5.0)), ("B", zeichnung(2.5, 5.0))])
open(os.path.join(wurzel, "broken.relayblock"), "w").write("{")


def namen(pfad):
    return [x for x, _e in V.varianten_von(V.block_lesen(pfad))]


# ---- list and filter
alle = V.scannen([wurzel, wurzel])
check(sorted(e.name for e in alle) == ["Motor", "Pumpe", "Schalter", "Ventil"], "each block once, broken left out")
check([e.name for e in V.filtern(alle, nur_ohne=True)] == ["Ventil"], "blocks without variants")
check(sorted(e.name for e in V.filtern(alle, suche="fluid verstell")) == ["Motor", "Pumpe"], "search")
check(V.filtern(alle, wurzel="elsewhere") == [], "folder filter")

# ---- rename, with undo
a = V.umbenennen([(pumpe, "Fest"), (motor, "Fest")], "Konstant")
check(a.anzahl == 2 and namen(pumpe) == ["Konstant", "Verstellbar"] == namen(motor), "bulk rename")
a.rueckgaengig()
check(namen(pumpe) == ["Fest", "Verstellbar"] == namen(motor) and not a.fehler, "undo of rename")
a = V.umbenennen([(pumpe, "Fest")], "Verstellbar")
check(a.anzahl == 0 and a.ausgelassen and namen(pumpe) == ["Fest", "Verstellbar"], "no two of the same name")
a = V.umbenennen([(pumpe, "Fest"), (pumpe, "Verstellbar")], "X")
check(a.anzahl == 0 and len(a.ausgelassen) == 2, "two variants of one block cannot get one name")

# ---- default, delete
V.als_standard([(pumpe, "Verstellbar")])
d = block_laden(pumpe, fabrik._dict_zu_element)
check(namen(pumpe) == ["Verstellbar", "Fest"] and d.elemente[0].r == 4, "default = first drawing")
a = V.loeschen([(pumpe, "Verstellbar")])
check(a.anzahl == 1 and namen(pumpe) == ["Fest"] and V.block_lesen(pumpe)["elemente"][0]["r"] == 3, "delete")
a.rueckgaengig()
check(namen(pumpe) == ["Verstellbar", "Fest"], "undo of delete")
a = V.loeschen([(pumpe, "Verstellbar"), (pumpe, "Fest")])
check(a.anzahl == 0 and len(a.ausgelassen) == 2 and namen(pumpe) == ["Verstellbar", "Fest"],
      "a block keeps a drawing")
a = V.loeschen([(schalter, "B")])
check("varianten" not in V.block_lesen(schalter), "one unnamed drawing left = no variants")
a.rueckgaengig()
a = V.loeschen([(schalter, "B")])
open(schalter, "a").write(" ")
check(a.rueckgaengig() and namen(schalter) == ["A"], "undo leaves a file that was changed since")

# ---- copy to other blocks
quellen = [(motor, "Verstellbar")]
plan = V.kopier_plan(quellen, [ventil, pumpe])
check(plan == {"neu": 1, "vorhanden": 1, "anschluesse": []}, "plan of a copy: %s" % plan)
check(V.kopier_plan(quellen, [schalter])["anschluesse"] == ["Schalter"], "other connection points are reported")
vorher = V.block_lesen(pumpe)
a = V.kopieren(quellen, [ventil, pumpe])
check(namen(ventil) == ["A", "Verstellbar"], "copied")
check(V.block_lesen(pumpe) == vorher and a.ausgelassen, "a variant that exists is not overwritten")
block_laden(ventil, fabrik._dict_zu_element)
a.rueckgaengig()
check(namen(ventil) == ["A"], "undo of copy")

# ---- export, import
ziel = os.path.join(tempfile.mkdtemp(), "p" + V.PAKET_ENDUNG)
alle = V.scannen([wurzel])
got = V.exportieren(ziel, alle, [(motor, "Fest"), (motor, "Verstellbar"), (pumpe, "Fest")])
check(got == 3, "export %s %s" % (got, [(e.name, e.namen) for e in alle]))
inhalt = V.paket_lesen(ziel)
plan = V.import_plan(inhalt, alle)
check((len(plan.neu), len(plan.gleich), len(plan.konflikt), len(plan.unbekannt)) == (0, 3, 0, 0),
      "own export is identical")

V.loeschen([(motor, "Verstellbar")])
V.umbenennen([(motor, "Fest")], "Alt")
V.umbenennen([(motor, "Alt")], "Fest")
bd = V.block_lesen(pumpe)
bd["varianten"][1]["elemente"][0]["r"] = 9            # "Fest" of the pump now differs
a0 = V.Aenderung()
a0.speichern(pumpe, bd, 0)
plan = V.import_plan(inhalt, V.scannen([wurzel]))
check((len(plan.neu), len(plan.konflikt)) == (1, 1), "new and clash found")
a = V.importieren(plan)
check(namen(motor) == ["Fest", "Verstellbar"] and a.ausgelassen, "import adds")
check(V.block_lesen(pumpe) == bd, "import does not overwrite by default")
a.rueckgaengig()
V.importieren(plan, V.BEIDE)
check(namen(pumpe) == ["Verstellbar", "Fest", "Fest (2)"], "keep both: %s" % namen(pumpe))
V.importieren(V.import_plan(inhalt, V.scannen([wurzel])), V.ERSETZEN)
check(dict(V.varianten_von(V.block_lesen(pumpe)))["Fest"][0]["r"] == 3, "replace when asked")

# a block the library does not have; the path in the package is never used for writing
fremd = {"format": V.PAKET_KENNUNG, "version": 1, "blocks": [
    {"block": "../Fremd", "file": "../../evil.relayblock",
     "variants": [{"name": "X", "elemente": V.block_lesen(motor)["elemente"]}]}]}
json.dump(fremd, open(ziel, "w", encoding="utf-8"))
neu = tempfile.mkdtemp()
plan = V.import_plan(V.paket_lesen(ziel), V.scannen([wurzel]))
check(len(plan.unbekannt) == 1 and V.importieren(plan).anzahl == 0, "unknown blocks only when asked")
a = V.importieren(plan, neuer_ordner=neu)
check(len(a.pfade) == 1 and os.path.dirname(a.pfade[0]) == neu, "new block stays in the chosen folder")
b = V.importieren(plan, neuer_ordner=neu)
check(b.pfade[0] != a.pfade[0], "an existing file is not overwritten")
check(block_laden(a.pfade[0], fabrik._dict_zu_element).variante_liste()[0][0] == "X", "readable")
a.rueckgaengig()
check(not os.path.exists(a.pfade[0]), "undo removes a created block")
check(V.paket_lesen(pumpe)[0][0] == "Pumpe", "a block file can be imported too")
try:
    V.paket_lesen(os.path.join(wurzel, "broken.relayblock"))
    check(False, "broken file")
except V.VariantenFehler:
    check(True, "broken file refused")

# ---- the shipped library is readable, and all texts exist in four languages
bib = V.scannen([symbol_ordner()])
check(len(bib) > 100 and any(len(e.varianten) >= 15 for e in bib), "library scanned")
schluessel = [k for k in TEXTE["en"] if k.startswith("vv.")]
check(len(schluessel) > 40 and all(set(schluessel) <= set(TEXTE[s]) for s in ("de", "es", "fr")), "4 languages")
quelle = open(os.path.join(ROOT, "relaycad", "ui", "variantenfenster.py"), encoding="utf-8").read()
import re
fehlen = [k for k in re.findall(r'"(vv\.[a-z_.]*[a-z])"', quelle) if k not in TEXTE["en"]]
check(not fehlen, "missing texts: %s" % fehlen)
print("test_variantenverwaltung: %d Pruefungen bestanden" % n)
