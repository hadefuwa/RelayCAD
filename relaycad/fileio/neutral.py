# -*- coding: utf-8 -*-
"""
relaycad/fileio/neutral.py - neutral XML netlist of a project (F2 of docs/FEATURE_PLAN.md; NO Tkinter).

A plain, documented XML that other tools can read and write: the devices with their pins, the terminal strips, and the nets
(which pins are joined). It is a data exchange for devices, pins, nets and terminals, not a drawing format.

    <relaycad-netlist version="1" project="...">
      <devices>  <device name="K1" class="coil" type="LC1D09" manufacturer="ACME" sheet="2"> <pin name="A1"/> ... </device> </devices>
      <terminals> <strip name="X1"> <terminal number="1" type="SAK 4"/> ... </strip> </terminals>
      <nets> <net name="L1" sheet="1"> <pin ref="Q1:1"/> ... </net> </nets>
    </relaycad-netlist>

exportieren() writes it from sheets ([(index, name, elements)]), lesen() reads it back into a dict, vergleichen() lists what
differs between two netlists (devices, terminals, nets joined by their pins), so a project can be checked against a file that
another tool wrote.
"""
import xml.etree.ElementTree as ET

from relaycad.electrical import funktionsklasse as F
from relaycad.electrical import kennzeichen as KZ
from relaycad.electrical import potentiale
from relaycad.electrical.logic import verbindungspunkte
from relaycad.model.core import BlockReferenz, Klemme, ist_einpolig
from relaycad.reports.netz import leisten_ermitteln

VERSION = "1"


class NeutralFehler(Exception):
    pass


def _ind(el):
    return str(el.attribute.get("IND", "")).strip().lstrip("-")


def exportieren(blaetter, projektname="", klassen=None, einbauorte=None, funktionen=None):
    """The netlist as XML text (utf-8 declaration included)."""
    from relaycad_skin import drahtnummern
    klassen = F.bibliothek_klassen() if klassen is None else klassen
    namen = KZ.Namen(blaetter, einbauorte, funktionen)
    wurzel = ET.Element("relaycad-netlist", version=VERSION, project=str(projektname))
    geraete = ET.SubElement(wurzel, "devices")
    leisten_el = ET.SubElement(wurzel, "terminals")
    netze_el = ET.SubElement(wurzel, "nets")
    dev = {}
    strips = {}
    for b in blaetter:
        sheet = str(b[0] + 1)
        elemente = b[2]
        leisten = leisten_ermitteln([e for e in elemente if isinstance(e, Klemme) and not ist_einpolig(e)])
        for el in elemente:
            if ist_einpolig(el):
                continue
            if isinstance(el, BlockReferenz):
                name = _ind(el)
                if not name:
                    continue
                name = namen.name(name, namen.struktur(el.attribute, b[0]))
                d = dev.setdefault(name, {"class": "", "type": "", "manufacturer": "", "sheet": sheet, "pins": []})
                if el.geraet_maske() is not None and el.geraet_maske().rolle == "haupt":
                    d["class"] = F.klasse_von_referenz(el, klassen)
                    d["sheet"] = sheet
                typ = str(el.attribute.get("TYP", "")).strip()
                man = str(el.attribute.get("MAN", "")).strip()
                if typ and typ != "TYP":
                    d["type"] = typ
                if man and man != "MAN":
                    d["manufacturer"] = man
                for vp in verbindungspunkte([el]):
                    pin = str(vp.wert).strip()
                    if pin and pin not in d["pins"]:
                        d["pins"].append(pin)
            elif isinstance(el, Klemme):
                leiste = (leisten.get(id(el), "") or el.werte.get("IND", "").strip()).lstrip("-")
                num = el.werte.get("NUM", "").strip()
                if leiste:
                    leiste = namen.name(leiste, namen.struktur(el.werte, b[0]))
                if leiste or num:
                    strips.setdefault(leiste, []).append((num, el.werte.get("TYP", "").strip()))
    for name in sorted(dev, key=_nat):
        d = dev[name]
        e = ET.SubElement(geraete, "device", name=name, **{"class": d["class"], "type": d["type"],
                                                           "manufacturer": d["manufacturer"], "sheet": d["sheet"]})
        for pin in sorted(d["pins"], key=_nat):
            ET.SubElement(e, "pin", name=pin)
    for name in sorted(strips, key=_nat):
        s = ET.SubElement(leisten_el, "strip", name=name)
        for num, typ in sorted(strips[name], key=lambda t: _nat(t[0])):
            ET.SubElement(s, "terminal", number=num, type=typ)
    for b in blaetter:
        sheet = str(b[0] + 1)
        voll = lambda a, idx=b[0]: namen.name(str(a.get("IND", "")).strip(), namen.struktur(a, idx))
        for k, n in enumerate(drahtnummern.netze(b[2], voll)):
            pins = [p for p in n["pins_voll"] if p.split(":", 1)[0].strip()]
            pot = next((potentiale.potential(t) for t in n["pfeile"] if potentiale.potential(t)), "")
            if len(pins) + (1 if pot else 0) < 2:
                continue
            ne = ET.SubElement(netze_el, "net", name=pot or "S%s.N%d" % (sheet, k + 1), sheet=sheet)
            for p in pins:
                ET.SubElement(ne, "pin", ref=p.lstrip("-"))
    ET.indent(wurzel)
    return '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(wurzel, encoding="unicode") + "\n"


