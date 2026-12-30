# -*- coding: utf-8 -*-
"""
relaycad/electrical/io_liste.py - I/O list import to PLC drawings (B2 of docs/FEATURE_PLAN.md; NO Tkinter).

An I/O list (CSV or Excel .xlsx) has one row per channel: address, symbol (the short name in the program),
comment, and optionally station, module and slot. Two jobs:

* aktualisieren(elemente, zeilen): the PLC modules already on a sheet get the symbol and comment of the list
  (attributes VPn_SYM / VPn_KOM, which the PLC list report reads). Only changed channels are touched, so
  editing the list and importing again moves nothing else.
* module_planen(zeilen) + referenzen_bauen(...): modules for the channels that no module carries yet.
"""
import csv
import io
import re
import zipfile
import xml.etree.ElementTree as ET

from relaycad.electrical import kennzeichen as KZ
from relaycad.reports import daten_sps as SPS

ADRESSE = re.compile(r"^%?([A-Za-z]+?)(?:[ ]*)(\d+)(?:\.(\d+))?$")
ART_VORSILBE = {"I": "DI", "E": "DI", "Q": "DO", "A": "DO", "IW": "AI", "EW": "AI", "PIW": "AI", "PEW": "AI",
                "QW": "AO", "AI": "AI", "AO": "AO", "AW": "AO", "PQW": "AO", "PAW": "AO"}
SPALTEN = {"adresse": ("adresse", "address", "addr", "dirección", "direccion", "adr"),
           "symbol": ("symbol", "name", "tag", "símbolo", "simbolo", "nom"),
           "kommentar": ("kommentar", "comment", "beschreibung", "description", "comentario", "commentaire"),
           "station": ("station", "controller", "sps", "plc", "cpu"),
           "baugruppe": ("baugruppe", "modul", "module", "módulo"),
           "platz": ("platz", "slot", "rack", "ranura", "emplacement")}
# module blocks of the library: art -> [(capacity, file name without extension)], largest first
BAUGRUPPEN = {"DI": [(16, "PLC DI 16"), (8, "PLC DI 8")], "DO": [(16, "PLC DO 16"), (8, "PLC DO 8")],
              "AI": [(4, "PLC AI4")], "AO": [(4, "PLC AO 4")]}


class IoFehler(Exception):
    pass


def adresse_zerlegen(text):
    """'%I0.3' -> ('DI', 0, 3); 'IW64' -> ('AI', 64, None); unknown form -> None."""
    m = ADRESSE.match(str(text or "").strip())
    if not m:
        return None
    vor = m.group(1).upper()
    art = ART_VORSILBE.get(vor)
    if art is None:
        return None
    byte, bit = int(m.group(2)), m.group(3)
    if art in ("DI", "DO") and bit is None:
        return None
    return art, byte, (int(bit) if bit is not None else None)


def adresse_normal(text):
    """Address without '%' and blanks, upper case: '%i 0.3' -> 'I0.3'."""
    return re.sub(r"\s+", "", str(text or "")).lstrip("%").upper()


def art_von(text):
    z = adresse_zerlegen(text)
    return z[0] if z else ""


# ---- reading --------------------------------------------------------------------------------------------------
def _xlsx_zeilen(daten):
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    z = zipfile.ZipFile(io.BytesIO(daten))
    gemeinsam = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
            gemeinsam.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
    blatt = sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet"))
    if not blatt:
        raise IoFehler("no worksheet in the file")
    zeilen = []
    for row in ET.fromstring(z.read(blatt[0])).iter("{%s}row" % ns["m"]):
        zelle = {}
        for c in row.findall("m:c", ns):
            ref = re.match(r"([A-Z]+)", c.get("r", ""))
            if not ref:
                continue
            sp = 0
            for ch in ref.group(1):
                sp = sp * 26 + ord(ch) - 64
            v = c.find("m:v", ns)
            if c.get("t") == "s" and v is not None:
                wert = gemeinsam[int(v.text)]
            elif c.get("t") == "inlineStr":
                wert = "".join(t.text or "" for t in c.iter("{%s}t" % ns["m"]))
            else:
                wert = v.text if v is not None and v.text is not None else ""
            zelle[sp - 1] = wert
        if zelle:
            zeilen.append([zelle.get(i, "") for i in range(max(zelle) + 1)])
    return zeilen


