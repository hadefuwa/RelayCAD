"""Wire numbers (EPLAN style) for the current sheet - used by the Electrical menu, the
toolbar button and the MCP bridge (relaycad.automation.number_wires).

A net = wire segments joined where their ends meet, at junctions and THROUGH terminals
(the number continues across a terminal); devices separate nets. Each net gets one
name, written on its wire segments (along vertical wires) on the WIRE_NO layer.

Name priority: explicit `names` keyed by a pin ("-PLC1:Q0.0") > the number the net
already shows (so re-running keeps your numbers) > a cross-reference arrow on the net
(L2, L6, ...) > the next free number.
"""
import math
from collections import Counter

from relaycad.electrical.logic import verbindungspunkte
from relaycad.model.core import (BlockReferenz, Klemme, Layer, Leitung, Querverweis, Text,
                                 Verbindung)

LAYER = "WIRE_NO"
FARBE = "#4d4d4d"
VERSATZ = 0.8               # label distance from the wire in older drawings


def _laenge(s):
    return math.hypot(s.x2 - s.x1, s.y2 - s.y1)


def _anker(s):
    """Label position and angle of a segment."""
    mx, my = (s.x1 + s.x2) / 2.0, (s.y1 + s.y2) / 2.0
    winkel = 90.0 if abs(s.x2 - s.x1) < abs(s.y2 - s.y1) else 0.0     # vertical: along the wire
    return mx, my, winkel, "mitte_zentriert"            # in the line, which is broken there


FREI = 2.0                  # mm a number keeps away from a crossing wire (the jump is 1.25)


def _freier_platz(s, segmente, name, hoehe):
    """Where the number of segment `s` goes: the middle, or else the nearest spot along the
    wire that does not sit on a crossing or branching wire (and its jump). None if the whole
    segment is taken."""
    mx, my, winkel, _e = _anker(s)
    x1, y1, x2, y2 = Text(0, 0, name, hoehe=hoehe, einfuegepunkt="mitte_zentriert").bbox()
    halb = (x2 - x1) / 2.0
    k = 1 if winkel else 0                                   # coordinate along the wire
    a, b = (s.x1, s.y1), (s.x2, s.y2)
    anfang, ende = sorted((a[k], b[k]))
    quer = a[1 - k]
    belegt = []
    for o in segmente:
        c, d = (o.x1, o.y1), (o.x2, o.y2)
        if o is s or abs(c[k] - d[k]) > 0.05:                # only wires at right angles
            continue
        lo, hi = sorted((c[1 - k], d[1 - k]))
        if lo - 0.05 <= quer <= hi + 0.05 and anfang + 0.05 < c[k] < ende - 0.05:
            belegt.append(c[k])
    mitte = (anfang + ende) / 2.0
    for schritt in range(int((ende - anfang) / 1.0) + 1):
        for wert in ((mitte,) if schritt == 0 else (mitte + schritt * 0.5, mitte - schritt * 0.5)):
            if belegt and any(abs(wert - p) < halb + FREI for p in belegt):
                continue
            if schritt and not (anfang + halb + 0.5 <= wert <= ende - halb - 0.5):
                continue
            return (mx, wert) if k else (wert, my)
    return None


# symbols placed before the BRIDGE attribute existed: block name -> pins connected inside
BRIDGE_ALT = {"Sammelschienenabgang": "1 2 3"}


