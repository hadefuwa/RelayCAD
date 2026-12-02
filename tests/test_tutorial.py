# -*- coding: utf-8 -*-
"""Tutorials (relaycad_skin/tutorial.py, tutorial2.py): both lessons build in English and German,
the on-screen words their hints quote exist in the interface texts, and the supply-rail geometry
lines up with the breaker's pins."""
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401  (installs the tkinter stand-in)
import relaycad.common.i18n as I
from relaycad_skin import tutorial as T1
from relaycad_skin import tutorial2 as T2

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


def fake_tutorial(lektion):
    """Just enough of a Tutorial for building steps and reading their texts."""
    app = types.SimpleNamespace(aktives_werkzeug=_Var("auswahl"), _qv_vorgabe=None, _vb_vorgabe=None,
                                projekt=None, _warte_auf_blockpunkt=False, _block_einfuege_name=None)
    t = T1.Tutorial.__new__(T1.Tutorial)
    t.app, t.lektion, t._hinweis = app, lektion, ""
    t._liste = lambda: []
    return t


def text_von(st, key):
    v = st.get(key)
    return v() if callable(v) else v


# every interface word a hint quotes exists in all four languages (tr() returns the key if missing)
KEYS = ("menu.projekt.erstellen", "menu.projekt.bauteile", "menu.projekt.doku", "rep.stueckliste",
        "dlg.doku.erzeugen", "dlg.qv.art.ankommend", "dlg.qv.rt.0", "dlg.richtung.180", "dlg.richtung.270",
        "dlg.verb.punkt", "dlg.ok", "txt.0247")
for lang in ("en", "de", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    for k in KEYS:
        check(I.tr(k) != k, "%s fehlt in %s" % (k, lang))

# both lessons build and every text is a string, in English and German (es/fr show English)
for lang in ("en", "de", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    for lek, mindest in ((1, 8), (2, 18)):
        t = fake_tutorial(lek)
        steps = t._schritte_bauen() if lek == 1 else T2.schritte(t)
        check(len(steps) >= mindest, "Lektion %d hat Schritte (%s)" % (lek, lang))
        titel = [st["titel"] for st in steps]
        check(all(isinstance(x, str) and x for x in titel), "Titel Lektion %d (%s)" % (lek, lang))
        for st in steps:
            for key in ("text", "dialog_text"):
                v = text_von(st, key)
                check(v is None or (isinstance(v, str) and v.strip()), "%s Lektion %d: %s" % (key, lek, st["titel"]))
            h = st.get("hinweis")
            check(h is None or isinstance(h(), str), "Hinweis Lektion %d: %s" % (lek, st["titel"]))
            check(("fertig" in st) or st.get("knoepfe"), "Schritt hat Ende oder Knopf: %s" % st["titel"])

# the German lesson really is German
I.SPRACHE["aktuell"] = "de"
t = fake_tutorial(2)
check(any("Schutzschalter" in text_von(st, "text") for st in T2.schritte(t) if st.get("text")), "Lektion 2 auf Deutsch")
I.SPRACHE["aktuell"] = "en"

# supply rails: one rail per phase, 5 mm apart, each corner above the breaker pin of that phase
check([n for n, _y, _x in T2.SCHIENEN] == ["L1", "L2", "L3"], "drei Phasen")
ys = [y for _n, y, _x in T2.SCHIENEN]
xs = [x for _n, _y, x in T2.SCHIENEN]
check(ys == sorted(ys, reverse=True) and len(set(ys)) == 3, "Schienen untereinander, L1 oben")
check(xs == [T1.SPALTE_X, T1.SPALTE_X + 5, T1.SPALTE_X + 10], "Ecken ueber den Anschluessen 1, 3, 5")
check(T2.ECKE == {180, 270}, "Ecke: West und Sued")
check(max(ys) + 5 <= T2.Y_MAX and min(ys) > T1.GERAETE[0]["y"], "Schienen liegen im Sichtbereich ueber Q1")

# Back: goes to the previous applicable step and stops auto-advancing there
t = fake_tutorial(1)
shown = []
t._schritte = [{"nur_wenn": None}, {"nur_wenn": lambda: False}, {"nur_wenn": None}, {"nur_wenn": None}]
t._manuell, t._nr = set(), 2
t._karte_zeigen = lambda st: shown.append(st)
t.beenden = lambda: shown.append("ende")
t._aktion("zurueck")
check(t._nr == 0 and t._manuell == {0}, "Zurueck ueberspringt nicht zutreffende Schritte")
t._aktion("zurueck")
check(t._nr == 0 and "ende" not in shown, "Zurueck am ersten Schritt bleibt dort")
t._nr = 3
t._weiter(-1)                       # internal step back (failed placement) is not a manual step
check(t._nr == 2 and 2 not in t._manuell, "interner Rueckschritt macht keinen manuellen Schritt")

print("OK     test_tutorial - OK (%d Pruefungen)" % ok)
