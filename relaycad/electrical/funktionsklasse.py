# -*- coding: utf-8 -*-
"""
relaycad/electrical/funktionsklasse.py - function classes of symbols (C3 of docs/FEATURE_PLAN.md; NO Tkinter).

Every symbol has a function class next to its main / auxiliary role: coil, contact, switch, protection, motor ...
The class is worked out from the symbol's English file name and its library category, so every symbol of the
library (and every user symbol with a sensible name) gets one without editing the files. A symbol can state its
class explicitly with the block attribute FUNKTION; that wins.

The rule check, the parts catalogue and the navigators use the class (rule 4 of the net rules: a load needs a
protective device in its feeder).
"""
import os
import re

SPULE, SCHUETZ, KONTAKT, SCHALTER, SCHUTZ = "coil", "contactor", "contact", "switch", "protection"
MOTOR, LAST, MELDER, VERSORGUNG, ANTRIEB = "motor", "load", "indicator", "supply", "drive"
SPS, KLEMME, STECKER, ERDE, SENSOR = "plc", "terminal", "connector", "earth", "sensor"
SICHERHEIT, MESSUNG, BAUTEIL, INSTALLATION, NETZWERK, SONSTIGE = (
    "safety", "measuring", "component", "installation", "network", "other")
FLUID = "fluid"            # hydraulic and pneumatic parts (library folder 16): not part of the electrical rules
KLASSEN = (SPULE, SCHUETZ, KONTAKT, SCHALTER, SCHUTZ, MOTOR, LAST, MELDER, VERSORGUNG, ANTRIEB, SPS, KLEMME,
           STECKER, ERDE, SENSOR, SICHERHEIT, MESSUNG, BAUTEIL, INSTALLATION, NETZWERK, FLUID, SONSTIGE)

# The classes a current path passes through (contacts, switches, protective devices, terminals, connectors)
DURCHLASS = (KONTAKT, SCHALTER, SCHUTZ, KLEMME, STECKER, SICHERHEIT, SCHUETZ, ANTRIEB, VERSORGUNG)
# Devices that protect a feeder against overload or short circuit
SCHUTZGERAETE = (SCHUTZ,)
# Classes that draw power from a feeder and need protection
VERBRAUCHER = (MOTOR, LAST, ANTRIEB)

# (regular expression on the lower-case English name, class); the first match wins
_REGELN = [
    (r"terminal", KLEMME),
    (r"earth|chassis|equipotential", ERDE),
    (r"connector|plug and socket|^connector", STECKER),
    (r"busbar|cable gland", KLEMME),
    (r"plc|ethernet", None),                              # decided below
    (r"safety|light curtain|two-hand|emergency stop|emergency rotary", SICHERHEIT),
    (r"ac relay|electromagnetic drive|electromechanical (drive|actuation)", SPULE),
    (r"thermal relay|overload(?! relay contact)|thermistor relay(?! contact)|motor protection switch(?! trip)", SCHUTZ),
    (r"contactor|plug-in relay", SCHUETZ),
    (r"contact", KONTAKT),
    (r"coil|solenoid|solid-state relay|valve", SPULE),
    (r"breaker|fuse|rcd|arc-fault|overvoltage", SCHUTZ),
    (r"potentiometer|resistan|diode|transistor|igbt|mosfet|thyristor|triac|capacitor|resistor|inductor", BAUTEIL),
    (r"socket", INSTALLATION),
    (r"lamp|beacon|siren|buzzer|horn|bell|display", MELDER),
    (r"vfd|soft starter", ANTRIEB),
    (r"power supply|transformer|rectifier|ups\b|battery|dc-dc|inverter", VERSORGUNG),
    (r"sensor|encoder|thermocouple|pt100|ptc|transmitter|thermostat|bimetal|limit switch|pressure switch|"
     r"level switch|flow switch", SENSOR),
    (r"meter|shunt|ammeter|voltmeter|wattmeter|instrument", MESSUNG),
    (r"switch|push-button|selector|key|pull-cord|foot", SCHALTER),
    (r"motor|generator", MOTOR),
    (r"fan|heater|heating|luminaire|lighting|light\b", LAST),
    (r"capacitor|resistor|inductor|potentiometer|diode|transistor|igbt|mosfet|thyristor|triac", BAUTEIL),
]
_KATEGORIE = {"11": INSTALLATION, "10": SPS}
_UEBERSETZUNG = [(re.compile(p), c) for p, c in _REGELN]


def klasse(englisch, kategorie=""):
    """Function class of a symbol from its English name (file name without extension) and its library
    category number ('02' ...). Always one of KLASSEN."""
    n = str(englisch or "").lower().strip()
    n = re.sub(r"\s+1p$", "", n)                    # single-pole twins classify like their multi-pole original
    if kategorie in ("11",):
        return INSTALLATION
    if kategorie == "16":                           # fluid power: valves are no coils, motors are no electric loads
        return FLUID
    for rx, c in _UEBERSETZUNG:
        if rx.search(n):
            if c is None:
                if re.search(r"ethernet", n):
                    return NETZWERK
                return SICHERHEIT if "safety" in n else SPS
            return c
    return _KATEGORIE.get(str(kategorie), SONSTIGE)


SYMBOL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "symbols")
_CACHE = {}


def bibliothek_klassen(symbol_dir=None):
    """{German block name: class} of every symbol under `symbol_dir` (cached per folder). Block names are what a
    placed symbol carries, so this table answers 'which class is this reference?'."""
    symbol_dir = symbol_dir or SYMBOL_DIR
    if symbol_dir in _CACHE:
        return _CACHE[symbol_dir]
    import json
    out = {}
    for wurzel, dirs, dateien in os.walk(symbol_dir):
        dirs.sort()
        kat = os.path.basename(wurzel)[:2]
        if os.path.relpath(wurzel, symbol_dir).startswith("10 "):
            kat = "10"                              # PLC hardware sits in maker sub-folders
        for f in sorted(dateien):
            if not f.endswith(".relayblock"):
                continue
            try:
                with open(os.path.join(wurzel, f), encoding="utf-8") as fh:
                    name = json.load(fh)["block"]["name"]
            except (OSError, ValueError, KeyError, TypeError):
                continue
            out.setdefault(name, klasse(f[:-len(".relayblock")], kat))
    _CACHE[symbol_dir] = out
    return out


def klasse_von_referenz(ref, tabelle):
    """Class of a placed symbol: attribute FUNKTION first, then the library table by block name, then the name
    itself (user symbols named like library ones), else 'other'."""
    a = getattr(ref, "attribute", None) or {}
    f = str(a.get("FUNKTION", "")).strip().lower()
    if f in KLASSEN:
        return f
    name = getattr(ref, "block_name", "")
    if name in tabelle:
        return tabelle[name]
    k = klasse(name)
    return k
