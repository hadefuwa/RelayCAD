# -*- coding: utf-8 -*-
"""
relaycad/fileio/pdf.py - PDF generation for model and layout view.
Contains NO Tkinter. Called by CadApp.

NEW (step 2): BlockReferenz is output resolved.
NEW (step 8): hatchings (solid and lines) are supported.
NEW (electrical): cross references, connection point labels, multi-page PDFs.
"""

import re
import math, os, sys, tempfile, subprocess
from relaycad.ui import meldung as messagebox

from relaycad.model.core import (
    ZEICHNUNGSFORMATE, MASSSTAEBE, LINIENTYPEN, PdfSeite,
    Text, Bemassung, Viewport, etage_ausgeblendet, schrift_fett, schrift_name,
    Linie, Rechteck, Polylinie, Kreis, Bogen, Wand, Oeffnung, Kabelkanal, Raum, wand_verknuepfen,
    BlockReferenz, Schraffur, Bild, Querverweis, Verbindungspunkt,
    Verbindung, ElektroMaske, Klemme, Koordinatenfeld, LogoFeld, Kabel,
    pdf_mehrseitig,
    bogen_sweep, bogen_punkte,
    normmassstab_unter, massstab_text,
)
from relaycad.common.i18n import tr, SPRACHE


def _pdf_farbe(el, layers, farbig):
    if not farbig:
        return "#000000"
    f = (el.farbe if getattr(el, "eig_farbe", False)
         else (layers[el.layer].farbe if el.layer in layers
               else el.farbe))
    try:
        h = f.lstrip("#")
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        if 0.299 * r + 0.587 * g + 0.114 * b > 200:
            return "#000000"
    except Exception:
        return "#000000"
    return f


def _effektive_staerke_mm(el, layers):
    if getattr(el, "staerke", None) is not None:
        return el.staerke
    l = layers.get(el.layer)
    basis = l.staerke if l else 0.35
    if "breit" in (el.linientyp or ""):
        return max(basis * 2, 0.7)
    return basis


