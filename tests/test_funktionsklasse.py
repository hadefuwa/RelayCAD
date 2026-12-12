"""Function classes of symbols (C3) and the net rule 4 of the project check: a motor feeder without a protective
device. Built from real symbols."""
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as I
I.SPRACHE["aktuell"] = "en"
import relaycad.ui.app as A
from relaycad.electrical import funktionsklasse as F
from relaycad.electrical import potentiale as P
from relaycad.electrical.logic import anschlusspunkte
from relaycad.electrical.pruefung import pruefe, WARNUNG
from relaycad.model.blocks import block_laden
from relaycad.model.core import BlockReferenz, Leitung, Querverweis

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


holder = types.SimpleNamespace()
holder._dict_zu_element = lambda d: A.CadApp._dict_zu_element(holder, d)
fac = holder._dict_zu_element


def place(rel, x, y, ind):
    d = block_laden(os.path.join(ROOT, "symbols", rel), fac)
    ref = BlockReferenz(x, y, d.name, d.elemente)
    ref.setze_attribute({"IND": ind})
    return ref


def pin(ref, name):
    for a in anschlusspunkte([ref]):
        if a.name.replace("Pin ", "", 1) == name:
            return round(a.x, 3), round(a.y, 3)
    raise KeyError(name)


def draht(a, b):
    return Leitung(a[0], a[1], b[0], b[1])


# ---- classes
k = F.klasse
for name, cat, want in (("NO contact", "02", F.KONTAKT), ("Coil", "04", F.SPULE), ("Contactor 3-pole with auxiliary blocks", "04", F.SCHUETZ),
                        ("Circuit breaker 3-pole", "03", F.SCHUTZ), ("Overload relay 3-pole", "13", F.SCHUTZ),
                        ("Overload relay contact NC", "13", F.KONTAKT), ("Motor 3 phase", "05", F.MOTOR),
                        ("Motor protection switch trip contact NC", "03", F.KONTAKT), ("PLC DI 8", "10", F.SPS),
                        ("Inductive sensor 3-wire", "15", F.SENSOR), ("Fuse terminal", "01", F.KLEMME),
                        ("Socket 2-pole", "11", F.INSTALLATION), ("Potentiometer", "06", F.BAUTEIL),
                        ("Motor 3 phase 1p", "12", F.MOTOR), ("VFD power", "13", F.ANTRIEB),
                        ("Ethernet switch", "14", F.NETZWERK), ("Safety PLC", "14", F.SICHERHEIT),
                        ("Emergency stop", "02", F.SICHERHEIT), ("Light-emitting diode", "07", F.BAUTEIL),
                        ("Thermistor relay contact", "14", F.KONTAKT), ("Something odd", "99", F.SONSTIGE)):
    check(k(name, cat) == want, "%s -> %s (got %s)" % (name, want, k(name, cat)))
check(F.klasse("Valve 5/2 solenoid spring", "16") == F.FLUID and F.klasse("Hydraulic motor", "16") == F.FLUID
      and F.klasse("Motor 3 phase", "05") == F.MOTOR, "folder 16 is fluid power")
check(F.klasse("") == F.SONSTIGE and F.klasse(None) == F.SONSTIGE, "empty name")

tab = F.bibliothek_klassen()
check(len(tab) > 200, "library table")
check(tab["Schließer"] == F.KONTAKT and tab["Relais Spule"] == F.SPULE, "German block names")
check(all(c in F.KLASSEN for c in tab.values()), "all classes are known ones")
anders = [n for n, c in tab.items() if c == F.SONSTIGE]
check(len(anders) <= 12 and "Wechsler" not in anders and "Motor 3pol" not in anders,
      "the schematic symbols all have a class (only floor plan and panel layout may stay 'other'): %s" % anders)
ref = place("02 Contacts and switches/NO contact.relayblock", 0, 0, "K1")
check(F.klasse_von_referenz(ref, tab) == F.KONTAKT, "reference class")
ref.attribute["FUNKTION"] = "coil"
check(F.klasse_von_referenz(ref, tab) == F.SPULE, "attribute FUNKTION wins")
ref.attribute["FUNKTION"] = "nonsense"
check(F.klasse_von_referenz(ref, tab) == F.KONTAKT, "unknown attribute value is ignored")

import glob
import json
fluid_namen = [json.load(open(f, encoding="utf-8"))["block"]["name"]
               for f in glob.glob(os.path.join(ROOT, "symbols", "16 Fluid power", "*.relayblock"))]