def netze(elemente, name=None):
    """-> list of {"segmente": [Leitung], "pins": ["-K1:A1", ...], "pfeile": [text], "fluid": bool}
    name: optional function(attributes) -> designation; then every net also has "pins_voll", the same
    pins with those designations.
    "fluid" is true for an air or oil line: every pin on the net belongs to a fluid power symbol (library folder 16)."""
    par = {}

    def f(a):
        par.setdefault(a, a)
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    def u(a, b):
        par[f(a)] = f(b)

    R = lambda x, y: (round(x, 2), round(y, 2))
    segmente = [e for e in elemente if isinstance(e, Leitung)]
    for s in segmente:
        u(R(s.x1, s.y1), R(s.x2, s.y2))
    for e in elemente:
        if isinstance(e, Klemme):
            u(R(*e.anschluss_oben()), R(*e.anschluss_unten()))
        elif isinstance(e, Verbindung):
            arme = {d % 360: R(ax, ay) for ax, ay, d in e.anschluesse()}
            kreuzung = len(e.arme) == 4 and not e.punkt      # no dot: only straight through
            for d, p in arme.items():
                gegen = arme.get((d + 180) % 360) if kreuzung else next(iter(arme.values()))
                if gegen is not None:
                    u(gegen, p)
            # a wire drawn right to the centre of the junction is connected as well
            mitte = R(e.x, e.y)
            for s in segmente:
                for hier, dort in ((R(s.x1, s.y1), R(s.x2, s.y2)), (R(s.x2, s.y2), R(s.x1, s.y1))):
                    if hier == mitte:
                        richtung = int(round(math.degrees(math.atan2(
                            dort[1] - mitte[1], dort[0] - mitte[0])) / 90.0)) * 90 % 360
                        arm = arme.get(richtung) or (None if kreuzung else next(iter(arme.values()), None))
                        if arm is not None:
                            u(arm, mitte)
        elif isinstance(e, BlockReferenz):
            # pins connected inside the symbol: attribute BRIDGE holds their names, e.g. "1 2 3" (busbar tap)
            namen = str(e.attribute.get("BRIDGE") or BRIDGE_ALT.get(e.block_name, "")).replace(",", " ").split()
            innen = [R(v.x, v.y) for v in verbindungspunkte([e]) if str(v.wert) in namen] if namen else []
            for p in innen[1:]:
                u(innen[0], p)
    pins, voll, pfeile, elektrisch = {}, {}, {}, set()
    try:
        from relaycad.electrical import funktionsklasse as FK
        tabelle = FK.bibliothek_klassen()
    except Exception:
        FK = tabelle = None
    for e in elemente:
        if isinstance(e, BlockReferenz):
            ind = str(e.attribute.get("IND", "")).strip()
            fluid = FK is not None and FK.klasse_von_referenz(e, tabelle) == FK.FLUID
            for vp in verbindungspunkte([e]):
                w = f(R(vp.x, vp.y))
                pins.setdefault(w, []).append(f"{ind}:{vp.wert}")
                if name is not None:
                    voll.setdefault(w, []).append(f"{name(e.attribute) if ind else ''}:{vp.wert}")
                if not fluid:
                    elektrisch.add(w)
        elif isinstance(e, Querverweis) and e.text.strip():
            for p in (e.basis_punkt(), e.spitze_punkt()):
                pfeile.setdefault(f(R(*p)), []).append(e.text.strip())
    out = {}
    for s in segmente:
        out.setdefault(f(R(s.x1, s.y1)), {"segmente": [], "pins": [], "pfeile": []})["segmente"].append(s)
    for wurzel, n in out.items():
        n["pins"] = sorted(set(pins.get(wurzel, [])))
        n["pfeile"] = sorted(set(pfeile.get(wurzel, [])))
        if name is not None:
            n["pins_voll"] = sorted(set(voll.get(wurzel, [])))
        n["fluid"] = bool(n["pins"]) and wurzel not in elektrisch
    return list(out.values())


def _bisherige_namen(netzliste, alte_texte):
    """Name a net already shows: majority of the old labels sitting on its segments."""
    namen = {}
    for i, n in enumerate(netzliste):
        gefunden = Counter()
        for s in n["segmente"]:
            for t in alte_texte:
                if t.inhalt.strip() and _abstand(t, s) <= VERSATZ + 0.1:
                    gefunden[t.inhalt.strip()] += 1
        if gefunden:
            namen[i] = gefunden.most_common(1)[0][0]
    return namen


SPERR_ABSTAND = 6.0         # mm: how far a locked number may be dragged from its wire


def _abstand(t, s):
    dx, dy = s.x2 - s.x1, s.y2 - s.y1
    l2 = dx * dx + dy * dy
    u = max(0.0, min(1.0, ((t.x - s.x1) * dx + (t.y - s.y1) * dy) / l2)) if l2 else 0.0
    return math.hypot(t.x - s.x1 - u * dx, t.y - s.y1 - u * dy)


def _netz_von(netzliste, t):
    """Index of the net the label `t` belongs to (nearest wire), or None."""
    best = min(((_abstand(t, s), i) for i, n in enumerate(netzliste) for s in n["segmente"]),
               default=None)
    return best[1] if best and best[0] <= SPERR_ABSTAND else None


def sperren(app, auswahl, an):
    """Locks (an=True) or unlocks the NUMBER of the selected labels for their whole net: all
    labels of the net take that number and the flag. Only the number is locked - numbering
    still places the labels. Returns the number of labels changed."""
    elemente = app._ziel_liste()
    marken = [e for e in elemente if isinstance(e, Text) and e.layer == LAYER]
    netzliste = netze(elemente)
    ziele = {}                                              # id(label) -> (label, number)
    for t in (t for t in auswahl if t in marken):
        nummer = t.inhalt.strip()
        ziele[id(t)] = (t, nummer)
        i = _netz_von(netzliste, t)
        if i is not None:
            for o in marken:
                if o is not t and _netz_von(netzliste, o) == i:
                    ziele.setdefault(id(o), (o, nummer))
    aendern = [(t, n) for t, n in ziele.values() if t.fest != an or (an and t.inhalt != n)]
    if aendern:
        app._snapshot()
        for t, nummer in aendern:
            t.fest = an
            if an:
                t.inhalt = nummer
        app.redraw()
    return len(aendern)


