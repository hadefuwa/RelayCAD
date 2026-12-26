# -*- coding: utf-8 -*-
"""
relaycad/fileio/svg.py - SVG output (NO Tkinter, BSD-3-Clause).

SvgSeite draws with the same calls as the PDF page (core.PdfSeite), so a sheet looks the same in
both: pass it as `seite_klasse` to pdf.pdf_seite_erzeugen. Page coordinates are mm with the origin
bottom left; SVG counts from the top, so y is flipped here.
"""

import math
from xml.sax.saxutils import escape, quoteattr

from relaycad.model.core import (PdfSeite, NORMSCHRIFT, CAD_VERSALHOEHE, TEXT_ZEILE, pdf_textbreite)
from relaycad.fileio.pdf import pdf_seite_erzeugen, _layout_leer_modell_da


class SvgSeite(PdfSeite):
    def __init__(self, breite_mm, hoehe_mm):
        super().__init__(breite_mm, hoehe_mm)
        self._clips = 0

    def _punkte(self, pts):
        return " ".join("%.3f,%.3f" % (x, self.h - y) for x, y in pts)

    def clip_start(self, x1, y1, x2, y2):
        self._clips += 1
        cid = "c%d" % self._clips
        self.ops.append('<clipPath id="%s"><rect x="%.3f" y="%.3f" width="%.3f" height="%.3f"/></clipPath>'
                        '<g clip-path="url(#%s)">' % (cid, x1, self.h - y2, x2 - x1, y2 - y1, cid))

    def clip_ende(self):
        self.ops.append("</g>")

    def linie(self, pts, breite, farbe="#000000", dash=None, geschlossen=False):
        if len(pts) < 2:
            return
        strich = ' stroke-dasharray="%s"' % ",".join("%.3f" % d for d in dash) if dash else ""
        self.ops.append('<%s points="%s" fill="none" stroke=%s stroke-width="%.3f"%s/>'
                        % ("polygon" if geschlossen else "polyline", self._punkte(pts),
                           quoteattr(farbe), max(breite, 0.02), strich))

    def flaeche(self, pts, farbe="#000000"):
        if len(pts) >= 3:
            self.ops.append('<polygon points="%s" fill=%s/>' % (self._punkte(pts), quoteattr(farbe)))

    def text(self, x, y, inhalt, hoehe, winkel=0.0, farbe="#000000", mitte=False, fett=False, familie=None):
        a = math.radians(winkel)
        ex, ey = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        zeilen = inhalt.split("\n") or [""]
        fs = hoehe / CAD_VERSALHOEHE
        for i, z in enumerate(zeilen):
            up = (len(zeilen) - 1 - i) * TEXT_ZEILE * hoehe
            ox, oy = x + ey[0] * up, y + ey[1] * up
            if mitte:
                w = pdf_textbreite(z, fs, fett, familie)
                ox -= ex[0] * w / 2 + ey[0] * hoehe / 2
                oy -= ex[1] * w / 2 + ey[1] * hoehe / 2
            if familie and NORMSCHRIFT.ist_normschrift(familie):
                sb = NORMSCHRIFT.strichbreite(hoehe, fett)
                for zug in NORMSCHRIFT.zuege_welt(z, ox, oy, hoehe, winkel, NORMSCHRIFT.ist_kursiv(familie)):
                    self.linie(zug, sb, farbe)
                continue
            schrift = "%s, Helvetica, Arial, sans-serif" % familie if familie else "Helvetica, Arial, sans-serif"
            drehung = ' transform="rotate(%.3f %.3f %.3f)"' % (-winkel, ox, self.h - oy) if winkel else ""
            self.ops.append('<text x="%.3f" y="%.3f" font-family=%s font-size="%.3f"%s fill=%s%s>%s</text>'
                            % (ox, self.h - oy, quoteattr(schrift), fs, ' font-weight="bold"' if fett else "",
                               quoteattr(farbe), drehung, escape(z)))

    def bild(self, x, y, breite, hoehe, daten, format, pw, ph):
        self.ops.append('<image x="%.3f" y="%.3f" width="%.3f" height="%.3f" preserveAspectRatio="none" '
                        'href="data:image/%s;base64,%s"/>'
                        % (x, self.h - y - hoehe, breite, hoehe, "jpeg" if format == "jpeg" else "png",
                           "".join(str(daten).split())))

    def als_text(self):
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g" '
                'stroke-linecap="round" stroke-linejoin="round">\n'
                '<rect width="%g" height="%g" fill="#ffffff"/>\n%s\n</svg>\n'
                % (self.b, self.h, self.b, self.h, self.b, self.h, "\n".join(self.ops)))


def svg_erzeugen(ctx, quelle="modell", farbig=True, vp_rahmen=False):
    """The SVG text of one sheet (ctx: what pdf.pdf_erzeugen takes)."""
    q = "layout" if getattr(ctx, "bericht", None) else quelle
    if q == "layout" and not getattr(ctx, "bericht", None) and _layout_leer_modell_da(ctx):
        q = "modell"
    return pdf_seite_erzeugen(ctx, q, farbig, vp_rahmen, seite_klasse=SvgSeite).als_text()


def svg_schreiben(pfad, ctx, quelle="modell", farbig=True, vp_rahmen=False):
    text = svg_erzeugen(ctx, quelle, farbig, vp_rahmen)
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
