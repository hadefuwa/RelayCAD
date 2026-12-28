# -*- coding: utf-8 -*-
"""
relaycad/electrical/drahtliste.py - wire length and harness list (E3 of docs/FEATURE_PLAN.md; NO Tkinter).

From the connection list (point-to-point rows) and the positions of the footprints on the panel sheet, every wire gets a
length, a colour and a cross-section. The length is estimated: the wire leaves the device, runs along the ducts (the
horizontal and vertical distance between the two device centres, "Manhattan"), enters the other device, plus a service loop
at each end. It is an estimate for cutting wire, not a measured path.

drahtliste() -> one row per wire; kabelbaum() -> the wires summed up per device pair (the bundles of a harness).
"""
import csv
import io
import re

from relaycad.electrical import kennzeichen as KZ
from relaycad.reports.anwenden import csv_sicher

SCHLEIFE = 100.0                # mm of service loop at each end
STANDARD_QUERSCHNITT = 1.5      # mm2, control wires; override per potential in `querschnitte`
FARBEN = {                      # colour by potential at either end (IEC 60445 / usual practice)
    "PE": "GNYE", "PEN": "GNYE", "N": "BU", "0V": "BU", "L-": "BU",
    "L1": "BK", "L2": "BK", "L3": "BK", "+24V": "RD", "24V": "RD", "L+": "RD", "+": "RD",
}
STANDARD_FARBE = "BK"


def geraet_von(text):
    """'-K1:13' -> 'K1'; 'X1:3' -> 'X1'; '→ L1' -> '' (a cross reference has no device)."""
    t = str(text or "").strip()
    if t.startswith("→"):
        return ""
    t = t.split(" (")[0]
    return t.rsplit(":", 1)[0].lstrip("-").strip() if ":" in t else t.lstrip("-").strip()


def potential_von(text):
    """The potential an end names: '→ L1' -> 'L1'; pin names such as 'PE', 'N', '0V' -> themselves; else ''."""
    t = str(text or "").strip()
    if t.startswith("→"):
        t = t[1:].strip()
    elif ":" in t:
        t = t.rsplit(":", 1)[1]
    t = t.replace(" ", "").upper()
    return t if t in FARBEN else ""


def farbe_fuer(von, nach):
    for t in (von, nach):
        p = potential_von(t)
        if p:
            return FARBEN[p]
    return STANDARD_FARBE


def laenge(a, b, schleife=SCHLEIFE):
    """Estimated length in mm between two device centres (x, y): Manhattan distance plus a service loop at each end."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) + 2.0 * schleife


def drahtliste(verbindungen, positionen, schleife=SCHLEIFE, querschnitt=STANDARD_QUERSCHNITT, querschnitte=None):
    """verbindungen: rows of reports.daten_listen.verbindungsliste ({von, nach, kabel, ...}); positionen: {device name
    (lower case, no '-'): (x, y)} of the footprints. Cable cores (rows with a cable) are left out - the cable has its
    own list. -> [{"nr", "von", "nach", "querschnitt", "farbe", "laenge_mm", "fehlt": [device names without footprint]}].
    A wire whose two ends sit on one device, or an end without footprint, has no length ("" and listed in fehlt)."""
    querschnitte = querschnitte or {}
    out = []
    for r in verbindungen:
        if str(r.get("kabel", "")).strip():
            continue
        a, b = geraet_von(r.get("von")), geraet_von(r.get("nach"))
        fehlt = [d for d in (a, b) if d and d.lower() not in positionen]
        if a and b and not fehlt:
            if a.lower() == b.lower():
                lg = 2.0 * schleife / 2.0              # both ends on one device: just a short jumper
            else:
                lg = laenge(positionen[a.lower()], positionen[b.lower()], schleife)
        else:
            lg = ""
        pot = potential_von(r.get("von")) or potential_von(r.get("nach"))
        out.append({"nr": str(len(out) + 1), "von": r.get("von", ""), "nach": r.get("nach", ""),
                    "querschnitt": querschnitte.get(pot, querschnitt),
                    "farbe": farbe_fuer(r.get("von"), r.get("nach")),
                    "laenge_mm": round(lg) if lg != "" else "", "fehlt": fehlt})
    return out


def kabelbaum(drahte):
    """The wires summed per device pair: [{"von", "nach", "anzahl", "summe_mm", "laengste_mm"}] sorted by pair."""
    gruppen = {}
    for w in drahte:
        a, b = sorted((geraet_von(w["von"]).lower(), geraet_von(w["nach"]).lower()))
        g = gruppen.setdefault((a, b), {"von": a, "nach": b, "anzahl": 0, "summe_mm": 0, "laengste_mm": 0})
        g["anzahl"] += 1
        if w["laenge_mm"] != "":
            g["summe_mm"] += w["laenge_mm"]
            g["laengste_mm"] = max(g["laengste_mm"], w["laenge_mm"])
    return sorted(gruppen.values(), key=lambda g: (_nat(g["von"]), _nat(g["nach"])))


def _nat(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def nach_csv(drahte):
    out = io.StringIO()
    w = csv.writer(out, delimiter=";", lineterminator="\n")
    w.writerow(["nr", "von", "nach", "querschnitt_mm2", "farbe", "laenge_mm"])
    for d in drahte:
        von, nach = (csv_sicher(t) if KZ.hat_struktur(t) else t for t in (d["von"], d["nach"]))
        w.writerow([d["nr"], von, nach, d["querschnitt"], d["farbe"], d["laenge_mm"]])
    return out.getvalue()

