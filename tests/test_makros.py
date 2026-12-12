"""Window macros: a selection is saved as a file, listed, loaded, and inserted through the normal paste,
so its devices are renumbered (K1 -> K2). Files are only replaced on request; broken files are ignored."""
import os
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as I
import relaycad.ui.app as A
from relaycad.electrical import nummerierung as NUM
from relaycad.model import macros as MK
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz, Leitung
from relaycad.ui.makros import MakroMixin

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)
fac = holder._dict_zu_element


def place(rel, x, y, ind):
    d = block_laden(os.path.join(ROOT, "symbols", rel), fac)
    ref = BlockReferenz(x, y, d.name, d.elemente)
    ref.setze_attribute({"IND": ind})
    return ref


class Status:
    def __init__(self):
        self.text = ""

    def set(self, t):
        self.text = t


class Fake(MakroMixin):
    """The parts of CadApp the macro logic touches."""
    def __init__(self, ordner):
        self.auswahl = []
        self.status = Status()
        self.projekt = types.SimpleNamespace(ordner=ordner)
        self._clipboard, self._clipboard_basispunkt, self._clipboard_mit_basis = [], None, False
        self.eingefuegt = 0

    def einfuegen(self, event=None):
        self.eingefuegt += 1


import relaycad.ui.makros as UIM
with tempfile.TemporaryDirectory() as tmp:
    UIM.konfig_ordner = lambda: os.path.join(tmp, "benutzer")          # user folder inside the temp dir
    proj = os.path.join(tmp, "projekt")
    app = Fake(proj)

    # a start/stop style group: coil, contact, wire
    spule = place("04 Coils and actuators/Coil.relayblock", 10, 10, "K1")
    kontakt = place("02 Contacts and switches/NO contact.relayblock", 10, 40, "K1")
    draht = Leitung(10, 18, 10, 32)

    # nothing selected -> error, nothing written
    try:
        app.makro_speichern("Leer")
        check(False, "leere Auswahl wird abgelehnt")
    except MK.MakroFehler:
        check(not os.path.isdir(os.path.join(tmp, "benutzer")), "leere Auswahl schreibt nichts")

    app.auswahl = [spule, kontakt, draht]
    pfad = app.makro_speichern("Motor Start/Stop")
    check(os.path.isfile(pfad) and pfad.endswith(".relaymacro"), "Makrodatei geschrieben: " + pfad)
    check(os.path.dirname(pfad) == os.path.join(tmp, "benutzer", "makros"), "Benutzerordner")
    check("/" not in os.path.basename(pfad), "Dateiname ohne Pfadzeichen")

    # replacing needs the flag
    try:
        app.makro_speichern("Motor Start/Stop")
        check(False, "vorhandenes Makro wird nicht still ersetzt")
    except MK.MakroFehler as e:
        check(str(e) == "exists", "Fehler 'exists'")
    app.makro_speichern("Motor Start/Stop", ueberschreiben=True)

    # project folder
    p2 = app.makro_speichern("Nur Projekt", in_projekt=True)
    check(os.path.dirname(p2) == os.path.join(proj, "makros"), "Projektordner")

    # listing: both folders, a broken file is ignored
    with open(os.path.join(proj, "makros", "kaputt.relaymacro"), "w") as f:
        f.write("{not json")
    liste = MK.auflisten(*app._makro_ordner())
    check([m["name"] for m in liste] == ["Motor Start/Stop", "Nur Projekt"], "Liste: %s" % [m["name"] for m in liste])
    check({m["quelle"] for m in liste} == {"benutzer", "projekt"}, "Quellen")
    check(all(m["anzahl"] == 3 for m in liste), "Elementzahl")

    # load -> back to elements -> renumbered against the sheet that already has K1
    d = MK.laden(pfad)
    check(len(d["elemente"]) == 3 and d["name"] == "Motor Start/Stop", "geladen")
    neu = [fac(dict(e)) for e in d["elemente"]]
    neu = [e for e in neu if e is not None]
    check(len(neu) == 3, "alle Elemente wieder da")
    bloecke = [e for e in neu if isinstance(e, BlockReferenz)]
    check(sorted(b.attribute["IND"] for b in bloecke) == ["K1", "K1"], "Namen aus der Datei")
    bestand = [spule, kontakt]
    abb = NUM.kopien_umnummerieren(bloecke, [(0, bestand + bloecke)])
    check(abb == {"K1": "K2"}, "beim Einfuegen K1 -> K2: %s" % abb)
    check(sorted(b.attribute["IND"] for b in bloecke) == ["K2", "K2"], "beide Teile heissen K2")
    check(spule.attribute["IND"] == "K1", "Original unveraendert")
    check(isinstance(neu[2], Leitung), "Leitung bleibt Leitung")

    # insert puts it on the mouse (the app's paste) and sets the clipboard
    app.makro_laden_einfuegen(pfad)
    check(app.eingefuegt == 1 and len(app._clipboard) == 3, "Zwischenablage gefuellt, Einfuegen gestartet")
    check("Motor Start/Stop" in app.status.text, "Statustext nennt das Makro")

    # delete and bad names
    MK.loeschen(p2)
    check(not os.path.exists(p2), "geloescht")
    try:
        MK.dateiname("  .. ")
        check(False, "leerer Name")
    except MK.MakroFehler:
        check(True, "leerer Name wird abgelehnt")
    try:
        MK.laden(os.path.join(proj, "makros", "kaputt.relaymacro"))
        check(False, "kaputte Datei")
    except MK.MakroFehler:
        check(True, "kaputte Datei wird abgelehnt")

# the menu entries exist in all four languages
for lang in ("de", "en", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    for k in ("menu.bearbeiten.makro_speichern", "menu.bearbeiten.makro_einfuegen", "msg.makro.gespeichert"):
        check(I.tr(k) != k, "%s in %s" % (k, lang))
I.SPRACHE["aktuell"] = "en"

print("OK     test_makros - OK (%d Pruefungen)" % ok)
