# -*- coding: utf-8 -*-
"""
relaycad/model/sperren.py - sheet locks for teams working on one project folder (F3 of docs/FEATURE_PLAN.md; BSD-3-Clause).

A lock is a small file in <project>/.sperren/ named like the sheet file. It says who holds the sheet, on which computer, since
when. Locks are advisory: RelayCAD shows them and warns, it does not stop a determined user. A lock older than `ABLAUF_H`
hours counts as stale (a crashed session) and anyone may take it over. Real-time co-editing is not part of this.
"""
import json
import os
import socket
import time

ORDNER = ".sperren"
ABLAUF_H = 12.0


class SperrFehler(Exception):
    pass


def _pfad(projektordner, datei):
    return os.path.join(projektordner, ORDNER, os.path.basename(datei) + ".lock")


def lesen(projektordner, datei):
    """The lock of a sheet file as {"benutzer", "rechner", "seit", "alter_h", "veraltet"} or None."""
    try:
        with open(_pfad(projektordner, datei), encoding="utf-8") as f:
            d = json.load(f)
        seit = float(d.get("seit", 0))
    except (OSError, ValueError, TypeError):
        return None
    alter = max(0.0, (time.time() - seit) / 3600.0)
    return {"benutzer": str(d.get("benutzer", "")), "rechner": str(d.get("rechner", "")), "seit": seit,
            "alter_h": alter, "veraltet": alter > ABLAUF_H}


def eigene(sperre, benutzer, rechner=None):
    return bool(sperre) and sperre["benutzer"] == benutzer and sperre["rechner"] == (rechner or socket.gethostname())


def fremde_sperre(projektordner, datei, benutzer, rechner=None):
    """The fresh lock of someone else on this sheet, or None (no lock, my own, or a stale one). Used to warn when a sheet
    is opened."""
    s = lesen(projektordner, datei)
    if s and not s["veraltet"] and not eigene(s, benutzer, rechner):
        return s
    return None


def sperren(projektordner, datei, benutzer, rechner=None, uebernehmen=False):
    """Locks the sheet for `benutzer`. Refuses (SperrFehler) when someone else holds a fresh lock, unless uebernehmen is
    True. Locking again as the same user on the same computer renews the time."""
    rechner = rechner or socket.gethostname()
    alt = lesen(projektordner, datei)
    if alt and not eigene(alt, benutzer, rechner) and not alt["veraltet"] and not uebernehmen:
        raise SperrFehler("%s@%s" % (alt["benutzer"], alt["rechner"]))
    ordner = os.path.join(projektordner, ORDNER)
    os.makedirs(ordner, exist_ok=True)
    pfad = _pfad(projektordner, datei)
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"benutzer": benutzer, "rechner": rechner, "seit": time.time()}, f)
    os.replace(tmp, pfad)


def freigeben(projektordner, datei, benutzer, rechner=None, erzwingen=False):
    """Removes the lock. Only the holder may, unless erzwingen. Returns True when a lock was removed."""
    alt = lesen(projektordner, datei)
    if alt is None:
        return False
    if not erzwingen and not eigene(alt, benutzer, rechner):
        raise SperrFehler("%s@%s" % (alt["benutzer"], alt["rechner"]))
    try:
        os.remove(_pfad(projektordner, datei))
    except OSError:
        return False
    return True


def uebersicht(projektordner, dateien):
    """{sheet file: lock dict} for the sheet files that are locked."""
    out = {}
    for d in dateien:
        s = lesen(projektordner, d)
        if s:
            out[d] = s
    return out


def blatt_vergleichen(pfad_a, pfad_b):
    """Compares two copies of a sheet file (.cadjson): {'hinzu', 'weg', 'geaendert'} from a to b, or None if one is not
    readable. This is the merge view: it shows what the other copy added, removed or changed."""
    from relaycad.model import schnappschuss as SN
    ea, eb = SN._blatt_elemente(pfad_a), SN._blatt_elemente(pfad_b)
    if ea is None or eb is None:
        return None
    return SN.elemente_vergleichen(ea, eb)
