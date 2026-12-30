"""Block browser: size and attributes of a block are closed by default and open with the Details switch;
messages such as "no blocks" stay visible."""
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.config as K
from relaycad.ui.dialogs import BlockBrowserBasis

gespeichert = {}
K.lade_konfiguration = lambda: dict(gespeichert)
K.speichere_konfiguration = lambda cfg: gespeichert.update(cfg)
ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


class Feld:
    def __init__(self):
        self.text, self.da = "", False

    def config(self, text=""):
        self.text = text

    def pack(self, **kw):
        self.da = True

    def pack_forget(self):
        self.da = False


b = BlockBrowserBasis()
b.info, b.details_knopf, b.details = Feld(), Feld(), Feld()
b._details_text = "64 elements"
b._details_zeigen()
check(b.details_knopf.da and not b.details.da and not b.info.da, "closed by default: only the switch")
b.details_umschalten()
check(b.details.da and b.details.text == "64 elements" and gespeichert["block_details_offen"], "opens, remembered")
b.details_umschalten()
check(not b.details.da and not gespeichert["block_details_offen"], "closes again")
b._meldung("no blocks")
check(b.info.da and b.info.text == "no blocks" and not b.details_knopf.da, "messages stay visible, no switch")
print("OK     test_blockdetails - OK (%d Pruefungen)" % ok)
