"""The library block "Hydraulic pump": 15 variants, every pin on the grid, names in four languages."""
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as i18n
import relaycad.ui.app as A
from relaycad.model.blocks import block_laden, variantenanzeige
from relaycad.model.core import BlockReferenz, Verbindungspunkt

holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)
ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


d = block_laden(os.path.join(ROOT, "symbols", "16 Fluid power", "Hydraulic pump.relayblock"),
                holder._dict_zu_element)
namen = [n for n, _e in d.variante_liste()]
check(len(namen) == 15 and len(set(namen)) == 15, "15 variants with different names")

for name, els in d.variante_liste():
    pins = [e for e in els if isinstance(e, Verbindungspunkt)]
    check(len(pins) >= 2 and len({p.wert for p in pins}) == len(pins), name + ": unique pins")
    check(all(abs(v / 2.5 - round(v / 2.5)) < 1e-6 for p in pins for v in (p.x, p.y)), name + ": pins on grid")

for sprache in ("de", "en", "es", "fr"):
    i18n.SPRACHE["aktuell"] = sprache
    for n in namen:
        check("var." + n in i18n.TEXTE[sprache], "%s: text for %s" % (sprache, n))
    check(len({variantenanzeige(n) for n in namen}) == 15, sprache + ": shown names differ")
i18n.SPRACHE["aktuell"] = "en"
check(variantenanzeige("Konstant") == "Fixed displacement", "English name")
check(variantenanzeige("B") == "B", "a user's own variant name is left alone")

ref = BlockReferenz(0, 0, d.name, d.elemente, varianten=d.varianten)
for i in range(1, 15):
    check(ref.setze_variante(i) and ref.geraet_maske() is not None, "switch to " + namen[i])

print("test_pumpenvarianten: %d Pruefungen bestanden" % ok)
