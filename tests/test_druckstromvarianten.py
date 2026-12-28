"""Variantenbloecke der Druck-, Strom- und Sperrventile: gleiche Anschluesse je Block, vier Sprachen."""
from variantenpruefung import check, pruefe_block
import variantenpruefung as vp
from relaycad.model.blocks import variantenanzeige

for name, anzahl, pins in (("Relief valve", 9, ["P", "T"]), ("Pressure reducing valve", 8, ["1", "2"]),
                           ("Sequence valve", 6, ["P", "A"]), ("Counterbalance valve", 6, ["A", "B", "X"]),
                           ("Flow control valve", 9, ["1", "2"]), ("Non-return valve", 5, ["1", "2"]),
                           ("Non-return valve pilot operated", 7, ["1", "2", "X"]),
                           ("One-way flow control valve", 8, ["1", "2"])):
    pruefe_block("16 Fluid power/" + name, anzahl, pins)
check(variantenanzeige("Fest eingestellt") == "Fixed setting", "English name")

print("test_druckstromvarianten: %d Pruefungen bestanden" % vp.ok)
