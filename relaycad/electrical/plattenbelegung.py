# -*- coding: utf-8 -*-
"""
relaycad/electrical/plattenbelegung.py - automatic placement on the mounting plate (E2 of docs/FEATURE_PLAN.md; NO Tkinter).

anordnen() puts footprints rail by rail on a plate: each rail is a row, 40 mm of wiring duct sits between the rows, and
20 percent of every rail is kept free as spare. Footprints of one group (a feeder, here: a circuit sheet) stay together on
one rail when they fit on it. What does not fit is reported, not squeezed in. The result is deterministic: the same input
gives the same positions.
"""

KANAL = 40.0         # mm of wiring duct between two rails (and above the first)
RESERVE = 0.2        # share of every rail left free
ABSTAND = 5.0        # mm between two footprints on a rail


def anordnen(teile, platte_b, platte_h, kanal=KANAL, reserve=RESERVE, abstand=ABSTAND):
    """teile: [{"id", "b", "h", "gruppe"}] (footprint size in mm). The plate has its origin at the top left.
    -> {"positionen": {id: (x, y)} with (x, y) the top left corner of the footprint, "nicht_platziert": [id],
    "reihen": [[id, ...]], "frei": share of the plate area that stays free (0 to 1)}."""
    breite = max(1.0, platte_b * (1.0 - reserve))
    gruppen, reihenfolge = {}, []
    for t in teile:
        k = t.get("gruppe")
        if k not in gruppen:
            gruppen[k] = []
            reihenfolge.append(k)
        gruppen[k].append(t)

    def laenge(gruppe):
        return sum(t["b"] for t in gruppe) + abstand * (len(gruppe) - 1)

    reihen = []          # each: {"teile": [], "x": used width}
    nicht = []
    for k in reihenfolge:
        gruppe = gruppen[k]
        zu_breit = [t for t in gruppe if t["b"] > breite or t["h"] > platte_h - kanal]
        nicht += [t["id"] for t in zu_breit]
        rest = [t for t in gruppe if t not in zu_breit]
        if not rest:
            continue
        ganz = laenge(rest) <= breite
        # a group that fits on one rail stays together: a fresh rail if it does not fit the current one
        if ganz and reihen and reihen[-1]["x"] + (abstand if reihen[-1]["teile"] else 0) + laenge(rest) > breite:
            reihen.append({"teile": [], "x": 0.0})
        for t in rest:
            if not reihen or reihen[-1]["x"] + (abstand if reihen[-1]["teile"] else 0) + t["b"] > breite:
                reihen.append({"teile": [], "x": 0.0})
            r = reihen[-1]
            r["x"] += (abstand if r["teile"] else 0) + t["b"]
            r["teile"].append(t)
    pos, y, fertig, benutzt = {}, kanal, [], 0.0
    for r in reihen:
        hoehe = max(t["h"] for t in r["teile"])
        if y + hoehe > platte_h:
            nicht += [t["id"] for t in r["teile"]]
            continue
        x = 0.0
        for t in r["teile"]:
            pos[t["id"]] = (x, y)
            x += t["b"] + abstand
            benutzt += t["b"] * t["h"]
        fertig.append([t["id"] for t in r["teile"]])
        y += hoehe + kanal
    frei = 1.0 - benutzt / (platte_b * platte_h) if platte_b * platte_h > 0 else 0.0
    return {"positionen": pos, "nicht_platziert": nicht, "reihen": fertig, "frei": max(0.0, frei)}
