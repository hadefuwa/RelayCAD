"""Elektrische Variantenbloecke: Befehlsgeraete, Sensoren und Drehstrommotoren. Gleiche Anschluesse je
Block, vier Sprachen, richtige Funktionsklasse fuer die Projektpruefung."""
from variantenpruefung import check, pruefe_block
import variantenpruefung as vp
from relaycad.electrical import funktionsklasse as F
from relaycad.model.blocks import variantenanzeige

C02, C05, C15 = "02 Contacts and switches/", "05 Motors and drives/", "15 Sensors and field devices/"
DREI = ["U1", "V1", "W1", "PE"]
BLOECKE = [(C02 + "Push-button with head NO", 10, ["13", "14"], F.SCHALTER),
           (C02 + "Push-button with head NC", 10, ["21", "22"], F.SCHALTER),
           (C02 + "Latching switch with head NO", 8, ["13", "14"], F.SCHALTER),
           (C02 + "Latching switch with head NC", 8, ["21", "22"], F.SCHALTER)]
BLOECKE += [(C15 + "Sensor %s %s" % (a, k), 8, ["BN", "BK", "BU"], F.SENSOR)
            for a in ("PNP", "NPN") for k in ("NO", "NC")]
BLOECKE += [(C05 + "Motor 3-phase add-ons", 8, DREI, F.MOTOR),
            (C05 + "Motor 3-phase wired brake", 5, DREI + ["BD1", "BD2"], F.MOTOR),
            (C05 + "Motor 3-phase wired fan", 4, DREI + ["F1", "F2"], F.MOTOR),
            (C05 + "Motor 3-phase wired brake and fan", 3, DREI + ["BD1", "BD2", "F1", "F2"], F.MOTOR)]

klassen = F.bibliothek_klassen()
for rel, anzahl, pins, klasse in BLOECKE:
    d = pruefe_block(rel, anzahl, pins)
    check(klassen[d.name] == klasse, "%s: function class %s" % (rel, klassen[d.name]))
check(variantenanzeige("Pilztaster") == "Mushroom button", "English name")

print("test_elektrovarianten: %d Pruefungen bestanden" % vp.ok)