check(len(fluid_namen) >= 30 and all(tab[n] == F.FLUID for n in fluid_namen), "every fluid power symbol has the class fluid")
ventil = place("16 Fluid power/Valve 5_2 solenoid spring.relayblock", 0, 0, "Q1")
zyl = place("16 Fluid power/Double-acting cylinder.relayblock", 60, 0, "M1")
pa, pb = pin(ventil, "A"), pin(zyl, "A")
fluid_nets = [draht(pa, (pa[0], pa[1] + 10)), draht((pa[0], pa[1] + 10), (pb[0], pa[1] + 10)), draht((pb[0], pa[1] + 10), pb)]
check([b for b in pruefe([(0, "S1", [ventil, zyl] + fluid_nets)]) if b.stufe != "hinweis"
       and ("protective" in b.text or "rated voltage" in b.text or "no contact" in b.text or "no coil" in b.text)] == [],
      "a fluid circuit raises no electrical rule findings")

from relaycad_skin import drahtnummern as DN
check([n["fluid"] for n in DN.netze([ventil, zyl] + fluid_nets)] == [True] * 3 or all(n["fluid"] for n in DN.netze([ventil, zyl] + fluid_nets)),
      "a line between fluid power symbols is a fluid net")
spule = place("04 Coils and actuators/Coil.relayblock", 120, 0, "Y1")
sp = pin(spule, "A1")
gem = DN.netze([ventil, spule, draht(pa, (pa[0], pa[1] + 10)), draht((pa[0], pa[1] + 10), (sp[0], pa[1] + 10)), draht((sp[0], pa[1] + 10), sp)])
check(len(gem) == 1 and gem[0]["fluid"] is False, "a net that also reaches an electrical pin is no fluid net")
el_netz = DN.netze([spule, draht(sp, (sp[0], sp[1] + 10))])
check(el_netz and el_netz[0]["fluid"] is False, "an electrical net stays electrical")

liste = [ventil, zyl] + fluid_nets + [spule, draht(sp, (sp[0], sp[1] + 10))]
fake = types.SimpleNamespace(_ziel_liste=lambda: liste, _snapshot=lambda: None, layers={},
                             layer_cb=types.SimpleNamespace(config=lambda **k: None), redraw=lambda: None)
erg = DN.nummerieren(fake)
check(len([r for r in erg if r["name"]]) == 1, "wire numbers go to the electrical wire only: %s" % [(r["name"], r["pins"]) for r in erg])

# ---- rule 4
def feeder(with_breaker, with_overload=False, x=0.0):
    """Motor at the bottom, optional overload relay and breaker above it, wired pole by pole."""
    el = []
    motor = place("05 Motors and drives/Motor 3 phase.relayblock", x, 0, "M1")
    el.append(motor)
    oben = [pin(motor, p) for p in ("U1", "V1", "W1")]
    if with_overload:
        ue = place("13 Drives and starters/Overload relay 3-pole.relayblock", x, 40, "F2")
        el.append(ue)
        for (pa, pb), top in zip((("2", "1"), ("4", "3"), ("6", "5")), oben):
            el.append(draht(top, pin(ue, pa)))
        oben = [pin(ue, p) for p in ("1", "3", "5")]
    if with_breaker:
        q = place("03 Protection/Circuit breaker 3-pole.relayblock", x, 80, "Q1")
        el.append(q)
        for p_in, top in zip(("2", "4", "6"), oben):
            el.append(draht(top, pin(q, p_in)))
    return el

befund = lambda els: [b for b in pruefe([(0, "S1", els)]) if "protective" in b.text]
check(len(befund(feeder(False))) == 0, "an unconnected motor is left to the open-pin check")
mot = feeder(False)
# a motor wired to a lone terminal of nothing: no protection device -> reported
mot += [draht(pin(mot[0], "U1"), (pin(mot[0], "U1")[0], pin(mot[0], "U1")[1] + 20))]
b = befund(mot)
check(len(b) == 1 and "M1" in b[0].text and b[0].stufe == WARNUNG, "unprotected motor is a warning")
check(len(befund(feeder(True))) == 0, "breaker above the motor protects it")
check(len(befund(feeder(True, True))) == 0, "breaker and overload protect it")
check(len(befund(feeder(False, True))) == 0, "overload relay alone counts as protective device")
mot2 = mot + [Querverweis(*pin(mot[0], "U1"), "-X2", "abgehend", 0)]
check(len(befund(mot2)) == 0, "a feeder leaving the sheet via cross reference is not judged")
check(P.REGEL_SCHUTZ in P.ALLE_REGELN, "rule is on by default")
check(not [b for b in pruefe([(0, "S1", mot)], netz_regeln=()) if "protective" in b.text], "rules can be switched off")
check(not [b for b in pruefe([(0, "S1", mot)], netz_regeln=(P.REGEL_KURZSCHLUSS,)) if "protective" in b.text], "rule switchable on its own")
print("test_funktionsklasse OK", ok)
