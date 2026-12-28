"""Variantenbloecke der Hydro- und Druckluftmotoren, Kompressor und Vakuumpumpe."""
from variantenpruefung import check, pruefe_block
import variantenpruefung as vp
from relaycad.model.blocks import variantenanzeige

for name, anzahl, pins in (("Motor hydraulic", 11, ["A", "B"]), ("Motor pneumatic", 6, ["A", "B"]),
                           ("Air compressor", 9, ["1", "2"]), ("Vacuum pump", 7, ["1", "2"])):
    pruefe_block("16 Fluid power/" + name, anzahl, pins)
check(variantenanzeige("Zweistufig") == "Two-stage", "English name")

print("test_motorluftvarianten: %d Pruefungen bestanden" % vp.ok)
