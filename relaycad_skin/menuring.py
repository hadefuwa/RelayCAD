# -*- coding: utf-8 -*-
"""The tour's highlight on a menu ENTRY: while a drop-down of the menu bar is open, the entry the
step text names gets a frame (in sub menus too).  Which entry is meant is read from the text, so
"Choose View > Drawings side by side" needs nothing else in the lesson.

The frame is drawn on the menu's own canvas: it cannot fall behind the menu or catch its clicks."""
import re

MARKE = "tourring"
BREITE = 3


def _kurz(label):
    """A menu label without '...' and without a trailing explanation in brackets."""
    s = re.sub(r"\s*\([^()]*\)\s*$", "", str(label or ""))
    return s.rstrip(" .…").strip()


def zeile_finden(labels, text):
    """Index of the label the text asks for, or None.  A label that follows '>', 'then' or a comma
    wins over one that merely occurs in a sentence; among equals the first mention, and the longer
    label ('New sheet' rather than 'New')."""
    funde = []
    for i, label in enumerate(labels):
        for name in {str(label or "").strip(), _kurz(label)}:
            if not name:
                continue
            for m in re.finditer(r"(?<!\w)%s(?!\w)" % re.escape(name), text or ""):
                davor = text[:m.start()].rstrip(" \"'„“«»")
                pfad = bool(re.search(r"(>|›|,|\bthen|\bdann|\bluego|\bpuis)$", davor))
                funde.append((m.start(), m.end(), pfad, i))
    funde = [f for f in funde                      # not the 'New' inside 'New sheet'
             if not any(g[0] <= f[0] and f[1] <= g[1] and g[1] - g[0] > f[1] - f[0] for g in funde)]
    if not funde:
        return None
    return min(funde, key=lambda f: (not f[2], f[0], f[0] - f[1]))[3]


def loeschen(leiste):
    """Removes every frame (the drop-down windows are kept and shown again)."""
    if leiste is None:
        return
    for p in list(getattr(leiste, "_cache", {}).values()) + list(getattr(leiste, "_subcache", {}).values()):
        try:
            p.cv.delete(MARKE)
        except Exception:
            pass


def zeichnen(leiste, text, farbe):
    """Frames the entry named by `text` in each open drop-down.  -> the rectangle (x, y, w, h on
    the screen) around the open drop-downs, or None when no menu of this step is open."""
    loeschen(leiste)
    if leiste is None or getattr(leiste, "_offen", None) is None or not leiste._stapel:
        return None
    try:
        kopf = leiste._eintraege[leiste._offen][0].cget("text")
    except Exception:
        return None
    if zeile_finden([kopf], text) is None:         # the user opened some other menu
        return None
    for p in leiste._stapel:
        labels = []
        for _y, idx, _state, _ids, menu in p.zeilen:
            try:
                labels.append(menu.entrycget(idx, "label"))
            except Exception:
                labels.append("")
        nr = zeile_finden(labels, text)
        if nr is None:
            continue
        y0, y1 = p.ys[nr]
        b = int(float(p.cv.cget("width")))
        p.cv.create_rectangle(2, y0 + 1, b - 2, y1 - 1, outline=farbe, width=BREITE, tags=MARKE)
    rahmen = [(p.pop.winfo_rootx(), p.pop.winfo_rooty(), p.pop.winfo_width(), p.pop.winfo_height())
              for p in leiste._stapel]
    x1, y1 = min(r[0] for r in rahmen), min(r[1] for r in rahmen)
    x2, y2 = max(r[0] + r[2] for r in rahmen), max(r[1] + r[3] for r in rahmen)
    return (x1, y1, x2 - x1, y2 - y1)
