# -*- coding: utf-8 -*-
"""PLC-controls tutorial series (relaycad_skin/lektionen.py + lektionen_plc.py, lessons 3 to 21):
every lesson builds in all languages, every device sits on the grid and in a column of its own so wires
only draw where pins really meet, every symbol the lessons use exists, and every interface word the
texts quote ({menu.xxx}) exists in all four languages."""
import copy
import os
import re
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401  (installs the tkinter stand-in)
import relaycad.common.i18n as I
import relaycad.ui.app as A
from relaycad.electrical.nummerierung import kopien_umnummerieren
from relaycad.electrical.pruefung import pruefe
from relaycad.model.core import BlockReferenz
from relaycad_skin import lektionen as L
from relaycad_skin import lektionen_plc as P
from relaycad_skin import tutorial as T1

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


class _Var:
    def __init__(self, v=""):
        self.v = v

    def get(self):
        return self.v


_app_klasse = A.CadApp.__new__(A.CadApp)


def fake_tutorial(lektion):
    app = types.SimpleNamespace(aktives_werkzeug=_Var("auswahl"), _qv_vorgabe=None, _vb_vorgabe=None,
                                projekt=None, _warte_auf_blockpunkt=False, _block_einfuege_name=None,
                                _dict_zu_element=_app_klasse._dict_zu_element)
    t = T1.Tutorial.__new__(T1.Tutorial)
    t.app, t.lektion, t._hinweis = app, lektion, ""
    t._liste = lambda: []
    t._anzahl_bloecke = lambda name: 0
    t._anzahl_leitungen = lambda: 0
    return t


def text_von(st, key):
    v = st.get(key)
    return v() if callable(v) else v


NUMMERN = tuple(range(3, 50))
SPS_NUMMERN = tuple(range(3, 22))
check(sorted(P.LEKTIONEN) == list(NUMMERN), "Lektionen 3 bis 31 sind alle da")
check(sorted(P.KURZNAMEN) == list(NUMMERN) and sorted(P.MENUE) == list(NUMMERN), "Namen und Menuetexte")
from relaycad_skin import lektionen_cad as CAD
in_spuren = [n for _t, nrn in P.SPUREN for n in nrn]
check(sorted(in_spuren) == list(SPS_NUMMERN), "jede SPS-Lektion steht in genau einer Spur")
in_spuren2 = [n for _t, nrn in CAD.SPUREN for n in nrn]
check(sorted(in_spuren2) == list(range(22, 31)), "jede CAD-Lektion steht in genau einer Spur")
from relaycad_skin import lektionen_neu as NEU
check(sorted(n for _t, nrn in NEU.SPUREN for n in nrn) == list(range(31, 50)), "jede Lektion der Reihe 3 steht in genau einer Spur")

# every interface word a text quotes exists in all four languages
platzhalter = set()
quelle = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "relaycad_skin", "lektionen_plc.py"), encoding="utf-8").read()
platzhalter |= set(re.findall(r"\{(menu\.[a-z_0-9.]+)\}", quelle))
quelle_neu = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "relaycad_skin", "lektionen_neu.py"), encoding="utf-8").read()
platzhalter |= set(re.findall(r"\{(menu\.[a-z_0-9.]+)\}", quelle_neu))
platzhalter |= {"menu.projekt.doku", "dlg.doku.erzeugen"} | {"rep." + k for k in (
    "potenziale", "sps", "klemmen", "kabel", "verbindungen", "etiketten", "stueckliste", "deckblatt",
    "inhalt", "geraete")}
