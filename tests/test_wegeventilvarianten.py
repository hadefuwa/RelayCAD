"""Variantenbloecke der Wegeventile: acht Bloecke, gleiche Anschluesse je Block, Namen in vier Sprachen."""
from variantenpruefung import check, pruefe_block
import variantenpruefung as vp
from relaycad.model.blocks import variantenanzeige

BLOECKE = [("2_2 normally closed", 17, ["P", "A"]), ("2_2 normally open", 17, ["P", "A"]),
           ("3_2 normally closed", 17, ["A", "P", "R"]), ("3_2 normally open", 17, ["A", "P", "R"]),
           ("4_2", 17, ["A", "B", "P", "R"]), ("5_2", 17, ["A", "B", "R", "P", "S"]),
           ("4_3", 15, ["A", "B", "P", "R"]), ("5_3", 15, ["A", "B", "R", "P", "S"])]

for name, anzahl, pins in BLOECKE:
    pruefe_block("16 Fluid power/Directional valve " + name, anzahl, pins)

check(variantenanzeige("Magnet, Federrückstellung") == "Solenoid, spring return", "English name")
check(variantenanzeige("Mitte gesperrt, Magnet") == "Centre closed, solenoid", "English name of a 3-position valve")

print("test_wegeventilvarianten: %d Pruefungen bestanden" % vp.ok)
