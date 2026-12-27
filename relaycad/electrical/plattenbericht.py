# -*- coding: utf-8 -*-
"""
relaycad/electrical/plattenbericht.py - duct fill, drill data and heat map of a panel layout
(BSD-3-Clause, NO Tkinter).

Everything is worked out from the footprints on the panel sheet ([{"dev", "x1", "y1", "x2", "y2"}], mm, y up)
and, for the ducts, the wire list (drahtliste.drahtliste). The model is simple and says so on screen: a duct runs
above every rail row and one down the left side; a wire leaves a device into the duct above its row and, to reach
another row, goes through the side duct. Fill is the wires' cross-section area (with insulation) over the duct's.
"""
import math

from relaycad.electrical.drahtliste import geraet_von

KANAL_B, KANAL_H = 40.0, 60.0         # duct width and height, mm
GRENZE = 0.7                          # share of a duct that may be filled
AUSSEN = {0.5: 2.1, 0.75: 2.4, 1.0: 2.7, 1.5: 3.0, 2.5: 3.6, 4.0: 4.2, 6.0: 4.8, 10.0: 6.2, 16.0: 7.6}
RAND = 30.0                           # mm from the plate's corner (origin of the drill data) to the outermost part
LOCH_SCHIENE, LOCH_KANAL = 5.5, 4.5   # hole diameters
ENDE, TEILUNG = 25.0, 200.0           # first hole from the end; largest distance between holes


def durchmesser(querschnitt):
    """Outer diameter of a single-core wire of this cross-section (mm2), nearest table value."""
    try:
        q = float(str(querschnitt).replace(",", "."))
    except ValueError:
        q = 1.5
    return AUSSEN[min(AUSSEN, key=lambda k: abs(k - q))]


def reihen(teile):
    """The rail rows, top first: footprints whose heights overlap belong to one rail."""
    out = []
    for t in sorted(teile, key=lambda t: -t["y2"]):
        mitte = (t["y1"] + t["y2"]) / 2.0
        for r in out:
            if r["y1"] <= mitte <= r["y2"]:
                r["teile"].append(t)
                r["y1"], r["y2"] = min(r["y1"], t["y1"]), max(r["y2"], t["y2"])
                break
        else:
            out.append({"y1": t["y1"], "y2": t["y2"], "teile": [t]})
    for r in out:
        r["teile"].sort(key=lambda t: t["x1"])
    return out


def kanalfuellung(teile, drahte, breite=KANAL_B, hoehe=KANAL_H):
    """-> [{"kanal": row number from 1, or 0 for the side duct, "adern", "flaeche" mm2, "anteil", "zu_voll"}].
    A wire counts in every duct it passes through; wires without footprints at both ends are not counted."""
    rs = reihen(teile)
    zeile = {t["dev"].lstrip("-").lower(): i + 1 for i, r in enumerate(rs) for t in r["teile"]}
    inhalt = {k: [0, 0.0] for k in range(len(rs) + 1)}
    for w in drahte:
        a, b = geraet_von(w.get("von")).lower(), geraet_von(w.get("nach")).lower()
        if a not in zeile or b not in zeile or a == b:
            continue
        i, j = zeile[a], zeile[b]
        wege = {i, j} if i == j else {0} | set(range(min(i, j), max(i, j) + 1, max(1, abs(j - i))))
        for k in wege:
            inhalt[k][0] += 1
            inhalt[k][1] += math.pi * (durchmesser(w.get("querschnitt")) / 2.0) ** 2
    out = []
    for k in list(range(1, len(rs) + 1)) + [0]:
        n, f = inhalt[k]
        anteil = f / (breite * hoehe)
        out.append({"kanal": k, "adern": n, "flaeche": round(f, 1), "anteil": anteil, "zu_voll": anteil > GRENZE})
    return out


def _lochreihe(x1, x2, y, d, teil):
    """Holes along a rail or duct from x1 to x2: ENDE from both ends, not further apart than TEILUNG."""
    a, b = x1 + min(ENDE, (x2 - x1) / 4.0), x2 - min(ENDE, (x2 - x1) / 4.0)
    n = max(1, int(math.ceil((b - a) / TEILUNG)))
    return [{"x": a + (b - a) * i / n, "y": y, "d": d, "teil": teil} for i in range(n + 1)]


def bohrungen(teile, kanal_b=KANAL_B):
    """Holes for the rails and the ducts above them. Origin: lower left, RAND outside the outermost part, so every
    coordinate is positive. -> [{"x", "y", "d", "teil"}]"""
    rs = reihen(teile)
    if not rs:
        return []
    links = min(t["x1"] for t in teile) - RAND
    rechts = max(t["x2"] for t in teile)
    unten = min(t["y1"] for t in teile) - RAND
    out = []
    for i, r in enumerate(rs, 1):
        x1 = min(t["x1"] for t in r["teile"]) - 10.0
        x2 = max(t["x2"] for t in r["teile"]) + 10.0
        out += _lochreihe(x1, x2, (r["y1"] + r["y2"]) / 2.0, LOCH_SCHIENE, "rail %d" % i)
        out += _lochreihe(min(t["x1"] for t in teile), rechts, r["y2"] + kanal_b / 2.0, LOCH_KANAL, "duct %d" % i)
    for h in out:
        h["x"], h["y"] = round(h["x"] - links, 1), round(h["y"] - unten, 1)
    return out


def bohr_csv(loecher):
    return "nr;x_mm;y_mm;diameter_mm;part\n" + "".join(
        "%d;%.1f;%.1f;%.1f;%s\n" % (i, h["x"], h["y"], h["d"], h["teil"]) for i, h in enumerate(loecher, 1))


def gcode(loecher, tiefe=4.0, sicher=5.0, vorschub=100, drehzahl=1500):
    """A plain drilling program (millimetres, absolute, Z0 = plate surface), one block per hole and a stop with a
    message before every change of drill size. It is a starting point: check it for the machine before running it."""
    out = ["(RelayCAD drill data - CHECK FOR YOUR MACHINE BEFORE RUNNING)",
           "(units mm, origin lower left of the plate, Z0 = surface, depth %.1f, feed %d, speed %d)"
           % (tiefe, vorschub, drehzahl),
           "G21 G90", "G0 Z%.1f" % sicher]
    for d in sorted({h["d"] for h in loecher}):
        out += ["M5", "M0 (fit drill %.1f mm)" % d, "M3 S%d" % drehzahl]
        for h in loecher:
            if h["d"] == d:
                out += ["G0 X%.1f Y%.1f" % (h["x"], h["y"]), "G1 Z%.1f F%d" % (-tiefe, vorschub),
                        "G0 Z%.1f" % sicher]
    return "\n".join(out + ["M5", "M30"]) + "\n"


def waermefarbe(watt, groesste):
    """Colour of a footprint in the heat map: green (little) over yellow to red (the largest loss); grey: unknown."""
    if watt is None:
        return "#8a8a8a"
    a = 0.0 if groesste <= 0 else max(0.0, min(1.0, watt / groesste))
    rot, gruen = (int(510 * a), 200) if a <= 0.5 else (255, int(200 * (2.0 - 2.0 * a)))
    return "#%02x%02x40" % (min(255, rot), gruen)