for lang in ("en", "de", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    for k in sorted(platzhalter):
        check(I.tr(k) != k, "%s fehlt in %s" % (k, lang))

# every lesson builds, every text is a string with no unresolved placeholder, in every language
alle_geraete = {}
for lang in ("en", "de", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    for nr in NUMMERN:
        t = fake_tutorial(nr)
        steps = L.schritte_fuer(t, nr)
        check(len(steps) >= 5, "Lektion %d hat Schritte (%s)" % (nr, lang))
        for st in steps:
            check(isinstance(st["titel"], str) and st["titel"].strip(), "Titel Lektion %d" % nr)
            for key in ("text", "dialog_text"):
                v = text_von(st, key)
                check(v is None or (isinstance(v, str) and v.strip() and "{" not in v),
                      "%s Lektion %d (%s): %s" % (key, nr, lang, st["titel"]))
            h = st.get("hinweis")
            check(h is None or isinstance(h(), str), "Hinweis Lektion %d" % nr)
            check(("fertig" in st) or st.get("knoepfe"), "Schritt hat Ende oder Knopf: %s (%d)" % (st["titel"], nr))
        check(steps[-1].get("knoepfe"), "Lektion %d endet mit einem Knopf" % nr)
        if lang == "en":
            w = L.Werkbank(fake_tutorial(nr))
            P.LEKTIONEN[nr](w)
            alle_geraete[nr] = w.alle

# menu entries stay short
for nr, namen in P.MENUE.items():
    check(all(len(n) <= 40 for n in namen), "Menuename Lektion %d zu lang" % nr)

# lesson 11: after copying, the card sends the user back to the lesson's sheet (no second "add a sheet")
I.SPRACHE["aktuell"] = "en"
t = fake_tutorial(11)
blaetter = [types.SimpleNamespace(name="Forward/reverse", bericht=False),
            types.SimpleNamespace(name="Motor protection", bericht=False)]
t.app.projekt = types.SimpleNamespace(blaetter=blaetter, aktiv=0)
t._liste = lambda: [object()]                       # both sheets have content
zurueck = [st for st in L.schritte_fuer(t, 11) if st["titel"].startswith("Copied.")]
check(len(zurueck) == 1, "Lektion 11: Schritt zurueck zum Blatt")
check(zurueck[0]["nur_wenn"]() and not zurueck[0]["fertig"](), "Lektion 11: wartet auf dem falschen Blatt")
t.app.projekt.aktiv = 1
check(zurueck[0]["fertig"](), "Lektion 11: das vorhandene Blatt zaehlt")

# the German lessons really are German
I.SPRACHE["aktuell"] = "de"
t = fake_tutorial(5)
check(any("Selbsthaltung" in text_von(st, "titel") or "Selbsthalte" in (text_von(st, "text") or "")
          for st in L.schritte_fuer(t, 5)), "Lektion 5 auf Deutsch")
I.SPRACHE["aktuell"] = "en"

# lesson 10: the first card reads as a sentence
for sprache, teil in (("en", "and then compare it with"), ("de", "und vergleichst ihn dann")):
    I.SPRACHE["aktuell"] = sprache
    check(teil in L.schritte_fuer(fake_tutorial(10), 10)[0]["text"], "Lektion 10 Einleitung " + sprache)
I.SPRACHE["aktuell"] = "en"

# devices: the symbol file exists, position is set and on the 5 mm grid, no two devices share a spot
for nr, geraete in alle_geraete.items():
    check(geraete or nr in (3, 18, 19, 21, 35) + tuple(range(22, 31)) + tuple(range(36, 50)), "Lektion %d hat Geraete" % nr)      # 3 and 20 are about the project
    orte = set()
    for g in geraete:
        check(os.path.isfile(g.pfad()), "Lektion %d: Symbol %s/%s existiert" % (nr, g.ordner, g.symbol))
        check(g.x is not None and g.y is not None and g.block, "Lektion %d: %s hat Ort" % (nr, g.ind))
        check(abs(g.x / 5 - round(g.x / 5)) < 1e-9 and abs(g.y / 5 - round(g.y / 5)) < 1e-9,
              "Lektion %d: %s liegt im 5-mm-Raster (%s, %s)" % (nr, g.ind, g.x, g.y))
        check((g.block, g.x, g.y) not in orte, "Lektion %d: %s doppelt gesetzt" % (nr, g.ind))
        orte.add((g.block, g.x, g.y))
        check(-50 <= g.x <= 520 and -10 <= g.y <= 260, "Lektion %d: %s im Blatt (%s, %s)" % (nr, g.ind, g.x, g.y))

# columns: a chained device sits right under the one above it, so its top pins line up with the
# bottom pins of the one above (what makes the wires draw themselves)
for nr in (4, 5, 7):
    spalte0 = [g for g in alle_geraete[nr] if g.spalte == 0]
    ys = [g.y for g in spalte0]
    check(len(spalte0) >= 3 and ys == sorted(ys, reverse=True) and len(set(ys)) == len(ys),
          "Lektion %d: Spalte laeuft von oben nach unten" % nr)

# lesson 7 example: breaker -> contactor -> motor pins coincide in x
l7 = {g.ind: g for g in alle_geraete[7] if g.spalte == 0}
check(l7["Q2"].x == l7["K4"].x == l7["M1"].x, "Lektion 7: Hauptstrom steht in einer Spalte")
l10 = [g for g in alle_geraete[10] if g.spalte == 0][0:3]      # the drive of lesson 10
# VFD power pins L1 L2 L3 (x -5, 0, 5) sit under breaker pins 2, 4, 6 (x 0, 5, 10): the drive is shifted left
pins = {n: dx for n, dx, _dy, _d in l10[1].pins}
q1pins = {n: dx for n, dx, _dy, _d in l10[0].pins}
check(l10[1].x + pins["L1"] == l10[0].x + q1pins["2"], "Lektion 10: L1 liegt unter Pol 2")
check(l10[1].x + pins["L3"] == l10[0].x + q1pins["6"], "Lektion 10: L3 liegt unter Pol 6")

# the lessons add one sheet each to the same project: built one after the other, the project check has no errors
# and no contact without a coil (duplicate tags and contacts without a main device were reachable before)
def symbol(g):
    d = g.laden(types.SimpleNamespace(_dict_zu_element=_app_klasse._dict_zu_element))
    ref = BlockReferenz(g.x, g.y, d.name, d.elemente)
    werte = dict(g.felder)
    werte[g.ind_tag] = g.ind
    ref.setze_attribute(werte)
    return ref


blatt = {}
for nr in range(4, 21):
    blatt[nr] = [symbol(g) for g in alle_geraete.get(nr, [])]
    # the copy steps: lesson 6 pastes the whole circuit of lesson 5, lesson 11 the feeder of lesson 7
    quelle = []
    if nr == 6:
        quelle = blatt[5]
    elif nr == 11:
        quelle = [e for e, g in zip(blatt[7], alle_geraete[7]) if g.ind in ("Q2", "K4", "M1") and g.spalte == 0
                  and e.geraet_maske() is not None][:3]
    if quelle:
        kopie = copy.deepcopy(quelle)
        kopien_umnummerieren(kopie, [(n, b) for n, b in blatt.items() if n < nr])     # pasted first, then the rest
        blatt[nr] = kopie + blatt[nr]
    befunde = pruefe([(n, str(n), b) for n, b in blatt.items()])
    schlecht = [f for f in befunde if f.stufe == "fehler" or "has no coil" in f.text]
    check(not schlecht, "Projektpruefung nach Lektion %d: %s" % (nr, schlecht))

# lesson 8 ends with a complete star-delta starter: with its own "for me" buttons every wiring step is
# satisfied, no two potentials meet and the sheet has nothing for the project check
I.SPRACHE["aktuell"] = "en"
w8 = L.Werkbank(fake_tutorial(8))
liste8 = []
w8.t._liste = lambda: liste8
w8.a._snapshot = w8.a.redraw = lambda: None
w8.a._ziel_liste = lambda: liste8
w8.a._elektro_layer = lambda name: name
w8.a._layer_daten_fuer = lambda name: {"layer": name}
P.LEKTIONEN[8](w8)
liste8.extend(symbol(g) for g in w8.alle)
knopf = ("Place them for me", "Draw these wires for me")
schritte8 = [st for st in w8.s if st.get("knoepfe") and st["knoepfe"][0][0] in knopf
             and st["titel"] != "Copy precisely"]
from relaycad.electrical.logic import leitungen_automatisch
from relaycad_skin import drahtnummern
geraete8 = list(liste8)
for automatisch in (False, True):              # the app wires facing pins by itself when that is on
    liste8[:] = geraete8
    for st in schritte8:
        if automatisch:
            leitungen_automatisch(liste8)
        st["knoepfe"][0][1]()
    if automatisch:
        leitungen_automatisch(liste8)
    for st in schritte8:
        check(st["fertig"](), "Lektion 8 (auto=%s), Schritt nicht erfuellt: %s" % (automatisch, st["titel"]))
    for n in drahtnummern.netze(liste8):
        check(len(n["pfeile"]) <= 1, "Lektion 8 (auto=%s): Kurzschluss %s %s" % (automatisch, n["pfeile"], n["pins"]))
        check(len(n["pins"]) + len(n["pfeile"]) >= 2, "Lektion 8: Leitung ins Leere %s" % n["pins"])
    befunde8 = pruefe([(8, "8", liste8)])
    check(not befunde8, "Lektion 8 (auto=%s): Projektpruefung %s" % (automatisch, befunde8))


from relaycad.electrical.logic import leitungen_einrasten
# lesson 12: the placed DO 8 carries its layouts, and turning the outputs down completes the step
w12 = L.Werkbank(fake_tutorial(12))
liste12 = []
w12.t._liste = lambda: liste12
w12.a._snapshot = w12.a.redraw = lambda: None
w12.a._einrasten = lambda refs: None
w12.a._ziel_liste = lambda: liste12
w12.a._dict_zu_element = _app_klasse._dict_zu_element.__get__(w12.a)
w12.a.block_bibliothek = types.SimpleNamespace(setze=lambda d, persistieren=True: None)
w12.a._block_layer = lambda elemente: "0"
w12.a.zeichenfarbe, w12.a._staerke_neu = "#000000", lambda: None
w12.a.linientyp = types.SimpleNamespace(get=lambda: "Volllinie")
w12.a.eigene_farbe = types.SimpleNamespace(get=lambda: False)
P.LEKTIONEN[12](w12)
next(g for g in w12.alle if g.ind == "A3").setzen(w12.t)
check(len(liste12) == 1 and len(liste12[0].varianten) == 11, "Lektion 12: DO 8 hat Aufbauten")
drehen = next(st for st in w12.s if st["titel"].startswith("Turn the outputs"))
check(not drehen["fertig"](), "Lektion 12: noch nicht gedreht")
liste12[0].setze_variante(liste12[0].variantennamen().index("Kanäle unten, L+ und M"))
check(drehen["fertig"](), "Lektion 12: Schritt erfuellt")
versorgung = next(st for st in w12.s if st["titel"].startswith("Supply pins at the bottom"))
check(not versorgung["fertig"](), "Lektion 12: Versorgung noch oben")
liste12[0].setze_variante(liste12[0].variantennamen().index("Kanäle unten, L+ und M unten"))
check(versorgung["fertig"](), "Lektion 12: Versorgung unten")

# lesson 6: paste lesson 5 anywhere sensible, then its own buttons give a complete circuit
for versatz in ((0.0, 0.0), (15.0, -10.0)):
    for automatisch in (False, True):
        w6 = L.Werkbank(fake_tutorial(6))
        kopie = [symbol(g) for g in alle_geraete[5]]
        for e in kopie:
            e.verschieben(*versatz)
        kopien_umnummerieren(kopie, [(5, [symbol(g) for g in alle_geraete[5]])])
        liste6 = list(kopie)
        leitungen_automatisch(liste6)                     # a real paste brings its wires along
        w6.t._liste = lambda: liste6
        w6.a._snapshot = w6.a.redraw = lambda: None
        w6.a._ziel_liste = lambda: liste6
        w6.a._elektro_layer = lambda n: n
        w6.a._layer_daten_fuer = lambda n: {"layer": n}
        w6.a._dict_zu_element = _app_klasse._dict_zu_element
        w6.a._block_layer = lambda el: "0"
        w6.a.block_bibliothek = types.SimpleNamespace(setze=lambda d, persistieren=False: None)
        w6.a.linientyp = types.SimpleNamespace(get=lambda: "Continuous")
        w6.a.eigene_farbe = types.SimpleNamespace(get=lambda: False)
        w6.a.zeichenfarbe, w6.a._staerke_neu = "#000000", lambda: None
        w6.a._einrasten = lambda neue: leitungen_einrasten(liste6, neue)
        P.LEKTIONEN[6](w6)
        liste6.extend(symbol(g) for g in w6.alle)
        schritte6 = [st for st in w6.s if st["titel"] in ("Let the timer act on motor 2", "The supply",
                                                          "Connect both branches")]
        check(len(schritte6) == 3, "Lektion 6 hat die drei Schritte")
        for st in schritte6:
            if automatisch:
                leitungen_automatisch(liste6)
            st["knoepfe"][0][1]()
        if automatisch:
            leitungen_automatisch(liste6)
        for st in schritte6:
            check(st["fertig"](), "Lektion 6 (%s, auto=%s): %s" % (versatz, automatisch, st["titel"]))
        for n in drahtnummern.netze(liste6):
            check(len(n["pfeile"]) <= 1, "Lektion 6: Kurzschluss %s" % n["pins"])
        befunde6 = pruefe([(5, "5", [symbol(g) for g in alle_geraete[5]]), (6, "6", liste6)])   # K1 coil is there
        # without auto-wiring (the program always does it) nothing joins K1 to the K3 coil above it, and the check rightly says so
        rest = [f for f in befunde6 if ("K3" in f.text or f.stufe == "fehler")
                and (automatisch or not f.schluessel.startswith("pr.netz.offen"))]
        check(not rest, "Lektion 6 (%s, auto=%s): %s" % (versatz, automatisch, rest))


# device numbers count up through the series: no letter skips a number (also after the two copy steps)
nummern = {}
for elemente in blatt.values():
    for e in elemente:
        m = e.geraet_maske()
        treffer = re.fullmatch(r"([QKSFMHAB])(\d+)", str(e.attribute.get("IND", "")))
        if m is not None and m.rolle == "haupt" and treffer:
            nummern.setdefault(treffer.group(1), set()).add(int(treffer.group(2)))
for buchstabe, n in sorted(nummern.items()):
    start = 0 if buchstabe == "S" else 1
    check(sorted(n) == list(range(start, max(n) + 1)), "%s nicht fortlaufend: %s" % (buchstabe, sorted(n)))

# the footprints of the panel layout carry their size and are named through DEV
for g in alle_geraete[17]:
    check(g.ind_tag == "DEV" and g.groesse, "Lektion 17: %s ist ein Fussabdruck" % g.ind)

print("OK     test_lektionen - OK (%d Pruefungen)" % ok)