def _tabelle(inhalt, name=""):
    if isinstance(inhalt, bytes) and (name.lower().endswith(".xlsx") or inhalt[:2] == b"PK"):
        try:
            return _xlsx_zeilen(inhalt)
        except (zipfile.BadZipFile, ET.ParseError, KeyError, ValueError) as e:
            raise IoFehler("not a readable Excel file (%s)" % e)
    text = inhalt.decode("utf-8-sig", errors="replace") if isinstance(inhalt, bytes) else str(inhalt).lstrip("﻿")
    if not text.strip():
        return []
    probe = text.splitlines()[0]
    delim = max(";,\t", key=probe.count)
    return list(csv.reader(io.StringIO(text), delimiter=delim))


def lesen(inhalt, name=""):
    """CSV text / bytes or .xlsx bytes -> list of rows {adresse, symbol, kommentar, station, baugruppe, platz}.
    A header row is recognised by its column names; without one the columns are address, symbol, comment.
    Rows without a valid address are skipped; a repeated address keeps its LAST row. Raises IoFehler for
    an unreadable file."""
    zeilen = [[str(c).strip() for c in z] for z in _tabelle(inhalt, name)]
    zeilen = [z for z in zeilen if any(z)]
    if not zeilen:
        return []
    kopf = [c.lower() for c in zeilen[0]]
    zuord = {}
    for feld, namen in SPALTEN.items():
        for i, c in enumerate(kopf):
            if c in namen and i not in zuord.values():
                zuord[feld] = i
                break
    if "adresse" in zuord:
        daten = zeilen[1:]
    else:
        zuord = {"adresse": 0, "symbol": 1, "kommentar": 2}
        daten = zeilen
    aus = {}
    for z in daten:
        r = {f: (z[i] if i < len(z) else "") for f, i in zuord.items()}
        r.setdefault("symbol", ""); r.setdefault("kommentar", "")
        for f in ("station", "baugruppe", "platz"):
            r.setdefault(f, "")
        r["adresse"] = adresse_normal(r["adresse"])
        if adresse_zerlegen(r["adresse"]) is None:
            continue
        r["art"] = art_von(r["adresse"])
        modul = r["baugruppe"].lstrip("'")           # our CSV lists guard cells starting with = + -
        if modul.startswith(("=", "+", "-")):
            r["baugruppe"] = modul
        aus[r["adresse"]] = r
    return list(aus.values())


# ---- update of placed modules ---------------------------------------------------------------------------------
def aktualisieren(elemente, zeilen):
    """Writes symbol and comment of the list rows into the channels of the PLC modules in `elemente`
    (matching by address and kind). Returns {"geaendert": [(module, address)], "gleich": n, "ohne_modul": [rows]}.
    A channel whose list row has an empty symbol/comment keeps what it has (an empty cell is no deletion)."""
    nach = {z["adresse"]: z for z in zeilen}
    geaendert, gleich, gefunden = [], 0, set()
    for b in elemente:
        art = SPS.sps_art(b) if hasattr(b, "attribute") else ""
        if art not in SPS.ARTEN:
            continue
        a = b.attribute
        ind = str(a.get("IND", "")).strip()
        for p in SPS.kanaele(b):
            adr = adresse_normal(a.get(p.tag, p.wert))
            z = nach.get(adr)
            if z is None or z["art"] != art:
                continue
            gefunden.add(adr)
            aend = False
            for feld, tag in (("symbol", p.tag + "_SYM"), ("kommentar", p.tag + "_KOM")):
                if z[feld] and a.get(tag, "") != z[feld]:
                    a[tag] = z[feld]
                    aend = True
            if aend:
                geaendert.append((ind, adr))
            else:
                gleich += 1
    return {"geaendert": geaendert, "gleich": gleich,
            "ohne_modul": [z for adr, z in nach.items() if adr not in gefunden]}


# ---- planning new modules -------------------------------------------------------------------------------------
def _sortschluessel(z):
    art, byte, bit = adresse_zerlegen(z["adresse"])
    return byte, bit or 0


