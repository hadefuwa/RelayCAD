# -*- coding: utf-8 -*-
"""
relaycad/model/schnappschuss.py - named project snapshots, restore and compare (C2 of docs/FEATURE_PLAN.md;
NO Tkinter).

A snapshot is a copy of the project file and of every sheet file in <project folder>/schnappschuesse/<id>/,
with an info.json (name, date, author, description, the sheet list). The block folder is not copied.
  * erstellen      saves one
  * auflisten      newest first
  * wiederherstellen  puts a snapshot back; the current state is saved first as an automatic snapshot, so
                   a restore can itself be undone
  * vergleichen    compares two snapshots (or a snapshot and the current files) sheet by sheet: sheets added or
                   removed, and the elements added, removed or changed on the sheets both have. Devices with a
                   designation (IND) are matched by it, so a changed rating shows as "changed", not as one
                   removed and one added element.
"""
import datetime
import json
import os
import re
import shutil

ORDNER = "schnappschuesse"
INFO = "info.json"


class SchnappschussFehler(Exception):
    pass


def _slug(name):
    s = re.sub(r"[^\w\-]+", "_", str(name).strip(), flags=re.UNICODE).strip("_")
    return s[:40] or "stand"


def ordner_von(projekt_ordner):
    return os.path.join(projekt_ordner, ORDNER)


def _blatt_dateien(projekt):
    return [b.datei for b in projekt.blaetter]


def erstellen(projekt, name, beschreibung="", autor="", automatisch=False, jetzt=None):
    """Saves the project's files as a snapshot and returns its id. The project's sheets must already be written
    to disk (the app saves the open sheet first)."""
    name = str(name or "").strip()
    if not name:
        raise SchnappschussFehler("empty name")
    jetzt = jetzt or datetime.datetime.now()
    sid = jetzt.strftime("%Y%m%d-%H%M%S") + "-" + _slug(name)
    ziel = os.path.join(ordner_von(projekt.ordner), sid)
    n = 2
    while os.path.exists(ziel):
        ziel = os.path.join(ordner_von(projekt.ordner), "%s-%d" % (sid, n))
        n += 1
    sid = os.path.basename(ziel)
    try:
        os.makedirs(ziel)
        if os.path.isfile(projekt.projektdatei):
            shutil.copy2(projekt.projektdatei, os.path.join(ziel, os.path.basename(projekt.projektdatei)))
        kopiert = []
        for d in _blatt_dateien(projekt):
            quelle = os.path.join(projekt.ordner, d)
            if os.path.isfile(quelle):
                os.makedirs(os.path.dirname(os.path.join(ziel, d)), exist_ok=True)
                shutil.copy2(quelle, os.path.join(ziel, d))
                kopiert.append(d)
        info = {"id": sid, "name": name, "beschreibung": str(beschreibung or ""), "autor": str(autor or ""),
                "datum": jetzt.strftime("%Y-%m-%d %H:%M:%S"), "automatisch": bool(automatisch),
                "projektdatei": os.path.basename(projekt.projektdatei),
                "blaetter": [{"name": b.name, "datei": b.datei} for b in projekt.blaetter if b.datei in kopiert]}
        with open(os.path.join(ziel, INFO), "w", encoding="utf-8") as f:
            json.dump(info, f, indent=1, ensure_ascii=False)
    except OSError as e:
        shutil.rmtree(ziel, ignore_errors=True)
        raise SchnappschussFehler(str(e))
    return sid


def auflisten(projekt_ordner):
    """[info dict, ...] newest first. Folders without a readable info.json are left out."""
    wurzel = ordner_von(projekt_ordner)
    out = []
    if os.path.isdir(wurzel):
        for n in os.listdir(wurzel):
            try:
                with open(os.path.join(wurzel, n, INFO), "r", encoding="utf-8") as f:
                    d = json.load(f)
                d["id"] = n
                out.append(d)
            except (OSError, ValueError):
                continue
    out.sort(key=lambda d: (d.get("datum", ""), d["id"]), reverse=True)
    return out


