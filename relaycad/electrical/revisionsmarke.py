# -*- coding: utf-8 -*-
"""
relaycad/electrical/revisionsmarke.py - revision marker: a cloud around a changed area and a triangle with the
revision letter (C2 of docs/FEATURE_PLAN.md; NO Tkinter). The letter is the last filled index of the project's
revision table (project properties).
"""
import math

from relaycad.model.core import Polylinie, Text


def letzte_revision(projektdaten):
    """The last revision index in the project's revision table ('B', '2' ...) or ''."""
    from relaycad.reports.daten_listen import revisionsuebersicht
    zeilen = [z for z in revisionsuebersicht(projektdaten) if z["stand"]]
    return zeilen[-1]["stand"] if zeilen else ""


def _bogen(p0, p1, n=6, tiefe=0.5):
    """Points of a scallop from p0 to p1 bulging to the left of the direction of travel (exclusive of p0)."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    l = math.hypot(dx, dy)
    if l < 1e-9:
        return []
    nx, ny = -dy / l, dx / l
    out = []
    for i in range(1, n + 1):
        t = i / n
        h = math.sin(math.pi * t) * tiefe * l
        out.append((x0 + dx * t + nx * h, y0 + dy * t + ny * h))
    return out


def wolke_punkte(bbox, rand=3.0, bogen=8.0):
    """Closed cloud around bbox (x1, y1, x2, y2) enlarged by `rand`: scallops of about `bogen` mm, bulging out."""
    x1, y1, x2, y2 = bbox
    x1, y1, x2, y2 = x1 - rand, y1 - rand, x2 + rand, y2 + rand
    ecken = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]        # counter-clockwise: the left of travel is inside
    pts = [ecken[0]]
    for a, b in zip(ecken, ecken[1:] + ecken[:1]):
        n = max(1, int(round(math.hypot(b[0] - a[0], b[1] - a[1]) / bogen)))
        for i in range(n):
            p0 = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            p1 = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
            pts.extend(_bogen(p0, p1, tiefe=-0.22))          # negative: bulges to the right = outward
    return pts[:-1] if pts[-1] == pts[0] else pts


def marke_erzeugen(bbox, buchstabe, rand=3.0, **kw):
    """-> [cloud Polylinie, triangle Polylinie, letter Text] around bbox. `kw` (layer, farbe, linientyp ...) go to
    the elements; staerke defaults to 0.35. The triangle sits at the upper right corner of the cloud."""
    kw = dict(kw)
    if kw.get("staerke") is None:
        kw["staerke"] = 0.35
    wolke = Polylinie(wolke_punkte(bbox, rand), True, **kw)
    cx, cy = bbox[2] + rand + 7.0, bbox[3] + rand + 7.0       # triangle centre, clear of the cloud
    h = 6.0
    dreieck = Polylinie([(cx - h / 2.0, cy - h / 2.0), (cx + h / 2.0, cy - h / 2.0), (cx, cy + h / 2.0)], True, **kw)
    out = [wolke, dreieck]
    if str(buchstabe or "").strip():
        tk = {k: v for k, v in kw.items() if k != "staerke"}
        out.append(Text(cx, cy - h / 2.0 + 0.8, str(buchstabe).strip(), 2.5, 0.0, "Arial",
                        einfuegepunkt="unten_zentriert", **tk))
    return out
