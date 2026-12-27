# -*- coding: utf-8 -*-
"""
relaycad/electrical/klemmenleiste.py - terminal strip templates and reserve terminals (B6 of docs/FEATURE_PLAN.md;
NO Tkinter).

A template is a named list of terminal entries. An entry is a number/name ("PE", "L1", "1") with an optional
type ("L1;SAK 4") and "res" as the type for a reserve terminal. leiste_erzeugen() builds the terminals side by side
as a terminal strip (the first carries the strip name, the others inherit it, as leisten_ermitteln expects).
Own templates are stored in the project (Projekt.daten["klemmenvorlagen"]).
"""
from relaycad.model.core import Klemme

RESERVE = "RES"                      # TYP of a reserve terminal
VORLAGEN = {                         # built-in templates
    "power": ["PE", "L1", "L2", "L3", "N"],
    "power 1-phase": ["PE", "L", "N"],
    "24 V DC": ["+24V", "+24V", "0V", "0V", "PE"],
    "motor feeder": ["U", "V", "W", "PE"],
    "sensor 3-wire": ["+24V", "0V", "S"],
    "numbered 10": [str(i) for i in range(1, 11)],
}
SCHLUESSEL = "klemmenvorlagen"


def eintrag(text):
    """'L1;SAK 4' -> ('L1', 'SAK 4'); 'res' -> ('', 'RES'); 'L1;res' -> ('L1', 'RES')."""
    teile = [t.strip() for t in str(text).split(";")]
    num = teile[0]
    typ = teile[1] if len(teile) > 1 else ""
    if num.lower() in ("res", "reserve", "spare") and not typ:
        return "", RESERVE
    if typ.lower() in ("res", "reserve", "spare"):
        typ = RESERVE
    return num, typ


def ist_reserve(klemme):
    return str(klemme.werte.get("TYP", "")).strip().upper() == RESERVE


def vorlagen(projekt_daten=None):
    """All templates: the built-in ones and the project's own ({name: [entries]}); own ones override."""
    alle = {k: list(v) for k, v in VORLAGEN.items()}
    for k, v in ((projekt_daten or {}).get(SCHLUESSEL) or {}).items():
        if isinstance(v, list) and v:
            alle[str(k)] = [str(e) for e in v]
    return alle


def vorlage_speichern(projekt_daten, name, eintraege):
    name = str(name).strip()
    eintraege = [str(e).strip() for e in eintraege if str(e).strip()]
    if not name or not eintraege:
        raise ValueError("a template needs a name and at least one terminal")
    projekt_daten.setdefault(SCHLUESSEL, {})[name] = eintraege


def vorlage_aus_leiste(klemmen):
    """Template entries of existing terminals (a row of one strip), left to right."""
    out = []
    for k in sorted(klemmen, key=lambda c: c.x):
        num = str(k.werte.get("NUM", "")).strip()
        typ = str(k.werte.get("TYP", "")).strip()
        out.append(num + (";" + typ if typ else ""))
    return out


def leiste_erzeugen(eintraege, ind, x, y, abstand=5.0, darstellung="kasten", reserve_dazu=0, nummer_ab=None):
    """Terminals for a strip. eintraege: list of entries (see eintrag()); ind: strip name (-X1) for the first
    terminal; reserve_dazu: that many reserve terminals appended; nummer_ab: if given, entries without a number
    are numbered from there (terminal numbers of a reserve are filled too, so the strip stays continuous)."""
    folge = list(eintraege) + [RESERVE] * int(reserve_dazu)
    zaehler = nummer_ab
    klemmen = []
    for i, roh in enumerate(folge):
        num, typ = eintrag(roh)
        if not num and zaehler is not None:
            num = str(zaehler)
        if zaehler is not None and num.isdigit():
            zaehler = int(num) + 1
        werte = {"NUM": num, "TYP": typ}
        if i == 0 and ind:
            werte["IND"] = ind
        klemmen.append(Klemme(x + i * abstand, y, werte, darstellung=darstellung))
    return klemmen


def reserve_zaehlen(klemmen):
    """(reserve, total) of a list of terminals."""
    kl = [k for k in klemmen if isinstance(k, Klemme)]
    return sum(1 for k in kl if ist_reserve(k)), len(kl)


def reserve_belegt(zeilen):
    """Rows of a terminal plan (reports.daten.klemmenplan) that are reserve terminals but have a connection on
    either side: [(leiste, num)]."""
    out = []
    for z in zeilen:
        if str(z.get("typ", "")).strip().upper() == RESERVE and (z.get("oben") or z.get("unten")):
            out.append((z.get("leiste", ""), z.get("num", "")))
    return out


def ebenen_setzen(klemmen, ebenen, abstand=10.0):
    """Stack terminals into levels (multi-level terminals). `klemmen` are the terminals of one position in the
    strip, bottom level first; they keep the strip and number of the first one, get levels 1..n (at most
    ebenen, capped at Klemme.EBENEN_MAX) and sit on top of each other `abstand` mm apart from the first one's
    position. Terminals beyond `ebenen` stay as they are. -> number of terminals changed."""
    n = 0
    erste = klemmen[0] if klemmen else None
    if erste is None:
        return 0
    num = erste.werte.get("NUM", "")
    ind = erste.werte.get("IND", "")
    for i, k in enumerate(klemmen[:max(1, min(int(ebenen), Klemme.EBENEN_MAX))]):
        k.ebene = i + 1
        k.x, k.y = erste.x, erste.y + i * abstand
        if i:
            k.werte["NUM"], k.werte["IND"] = num, ind
        n += 1
    return n


def ebene_text(num, ebene):
    """Text of a terminal number for the lists: '3' on level 1, '3 (E2)' on level 2 ..."""
    num = str(num or "")
    return num if ebene <= 1 else ("%s (E%d)" % (num, ebene)).strip()


# ------------------------------------------------------------------
# Accessories of a terminal strip: end stops, end plates, partitions
# ------------------------------------------------------------------
ZUBEHOER = "klemmenzubehoer"        # project setting: count the accessories in the parts list
_NETZ = ("L", "L1", "L2", "L3", "N", "U", "V", "W")
_STEUER = ("24V", "+24V", "0V", "M", "24VDC", "+24VDC")


def spannungsart(num):
    """'netz' or 'steuer' from the terminal's name, "" if it does not say (PE, plain numbers)."""
    n = str(num or "").strip().upper().replace(" ", "")
    return "netz" if n in _NETZ else "steuer" if n in _STEUER else ""


def zubehoer(leisten):
    """leisten: [(strip name, [(number, type)] in the order of the strip)].
    Per named strip: an end stop at both ends; an end plate closing the strip and one wherever the terminal
    type changes; a partition wherever mains terminals meet 24 V control terminals.
    -> {"halter": [strip names], "platte": [...], "trenn": [...]}, one entry per piece."""
    out = {"halter": [], "platte": [], "trenn": []}
    for name, klemmen in leisten:
        if not name or not klemmen:
            continue
        out["halter"] += [name, name]
        out["platte"].append(name)
        art = ""
        for i, (num, typ) in enumerate(klemmen):
            if i and str(typ).strip().upper() != str(klemmen[i - 1][1]).strip().upper() \
                    and RESERVE not in (str(typ).upper(), str(klemmen[i - 1][1]).upper()):
                out["platte"].append(name)
            neu = spannungsart(num)
            if neu and art and neu != art:
                out["trenn"].append(name)
            art = neu or art
    return out
