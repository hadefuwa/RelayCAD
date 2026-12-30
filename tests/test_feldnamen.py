"""Block attributes window: every field of a library symbol has a name in the interface language, without
internal codes (SPS, VP1_SYM) or the German labels stored in the files."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from variantenpruefung import check, holder, ROOT
import variantenpruefung as vp
import relaycad.common.i18n as i18n
from relaycad.model.blocks import block_laden
from relaycad.ui.dialogs import feldname

DEUTSCH = ("Kanal", "Kommentar", "Steckplatz", "Steuerung", "SPS")
ordner = os.path.join(ROOT, "symbols", "10 PLC")
dateien = [os.path.join(w, f) for w, _d, fs in os.walk(ordner) for f in fs if f.endswith(".relayblock")]
for sprache in ("en", "es", "fr"):
    i18n.SPRACHE["aktuell"] = sprache
    for pfad in dateien:
        d = block_laden(pfad, holder._dict_zu_element)
        for _n, els in d.variante_liste():
            for ad in d.attribut_definitionen():
                name = feldname(ad)
                check("[" not in name and "VP" not in name and not any(w in name for w in DEUTSCH),
                      "%s (%s): %r" % (os.path.basename(pfad), sprache, name))
i18n.SPRACHE["aktuell"] = "en"
namen = [feldname(a) for a in block_laden(os.path.join(ordner, "PLC DI 8.relayblock"),
                                          holder._dict_zu_element).attribut_definitionen()]
check("Channel 1 comment" in namen and "PLC module type" in namen and "Pin 2" in namen, str(namen[:14]))
print("OK     test_feldnamen - OK (%d Pruefungen)" % vp.ok)
