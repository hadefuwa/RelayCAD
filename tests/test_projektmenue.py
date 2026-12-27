"""The Project menu: grouped, short at the top, nothing lost, and the tutorials name the same paths."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import stub                                                          # noqa: E402,F401
from relaycad.common import i18n                                     # noqa: E402
from relaycad.ui import projektmenue as PM                           # noqa: E402

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1


oben = [e for e in PM.AUFBAU if e is not PM.TRENNER]
alle = [k for e in oben for k in (e[1] if isinstance(e, tuple) else (e,)) if k is not PM.TRENNER]
check(len(oben) <= 16, "the top level stays short: %d" % len(oben))
check(len(alle) == len(set(alle)), "no entry twice")
quelle = open(os.path.join(ROOT, "relaycad", "ui", "app.py"), encoding="utf-8").read()
for k in alle:
    check(k in ("beispiele", "sps_export") or '"%s": ' % k in quelle, "no command for %s" % k)
i18n.SPRACHE["aktuell"] = "en"
for spr in ("de", "en", "es", "fr"):
    i18n.SPRACHE["aktuell"] = spr
    for k in alle:
        check(i18n.tr(PM.schluessel(k)) != PM.schluessel(k), "%s: no text for %s" % (spr, k))
    for e in oben:
        if isinstance(e, tuple):
            check(i18n.tr("menu.projekt." + e[0]) != "menu.projekt." + e[0], "%s: no text for %s" % (spr, e[0]))
i18n.SPRACHE["aktuell"] = "en"
from relaycad_skin.lektionen import sub                              # noqa: E402
check(sub("Choose {menu.projekt} > {menu.projekt.bauteile}.")
      == "Choose Project > Devices and terminals > Parts catalogue....", sub("{menu.projekt} > {menu.projekt.bauteile}"))
check(sub("{menu.projekt} > {menu.projekt.pruefen}") == "Project > " + i18n.tr("menu.projekt.pruefen"), "top level")
print("test_projektmenue OK (%d Pruefungen)" % ok)
