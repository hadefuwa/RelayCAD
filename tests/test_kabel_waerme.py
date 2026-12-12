"""D2 cable cross-section and voltage drop, D3 heat load and cabinet size."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.electrical import kabel_rechnung as K
from relaycad.electrical import waerme as W
from relaycad.model.schrank import SCHRAENKE

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def near(a, b, tol=1e-6):
    return a is not None and abs(a - b) <= tol


tab = K.tabellen()
n = len(tab["querschnitte_mm2"])
check(all(len(v) == n for v in tab["belastbarkeit_A"].values()), "jede Verlegeart hat einen Wert je Querschnitt")
for art, werte in tab["belastbarkeit_A"].items():
    check(werte == sorted(werte) and len(set(werte)) == n, "Belastbarkeit steigt mit dem Querschnitt (%s)" % art)
check("VERIFY" in tab["pruefen"], "Tabelle ist als ungeprueft gekennzeichnet")
check(all(tab["belastbarkeit_A"]["B1"][i] < tab["belastbarkeit_A"]["C"][i] < tab["belastbarkeit_A"]["E"][i]
          for i in range(n)), "B1 < C < E")

# ampacity and derating
check(near(K.strom_belastbarkeit(2.5, "C"), 24.0), "2,5 mm2 Methode C bei 30 C: 24 A")
check(near(K.strom_belastbarkeit(2.5, "C", 40, 1), 24 * 0.87), "40 C: Faktor 0,87")
check(near(K.strom_belastbarkeit(2.5, "C", 30, 3), 24 * 0.7), "3 Kabel gebuendelt: 0,7")
check(near(K.strom_belastbarkeit(2.5, "C", 37, 1), 24 * 0.87), "zwischen den Stufen gilt der vorsichtigere Faktor")
check(K.strom_belastbarkeit(3.0, "C") is None, "unbekannter Querschnitt")
# three loaded conductors, BS 7671 table 4D2A column 9 (method E held the two-core values of method C once)
check(tab["belastbarkeit_A"]["E"] == [18.5, 25, 34, 43, 60, 80, 101, 126, 153, 196, 238, 276], "Methode E, 3 belastete Leiter")
check(near(K.umgebungsfaktor(5), 1.22) and near(K.umgebungsfaktor(80), 0.5), "ausserhalb der Tabelle: naechster Rand")
check(near(K.gruppenfaktor(20), 0.5), "viele Kabel: letzter Faktor")

# cross-section choice
check(K.waehle_querschnitt(16, "C") == 1.5, "16 A auf 1,5 mm2 (17,5 A, Methode C)")
check(K.waehle_querschnitt(20, "C") == 2.5, "20 A auf 2,5 mm2")
check(K.waehle_querschnitt(25, "C") == 4, "25 A auf 4 mm2 (32 A, Methode C)")
check(K.waehle_querschnitt(25, "C", 50, 1) == 6, "bei 50 C ein groesserer Querschnitt (29 A)")
check(K.waehle_querschnitt(1.0, "C") == 1.5 and K.waehle_querschnitt(1.0, "C", mindest=2.5) == 2.5, "Mindestquerschnitt")
check(K.waehle_querschnitt(1000, "C") is None, "zu viel Strom fuer die Tabelle")

# motor current from power: 2.2 kW, 400 V
i = K.nennstrom_aus_leistung(2200, 400, 3, 0.85, 0.9)
check(4.0 < i < 4.6, "2,2 kW Motor etwa 4,1 A: %.2f" % i)

# voltage drop: 16 A, 3-phase, 400 V, 50 m, 2.5 mm2, cos 1 -> sqrt3 * 16 * 50 * 0.0225/2.5 = 12.47 V
dU, p = K.spannungsfall(16, 50, 2.5, 400, 3, 1.0)
check(near(dU, math.sqrt(3) * 16 * 50 * 0.0225 / 2.5, 0.05), "Spannungsfall 3-phasig: %.2f V" % dU)
check(near(p, dU / 4.0, 1e-9), "Prozent vom Netz")
dU1, _ = K.spannungsfall(10, 20, 1.5, 230, 1, 1.0)
check(near(dU1, 2 * 10 * 20 * 0.0225 / 1.5, 0.05), "einphasig: Hin- und Rueckleiter")
dUdc, _ = K.spannungsfall(10, 20, 1.5, 24, 0)
check(near(dUdc, 2 * 10 * 20 * 0.0225 / 1.5, 1e-9), "Gleichstrom")

# the whole result: a long cable gets a larger cross-section for the voltage drop
kurz = K.berechne(10, 10, 400)
check(kurz["querschnitt"] == 1.5 and kurz["ok"] and kurz["grund"] == "strom", "kurzes Kabel: Strom entscheidet %s" % kurz)
lang = K.berechne(10, 150, 400)
check(lang["querschnitt"] > 1.5 and lang["grund"] == "spannungsfall" and lang["ok"], "langes Kabel: Spannungsfall entscheidet %s" % lang)
check(lang["dU_prozent"] <= lang["grenze"], "Ergebnis haelt die Grenze ein")
check(K.berechne(1000, 10, 400)["querschnitt"] is None and not K.berechne(1000, 10, 400)["ok"], "kein Querschnitt gross genug")
check("not a certified" in kurz["hinweis"], "Hinweis: keine zertifizierte Berechnung")

# ---------------- heat load
a_frei = W.wirksame_flaeche(600, 1800, 400)                     # 1.8*1.8*(0.6+0.4)+1.4*0.6*0.4
check(near(a_frei, 1.8 * 1.8 * 1.0 + 1.4 * 0.24), "freistehende Flaeche: %.3f m2" % a_frei)
a_wand = W.wirksame_flaeche(600, 1800, 400, W.WAND)
check(near(a_wand, 1.4 * 0.6 * 2.2 + 1.8 * 0.4 * 1.8), "Wandflaeche")
check(a_wand < a_frei, "an der Wand weniger Flaeche")
p10 = W.abfuehrbare_leistung(600, 1800, 400)
check(near(p10, 5.5 * a_frei * 10), "abfuehrbar bei 10 K: %.0f W" % p10)
check(W.abfuehrbare_leistung(600, 1800, 400, t_innen=20, t_aussen=25) == 0.0, "innen kaelter als aussen: 0")
try:
    W.wirksame_flaeche(0, 100, 100)
    check(False, "Groesse 0")
except ValueError:
    check(True, "Groesse 0 wird abgelehnt")

zeilen = [{"anzahl": "3", "typ": "MCB C16", "verlust": "3 W"}, {"anzahl": "1", "typ": "VFD", "verlust": "70 W"},
          {"anzahl": "2", "typ": "UNBEKANNT", "verlust": ""}]
summe, fehlt = W.verlustsumme(zeilen)
check(near(summe, 79.0) and fehlt == ["UNBEKANNT"], "Summe 79 W, ein Typ ohne Wert: %s %s" % (summe, fehlt))
b = W.bewerten(100, 150)
check(b["ergebnis"] == "passt" and b["fehlt"] == 0, "passt")
b = W.bewerten(300, 200, reserve=0.1)
check(b["ergebnis"] == "kuehlung" and near(b["fehlt"], 130.0), "Kuehlung noetig: %s" % b)
r = W.schrank_pruefen(SCHRAENKE[0], zeilen)
check(r["ergebnis"] == "passt" and r["ohne_wert"] == ["UNBEKANNT"] and r["flaeche"] > 1, "Schrank 1600x600x400: %s" % r)
heiss = [{"anzahl": "1", "typ": "X", "verlust": "2 kW"}]
check(W.schrank_pruefen(SCHRAENKE[-1], heiss)["ergebnis"] == "kuehlung", "kleiner Schrank, 2 kW: Kuehlung")
k = W.kleinster_schrank(SCHRAENKE, [{"anzahl": "1", "typ": "X", "verlust": "150 W"}])
check(k is not None and k[0] * k[1] * k[2] <= 1800 * 800 * 300, "kleinster passender Schrank fuer 150 W: %s" % (k,))
check(W.kleinster_schrank(SCHRAENKE, [{"anzahl": "1", "typ": "X", "verlust": "50 kW"}]) is None, "50 kW: keiner passt")
# the screens' texts, every language, no unresolved placeholder
import relaycad.common.i18n as I
from relaycad.ui import rechnen as R
start_zeilen = [{"anzahl": "2", "typ": "MCB C16", "verlust": "3 W"}, {"anzahl": "1", "typ": "VFD", "verlust": "70 W"},
                {"anzahl": "1", "typ": "NOVALUE", "verlust": ""}]
for lang in ("de", "en", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    for txt in (R.waerme_text(start_zeilen), R.waerme_text([]), R.waerme_text([{"anzahl": "1", "typ": "X", "verlust": "90 kW"}]),
                R.kabel_text(16, 50, 400), R.kabel_text(5000, 10, 400), R.kabel_text(10, 10, 24, 0, 1.0, "B1", 40, 3)):
        check(txt.strip() and "{" not in txt and "msg.rechnen" not in txt, "Text ohne offene Platzhalter (%s): %s" % (lang, txt[:50]))
    check(I.tr("menu.projekt.waerme") != "menu.projekt.waerme" and I.tr("menu.projekt.kabel") != "menu.projekt.kabel", "Menue " + lang)
I.SPRACHE["aktuell"] = "en"
check("MCB" not in R.waerme_text(start_zeilen) and "NOVALUE" in R.waerme_text(start_zeilen), "Typ ohne Wert wird genannt")
check("2 mm" in R.kabel_text(16, 50, 400) or "mm\u00b2" in R.kabel_text(16, 50, 400), "Querschnitt im Text")
print("OK     test_kabel_waerme - OK (%d Pruefungen)" % ok)
