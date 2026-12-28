"""Variantenbloecke der Zylinder (einfach- und doppeltwirkend): gleiche Anschluesse, vier Sprachen."""
from variantenpruefung import check, pruefe_block
import variantenpruefung as vp
from relaycad.model.blocks import variantenanzeige

pruefe_block("16 Fluid power/Cylinder single-acting", 11, ["A"])
pruefe_block("16 Fluid power/Cylinder double-acting", 16, ["A", "B"])
check(variantenanzeige("Durchgehende Kolbenstange") == "Through rod", "English name")

print("test_zylindervarianten: %d Pruefungen bestanden" % vp.ok)