def nummerieren(app, names=None, start=1, min_len=12.0, hoehe=2.0, behalten=True,
                nur_benannt=False):
    """Numbers the wires of the current sheet. Returns [{name, pins, arrows, labels}].
    A name "" in `names` leaves that net without a label; `nur_benannt` labels only
    nets that got a name (from `names`, an earlier label or a cross-reference arrow)."""
    namen = {str(k).strip(): str(v) for k, v in (names or {}).items()}
    elemente = app._ziel_liste()
    netzliste = netze(elemente)
    if not netzliste:
        raise ValueError("no wires on this sheet")
    bekannt = {p for n in netzliste for p in n["pins"]} | \
        {a for n in netzliste for a in n["pfeile"]}          # arrow texts name nets too
    fehlt = sorted(k for k in namen if k not in bekannt)
    if fehlt:
        raise ValueError(f"pins not found on this sheet: {fehlt} (format '-IND:pin')")
    alte = [e for e in elemente if isinstance(e, Text) and e.layer == LAYER]
    bisher = _bisherige_namen(netzliste, alte) if behalten else {}
    # locked numbers always win; their labels are placed afresh like all others
    gesperrt = [t for t in alte if t.fest and t.inhalt.strip()]
    je_netz = {}
    for t in gesperrt:
        i = _netz_von(netzliste, t)
        if i is not None:
            je_netz.setdefault(i, []).append(t)
    fest = {i: Counter(t.inhalt.strip() for t in ts).most_common(1)[0][0]
            for i, ts in je_netz.items()}

    app._snapshot()
    if LAYER not in app.layers:
        app.layers[LAYER] = Layer(LAYER, FARBE, 0.25)
        try:
            app.layer_cb.config(values=list(app.layers.keys()))
        except Exception:
            pass
    # a locked label too far from any wire to belong to one is left where it is
    lose = [t for t in gesperrt if _netz_von(netzliste, t) is None]
    elemente[:] = [e for e in elemente
                   if not (isinstance(e, Text) and e.layer == LAYER and e not in lose)]

    # reading order: top to bottom, left to right
    reihenfolge = sorted(range(len(netzliste)), key=lambda i: (
        -max(max(s.y1, s.y2) for s in netzliste[i]["segmente"]),
        min(min(s.x1, s.x2) for s in netzliste[i]["segmente"])))
    reserviert = {t.inhalt.strip() for t in gesperrt}
    bisher = {i: n for i, n in bisher.items() if n not in reserviert}
    vergeben = set(namen.values()) | set(bisher.values()) | reserviert
    naechste = int(start)
    ergebnis = []
    for i in reihenfolge:
        n = netzliste[i]
        name = fest.get(i) or next((namen[p] for p in n["pins"] + n["pfeile"] if namen.get(p)), None) \
            or bisher.get(i)
        leer = any(namen.get(p) == "" for p in n["pins"] + n["pfeile"]) or n.get("fluid", False)   # air and oil lines get no wire number
        if name is None and n["pfeile"] and n["pfeile"][0] not in reserviert:
            name = n["pfeile"][0]
        leer = leer and i not in fest
        if leer or (name is None and nur_benannt):
            ergebnis.append({"name": "", "pins": n["pins"], "arrows": n["pfeile"],
                             "labels": 0})
            continue
        if name is None:
            while str(naechste) in vergeben:
                naechste += 1
            name = str(naechste)
            naechste += 1
        vergeben.add(name)
        segs = [s for s in n["segmente"] if _laenge(s) >= min_len] or \
            [max(n["segmente"], key=_laenge)]
        alle = [s for netz in netzliste for s in netz["segmente"]]
        frei = [(s, p) for s in segs for p in [_freier_platz(s, alle, name, hoehe)] if p]
        if not frei:
            # nothing clear on the preferred segments: any other one, else the middle after all
            andere = sorted(n["segmente"], key=_laenge, reverse=True)
            frei = next(([(s, p)] for s in andere for p in [_freier_platz(s, alle, name, hoehe)] if p),
                        [(andere[0], _anker(andere[0])[:2])])
        for s, (x, y) in frei:
            _mx, _my, winkel, anker = _anker(s)
            elemente.append(Text(x, y, name, hoehe=hoehe, winkel=winkel, einfuegepunkt=anker,
                                 layer=LAYER, farbe=app.layers[LAYER].farbe, fest=i in fest))
        ergebnis.append({"name": name, "pins": n["pins"], "arrows": n["pfeile"],
                         "labels": len(frei)})
    app.redraw()
    return ergebnis
