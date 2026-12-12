# -*- coding: utf-8 -*-
"""
relaycad/electrical/potentiale.py - supply potentials and the net rules of the project check (NO Tkinter).

D1 of docs/FEATURE_PLAN.md, first two rules (they need only the net):
  1. A net that joins two different supply potentials (L1 and N, +24V and 0V ...).
  2. An output driving an output: two source pins on one net.

A supply point is a cross-reference arrow whose text names a potential (L1, N, PE, +24V, 0V ...); the
potential reaches the whole net the arrow sits on. Which pins are outputs is decided by pin name for now
(PLC outputs Q0.0, sensor OUT); function definitions (plan item C3) will replace the name list.
Nets are per sheet: wires joined at their ends and through junctions (relaycad_skin.drahtnummern.netze).
"""
import re

REGEL_KURZSCHLUSS = "kurzschluss"
REGEL_AUSGANG = "ausgang"
REGEL_SCHUTZ = "schutz"
ALLE_REGELN = (REGEL_KURZSCHLUSS, REGEL_AUSGANG, REGEL_SCHUTZ)
# severity of a rule's finding ("fehler" unless listed): a missing protective device is a warning, because the
# protection may sit on another sheet or in the supply
STUFE = {REGEL_SCHUTZ: "warnung"}

# potential names: mains phases, neutral, protective earth, DC rails
_POTENTIAL = re.compile(r"^(L[123]|N|PE|PEN|[+-]?\d+(\.\d+)?V(DC|AC)?|0V|L\+|L-|[+-]\d+V\d*)$", re.IGNORECASE)
# outputs by pin name: PLC outputs (Q0.0, Q1.7), sensor and module outputs (OUT, OUT1 ...)
_AUSGANG = re.compile(r"^(Q\d+\.\d+|OUT\d*)$", re.IGNORECASE)


def potential(text):
    """The supply potential a cross-reference text names (upper case, spaces removed), or None."""
    t = str(text or "").strip().replace(" ", "")
    return t.upper() if t and _POTENTIAL.match(t) else None


def ist_ausgang(pin_name):
    return bool(_AUSGANG.match(str(pin_name or "").strip()))


def netz_befunde(elemente, regeln=ALLE_REGELN):
    """-> [(regel, params, (x, y))] for one sheet's elements. params feed the message text."""
    from relaycad_skin import drahtnummern
    out = []
    for n in drahtnummern.netze(elemente):
        seg = n["segmente"][0] if n["segmente"] else None
        pos = (seg.x1, seg.y1) if seg is not None else (0.0, 0.0)
        if REGEL_KURZSCHLUSS in regeln:
            pots = sorted({p for p in (potential(t) for t in n["pfeile"]) if p})
            if len(pots) > 1:
                out.append((REGEL_KURZSCHLUSS, {"a": pots[0], "b": pots[1], "alle": ", ".join(pots)}, pos))
        if REGEL_AUSGANG in regeln:
            quellen = [p for p in n["pins"] if ist_ausgang(p.rsplit(":", 1)[-1])]
            if len(quellen) > 1:
                out.append((REGEL_AUSGANG, {"pins": ", ".join(quellen)}, pos))
    if REGEL_SCHUTZ in regeln:
        out.extend(schutz_befunde(elemente))
    return out


def schutz_befunde(elemente, tabelle=None):
    """Rule 4: a motor, drive or load whose feeder holds no protective device. The feeder is followed from the
    consumer through the devices a current passes (contacts, switches, terminals, contactors, drives, supplies)
    until a protective device (breaker, fuse, overload relay ...) is found. A path that leaves the sheet through a
    cross reference counts as protected (the protection is out of sight); a consumer without any wire is left
    to the open-pin check. -> [(REGEL_SCHUTZ, {"ind", "name"}, (x, y))]"""
    from relaycad.electrical import funktionsklasse as F
    from relaycad.electrical.logic import verbindungspunkte
    from relaycad.model.core import BlockReferenz, Klemme, Leitung, Querverweis
    from relaycad_skin import drahtnummern
    tabelle = F.bibliothek_klassen() if tabelle is None else tabelle
    R = lambda x, y: (round(x, 2), round(y, 2))
    netze = drahtnummern.netze(elemente)
    netz_von = {}
    for i, n in enumerate(netze):
        for s in n["segmente"]:
            netz_von[R(s.x1, s.y1)] = i
            netz_von[R(s.x2, s.y2)] = i
    fremd = {i for i, n in enumerate(netze) if any(potential(t) is None for t in n["pfeile"])}
    knoten = []           # (element, class, set of net indices)
    for el in elemente:
        if isinstance(el, BlockReferenz):
            nets = {netz_von[R(vp.x, vp.y)] for vp in verbindungspunkte([el]) if R(vp.x, vp.y) in netz_von}
            knoten.append((el, F.klasse_von_referenz(el, tabelle), nets))
        elif isinstance(el, Klemme):
            nets = {netz_von[p] for p in (R(*el.anschluss_oben()), R(*el.anschluss_unten())) if p in netz_von}
            knoten.append((el, F.KLEMME, nets))
    an_netz = {}
    for k, (_el, _c, nets) in enumerate(knoten):
        for i in nets:
            an_netz.setdefault(i, []).append(k)
    out = []
    for k0, (el, kl, nets) in enumerate(knoten):
        if kl not in F.VERBRAUCHER or not nets:
            continue
        besucht, offen, geschuetzt = {k0}, list(nets), False
        gesehen_netze = set()
        while offen and not geschuetzt:
            i = offen.pop()
            if i in gesehen_netze:
                continue
            gesehen_netze.add(i)
            if i in fremd:
                geschuetzt = True               # continues on another sheet: cannot judge
                break
            for k in an_netz.get(i, []):
                if k in besucht:
                    continue
                besucht.add(k)
                c = knoten[k][1]
                if c in F.SCHUTZGERAETE:
                    geschuetzt = True
                    break
                if c in F.DURCHLASS:
                    offen.extend(knoten[k][2])
        if not geschuetzt:
            ind = str(getattr(el, "attribute", {}).get("IND", "")).strip() if isinstance(el, BlockReferenz) else ""
            out.append((REGEL_SCHUTZ, {"ind": ind or getattr(el, "block_name", "?")}, (el.x, el.y)))
    return out
