# -*- coding: utf-8 -*-
"""
relaycad/electrical/mehrpolig.py - single-line to multi-line (B3 of docs/FEATURE_PLAN.md; NO Tkinter).

A single-line sheet holds the single-pole symbols of the library ("12 Single-pole": breaker, fuse, motor protection,
motor ...). multi_line_erzeugen() builds the power circuit for each feeder with the multi-pole symbols: the devices
of a feeder (connected through wires) are stacked in the order they have on the single-line sheet, keep their device
names and values (IND, TYP, MAN, PER ...), and are wired pole by pole. The single-pole symbols carry the "single-pole"
flag, so a device that appears on both sheets is counted once.
"""
import os

from relaycad.model.core import BlockReferenz, Leitung

# English file name of the single-pole symbol -> English file name of the multi-pole one
ZUORDNUNG = {
    "Circuit breaker 1p": "Circuit breaker 3-pole",
    "Fuse 1p": "Fuse 3-pole",
    "NH fuse 1p": "NH fuse 3-pole",
    "Motor protection switch 1p": "Motor protection switch 3-pole",
    "RCD 1p": "RCD 4-pole",
    "Overvoltage protection 1p": "Overvoltage protection 4-pole",
    "Motor 3 phase 1p": "Motor 3 phase",
    "Motor 1 phase 1p": "Motor 1 phase",
    "Transformer 1 phase 1p": "Transformer 1 phase",
}
ABSTAND = 10.0        # vertical gap between two devices of a feeder
SPALTE = 40.0         # horizontal distance between feeders
ATTRIBUTE = ("IND", "MAN", "TYP", "PER")


def _stamm_zu_name(symbol_dir):
    """{English file stem: (German block name, path)} of the whole library."""
    import json
    out = {}
    for wurzel, dirs, dateien in os.walk(symbol_dir):
        dirs.sort()
        for f in sorted(dateien):
            if f.endswith(".relayblock"):
                pfad = os.path.join(wurzel, f)
                try:
                    with open(pfad, encoding="utf-8") as fh:
                        name = json.load(fh)["block"]["name"]
                except (OSError, ValueError, KeyError, TypeError):
                    continue
                out.setdefault(f[:-len(".relayblock")], (name, pfad))
    return out


def tabelle(symbol_dir):
    """{German block name of a single-pole symbol: path of its multi-pole counterpart}."""
    st = _stamm_zu_name(symbol_dir)
    return {st[ein][0]: st[mehr][1] for ein, mehr in ZUORDNUNG.items() if ein in st and mehr in st}


def _einpolig_symbol(el, tab):
    return isinstance(el, BlockReferenz) and el.block_name in tab


def _pins(ref):
    from relaycad.electrical.logic import anschlusspunkte
    return [(round(a.x, 3), round(a.y, 3)) for a in anschlusspunkte([ref])]


def _verbunden(elemente, geraete):
    """Groups `geraete` (single-pole refs) into feeders: devices whose pins sit on one wire network."""
    from relaycad.electrical.logic import anschlusspunkte
    from relaycad_skin import drahtnummern
    R = lambda x, y: (round(x, 2), round(y, 2))
    netz_von = {}
    for i, n in enumerate(drahtnummern.netze(elemente)):
        for s in n["segmente"]:
            netz_von[R(s.x1, s.y1)] = i
            netz_von[R(s.x2, s.y2)] = i
    eltern = list(range(len(geraete)))

    def wurzel(a):
        while eltern[a] != a:
            eltern[a] = eltern[eltern[a]]
            a = eltern[a]
        return a
    erstes = {}
    for k, g in enumerate(geraete):
        for a in anschlusspunkte([g]):
            i = netz_von.get(R(a.x, a.y))
            if i is None:
                continue
            if i in erstes:
                eltern[wurzel(k)] = wurzel(erstes[i])
            else:
                erstes[i] = k
    gruppen = {}
    for k, g in enumerate(geraete):
        gruppen.setdefault(wurzel(k), []).append(g)
    return list(gruppen.values())


def multi_line_erzeugen(elemente, tab, lade_block, x0=0.0, y0=0.0):
    """Builds the multi-line power circuit for the single-pole symbols in `elemente`.
    tab: tabelle(); lade_block(path) -> block definition (.name, .elemente).
    Returns (new elements, report) with report = {"feeders": n, "devices": n, "wires": n, "skipped": [text]}."""
    geraete = [e for e in elemente if _einpolig_symbol(e, tab)]
    bericht = {"feeders": 0, "devices": 0, "wires": 0, "skipped": []}
    neu = []
    if not geraete:
        return neu, bericht
    gruppen = _verbunden(elemente, geraete)
    gruppen.sort(key=lambda g: (min(e.x for e in g), -max(e.y for e in g)))
    cache = {}
    for spalte, gruppe in enumerate(gruppen):
        gruppe.sort(key=lambda e: -e.y)                       # top of the single-line sheet first
        y = y0
        voriges = None
        for e in gruppe:
            pfad = tab[e.block_name]
            if pfad not in cache:
                cache[pfad] = lade_block(pfad)
            d = cache[pfad]
            if d is None:
                bericht["skipped"].append(str(e.attribute.get("IND", "")) or e.block_name)
                continue
            probe = BlockReferenz(0.0, 0.0, d.name, d.elemente)
            ys = [p[1] for p in _pins(probe)] or [0.0]
            oben, unten = max(ys), min(ys)
            if voriges is not None:
                y = voriges[1] - ABSTAND
            ref = BlockReferenz(x0 + spalte * SPALTE, y - oben, d.name, d.elemente)
            for tag in ATTRIBUTE:
                if tag in e.attribute:
                    ref.attribute[tag] = e.attribute[tag]
            ref.layer = getattr(e, "layer", ref.layer)
            neu.append(ref)
            bericht["devices"] += 1
            if voriges is not None:
                bericht["wires"] += _verdrahten(neu, voriges[0], ref, bericht)
            voriges = (ref, y - oben + unten)
        bericht["feeders"] += 1
    return neu, bericht


def _verdrahten(neu, oben_ref, unten_ref, bericht):
    """Wires the lowest pins of `oben_ref` to the highest pins of `unten_ref`, pole by pole (left to right)."""
    p1 = _pins(oben_ref)
    p2 = _pins(unten_ref)
    if not p1 or not p2:
        return 0
    tief = min(p[1] for p in p1)
    hoch = max(p[1] for p in p2)
    a = sorted(p for p in p1 if abs(p[1] - tief) < 0.01)
    b = sorted(p for p in p2 if abs(p[1] - hoch) < 0.01)
    if len(a) != len(b):
        bericht["skipped"].append("%s-%s: %d / %d poles" % (
            oben_ref.attribute.get("IND", ""), unten_ref.attribute.get("IND", ""), len(a), len(b)))
        return 0
    for (x1, y1), (x2, y2) in zip(a, b):
        neu.append(Leitung(x1, y1, x2, y2))
    return len(a)
