# -*- coding: utf-8 -*-
"""
relaycad/model/macros.py - window macros (BSD-3-Clause).

A window macro is a selected area of a sheet (devices, wires, texts) saved as a file and inserted
anywhere. The file holds the elements the way the clipboard does (a list of element dicts), so
inserting one goes through the normal paste, which renumbers devices (K1 -> K2). Macros live in two
folders: one per user (the settings folder) and one per project (a "makros" folder next to the
project), so a company library is one folder that is copied around.

File format  (.relaymacro, JSON):
    {"format": "relaycad-macro", "version": 1, "name": str, "beschreibung": str,
     "basis": [x, y] or null, "elemente": [element dict, ...]}
"""
import json
import os
import re

KENNUNG = "relaycad-macro"
VERSION = 1
ENDUNG = ".relaymacro"
ORDNER_NAME = "makros"


class MakroFehler(Exception):
    pass


def dateiname(name):
    """A safe file name for a macro name (letters, digits, space, dash, underscore, dot)."""
    s = re.sub(r"[^\w .\-]", "_", str(name).strip(), flags=re.UNICODE).strip(" .")
    if not s:
        raise MakroFehler("empty name")
    return s[:80] + ENDUNG


def benutzer_ordner(konfig):
    return os.path.join(konfig, ORDNER_NAME)


def projekt_ordner(projekt_verzeichnis):
    return os.path.join(projekt_verzeichnis, ORDNER_NAME) if projekt_verzeichnis else None


def speichern(ordner, name, elemente, basis=None, beschreibung="", ueberschreiben=False):
    """Writes the macro and returns its path. elemente = list of element dicts (el.to_dict()).
    An existing macro is only replaced with ueberschreiben=True."""
    if not elemente:
        raise MakroFehler("nothing selected")
    pfad = os.path.join(ordner, dateiname(name))
    if os.path.exists(pfad) and not ueberschreiben:
        raise MakroFehler("exists")
    daten = {"format": KENNUNG, "version": VERSION, "name": str(name).strip(),
             "beschreibung": beschreibung, "basis": list(basis) if basis else None,
             "elemente": [dict(e) for e in elemente]}
    try:
        os.makedirs(ordner, exist_ok=True)
        tmp = pfad + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(daten, f, indent=1, ensure_ascii=False)
        os.replace(tmp, pfad)
    except OSError as e:
        raise MakroFehler(str(e))
    return pfad


def laden(pfad):
    """Returns the macro dict (name, beschreibung, basis, elemente)."""
    try:
        with open(pfad, "r", encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError) as e:
        raise MakroFehler(str(e))
    if not isinstance(d, dict) or d.get("format") != KENNUNG or not isinstance(d.get("elemente"), list):
        raise MakroFehler("not a macro file")
    el = [e for e in d["elemente"] if isinstance(e, dict)]
    if not el:
        raise MakroFehler("empty macro")
    b = d.get("basis")
    return {"name": str(d.get("name") or os.path.splitext(os.path.basename(pfad))[0]),
            "beschreibung": str(d.get("beschreibung") or ""),
            "basis": (float(b[0]), float(b[1])) if isinstance(b, (list, tuple)) and len(b) >= 2 else None,
            "elemente": el}


def auflisten(*ordner_mit_quelle):
    """[(quelle, ordner), ...] -> [{"name", "pfad", "quelle", "anzahl"}, ...] sorted by name.
    Unreadable files are left out."""
    out = []
    for quelle, ordner in ordner_mit_quelle:
        if not ordner or not os.path.isdir(ordner):
            continue
        for n in sorted(os.listdir(ordner)):
            if not n.lower().endswith(ENDUNG):
                continue
            pfad = os.path.join(ordner, n)
            try:
                d = laden(pfad)
            except MakroFehler:
                continue
            out.append({"name": d["name"], "pfad": pfad, "quelle": quelle, "anzahl": len(d["elemente"])})
    out.sort(key=lambda m: (m["name"].lower(), m["quelle"]))
    return out


def loeschen(pfad):
    try:
        os.remove(pfad)
    except OSError as e:
        raise MakroFehler(str(e))