def lesen(text):
    """XML text/bytes -> {"project", "devices": {name: {class, type, manufacturer, sheet, pins: [..]}},
    "terminals": {strip: [(number, type)]}, "nets": [{"name", "sheet", "pins": [ref, ...]}]}. Raises NeutralFehler."""
    try:
        w = ET.fromstring(text if isinstance(text, bytes) else text.encode("utf-8"))
    except ET.ParseError as e:
        raise NeutralFehler("not valid XML (%s)" % e)
    if w.tag != "relaycad-netlist":
        raise NeutralFehler("not a RelayCAD netlist (root element %r)" % w.tag)
    out = {"project": w.get("project", ""), "devices": {}, "terminals": {}, "nets": []}
    for d in w.findall("./devices/device"):
        out["devices"][d.get("name", "")] = {"class": d.get("class", ""), "type": d.get("type", ""),
                                             "manufacturer": d.get("manufacturer", ""), "sheet": d.get("sheet", ""),
                                             "pins": [p.get("name", "") for p in d.findall("pin")]}
    for s in w.findall("./terminals/strip"):
        out["terminals"][s.get("name", "")] = [(t.get("number", ""), t.get("type", "")) for t in s.findall("terminal")]
    for n in w.findall("./nets/net"):
        out["nets"].append({"name": n.get("name", ""), "sheet": n.get("sheet", ""),
                            "pins": [p.get("ref", "") for p in n.findall("pin")]})
    return out


def vergleichen(a, b):
    """What differs between two netlists as read by lesen(): {"geraete_nur_a", "geraete_nur_b", "pins" (device: (only a,
    only b)), "klemmen" (strip: (only a, only b)), "netze_nur_a", "netze_nur_b"} - nets compare by their set of pins."""
    ga, gb = set(a["devices"]), set(b["devices"])
    pins = {}
    for d in ga & gb:
        pa, pb = set(a["devices"][d]["pins"]), set(b["devices"][d]["pins"])
        if pa != pb:
            pins[d] = (sorted(pa - pb, key=_nat), sorted(pb - pa, key=_nat))
    klemmen = {}
    for s in set(a["terminals"]) | set(b["terminals"]):
        ta, tb = {t[0] for t in a["terminals"].get(s, [])}, {t[0] for t in b["terminals"].get(s, [])}
        if ta != tb:
            klemmen[s] = (sorted(ta - tb, key=_nat), sorted(tb - ta, key=_nat))
    na = {frozenset(n["pins"]) for n in a["nets"] if len(n["pins"]) > 1}
    nb = {frozenset(n["pins"]) for n in b["nets"] if len(n["pins"]) > 1}
    return {"geraete_nur_a": sorted(ga - gb, key=_nat), "geraete_nur_b": sorted(gb - ga, key=_nat), "pins": pins,
            "klemmen": klemmen, "netze_nur_a": sorted(sorted(n, key=_nat) for n in na - nb),
            "netze_nur_b": sorted(sorted(n, key=_nat) for n in nb - na)}


def gleich(diff):
    return not any(diff[k] for k in diff)


def _nat(s):
    import re
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(s))]


def _sx(t):
    """A string as a quoted S-expression atom."""
    return '"' + str(t).replace("\\", "\\\\").replace('"', '\\"') + '"'


def kicad_netzliste(daten):
    """The netlist (as read by lesen()) in the text netlist format of KiCad (".net", an open S-expression format), so the
    devices, pins and nets can be read by tools that import it. Terminals are written as parts with one pin."""
    z = ["(export (version \"E\")", "  (design (source %s) (tool \"RelayCAD\"))" % _sx(daten.get("project", "")), "  (components"]
    for name in sorted(daten["devices"], key=_nat):
        d = daten["devices"][name]
        z.append("    (comp (ref %s) (value %s) (fields (field (name \"Manufacturer\") %s) (field (name \"Class\") %s)))"
                 % (_sx(name), _sx(d["type"] or d["class"]), _sx(d["manufacturer"]), _sx(d["class"])))
    z.append("  )")
    z.append("  (nets")
    for k, n in enumerate(daten["nets"], 1):
        z.append("    (net (code %d) (name %s)" % (k, _sx(n["name"])))
        for ref in n["pins"]:
            r, _, pin = ref.partition(":")
            z.append("      (node (ref %s) (pin %s))" % (_sx(r.strip()), _sx(pin.strip())))
        z.append("    )")
    z.append("  )")
    z.append(")")
    return "\n".join(z) + "\n"