def _info(projekt_ordner, sid):
    if not sid or os.sep in sid or "/" in sid or sid.startswith("."):
        raise SchnappschussFehler("bad id")
    pfad = os.path.join(ordner_von(projekt_ordner), sid, INFO)
    try:
        with open(pfad, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        raise SchnappschussFehler("unknown snapshot")


def loeschen(projekt_ordner, sid):
    _info(projekt_ordner, sid)
    shutil.rmtree(os.path.join(ordner_von(projekt_ordner), sid), ignore_errors=True)


def wiederherstellen(projekt, sid, autor=""):
    """Puts snapshot `sid` back in the project folder. First saves the current state as an automatic
    snapshot ("before restore") and returns its id. Sheet files the snapshot does not have are removed from
    the folder (they are in the safety snapshot). The caller reloads the project afterwards."""
    info = _info(projekt.ordner, sid)
    quelle = os.path.join(ordner_von(projekt.ordner), sid)
    sicher = erstellen(projekt, "vor Wiederherstellung", "automatisch vor dem Zurueckholen von " + info.get("name", sid),
                       autor, automatisch=True)
    try:
        pf = info.get("projektdatei") or os.path.basename(projekt.projektdatei)
        wieder = {b["datei"] for b in info.get("blaetter", [])}
        for d in _blatt_dateien(projekt):
            if d not in wieder:
                try:
                    os.remove(os.path.join(projekt.ordner, d))
                except OSError:
                    pass
        for d in wieder:
            ziel = os.path.join(projekt.ordner, d)
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            shutil.copy2(os.path.join(quelle, d), ziel)
        if os.path.isfile(os.path.join(quelle, pf)):
            shutil.copy2(os.path.join(quelle, pf), os.path.join(projekt.ordner, os.path.basename(projekt.projektdatei)))
    except OSError as e:
        raise SchnappschussFehler(str(e))
    return sicher


# ------------------------------------------------------------------ compare
def _blatt_elemente(pfad):
    try:
        with open(pfad, "r", encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    el = d.get("elemente") if isinstance(d, dict) else None
    return [e for e in (el or []) if isinstance(e, dict)]


def _kanon(e):
    return json.dumps(e, sort_keys=True, ensure_ascii=False)


def _schluessel(e):
    """Devices with a designation are matched by it, everything else by its full content."""
    if e.get("typ") == "block":
        ind = str((e.get("attribute") or {}).get("IND", "")).strip()
        if ind:
            return ("block", e.get("name", ""), ind, (e.get("attribute") or {}).get("REF", ""))
    return None


def _beschreibung(e):
    typ = e.get("typ", "?")
    if typ == "block":
        a = e.get("attribute") or {}
        return ("%s %s" % (e.get("name", "block"), a.get("IND", ""))).strip()
    if typ == "text":
        return "text %r" % (e.get("inhalt") or e.get("text") or "")
    return str(typ)


def elemente_vergleichen(alt, neu):
    """-> {'hinzu': [text], 'weg': [text], 'geaendert': [text]} for two element dict lists."""
    zalt, zneu = {}, {}
    for e in alt:
        zalt.setdefault(_kanon(e), []).append(e)
    for e in neu:
        zneu.setdefault(_kanon(e), []).append(e)
    rest_alt, rest_neu = [], []
    for k in set(zalt) | set(zneu):
        a, n = zalt.get(k, []), zneu.get(k, [])
        m = min(len(a), len(n))
        rest_alt += a[m:]
        rest_neu += n[m:]
    # a device with a designation that is in both lists but differs is "changed", not removed + added
    frei_alt = {}
    for e in rest_alt:
        k = _schluessel(e)
        if k is not None:
            frei_alt.setdefault(k[:3], []).append(e)
    gepaart, geaendert, hinzu = set(), [], []
    for e in rest_neu:
        k = _schluessel(e)
        kandidaten = frei_alt.get(k[:3]) if k is not None else None
        if kandidaten:
            gepaart.add(id(kandidaten.pop(0)))
            geaendert.append(_beschreibung(e))
        else:
            hinzu.append(e)
    weg = [e for e in rest_alt if id(e) not in gepaart]
    return {"hinzu": sorted(_beschreibung(e) for e in hinzu),
            "weg": sorted(_beschreibung(e) for e in weg),
            "geaendert": sorted(geaendert)}


def _quelle_dateien(projekt, sid):
    """(folder holding the sheet files, {datei: name}) of a snapshot id or of the current project (sid None)."""
    if sid is None:
        return projekt.ordner, {b.datei: b.name for b in projekt.blaetter}
    info = _info(projekt.ordner, sid)
    return os.path.join(ordner_von(projekt.ordner), sid), {b["datei"]: b["name"] for b in info.get("blaetter", [])}


def vergleichen(projekt, sid_alt, sid_neu=None):
    """Compares snapshot `sid_alt` with snapshot `sid_neu` (None = the project's files now).
    Returns [{'blatt', 'art', 'hinzu', 'weg', 'geaendert'}]: art is 'neu' (sheet only in the newer state),
    'entfernt' (only in the older) or 'geaendert'; sheets without a difference are left out."""
    ord_a, bl_a = _quelle_dateien(projekt, sid_alt)
    ord_n, bl_n = _quelle_dateien(projekt, sid_neu)
    out = []
    for d in list(bl_n):
        if d not in bl_a:
            out.append({"blatt": bl_n[d], "art": "neu", "hinzu": [], "weg": [], "geaendert": []})
    for d in bl_a:
        if d not in bl_n:
            out.append({"blatt": bl_a[d], "art": "entfernt", "hinzu": [], "weg": [], "geaendert": []})
    for d in bl_a:
        if d in bl_n:
            ea = _blatt_elemente(os.path.join(ord_a, d))
            en = _blatt_elemente(os.path.join(ord_n, d))
            if ea is None or en is None:
                continue
            diff = elemente_vergleichen(ea, en)
            if diff["hinzu"] or diff["weg"] or diff["geaendert"]:
                out.append(dict(diff, blatt=bl_n[d], art="geaendert"))
    return out


def bericht_text(unterschiede):
    """A plain-text summary of vergleichen()."""
    if not unterschiede:
        return "-"
    zeilen = []
    for u in unterschiede:
        if u["art"] == "neu":
            zeilen.append("+ %s (new sheet)" % u["blatt"])
        elif u["art"] == "entfernt":
            zeilen.append("- %s (sheet removed)" % u["blatt"])
        else:
            zeilen.append("~ %s: %d added, %d removed, %d changed" % (
                u["blatt"], len(u["hinzu"]), len(u["weg"]), len(u["geaendert"])))
    return "\n".join(zeilen)
