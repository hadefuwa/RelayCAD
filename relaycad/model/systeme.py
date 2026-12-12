# -*- coding: utf-8 -*-
"""
relaycad/model/systeme.py - reusable systems (B4 of docs/FEATURE_PLAN.md; BSD-3-Clause).

A system is one or more sheets (for example "motor feeder with VFD") saved as a file with PARAMETERS. Texts and device
fields of the sheets may hold placeholders in curly braces ({POWER}, {N}); inserting the system asks for the values and
adds the sheets to the project with the placeholders replaced. A device name like "-M{N}" gives -M1, -M2 ... from one
system, so inserting it several times does not make duplicates.

File format (.relaysystem, JSON):
    {"format": "relaycad-system", "version": 1, "name": str, "beschreibung": str,
     "parameter": {NAME: default}, "blaetter": [{"name": str, "daten": sheet dict as in a .cadjson file}, ...]}
"""
import json
import os
import re

KENNUNG = "relaycad-system"
VERSION = 1
ENDUNG = ".relaysystem"
ORDNER_NAME = "systeme"
PLATZHALTER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
# keys whose string value, or dict values, may carry placeholders
_TEXTE = ("inhalt",)
_WERTE = ("werte", "attribute")


class SystemFehler(Exception):
    pass


def dateiname(name):
    s = re.sub(r"[^\w .\-]", "_", str(name).strip(), flags=re.UNICODE).strip(" .")
    if not s:
        raise SystemFehler("empty name")
    return s[:80] + ENDUNG


def platzhalter(daten):
    """Sorted names of the placeholders used in a sheet dict (or list of them)."""
    gefunden = set()
    _gehe(daten, lambda t: gefunden.update(PLATZHALTER.findall(t)) or t)
    return sorted(gefunden)


def ersetzen(daten, werte):
    """A copy of `daten` with {NAME} replaced by werte[NAME]; unknown placeholders stay. The structure and all other
    fields are untouched."""
    kopie = json.loads(json.dumps(daten))
    _gehe(kopie, lambda t: PLATZHALTER.sub(lambda m: str(werte.get(m.group(1), m.group(0))), t))
    return kopie


def _gehe(x, f):
    """Applies f to the strings that may carry placeholders, in place (f returns the new string)."""
    if isinstance(x, list):
        for v in x:
            _gehe(v, f)
    elif isinstance(x, dict):
        for k, v in list(x.items()):
            if k in _TEXTE and isinstance(v, str):
                x[k] = f(v)
            elif k in _WERTE and isinstance(v, dict):
                for kk, vv in list(v.items()):
                    if isinstance(vv, str):
                        v[kk] = f(vv)
            else:
                _gehe(v, f)


def speichern(ordner, name, blaetter, parameter=None, beschreibung="", ueberschreiben=False):
    """Writes the system; blaetter = [(sheet name, sheet dict)]. Returns the path."""
    if not blaetter:
        raise SystemFehler("no sheet")
    pfad = os.path.join(ordner, dateiname(name))
    if os.path.exists(pfad) and not ueberschreiben:
        raise SystemFehler("exists")
    daten = {"format": KENNUNG, "version": VERSION, "name": str(name).strip(), "beschreibung": beschreibung,
             "parameter": {str(k): str(v) for k, v in (parameter or {}).items()},
             "blaetter": [{"name": str(n), "daten": d} for n, d in blaetter]}
    os.makedirs(ordner, exist_ok=True)
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(daten, f, indent=1, ensure_ascii=False)
    os.replace(tmp, pfad)
    return pfad


def laden(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError) as e:
        raise SystemFehler(str(e))
    if not isinstance(d, dict) or d.get("format") != KENNUNG or not isinstance(d.get("blaetter"), list) \
            or not d["blaetter"]:
        raise SystemFehler("not a system file")
    d.setdefault("parameter", {})
    return d


def auflisten(*ordner):
    """[{"name", "beschreibung", "pfad", "parameter"}] of the systems in the folders (later folders win on equal names)."""
    out = {}
    for o in ordner:
        if not o or not os.path.isdir(o):
            continue
        for f in sorted(os.listdir(o)):
            if f.endswith(ENDUNG):
                try:
                    d = laden(os.path.join(o, f))
                except SystemFehler:
                    continue
                out[d.get("name") or f[:-len(ENDUNG)]] = {"name": d.get("name") or f[:-len(ENDUNG)],
                                                          "beschreibung": d.get("beschreibung", ""),
                                                          "pfad": os.path.join(o, f), "parameter": d["parameter"]}
    return sorted(out.values(), key=lambda s: s["name"].lower())


def loeschen(pfad):
    try:
        os.remove(pfad)
    except OSError as e:
        raise SystemFehler(str(e))


def einfuegen(system, werte):
    """The sheets of the system with parameters filled in: defaults first, then `werte`. -> [(sheet name, dict)].
    The sheet names are substituted too."""
    voll = dict(system.get("parameter", {}))
    voll.update({k: v for k, v in werte.items() if v != ""})
    out = []
    for b in system["blaetter"]:
        name = PLATZHALTER.sub(lambda m: str(voll.get(m.group(1), m.group(0))), str(b.get("name", "")))
        out.append((name, ersetzen(b["daten"], voll)))
    return out
