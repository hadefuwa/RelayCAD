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
ALLE_REGELN = (REGEL_KURZSCHLUSS, REGEL_AUSGANG)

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
    return out
