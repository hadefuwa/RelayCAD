# -*- coding: utf-8 -*-
"""
relaycad/electrical/kennzeichen.py - structured device designations like =A1+CAB1-K1 (NO Tkinter).

Three parts, kept apart in the data:
    funktion  "A1"    (=)  what the object does
    ort       "CAB1"  (+)  where it is mounted
    kz        "-K1"        the short device tag, the field IND (CAB for a cable) as before

The sheet gives the default function (Blatt.funktion) and location (Blatt.einbauort); a device can
override either one with KZ_FKT / KZ_ORT in its values. The composed text is never written into IND,
so a project without these fields behaves exactly as before.
"""
import re

FUNKTION = "KZ_FKT"
ORT = "KZ_ORT"
SCHLUESSEL = (FUNKTION, ORT)


def rein(teil):
    """A function or location as stored: without blanks and without a typed '=' or '+'."""
    return str(teil or "").strip().lstrip("=+").strip()


def zusammen(funktion, ort, kz):
    """-> "=A1+CAB1-K1"; without function and location the tag stays exactly as it is."""
    funktion, ort, kz = rein(funktion), rein(ort), str(kz or "").strip()
    vorne = ("=" + funktion if funktion else "") + ("+" + ort if ort else "")
    if not vorne or not kz:
        return vorne + kz
    return vorne + (kz if kz.startswith("-") else "-" + kz)


def zerlege(text):
    """"=A1+CAB1-K1" -> ("A1", "CAB1", "-K1"). A text without '=' or '+' in front is a tag.
    The tag starts at the last '-', so a location such as "UV-1" stays whole."""
    text = str(text or "").strip()
    if not text.startswith(("=", "+")):
        return "", "", text
    m = re.match(r"^(?:=([^+]*?))?(?:\+(.*?))?(-[^-]*)?$", text) if "+" in text else \
        re.match(r"^=(.*?)()(-[^-]*)?$", text)
    funktion, ort, kz = (g or "" for g in m.groups())
    return rein(funktion), rein(ort), kz


def _natuerlich(s):
    return [(0, int(t), "") if t.isdigit() else (1, 0, t.lower()) for t in re.split(r"(\d+)", s) if t]


def sortierschluessel(funktion, ort, kz):
    """Natural order: by function, then location, then tag (K2 before K10)."""
    return (_natuerlich(rein(funktion)), _natuerlich(rein(ort)),
            _natuerlich(str(kz or "").strip().lstrip("-")))


def gleich(a, b):
    """True if two (funktion, ort, kz) mean the same device; a leading '-' does not matter."""
    return sortierschluessel(*a) == sortierschluessel(*b)


def setze(werte, neu):
    """Puts the override fields of `neu` into a value dict; an empty field is removed."""
    for k in SCHLUESSEL:
        if k in (neu or {}):
            wert = rein(neu[k])
            if wert:
                werte[k] = wert
            else:
                werte.pop(k, None)


def struktur(werte, blatt=("", "")):
    """(funktion, ort) of one object: its own fields, else those of the sheet."""
    blatt = blatt or ("", "")
    return (rein(werte.get(FUNKTION)) or rein(blatt[0]), rein(werte.get(ORT)) or rein(blatt[1]))


def kennung(werte, blatt=("", ""), feld="IND"):
    """What tells one device from another: the tag, with function and location in front where
    set. "" without a tag. Without any structure fields this is the tag exactly as typed."""
    kz = str(werte.get(feld, "") or "").strip()
    return zusammen(*struktur(werte, blatt), kz) if kz else ""


def teile(element, blatt_funktion="", blatt_ort=""):
    """(funktion, ort, kz) of a device, cable or terminal on a sheet with these defaults."""
    werte = getattr(element, "werte", None)
    if not isinstance(werte, dict):
        werte = getattr(element, "attribute", None) or {}
    kz = str(werte.get("IND") or werte.get("CAB") or "").strip()
    return (rein(werte.get(FUNKTION)) or rein(blatt_funktion),
            rein(werte.get(ORT)) or rein(blatt_ort), kz)
