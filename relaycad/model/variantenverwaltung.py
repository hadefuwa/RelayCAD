# -*- coding: utf-8 -*-
"""
relaycad/model/variantenverwaltung.py - Block variants across the whole library: list, rename, delete,
copy to other blocks, export and import. Contains NO Tkinter.

Works on the JSON of the block files, so nothing in a file is lost by a round trip. A variant is
addressed as (path, variant name). Every operation that writes returns an `Aenderung` which can be
undone, and never replaces a variant of the same name unless it is told to.

Variant package (*.relayvariants):
    {"format": "relaycad-variants", "version": 1,
     "blocks": [{"block": name, "file": "folder/Name.relayblock",
                 "variants": [{"name": ..., "elemente": [...]}]}]}
"""
import json
import os

from relaycad.model.blocks import (FORMAT_KENNUNG, FORMAT_VERSION, blockdateien, unterordner,
                                   vorschlag_dateiname)
from relaycad.model.project import DATEITYP_BLOCK

PAKET_KENNUNG = "relaycad-variants"
PAKET_ENDUNG = ".relayvariants"
STANDARD = "A"                       # name of the only drawing of a block without variants

# what import does with a variant whose name exists with another drawing
UEBERSPRINGEN, BEIDE, ERSETZEN = "skip", "both", "replace"


class VariantenFehler(Exception):
    pass


class Eintrag:
    """One block file. `varianten`: [(name, [element dicts])], at least one."""

    def __init__(self, pfad, wurzel, ordner, block):
        self.pfad = pfad
        self.wurzel = wurzel          # root folder
        self.ordner = ordner          # folder below the root, "/" separated ("" = root)
        self.block = block            # the "block" object of the file

    @property
    def name(self):
        return str(self.block.get("name") or os.path.splitext(self.datei)[0])

    @property
    def datei(self):
        return os.path.basename(self.pfad)

    @property
    def relativ(self):
        return (self.ordner + "/" if self.ordner else "") + self.datei

    @property
    def varianten(self):
        return varianten_von(self.block)

    @property
    def namen(self):
        return [n for n, _e in self.varianten]

    @property
    def ohne_varianten(self):
        return len(self.varianten) < 2

    def elemente(self, name):
        return dict(self.varianten).get(name)


def varianten_von(block):
    vs = [(str(v.get("name", "")), v.get("elemente") or [])
          for v in block.get("varianten") or [] if isinstance(v, dict)]
    return vs or [(STANDARD, block.get("elemente") or [])]


def _setze_varianten(block, liste):
    """Same rule as BlockDefinition: a single variant is only stored if it has a name of its own."""
    block["elemente"] = liste[0][1]
    if len(liste) > 1 or liste[0][0] != STANDARD:
        block["varianten"] = [{"name": n, "elemente": e} for n, e in liste]
    else:
        block.pop("varianten", None)


def anschluesse(elemente):
    """Connection points of a drawing: {(tag, x, y)}."""
    return {(str(e.get("tag")), round(float(e.get("x", 0.0)), 3), round(float(e.get("y", 0.0)), 3))
            for e in elemente if isinstance(e, dict) and e.get("typ") == "vpunkt"}


# ------------------------------------------------------------ reading
def block_lesen(pfad):
    """The "block" object of a block file (raises VariantenFehler)."""
    try:
        with open(pfad, "r", encoding="utf-8") as f:
            daten = json.load(f)
    except (OSError, ValueError) as e:
        raise VariantenFehler(str(e))
    bd = None
    if isinstance(daten, dict):
        if daten.get("format") == FORMAT_KENNUNG:
            bd = daten.get("block")
        elif "elemente" in daten and "name" in daten:
            bd = daten
    if not isinstance(bd, dict) or not isinstance(bd.get("elemente"), list):
        raise VariantenFehler("kein_block")
    return bd


def scannen(wurzeln):
    """All block files below the folders `wurzeln`, each file once. Unreadable files are left out."""
    erg, gesehen = [], set()

    def lauf(wurzel, pfad, ordner, tiefe):
        for _n, voll in blockdateien(pfad):
            schluessel = os.path.normcase(os.path.realpath(voll))
            if schluessel in gesehen:
                continue
            gesehen.add(schluessel)
            try:
                erg.append(Eintrag(voll, wurzel, ordner, block_lesen(voll)))
            except VariantenFehler:
                pass
        if tiefe < 6:
            for u in unterordner(pfad):
                lauf(wurzel, os.path.join(pfad, u), ordner + "/" + u if ordner else u, tiefe + 1)

    for w in wurzeln:
        lauf(w, w, "", 0)
    return erg


