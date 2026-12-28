"""Variantenbloecke der Aufbereitung: Filter, Druckspeicher, Kuehler, Vorwaermer, Aufbereitungseinheit."""
from variantenpruefung import check, pruefe_block
import variantenpruefung as vp
from relaycad.model.blocks import variantenanzeige

for name, anzahl, pins in (("Fluid filter", 11, ["1", "2"]), ("Accumulator", 9, ["P"]),
                           ("Fluid cooler", 5, ["1", "2"]), ("Fluid heater", 5, ["1", "2"]),
                           ("Air preparation unit", 9, ["1", "2"])):
    pruefe_block("16 Fluid power/" + name, anzahl, pins)
check(variantenanzeige("Blasenspeicher") == "Bladder accumulator", "English name")

print("test_aufbereitungsvarianten: %d Pruefungen bestanden" % vp.ok)
