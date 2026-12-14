# -*- coding: utf-8 -*-
"""PLC-controls tutorial series (relaycad_skin/lektionen.py + lektionen_plc.py, lessons 3 to 20):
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


NUMMERN = tuple(range(3, 46))
SPS_NUMMERN = tuple(range(3, 21))
check(sorted(P.LEKTIONEN) == list(NUMMERN), "Lektionen 3 bis 31 sind alle da")
check(sorted(P.KURZNAMEN) == list(NUMMERN) and sorted(P.MENUE) == list(NUMMERN), "Namen und Menuetexte")
from relaycad_skin import lektionen_cad as CAD
in_spuren = [n for _t, nrn in P.SPUREN for n in nrn]
check(sorted(in_spuren) == list(SPS_NUMMERN), "jede SPS-Lektion steht in genau einer Spur")
in_spuren2 = [n for _t, nrn in CAD.SPUREN for n in nrn]
check(sorted(in_spuren2) == list(range(21, 30)), "jede CAD-Lektion steht in genau einer Spur")
from relaycad_skin import lektionen_neu as NEU
check(sorted(n for _t, nrn in NEU.SPUREN for n in nrn) == list(range(30, 46)), "jede Lektion der Reihe 3 steht in genau einer Spur")

# every interface word a text quotes exists in all four languages
platzhalter = set()
quelle = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "relaycad_skin", "lektionen_plc.py"), encoding="utf-8").read()
platzhalter |= set(re.findall(r"\{(menu\.[a-z_0-9.]+)\}", quelle))
quelle_neu = open(os.path.join(os.path.dirname(quelle_pfad := os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "relaycad_skin", "lektionen_neu.py")), "lektionen_neu.py"), encoding="utf-8").read()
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

# the German lessons really are German
I.SPRACHE["aktuell"] = "de"
t = fake_tutorial(5)
check(any("Selbsthaltung" in text_von(st, "titel") or "Selbsthalte" in (text_von(st, "text") or "")
          for st in L.schritte_fuer(t, 5)), "Lektion 5 auf Deutsch")
I.SPRACHE["aktuell"] = "en"

# devices: the symbol file exists, position is set and on the 5 mm grid, no two devices share a spot
for nr, geraete in alle_geraete.items():
    check(geraete or nr in (3, 17, 18, 20, 34) + tuple(range(21, 30)) + tuple(range(35, 46)), "Lektion %d hat Geraete" % nr)      # 3 and 20 are about the project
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
check(l7["Q1"].x == l7["K71"].x == l7["M1"].x, "Lektion 7: Hauptstrom steht in einer Spalte")
l10 = [g for g in alle_geraete[9] if g.spalte == 0][3:6]       # the drive of lesson 9
# VFD power pins L1 L2 L3 (x -5, 0, 5) sit under breaker pins 2, 4, 6 (x 0, 5, 10): the drive is shifted left
pins = {n: dx for n, dx, _dy, _d in l10[1].pins}
q1pins = {n: dx for n, dx, _dy, _d in l10[0].pins}
check(l10[1].x + pins["L1"] == l10[0].x + q1pins["2"], "Lektion 9: L1 liegt unter Pol 2")
check(l10[1].x + pins["L3"] == l10[0].x + q1pins["6"], "Lektion 9: L3 liegt unter Pol 6")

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
for nr in range(4, 20):
    blatt[nr] = [symbol(g) for g in alle_geraete.get(nr, [])]
    # the copy steps: lesson 6 pastes the whole circuit of lesson 5, lesson 10 the feeder of lesson 7
    quelle = []
    if nr == 6:
        quelle = blatt[5]
    elif nr == 10:
        quelle = [e for e, g in zip(blatt[7], alle_geraete[7]) if g.ind in ("Q1", "K71", "M1") and g.spalte == 0
                  and e.geraet_maske() is not None][:3]
    if quelle:
        kopie = copy.deepcopy(quelle)
        kopien_umnummerieren(kopie, [(n, b) for n, b in blatt.items()])
        blatt[nr] = kopie + blatt[nr]
    befunde = pruefe([(n, str(n), b) for n, b in blatt.items()])
    schlecht = [f for f in befunde if f.stufe == "fehler" or "has no coil" in f.text]
    check(not schlecht, "Projektpruefung nach Lektion %d: %s" % (nr, schlecht))

# the footprints of the panel layout carry their size and are named through DEV
for g in alle_geraete[16]:
    check(g.ind_tag == "DEV" and g.groesse, "Lektion 16: %s ist ein Fussabdruck" % g.ind)

print("OK     test_lektionen - OK (%d Pruefungen)" % ok)