# ------------------------------------------------------------ writing, undo
def _schreiben(pfad, inhalt):
    tmp = pfad + ".tmp"
    try:
        os.makedirs(os.path.dirname(os.path.abspath(pfad)), exist_ok=True)
        with open(tmp, "wb") as f:
            f.write(inhalt)
        os.replace(tmp, pfad)
    except OSError as e:
        raise VariantenFehler(str(e))


def _lesen_roh(pfad):
    try:
        with open(pfad, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return None
    except OSError as e:
        raise VariantenFehler(str(e))


class Aenderung:
    """What an operation did: the files it wrote (for undo), how many variants, and what it left out."""

    def __init__(self):
        self.dateien = {}             # path -> (bytes before or None, bytes after)
        self.anzahl = 0
        self.ausgelassen = []         # [(block name, variant name, reason)]
        self.fehler = []              # [(path, message)]

    @property
    def pfade(self):
        return list(self.dateien)

    def speichern(self, pfad, block, anzahl):
        daten = {"dateityp": DATEITYP_BLOCK, "format": FORMAT_KENNUNG, "version": FORMAT_VERSION,
                 "block": block}
        neu = json.dumps(daten, indent=2, ensure_ascii=False).encode("utf-8")
        try:
            alt = _lesen_roh(pfad)
            _schreiben(pfad, neu)
        except VariantenFehler as e:
            self.fehler.append((pfad, str(e)))
            return
        self.dateien[pfad] = (self.dateien.get(pfad, (alt,))[0], neu)
        self.anzahl += anzahl

    def rueckgaengig(self):
        """Puts the files back. A file that was changed since is left alone and listed in `fehler`."""
        fehler = []
        for pfad, (alt, neu) in self.dateien.items():
            try:
                if _lesen_roh(pfad) != neu:
                    fehler.append((pfad, "geaendert"))
                elif alt is None:
                    os.remove(pfad)
                else:
                    _schreiben(pfad, alt)
            except (OSError, VariantenFehler) as e:
                fehler.append((pfad, str(e)))
        self.fehler = fehler
        return fehler


def _nach_datei(auswahl):
    erg = {}
    for pfad, name in auswahl:
        erg.setdefault(pfad, []).append(name)
    return erg


def _frisch(a, pfad):
    try:
        return block_lesen(pfad)
    except VariantenFehler as e:
        a.fehler.append((pfad, str(e)))
        return None


def _blockname(block, pfad):
    return str(block.get("name") or os.path.basename(pfad))


def freier_name(name, vorhanden):
    i = 2
    while "%s (%d)" % (name, i) in vorhanden:
        i += 1
    return "%s (%d)" % (name, i)


# ------------------------------------------------------------ operations
def umbenennen(auswahl, neuer_name):
    """Gives every selected variant the name `neuer_name`. A block that would get the name twice is
    left as it is."""
    neu = str(neuer_name or "").strip()
    if not neu:
        raise VariantenFehler("name_leer")
    a = Aenderung()
    for pfad, namen in _nach_datei(auswahl).items():
        bd = _frisch(a, pfad)
        if bd is None:
            continue
        liste = varianten_von(bd)
        treffer = [i for i, (n, _e) in enumerate(liste) if n in namen and n != neu]
        if not treffer:
            continue
        if len(treffer) > 1 or neu in [n for n, _e in liste]:
            a.ausgelassen += [(_blockname(bd, pfad), liste[i][0], "vorhanden") for i in treffer]
            continue
        liste[treffer[0]] = (neu, liste[treffer[0]][1])
        _setze_varianten(bd, liste)
        a.speichern(pfad, bd, 1)
    return a


def loeschen(auswahl):
    """Deletes the selected variants. A block always keeps at least one drawing."""
    a = Aenderung()
    for pfad, namen in _nach_datei(auswahl).items():
        bd = _frisch(a, pfad)
        if bd is None:
            continue
        liste = varianten_von(bd)
        rest = [(n, e) for n, e in liste if n not in namen]
        if not rest:
            a.ausgelassen += [(_blockname(bd, pfad), n, "letzte") for n, _e in liste]
            continue
        if len(rest) == len(liste):
            continue
        _setze_varianten(bd, rest)
        a.speichern(pfad, bd, len(liste) - len(rest))
    return a


def als_standard(auswahl):
    """Moves the selected variant to the front: it is the one an inserted block shows."""
    a = Aenderung()
    for pfad, namen in _nach_datei(auswahl).items():
        bd = _frisch(a, pfad)
        if bd is None:
            continue
        liste = varianten_von(bd)
        i = next((i for i, (n, _e) in enumerate(liste) if n == namen[0]), 0)
        if i == 0:
            continue
        liste.insert(0, liste.pop(i))
        _setze_varianten(bd, liste)
        a.speichern(pfad, bd, 1)
    return a


def kopier_plan(quellen, ziele):
    """Before copying: {"neu": n, "vorhanden": n, "anschluesse": [block names whose connection points
    differ from the copied drawing]}. quellen: [(path, variant)], ziele: [path]."""
    zeichnungen = _zeichnungen(quellen)
    plan = {"neu": 0, "vorhanden": 0, "anschluesse": []}
    for pfad in ziele:
        try:
            bd = block_lesen(pfad)
        except VariantenFehler:
            continue
        liste = varianten_von(bd)
        namen = [n for n, _e in liste]
        for quelle, name, els in zeichnungen:
            if quelle == pfad:
                continue
            if name in namen:
                plan["vorhanden"] += 1
                continue
            plan["neu"] += 1
            if anschluesse(els) != anschluesse(liste[0][1]) and _blockname(bd, pfad) not in plan["anschluesse"]:
                plan["anschluesse"].append(_blockname(bd, pfad))
    return plan


def _zeichnungen(quellen):
    erg = []
    for pfad, name in quellen:
        els = dict(varianten_von(block_lesen(pfad))).get(name)
        if els:
            erg.append((pfad, name, els))
    return erg


def kopieren(quellen, ziele):
    """Adds the variants `quellen` to the block files `ziele`; a name a block has already is skipped."""
    zeichnungen = _zeichnungen(quellen)
    a = Aenderung()
    for pfad in ziele:
        bd = _frisch(a, pfad)
        if bd is None:
            continue
        liste = varianten_von(bd)
        dazu = 0
        for quelle, name, els in zeichnungen:
            if quelle == pfad:
                continue
            if name in [n for n, _e in liste]:
                a.ausgelassen.append((_blockname(bd, pfad), name, "vorhanden"))
                continue
            liste.append((name, els))
            dazu += 1
        if dazu:
            _setze_varianten(bd, liste)
            a.speichern(pfad, bd, dazu)
    return a


# ------------------------------------------------------------ export / import
def paket(eintraege, auswahl):
    """Package of the selected variants [(path, variant)]."""
    nach = _nach_datei(auswahl)
    bloecke = []
    for e in eintraege:
        namen = nach.get(e.pfad)
        if namen:
            bloecke.append({"block": e.name, "file": e.relativ,
                            "variants": [{"name": n, "elemente": els} for n, els in e.varianten if n in namen]})
    return {"format": PAKET_KENNUNG, "version": 1, "blocks": bloecke}


def exportieren(pfad, eintraege, auswahl):
    """Writes the package file. Returns the number of variants."""
    p = paket(eintraege, auswahl)
    _schreiben(pfad, json.dumps(p, indent=1, ensure_ascii=False).encode("utf-8"))
    return sum(len(b["variants"]) for b in p["blocks"])


def paket_lesen(pfad):
    """[(block name, file, [(variant, element dicts)])] of a package or of a single block file."""
    try:
        with open(pfad, "r", encoding="utf-8") as f:
            daten = json.load(f)
    except (OSError, ValueError) as e:
        raise VariantenFehler(str(e))
    if isinstance(daten, dict) and daten.get("format") == PAKET_KENNUNG:
        erg = []
        for b in daten.get("blocks") or []:
            if not isinstance(b, dict):
                continue
            vs = [(str(v.get("name") or "").strip(), v.get("elemente"))
                  for v in b.get("variants") or [] if isinstance(v, dict)]
            vs = [(n, e) for n, e in vs if n and isinstance(e, list) and e
                  and all(isinstance(d, dict) for d in e)]
            name = str(b.get("block") or "").strip()
            if name and vs:
                erg.append((name, str(b.get("file") or ""), vs))
    else:
        bd = block_lesen(pfad)
        erg = [(_blockname(bd, pfad), os.path.basename(pfad), varianten_von(bd))]
    if not erg:
        raise VariantenFehler("leer")
    return erg


def _ziel(eintraege, name, datei):
    """The library block a package block belongs to: same relative path, else same name."""
    for e in eintraege:
        if e.relativ == datei and e.name == name:
            return e
    gleich = [e for e in eintraege if e.name == name]
    basis = datei.replace("\\", "/").split("/")[-1]
    return next((e for e in gleich if e.datei == basis), gleich[0] if gleich else None)


class ImportPlan:
    """What importing would do. neu / gleich / konflikt: [(entry, variant, elements)];
    unbekannt: [(block name, [(variant, elements)])] - blocks the library does not have."""

    def __init__(self):
        self.neu, self.gleich, self.konflikt, self.unbekannt = [], [], [], []


def import_plan(inhalt, eintraege):
    plan = ImportPlan()
    for name, datei, varianten in inhalt:
        e = _ziel(eintraege, name, datei)
        if e is None:
            plan.unbekannt.append((name, varianten))
            continue
        da = dict(e.varianten)
        for vn, els in varianten:
            if vn not in da:
                plan.neu.append((e, vn, els))
            elif da[vn] == els:
                plan.gleich.append((e, vn, els))
            else:
                plan.konflikt.append((e, vn, els))
    return plan


def importieren(plan, konflikte=UEBERSPRINGEN, neuer_ordner=None):
    """Carries out a plan. `konflikte`: what to do with a name that exists with another drawing.
    `neuer_ordner`: where blocks the library does not have are created (None: not at all). An
    existing file is never overwritten by a new block."""
    a = Aenderung()
    je_datei = {}
    for art, teil in (("neu", plan.neu), ("konflikt", plan.konflikt)):
        for e, vn, els in teil:
            je_datei.setdefault(e.pfad, []).append((art, vn, els))
    for pfad, teile in je_datei.items():
        bd = _frisch(a, pfad)
        if bd is None:
            continue
        liste = varianten_von(bd)
        dazu = 0
        for art, vn, els in teile:
            namen = [n for n, _e in liste]
            if vn not in namen:
                liste.append((vn, els))
            elif konflikte == ERSETZEN:
                liste[namen.index(vn)] = (vn, els)
            elif konflikte == BEIDE:
                liste.append((freier_name(vn, namen), els))
            else:
                a.ausgelassen.append((_blockname(bd, pfad), vn, "vorhanden"))
                continue
            dazu += 1
        if dazu:
            _setze_varianten(bd, liste)
            a.speichern(pfad, bd, dazu)
    for name, varianten in plan.unbekannt:
        if not neuer_ordner:
            a.ausgelassen += [(name, vn, "unbekannt") for vn, _e in varianten]
            continue
        # the file name comes from the block name, never from a path inside the package
        pfad = os.path.join(neuer_ordner, vorschlag_dateiname(name))
        stamm, endung = os.path.splitext(pfad)
        i = 2
        while os.path.exists(pfad):
            pfad = "%s (%d)%s" % (stamm, i, endung)
            i += 1
        bd = {"name": name, "basispunkt": [0.0, 0.0]}
        liste = []
        for vn, els in varianten:
            namen = [n for n, _e in liste]
            liste.append((freier_name(vn, namen) if vn in namen else vn, els))
        _setze_varianten(bd, liste)
        a.speichern(pfad, bd, len(liste))
    return a


# ------------------------------------------------------------ filter
def filtern(eintraege, wurzel=None, suche="", nur_ohne=False, anzeige=None):
    """The entries to show: below `wurzel` (None = all), containing every word of `suche` in block,
    folder or variant names, and - with `nur_ohne` - only blocks without variants. `anzeige`: entry ->
    further searchable text (names as the interface shows them)."""
    worte = str(suche or "").lower().split()
    erg = []
    for e in eintraege:
        if (wurzel is not None and e.wurzel != wurzel) or (nur_ohne and not e.ohne_varianten):
            continue
        text = " ".join([e.name, e.relativ, *e.namen, anzeige(e) if anzeige else ""]).lower()
        if all(w in text for w in worte):
            erg.append(e)
    return erg
