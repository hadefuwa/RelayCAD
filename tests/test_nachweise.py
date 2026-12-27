"""Short circuit, selectivity, performance level and the test record."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub                                                        # noqa: E402,F401
from relaycad.common import i18n                                    # noqa: E402
from relaycad.electrical import nachweise as N                      # noqa: E402
from relaycad.reports import seiten as S                            # noqa: E402
from relaycad.ui import nachweise_ui as U                           # noqa: E402

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1


null = N.kurzschluss(6.0, 0.0, 2.5)
check(abs(null["ik_max_ende_a"] - 6000) < 1, "no cable: the current at the start")
r = N.kurzschluss(6.0, 20.0, 2.5, 400, 16, "B", 6.0)
# 20 m of 2.5 mm2: R = 0.144 ohm, source X = 0.0385 ohm -> about 1.55 kA
check(1400 < r["ik_max_ende_a"] < 1650 and r["ik_min_ende_a"] < r["ik_max_ende_a"], str(r))
check(r["abschaltung_ok"] and r["ansprech_a"] == 80 and r["schaltvermoegen_ok"], "B16 trips")
check(not N.kurzschluss(6.0, 300.0, 1.5, 400, 16, "D")["abschaltung_ok"], "a long thin cable does not trip a D16")
check(not N.kurzschluss(10.0, 5, 2.5)["schaltvermoegen_ok"], "6 kA breaker at 10 kA")
check(N.selektivitaet("sicherung", 32, "sicherung", 20)[0] == "selektiv"
      and N.selektivitaet("sicherung", 25, "sicherung", 20)[0] == "nicht", "fuse ratio 1.6")
check(N.selektivitaet("schalter", 63, "schalter", 16, "C") == ("teilweise", 315.0), "breakers")
check(N.selektivitaet("sicherung", 63, "schalter", 16)[0] == "tabelle", "needs tables")
check([N.plr(1, 1, 1), N.plr(1, 2, 2), N.plr(2, 1, 1), N.plr(2, 2, 2)] == ["a", "c", "c", "e"], "risk graph")
check(N.pl("1", 40, 0)[0] == "c" and N.pl("3", 40, 90, 65)[0] == "d" and N.pl("4", 50, 99, 80)[0] == "e", "PL")
check(N.pl("3", 40, 90, 50) == (None, "ccf") and N.pl("4", 50, 90, 80) == (None, "dc")
      and N.pl("1", 5, 0) == (None, "mttfd"), "what is missing")
check(N.mttfd_aus_b10d(400000, 8000) == 500, "MTTFd from B10d")
i18n.SPRACHE["aktuell"] = "en"
w = dict(ik="6", u="400", l="20", a="2,5", kl="B", icn="10", oart="schalter", oin="63", okl="C")
w["in"] = "16"
check("80 A" in U.kurzschluss_text(w) and "315 A" in U.kurzschluss_text(w), U.kurzschluss_text(w))
check("PL c" in U.sicherheit_text(dict(s="2", f="1", p="1", kat="3", mttfd="40", dc="90", ccf="65")), "text")
v, h = S.berichte_erzeugen([S.BlattInfo("1", [])], "P", {}, {"pruefprotokoll"}, None, "en")
z = S.listen_zeilen("pruefprotokoll", [(0, [])], lambda i: 1, S.netz_aufbauen([(0, [])]))
check(h and h[0].typ == "pruefprotokoll" and len(z) == 13 and all(x["messwert"] == "" for x in z), str(len(z)))
print("test_nachweise OK (%d Pruefungen)" % ok)