def _weiter(adr, schritt_analog=2):
    """The address after `adr` (digital: next bit, byte after bit 7; analog: +2)."""
    art, byte, bit = adresse_zerlegen(adr)
    vor = re.match(r"%?([A-Za-z]+)", adr).group(1).upper()
    if bit is None:
        return "%s%d" % (vor, byte + schritt_analog)
    return "%s%d.%d" % (vor, byte + (bit + 1) // 8, (bit + 1) % 8)


def _baugruppe_waehlen(art, n):
    """(capacity, block name) of the smallest module that holds n channels, else the largest."""
    liste = BAUGRUPPEN[art]
    for kap, name in reversed(liste):
        if n <= kap:
            return kap, name
    return liste[0]


def module_planen(zeilen, praefix="A", start=1):
    """Groups rows into modules. -> [{"art", "block", "ind", "station", "platz", "kanaele": [address, ...]
    (capacity long; spare channels continue the numbering), "zeilen": [rows]}]. Rows with a module name stay
    together in that module; the rest are sorted by address and cut into modules of the largest size."""
    plan, n = [], start
    for art in ("DI", "DO", "AI", "AO"):
        mine = [z for z in zeilen if z["art"] == art]
        benannt, frei = {}, []
        for z in mine:
            (benannt.setdefault((z["station"], z["baugruppe"]), []) if z["baugruppe"] else frei).append(z)
        gruppen = [sorted(g, key=_sortschluessel) for _k, g in sorted(benannt.items())]
        frei.sort(key=_sortschluessel)
        grosse = BAUGRUPPEN[art][0][0]
        while frei:
            gruppen.append(frei[:grosse])
            frei = frei[grosse:]
        for g in gruppen:
            kap, block = _baugruppe_waehlen(art, len(g))
            if len(g) > kap:                       # a named module larger than the largest block: split
                teile = [g[i:i + kap] for i in range(0, len(g), kap)]
            else:
                teile = [g]
            for t in teile:
                kap2, block2 = _baugruppe_waehlen(art, len(t))
                kan = [z["adresse"] for z in t]
                while len(kan) < kap2:
                    kan.append(_weiter(kan[-1]))
                funktion, ort, ind = KZ.zerlege(t[0]["baugruppe"])
                ind = ind or "%s%d" % (praefix, n)
                if not t[0]["baugruppe"]:
                    n += 1
                plan.append({"art": art, "block": block2, "ind": ind, "station": t[0]["station"],
                             "platz": t[0]["platz"], "kanaele": kan, "zeilen": t,
                             KZ.FUNKTION: funktion, KZ.ORT: ort})
    return plan


def referenz_attribute(modul, block_referenz_pins):
    """Attribute dict for a module block: SPS, IND, STATION, PLATZ, the channel addresses on the channel pins and
    VPn_SYM / VPn_KOM from the rows. `block_referenz_pins` = the channel pin tags of the block in order."""
    a = {"SPS": modul["art"], "IND": modul["ind"]}
    KZ.setze(a, modul)
    if modul["station"]:
        a["STATION"] = modul["station"]
    if modul["platz"]:
        a["PLATZ"] = modul["platz"]
    nach = {z["adresse"]: z for z in modul["zeilen"]}
    for tag, adr in zip(block_referenz_pins, modul["kanaele"]):
        a[tag] = adr
        z = nach.get(adr)
        if z:
            if z["symbol"]:
                a[tag + "_SYM"] = z["symbol"]
            if z["kommentar"]:
                a[tag + "_KOM"] = z["kommentar"]
    return a


def kanal_pins(definition_elemente, art):
    """Tags of the channel pins of a module block, in order: the pins whose default text is an address of the
    module's kind (the supply and ground pins 'L+', 'M' are no channels)."""
    from relaycad.model.core import Verbindungspunkt
    pins = [e for e in definition_elemente if isinstance(e, Verbindungspunkt)]
    kanaele = [p for p in pins if adresse_zerlegen(p.wert) and adresse_zerlegen(p.wert)[0] == art]
    return [p.tag for p in kanaele]


def referenzen_bauen(plan, lade_block, x0=0.0, y0=0.0, abstand=10.0):
    """Block references for the planned modules, side by side. lade_block(name) -> block definition (with
    .elemente, .name) or None. Returns (references, errors)."""
    from relaycad.model.core import BlockReferenz
    refs, fehler, x = [], [], x0
    for m in plan:
        d = lade_block(m["block"])
        if d is None:
            fehler.append("block %r not found" % m["block"])
            continue
        tags = kanal_pins(d.elemente, m["art"])
        if len(tags) < len(m["kanaele"]):
            m = dict(m, kanaele=m["kanaele"][:len(tags)])
        ref = BlockReferenz(x, y0, d.name, d.elemente, varianten=d.varianten)
        ref.attribute.update(referenz_attribute(m, tags))
        refs.append(ref)
        try:
            x1 = ref.bbox()[2]
            x = x1 + abstand
        except Exception:
            x += 60.0 + abstand
    return refs, fehler