def _prims(el, skala, einh_faktor, dezimalkomma):
    """Returns the primitives of an element (like CadApp._prims)."""
    if isinstance(el, Linie):
        if getattr(el, "spruenge", None) or getattr(el, "luecken", None):
            return [("l", pts, False) for pts in el.zeichenstrecken()]
        return [("l", [(el.x1, el.y1), (el.x2, el.y2)], False)]
    if isinstance(el, Rechteck):
        return [("l", [(el.x1, el.y1), (el.x2, el.y1),
                       (el.x2, el.y2), (el.x1, el.y2)], True)]
    if isinstance(el, Raum):
        return el.prims(dezimalkomma)
    if isinstance(el, (Wand, Oeffnung, Kabelkanal)):
        fl = [("f", q) for q in el.flaechen()] if isinstance(el, (Wand, Kabelkanal)) else []
        return fl + [("l", pl, c) for pl, c in el.prims()]
    if isinstance(el, Polylinie):
        return [("l", list(el.punkte), el.geschlossen)] if len(el.punkte) >= 2 else []
    if isinstance(el, Kreis):
        n = int(max(24, min(720, el.r * skala * 1.2)))
        pts = [(el.cx + el.r * math.cos(2 * math.pi * i / n),
                el.cy + el.r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        return [("l", pts, True)]
    if isinstance(el, Bogen):
        sw = bogen_sweep(el.start, el.ende)
        n = int(max(6, min(720, el.r * skala * 1.2 * sw / 360.0)))
        return [("l", bogen_punkte(el.cx, el.cy, el.r, el.start, el.ende, n), False)]
    if isinstance(el, Text):
        return [("t", el.x, el.y, el.inhalt, el.hoehe, el.winkel,
                 el.schriftart, el.einfuegepunkt)]
    if isinstance(el, Bemassung):
        g = el.geometrie(einh_faktor, dezimalkomma)
        out = [("l", [(l[0], l[1]), (l[2], l[3])], False) for l in g["linien"]]
        out += [("p", p[0], p[1], p[2], p[3]) for p in g["pfeile"]]
        if g["text"]:
            s, cx, cy, ang, w, h = g["text"]
            out.append(("t", cx, cy, s, h, ang, getattr(el, "schriftart", "Arial"), "mitte_zentriert"))
        return out
    return []


def _pdf_element(seite, el, tf, zs, farbig, layers, einh_faktor, dezimalkomma):
    """Draws an element; its layer becomes a PDF layer (optional content)."""
    aussen = getattr(seite, "ebene", None) is None
    if aussen:
        seite.ebene = str(getattr(el, "layer", "") or "0")
    try:
        _pdf_element_roh(seite, el, tf, zs, farbig, layers, einh_faktor, dezimalkomma)
    finally:
        if aussen:
            seite.ebene = None


def _pdf_element_roh(seite, el, tf, zs, farbig, layers, einh_faktor, dezimalkomma):
    # NEW: output block / cross reference resolved
    if isinstance(el, (ElektroMaske, Klemme, Kabel)):
        # Empty fields do not appear in the print (no <TAG> placeholders)
        for kind in el.aufgeloest(platzhalter=False):
            _pdf_element(seite, kind, tf, zs, farbig, layers,
                         einh_faktor, dezimalkomma)
        return
    if isinstance(el, LogoFeld):
        # the frame of a logo field is only a placement aid: not printed, only the picture
        for kind in el.aufgeloest(umriss=False):
            _pdf_element(seite, kind, tf, zs, farbig, layers,
                         einh_faktor, dezimalkomma)
        return
    if isinstance(el, (BlockReferenz, Querverweis, Verbindung, Koordinatenfeld)):
        for kind in el.aufgeloest():
            _pdf_element(seite, kind, tf, zs, farbig, layers,
                         einh_faktor, dezimalkomma)
        return

    # NEW: connection point - the circle appears only in the model, in the PDF
    # only the label.
    if isinstance(el, Verbindungspunkt):
        t = el.text_element()
        if t is not None:
            _pdf_element(seite, t, tf, zs, farbig, layers,
                         einh_faktor, dezimalkomma)
        return

    if isinstance(el, Bild):
        x1, y1 = tf(el.x, el.y)
        x2, y2 = tf(el.x + el.breite, el.y + el.hoehe)
        seite.bild(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1),
                   el.daten, el.format, el.pw, el.ph)
        return

    # NEW: output hatching
    if isinstance(el, Schraffur):
        farbe = _pdf_farbe(el, layers, farbig)
        if el.muster == "solid":
            pts = [tf(x, y) for (x, y) in el.punkte]
            seite.flaeche(pts, farbe)
        else:
            # Boundary line (optional, drawn here to get clean edges)
            pts = [tf(x, y) for (x, y) in el.punkte]
            seite.linie(pts, 0.25, farbe, None, True)
            
            # Hatch lines
            for (p1, p2) in el.geometrie_linien():
                seite.linie([tf(p1[0], p1[1]), tf(p2[0], p2[1])], 0.18, farbe)
        return

    farbe = _pdf_farbe(el, layers, farbig)
    w = _effektive_staerke_mm(el, layers)
    dash = None
    if not isinstance(el, (Bemassung, Text)):
        lt = LINIENTYPEN.get(el.linientyp, LINIENTYPEN["Volllinie (schmal)"])
        if lt["dash"]:
            dash = tuple(max(0.3, d * 0.45) for d in lt["dash"])
    if isinstance(el, Bemassung):
        w = min(w, 0.25)
    for p in _prims(el, max(zs, 0.05) * 10, einh_faktor, dezimalkomma):
        k = p[0]
        if k == "l":
            seite.linie([tf(x, y) for (x, y) in p[1]], w, farbe, dash, p[2])
        elif k == "f":
            seite.flaeche([tf(x, y) for (x, y) in p[1]], farbe)
        elif k == "p":
            _, x, y, ang, L = p
            ux, uy = math.cos(ang), math.sin(ang)
            bx, by = x - ux * L, y - uy * L
            hw = L / 6.0
            seite.flaeche([tf(x, y), tf(bx - uy * hw, by + ux * hw),
                           tf(bx + uy * hw, by - ux * hw)], farbe)
        else:
            if len(p) == 8:
                art, x, y, inhalt, hoehe, winkel, fam, einfuegepunkt = p
            else:
                art, x, y, inhalt, hoehe, winkel, fam = p
                einfuegepunkt = "unten_links"
            tmp = Text(x, y, inhalt, hoehe, winkel, fam,
                       einfuegepunkt=einfuegepunkt)
            w_mm, h_mm = tmp.masse()
            dxl, dyl = tmp._versatz_lokal(w_mm, h_mm)
            a = math.radians(winkel)
            ex = (math.cos(a), math.sin(a))
            ey = (-math.sin(a), math.cos(a))
            ux_mm = x + dxl * ex[0] + dyl * ey[0]
            uy_mm = y + dxl * ex[1] + dyl * ey[1]
            baseline_x = ux_mm + 0.3 * hoehe * ey[0]
            baseline_y = uy_mm + 0.3 * hoehe * ey[1]
            ox, oy = tf(baseline_x, baseline_y)
            seite.text(ox, oy, inhalt, hoehe * zs, winkel, farbe, mitte=False,
                       fett=schrift_fett(fam), familie=schrift_name(fam))


def _pdf_viewport_3d(seite, vp, elemente, layers, farbig, cxp, cyp):
    """3D wireframe view of the model inside a viewport."""
    from relaycad.model import szene3d as S

    vp_etage = getattr(vp, "etage", None)

    def sichtbar(el):
        l = layers.get(el.layer)
        return not (l and not l.sichtbar) and not etage_ausgeblendet(vp_etage, el)

    kam = S.vp_kamera(vp, vp.zoom)
    elemente = list(elemente) + [k for x in elemente if hasattr(x, "welt3d") and sichtbar(x)
                                 for k in x.welt3d()]          # 3D content of references
    elemente = S.ohne_tueren(elemente, bool((vp.ansicht3d or {}).get("tueren_aus")))
    linien, texte = S.szene_segmente(elemente, kam, 0.0, 0.0, sichtbar,
                                   verdeckt=bool((vp.ansicht3d or {}).get("verdeckt")),
                                   aufloesung=4.0)
    for el, ((x1, y1), (x2, y2)) in linien:
        farbe = _pdf_farbe(el, layers, farbig)
        w = _effektive_staerke_mm(el, layers)
        dash = None
        lt = LINIENTYPEN.get(el.linientyp, LINIENTYPEN["Volllinie (schmal)"])
        if lt["dash"]:
            dash = tuple(max(0.3, d * 0.45) for d in lt["dash"])
        seite.linie([(cxp + x1, cyp - y1), (cxp + x2, cyp - y2)], w, farbe, dash)
    for el, (x, y), text in texte:
        seite.text(cxp + x, cyp - y, text, 2.5, 0.0, _pdf_farbe(el, layers, farbig), mitte=True)


def _pdf_viewport(seite, vp, elemente, layers, farbig, rahmen,
                  einh_faktor, dezimalkomma):
    z = vp.zoom
    cxp, cyp = vp.x + vp.breite / 2, vp.y + vp.hoehe / 2

    def tf(mx, my):
        return (cxp + (mx - vp.modell_zentrum_x) * z,
                cyp + (my - vp.modell_zentrum_y) * z)

    seite.clip_start(vp.x, vp.y, vp.x + vp.breite, vp.y + vp.hoehe)
    if getattr(vp, "ansicht3d", None):
        _pdf_viewport_3d(seite, vp, elemente, layers, farbig, cxp, cyp)
        elemente = []
    vp_etage = getattr(vp, "etage", None)
    for me in elemente:
        l = layers.get(me.layer)
        if l and not l.sichtbar:
            continue
        if etage_ausgeblendet(vp_etage, me):
            continue
        b = me.bbox()
        ax, ay = tf(b[0], b[1])
        bx, by = tf(b[2], b[3])
        if (max(ax, bx) < vp.x or min(ax, bx) > vp.x + vp.breite or
                max(ay, by) < vp.y or min(ay, by) > vp.y + vp.hoehe):
            continue
        _pdf_element(seite, me, tf, z, farbig, layers, einh_faktor, dezimalkomma)
    seite.clip_ende()
    if rahmen:
        seite.linie([(vp.x, vp.y), (vp.x + vp.breite, vp.y),
                     (vp.x + vp.breite, vp.y + vp.hoehe),
                     (vp.x, vp.y + vp.hoehe)],
                    0.25, "#000000", None, True)


def blatt_modus_aktiv(ctx, layout_index=None):
    """True when the drawing is in page view: the model IS the sheet (1:1, origin = lower left
    corner of the page, size = format of the layout). Not for report sheets and not for layouts
    that carry viewports (those are composed on paper as before)."""
    if not getattr(ctx, "blatt_modus", False) or getattr(ctx, "bericht", None):
        return False
    try:
        lay = ctx.layouts[ctx.aktives_layout if layout_index is None else layout_index]
    except (AttributeError, IndexError, TypeError):
        return False
    return not any(isinstance(e, Viewport) for e in lay.elemente)


def _blatt_seite(app, layout_index, farbig, einh, komma, seite_klasse):
    """The page of the page view: the model content, cut at the page edge (anything outside is
    not printed), then the frame / title block of the layout on top."""
    lay = app.layouts[app.aktives_layout if layout_index is None else layout_index]
    b, h = ZEICHNUNGSFORMATE[lay.format]
    seite = seite_klasse(b, h)
    ident = lambda x, y: (x, y)
    seite.clip_start(0.0, 0.0, float(b), float(h))
    for el in app.elemente:
        l = app.layers.get(el.layer)
        if l and not l.sichtbar:
            continue
        try:
            bb = el.bbox()
        except Exception:
            bb = None
        if bb and (bb[2] < 0 or bb[0] > b or bb[3] < 0 or bb[1] > h):
            continue                                    # completely outside the page
        _pdf_element(seite, el, ident, 1.0, farbig, app.layers, einh, komma)
    seite.clip_ende()
    for el in lay.elemente:
        l = app.layers.get(el.layer)
        if l and not l.sichtbar:
            continue
        _pdf_element(seite, el, ident, 1.0, farbig, app.layers, einh, komma)
    return seite


def pdf_seite_erzeugen(app, quelle, farbig, vp_rahmen, layout_index=None,
                       seite_klasse=PdfSeite):
    """Creates a PdfSeite for model or layout.
    app must provide: elemente, layers, layouts, aktives_layout,
                     layout_format, _einh_faktor(), dezimalkomma.get()."""
    einh = app._einh_faktor()
    komma = app.dezimalkomma.get()
    wand_verknuepfen(app.elemente)
    if blatt_modus_aktiv(app, layout_index if quelle == "layout" else None):
        return _blatt_seite(app, layout_index if quelle == "layout" else None,
                            farbig, einh, komma, seite_klasse)

    if quelle == "layout":
        if layout_index is None:
            layout_index = app.aktives_layout
        lay = app.layouts[layout_index]
        b, h = ZEICHNUNGSFORMATE[lay.format]
        seite = seite_klasse(b, h)
        if getattr(app, "bericht", None) == "inhalt":
            seite.toc_boxen = inhalt_zeilen(lay.elemente, b)
        for el in lay.elemente:
            l = app.layers.get(el.layer)
            if l and not l.sichtbar:
                continue
            if isinstance(el, Viewport):
                _pdf_viewport(seite, el, app.elemente, app.layers, farbig,
                              vp_rahmen, einh, komma)
            else:
                _pdf_element(seite, el, lambda x, y: (x, y), 1.0, farbig,
                             app.layers, einh, komma)
        return seite

    b, h = ZEICHNUNGSFORMATE[app.layouts[app.aktives_layout].format]
    sichtbar = [e for e in app.elemente
                if not (app.layers.get(e.layer) and not app.layers[e.layer].sichtbar)]
    if not sichtbar:
        raise ValueError((tr("txt.0248")))
    bbs = [e.bbox() for e in sichtbar]
    x1, y1 = min(b_[0] for b_ in bbs), min(b_[1] for b_ in bbs)
    x2, y2 = max(b_[2] for b_ in bbs), max(b_[3] for b_ in bbs)
    bw, bh = max(x2 - x1, 1e-6), max(y2 - y1, 1e-6)
    if bh > bw and b > h:
        b, h = h, b
    rand = 10.0
    fit = min((b - 2 * rand) / bw, (h - 2 * rand) / bh)
    z = normmassstab_unter(fit, MASSSTAEBE)
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2

    def tf(x, y):
        return (b / 2 + (x - cx) * z, h / 2 + (y - cy) * z)

    seite = seite_klasse(b, h)
    seite.qv_boxen = []                 # cross-reference arrows on the page (for clickable links)
    for el in sichtbar:
        _pdf_element(seite, el, tf, z, farbig, app.layers, einh, komma)
        if isinstance(el, Querverweis) and el.text.strip() and not el.extern:
            try:
                bb = el.bbox()
                p1, p2 = tf(bb[0], bb[1]), tf(bb[2], bb[3])
                seite.qv_boxen.append((el.text.strip(), el.art, min(p1[0], p2[0]), min(p1[1], p2[1]),
                                       abs(p2[0] - p1[0]), abs(p2[1] - p1[1])))
            except Exception:
                pass
    seite.text(rand, 4.0,
               (tr("txt.0249")) + massstab_text(z),
               3.0, 0.0, "#000000")
    return seite


def pdf_erzeugen(app, quelle, farbig, vp_rahmen, layout_index=None):
    """Creates PDF bytes (one page) for model or layout."""
    return pdf_seite_erzeugen(app, quelle, farbig, vp_rahmen,
                              layout_index).to_bytes()


def _layout_leer_modell_da(ctx):
    """True for a drawing sheet whose layouts are all empty while its model has visible drawing:
    printing the layout would give a blank page, so the model is printed instead."""
    try:
        if any(lay.elemente for lay in ctx.layouts):
            return False
        return any(not (ctx.layers.get(e.layer) and not ctx.layers[e.layer].sichtbar)
                   for e in ctx.elemente)
    except Exception:
        return False


def inhalt_zeilen(elemente, seitenbreite):
    """Rows of a table-of-contents page as [(sheet number, x, y, w, h)] in page mm. The sheet number is the text in
    the first all-digit column (the Text elements holding only digits whose right edges line up on the left-most such
    edge); the clickable area is the whole row between the page margins."""
    from relaycad.model.core import Text
    zahlen = []
    for el in elemente:
        if isinstance(el, Text) and str(el.inhalt).strip().isdigit():
            try:
                zahlen.append((int(str(el.inhalt).strip()), el.bbox()))
            except Exception:
                pass
    if not zahlen:
        return []
    rechts = min(bb[2] for _n, bb in zahlen)
    zeilen = []
    for n, bb in zahlen:
        if abs(bb[2] - rechts) < 0.5:
            rand = max(0.0, bb[0] - 1.0)
            zeilen.append((n, rand, bb[1] - 0.6, max(1.0, seitenbreite - 2 * rand), (bb[3] - bb[1]) + 1.2))
    return zeilen


def inhalt_verlinken(seiten, nr_seite):
    """Every row of a table-of-contents page becomes a clickable area that jumps to the page of its sheet.
    nr_seite: {sheet number: page index}."""
    for sp in seiten:
        for n, x, y, w, h in getattr(sp, "toc_boxen", []):
            if n in nr_seite:
                sp.verweis(x, y, w, h, nr_seite[n])


def querverweise_verlinken(seiten):
    """Every cross-reference arrow becomes a clickable area that jumps to the page holding its
    counterpart (same text, the other kind: outgoing <-> incoming). seiten: list of PdfSeite."""
    gegen = {"abgehend": "ankommend", "ankommend": "abgehend"}
    nach_text = {}
    for i, sp in enumerate(seiten):
        for text, art, _x, _y, _w, _h in getattr(sp, "qv_boxen", []):
            nach_text.setdefault((text, art), []).append(i)
    for i, sp in enumerate(seiten):
        for text, art, x, y, w, h in getattr(sp, "qv_boxen", []):
            ziele = [j for j in nach_text.get((text, gegen.get(art, art)), []) if j != i]
            if ziele:
                sp.verweis(x, y, max(w, 2.0), max(h, 2.0), ziele[0])


def pdf_mehrseitig_erzeugen(kontexte, quelle, farbig, vp_rahmen):
    """Several sheets into ONE PDF file (one page per sheet/layout).

    kontexte: list of (display_name, ctx); ctx offers the same attributes
              as `app` in pdf_erzeugen.
    Returns: (pdf_bytes, skipped_names)
    """
    seiten, uebersprungen, marken, nr_seite = [], [], [], {}
    for name, ctx in kontexte:
        try:
            # Report sheets (lists, cover sheet) live in the layout
            q = "layout" if getattr(ctx, "bericht", None) else quelle
            if q == "layout" and not getattr(ctx, "bericht", None) and _layout_leer_modell_da(ctx):
                q = "modell"                    # nothing was set up on paper: print the drawing itself
            if q == "modell" and not getattr(ctx, "bericht", None) and not ctx.elemente:
                uebersprungen.append(name)      # an empty drawing sheet is skipped and reported
                continue
            seiten.append(pdf_seite_erzeugen(ctx, q, farbig, vp_rahmen))
            marken.append((name, len(seiten) - 1))          # one bookmark per page
            m = re.match(r"\s*(\d+)\s", name)
            if m:
                nr_seite.setdefault(int(m.group(1)), len(seiten) - 1)
        except Exception:
            uebersprungen.append(name)
    if not seiten:
        raise ValueError(tr("msg.druckp.keine_seiten"))
    querverweise_verlinken(seiten)
    inhalt_verlinken(seiten, nr_seite)
    return pdf_mehrseitig(seiten, lesezeichen=marken), uebersprungen


def pdf_senden(pfad, drucken):
    try:
        if sys.platform.startswith("win"):
            os.startfile(pfad, "print" if drucken else "open")
        elif sys.platform == "darwin":
            subprocess.run(["lpr", os.path.abspath(pfad)] if drucken else ["open", os.path.abspath(pfad)],
                           check=True)
        else:
            subprocess.run(["lpr", os.path.abspath(pfad)] if drucken else ["xdg-open", os.path.abspath(pfad)],
                           check=True)
    except Exception as ex:
        messagebox.showwarning(
            (tr("txt.0250")),
            (tr("txt.0251", p0=ex, p1=pfad)))
