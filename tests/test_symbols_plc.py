# -*- coding: utf-8 -*-
"""PLC-controls symbol pack (tools/make_symbols_plc.py): drives, relays, sensors and panel-layout
footprints. Schematic symbols follow the library conventions (checked for the whole library in
test_symbols.py); here: the pack is complete, main/auxiliary roles are right, footprints have no
pins or mask, and the drawing bridge finds symbols in nested folders."""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401  (installs the tkinter stand-in)
import relaycad.model.core as core
import relaycad.ui.app as A
from relaycad.automation import _Bruecke
from relaycad.model.blocks import block_laden, symbol_ordner

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


a = A.CadApp.__new__(A.CadApp)
root = symbol_ordner()


def laden(kategorie, name):
    return block_laden(os.path.join(root, kategorie, name + ".relayblock"), a._dict_zu_element)


def maske(d):
    m = [e for e in d.elemente if isinstance(e, core.ElektroMaske)]
    return m[0] if m else None


def pins(d):
    return [e.wert for e in d.elemente if isinstance(e, core.Verbindungspunkt)]


ANTR, REL, SENS = "13 Drives and starters", "14 Relays and monitoring", "15 Sensors and field devices"
PANEL = os.path.join("Panel layout", "01 DIN rail devices")

# the pack is complete
erwartet = {
    ANTR: 7, REL: 4, SENS: 11, PANEL: 11,
}
for kat, n in erwartet.items():
    check(len(glob.glob(os.path.join(root, kat, "*.relayblock"))) == n, "%s hat %d Symbole" % (kat, n))

# main / auxiliary roles: power parts and field devices are main devices, contacts and terminal blocks auxiliary
for kat, name, rolle in (
        (ANTR, "VFD power", "haupt"), (ANTR, "VFD control terminals", "hilfs"),
        (ANTR, "Soft starter power", "haupt"), (ANTR, "Soft starter control terminals", "hilfs"),
        (ANTR, "Overload relay 3-pole", "haupt"), (ANTR, "Overload relay contact NC", "hilfs"),
        (ANTR, "Overload relay contact NO", "hilfs"),
        (REL, "Thermistor relay (PTC)", "haupt"), (REL, "Thermistor relay contact", "hilfs"),
        (REL, "Safety relay 2-channel", "haupt"), (REL, "Safety relay contact NO", "hilfs"),
        (SENS, "Proximity sensor PNP", "haupt"), (SENS, "Limit switch NO", "haupt"),
        (SENS, "Selector switch 3-position", "haupt")):
    d = laden(kat, name)
    m = maske(d)
    check(m is not None and m.rolle == rolle, "%s: Rolle %s" % (name, rolle))

# key pins (the wiring the tutorials rely on)
check(pins(laden(ANTR, "VFD power")) == ["L1", "L2", "L3", "U", "V", "W", "PE"], "VFD Anschluesse")
check(pins(laden(ANTR, "Soft starter power")) == ["L1", "L2", "L3", "T1", "T2", "T3"], "Sanftstarter Anschluesse")
check(pins(laden(ANTR, "Overload relay 3-pole")) == ["1", "2", "3", "4", "5", "6"] or
      sorted(pins(laden(ANTR, "Overload relay 3-pole"))) == ["1", "2", "3", "4", "5", "6"], "Ueberlastrelais 1-6")
check(set(pins(laden(REL, "Thermistor relay (PTC)"))) == {"A1", "A2", "T1", "T2"}, "PTC-Relais")
check(set(pins(laden(REL, "Safety relay 2-channel"))) == {"A1", "A2", "S11", "S12", "S21", "S22", "S33", "S34"}, "Sicherheitsrelais")
check(pins(laden(SENS, "Proximity sensor PNP")) == ["BN", "BK", "BU"], "Naeherungsschalter 3-Draht")
check(pins(laden(SENS, "Transmitter 2-wire 4-20 mA")) == ["+", "-"], "Messumformer 2-Leiter")

# every pin of the boxed devices has an explicit wire direction (so auto-wiring never guesses); the
# contact-style symbols use the library's automatic direction like all other contacts
KONTAKTSTIL = ("contact", "Limit switch", "Pressure switch", "Selector switch")
for f in glob.glob(os.path.join(root, ANTR, "*.relayblock")) + glob.glob(os.path.join(root, REL, "*.relayblock")) \
        + glob.glob(os.path.join(root, SENS, "*.relayblock")):
    if any(k in os.path.basename(f) for k in KONTAKTSTIL):
        continue
    d = block_laden(f, a._dict_zu_element)
    for p in d.elemente:
        if isinstance(p, core.Verbindungspunkt):
            check(p.richtungen is not None, "%s: Pin %s hat Richtung" % (os.path.basename(f), p.wert))

# panel-layout footprints: no pins, no mask, a designation attribute, plausible real sizes
for f in glob.glob(os.path.join(root, PANEL, "*.relayblock")):
    d = block_laden(f, a._dict_zu_element)
    n = os.path.basename(f)
    check(maske(d) is None and not pins(d), n + ": Fussabdruck ohne Pins und Maske")
    tags = [e.tag for e in d.elemente if isinstance(e, core.AttributDefinition)]
    check("DEV" in tags, n + ": Attribut DEV")
mcb = laden(PANEL, "Panel MCB 3-pole")
xs = [c for e in mcb.elemente if isinstance(e, core.Rechteck) for c in (e.x1, e.x2)]
check(abs(max(xs) - min(xs) - 52.5) < 0.01, "LS 3-polig ist 52,5 mm breit (3 x 17,5)")

# the drawing bridge finds nested folders and nested symbols
b = _Bruecke.__new__(_Bruecke)
kats = [k for k, _d, _f in b._symbolordner()]
check("Panel layout/01 DIN rail devices" in kats and "13 Drives and starters" in kats, "Bruecke sieht verschachtelte Ordner")
check(os.path.basename(b._symbol_pfad("DIN rail 500 mm")) == "DIN rail 500 mm.relayblock", "Bruecke findet Hutschiene")
check(os.path.basename(b._symbol_pfad("01 DIN rail devices/Panel MCB 1-pole")) == "Panel MCB 1-pole.relayblock", "Ordner/Name genuegt")
check(os.path.basename(b._symbol_pfad("VFD power")) == "VFD power.relayblock", "flache Kategorie wie bisher")

print("OK     test_symbols_plc - OK (%d Pruefungen)" % ok)
