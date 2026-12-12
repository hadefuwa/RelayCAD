# -*- coding: utf-8 -*-
"""Converter: QElectroTech / FaseCAD elements (.elmt) -> RelayCAD blocks (.relayblock).

    python tools/import_elmt.py SOURCE [SOURCE ...] --out import_staging
        --commit 7d2d831 [--role auto|haupt|hilfs] [--allow-no-pins] [--limit N]

SOURCE is a folder (searched recursively) or single .elmt files. The converted blocks are written
to a STAGING folder, never straight into symbols/: look at preview.html, fix what is wrong, then
move the good ones into the symbols folders by hand.

Next to the blocks the tool writes
  credits.json   one entry per converted symbol (source file, author, licence, commit)
  preview.html   contact sheet of what was produced, for reviewing by eye
and prints a summary of what was skipped and why.

LICENCE. The QElectroTech collection (and FaseCAD's elements) is CC BY 3.0 with extra terms
(elements/ELEMENTS.LICENSE): redistribution outside a diagram needs attribution, and using the
files as sample data for building machine learning models is NOT permitted. This script only
converts file formats. Do not feed the source files to an AI tool that learns from its input.
credits.json is the raw material for THIRD_PARTY_SYMBOLS.md. See docs/RESEARCH_SOURCES.md.

Conventions of the result (same as tools/make_symbols.py): vertical symbols, y up, millimetres,
line weight 0.35, pin radius 0.5, text height about 2 mm. QElectroTech draws a pole pitch of
20 units and pins on a 10-unit grid; RelayCAD uses a 5 mm pole pitch and a 2.5 mm pin grid, so the
default scale is 0.25 mm per unit (a 3-pole breaker then comes out as wide as ours). y is flipped.
Imported symbols are about 10 mm between pins where ours are 15 mm; that only changes the length
of the wire in between.
"""
import argparse
import html
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from relaycad.model.core import (BlockDefinition, Bogen, ElektroMaske, Kreis, Linie, Polylinie,
                                 Rechteck, Schraffur, Text, Verbindungspunkt, vp_tags_eindeutig)
from relaycad.model.blocks import block_speichern, vorschlag_dateiname
import symbol_dupes

STYLE = dict(layer="0", farbe="#c29bff", linientyp="Volllinie (schmal)", eig_farbe=True)
DASH = dict(STYLE, linientyp="Strichlinie (verdeckt)")
W = 0.35
ORIENT = {"n": 90, "s": 270, "e": 0, "w": 180}      # side of the element the wire leaves on


def snap(v, step=2.5):
    return round(v / step) * step


def grid_origin(values, step=2.5):
    """Origin along one axis: the centre of the pins on the grid, or, if that leaves a pin off the
    grid (pins sit at odd multiples of half a step), the pin coordinate nearest the centre."""
    lo, hi = min(values), max(values)
    c = snap((lo + hi) / 2.0, step)
    if all(abs(round((v - c) / step) * step - (v - c)) < 0.01 for v in values):
        return c
    best = min(values, key=lambda v: abs(v - (lo + hi) / 2.0))
    return best


class Skipped(Exception):
    pass


class Converter:
    def __init__(self, scale=0.25, role="auto", allow_no_pins=False):
        self.s = scale
        self.role = role
        self.allow_no_pins = allow_no_pins

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _f(e, key, default=0.0):
        try:
            return float(e.get(key, default))
        except (TypeError, ValueError):
            return float(default)

    @staticmethod
    def _style(e):
        d = {}
        for part in (e.get("style") or "").split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                d[k.strip()] = v.strip()
        return d

    def _pt(self, x, y):
        return (x * self.s, -y * self.s)

    def _kw(self, st):
        return DASH if st.get("line-style", "normal") != "normal" else STYLE

    def _ellipse_pts(self, cx, cy, rx, ry, a0=0.0, a1=360.0, n=48):
        """Points of an ellipse or elliptic arc in RelayCAD coordinates (y up, degrees ccw)."""
        steps = max(8, int(n * abs(a1 - a0) / 360.0))
        out = []
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            out.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        return out

    # ------------------------------------------------------------------ one element
    def convert(self, path):
        root = ET.parse(path).getroot()
        if root.tag != "definition":
            raise Skipped("not an element definition")
        names = {n.get("lang"): (n.text or "").strip() for n in root.findall("./names/name")}
        name = names.get("en") or names.get("de") or next(iter(names.values()), "") or \
            os.path.splitext(os.path.basename(path))[0]
        name_de = names.get("de") or name        # the stored block name is German (see blocks.anzeigename)
        info = (root.findtext("informations") or "").strip()
        desc = root.find("description")
        if desc is None:
            raise Skipped("no description")

        el, pins, notes = [], [], []
        for e in desc:
            tag, st = e.tag, self._style(e)
            kw = self._kw(st)
            fill = st.get("filling", "none")
            if st.get("line-style", "normal") not in ("normal", "dashed"):
                notes.append("line style %s drawn dashed" % st["line-style"])
            if fill not in ("none", "black", "white"):
                notes.append("hatch fill %s ignored" % fill)
            if tag == "line":
                p1 = self._pt(self._f(e, "x1"), self._f(e, "y1"))
                p2 = self._pt(self._f(e, "x2"), self._f(e, "y2"))
                if p1 != p2:
                    el.append(Linie(p1[0], p1[1], p2[0], p2[1], staerke=W, **kw))
            elif tag == "polygon":
                pts, i = [], 1
                while e.get("x%d" % i) is not None and e.get("y%d" % i) is not None:
                    pts.append(self._pt(self._f(e, "x%d" % i), self._f(e, "y%d" % i)))
                    i += 1
                closed = e.get("closed", "true") == "true"
                if len(pts) >= 2:
                    if fill == "black" and closed and len(pts) >= 3:
                        el.append(Schraffur(pts, muster="solid", staerke=None, **STYLE))
                    else:
                        el.append(Polylinie(pts, geschlossen=closed, staerke=W, **kw))
            elif tag == "rect":
                x, y = self._f(e, "x"), self._f(e, "y")
                w, h = self._f(e, "width"), self._f(e, "height")
                a, b = self._pt(x, y), self._pt(x + w, y + h)
                if fill == "black":
                    el.append(Schraffur([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])],
                                        muster="solid", staerke=None, **STYLE))
                else:
                    el.append(Rechteck(a[0], a[1], b[0], b[1], staerke=W, **kw))
            elif tag in ("ellipse", "arc"):
                x, y = self._f(e, "x"), self._f(e, "y")
                w, h = self._f(e, "width"), self._f(e, "height")
                c = self._pt(x + w / 2.0, y + h / 2.0)
                rx, ry = abs(w) * self.s / 2.0, abs(h) * self.s / 2.0
                circle = abs(rx - ry) < 1e-6
                if tag == "ellipse":
                    if fill == "black":
                        el.append(Schraffur(self._ellipse_pts(c[0], c[1], rx, ry, n=36),
                                            muster="solid", staerke=None, **STYLE))
                    elif circle:
                        el.append(Kreis(c[0], c[1], rx, staerke=W, **kw))
                    else:
                        el.append(Polylinie(self._ellipse_pts(c[0], c[1], rx, ry)[:-1],
                                            geschlossen=True, staerke=W, **kw))
                else:
                    a0 = self._f(e, "start")
                    span = self._f(e, "angle")
                    a1 = a0 + span
                    if span < 0:
                        a0, a1 = a1, a0
                    if circle:
                        el.append(Bogen(c[0], c[1], rx, a0 % 360.0,
                                        a0 % 360.0 + (a1 - a0), staerke=W, **kw))
                    else:
                        notes.append("elliptic arc approximated by a polyline")
                        el.append(Polylinie(self._ellipse_pts(c[0], c[1], rx, ry, a0, a1),
                                            geschlossen=False, staerke=W, **kw))
            elif tag == "text":
                txt = e.get("text") or e.findtext("text") or ""
                if txt.strip():
                    size = 9.0
                    m = re.match(r"[^,]*,\s*([0-9.]+)", e.get("font") or "")
                    if m:
                        size = float(m.group(1))
                    p = self._pt(self._f(e, "x"), self._f(e, "y"))
                    el.append(Text(p[0], p[1], txt, round(max(1.5, size * 0.28), 1), 0.0, "Arial",
                                   "oben_links", staerke=None, **STYLE))
            elif tag == "terminal":
                p = self._pt(self._f(e, "x"), self._f(e, "y"))
                pins.append((p, e.get("name") or str(len(pins) + 1), ORIENT.get(e.get("orientation", "n"), 90)))
            elif tag == "dynamic_text":
                continue                      # replaced by the device mask
            else:
                notes.append("unknown element <%s> skipped" % tag)

        if not pins and not self.allow_no_pins:
            raise Skipped("no connection points (a graphical part, not a device)")
        if not el:
            raise Skipped("no geometry")

        # origin: centre of the pins (or of the drawing when there are none), on the 2.5 mm grid
        pts = [p for p, _n, _a in pins] or []
        if not pts:
            xs, ys = [], []
            for x in el:
                for attr in ("x1", "x2", "cx"):
                    if hasattr(x, attr):
                        xs.append(getattr(x, attr))
                for attr in ("y1", "y2", "cy"):
                    if hasattr(x, attr):
                        ys.append(getattr(x, attr))
            pts = [(min(xs or [0]), min(ys or [0])), (max(xs or [0]), max(ys or [0]))]
        ox = grid_origin([p[0] for p in pts]) if pins else snap((min(p[0] for p in pts) + max(p[0] for p in pts)) / 2.0)
        oy = grid_origin([p[1] for p in pts]) if pins else snap((min(p[1] for p in pts) + max(p[1] for p in pts)) / 2.0)
        self._shift(el, -ox, -oy)

        for (p, pname, ang) in pins:
            el.append(Verbindungspunkt(p[0] - ox, p[1] - oy, pname, 2.0, 0.0, "Arial", None,
                                       tag="VP", prompt="Pin " + pname, wert=pname, sichtbar=True,
                                       radius=0.5, richtungen=[ang], text_dx=0.0, staerke=0.25,
                                       **STYLE))
        if pins:
            geo_xs = []
            for x in el:
                for attr in ("x1", "x2", "cx"):
                    if hasattr(x, attr) and not isinstance(x, Verbindungspunkt):
                        geo_xs.append(getattr(x, attr))
            mx = snap(min(geo_xs or [0.0]) - 1.5, 0.5)
            role = self.role if self.role != "auto" else self._role(root, names, pins)
            el.append(ElektroMaske(mx, 0.0, {"IND": "IND", "MAN": "MAN", "TYP": "TYP", "PER": "PER"},
                                   rolle=role, staerke=None, **STYLE))
        vp_tags_eindeutig(el)
        if any(abs(round(v / 2.5) * 2.5 - v) > 0.01 for p, _n, _a in pins
               for v in (p[0] - ox, p[1] - oy)):
            notes.append("pin off the 2.5 mm grid")
        return {
            "name": name,
            "name_de": name_de,
            "block": BlockDefinition(name_de, (0.0, 0.0), el),
            "author": (info.split("\n")[0] if info else "").strip(),
            "info": info,
            "uuid": (root.find("uuid").get("uuid") if root.find("uuid") is not None else ""),
            "pins": [n for _p, n, _a in pins],
            "notes": sorted(set(notes)),
        }

    @staticmethod
    def _role(root, names, pins):
        """Guess main or auxiliary device. A contact (state NO/NC/SW in the kind information, or
        a name with 'contact') is an auxiliary device; everything else a main device. Check by eye."""
        kinds = {k.get("name"): (k.text or "") for k in root.findall(".//kindInformation")}
        n = " ".join(v for v in names.values()).lower()
        if kinds.get("state") in ("NO", "NC", "SW") or "contact" in n or "kontakt" in n:
            return "hilfs"
        return "haupt"

    @staticmethod
    def _shift(elements, dx, dy):
        for x in elements:
            for a in ("x1", "x2", "cx", "x"):
                if hasattr(x, a):
                    setattr(x, a, getattr(x, a) + dx)
            for a in ("y1", "y2", "cy", "y"):
                if hasattr(x, a):
                    setattr(x, a, getattr(x, a) + dy)
            if hasattr(x, "punkte"):
                x.punkte = [(px + dx, py + dy) for px, py in x.punkte]


# ---------------------------------------------------------------------- preview
def svg_of(defn, px=6.0):
    els = defn.elemente
    xs, ys = [], []

    def add(x, y):
        xs.append(x)
        ys.append(y)
    for e in els:
        if isinstance(e, Linie):
            add(e.x1, e.y1)
            add(e.x2, e.y2)
        elif isinstance(e, (Kreis, Bogen)):
            add(e.cx - e.r, e.cy - e.r)
            add(e.cx + e.r, e.cy + e.r)
        elif isinstance(e, Rechteck):
            add(e.x1, e.y1)
            add(e.x2, e.y2)
        elif isinstance(e, (Polylinie, Schraffur)):
            for p in e.punkte:
                add(*p)
        elif isinstance(e, (Verbindungspunkt, Text, ElektroMaske)):
            add(e.x, e.y)
    if not xs:
        return ""
    x0, x1, y0, y1 = min(xs) - 4, max(xs) + 4, min(ys) - 4, max(ys) + 4
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%g %g %g %g">'
             % (max(40, (x1 - x0) * px), max(40, (y1 - y0) * px), x0, -y1, x1 - x0, y1 - y0)]
    line = 'stroke="#222" stroke-width="0.35" fill="none" stroke-linecap="round"'
    for e in els:
        dash = ' stroke-dasharray="1.5 1"' if getattr(e, "linientyp", "").startswith("Strich") else ""
        if isinstance(e, Linie):
            parts.append('<line x1="%g" y1="%g" x2="%g" y2="%g" %s%s/>' % (e.x1, -e.y1, e.x2, -e.y2, line, dash))
        elif isinstance(e, Kreis):
            parts.append('<circle cx="%g" cy="%g" r="%g" %s%s/>' % (e.cx, -e.cy, e.r, line, dash))
        elif isinstance(e, Bogen):
            a0, a1 = math.radians(e.start), math.radians(e.ende)
            p0 = (e.cx + e.r * math.cos(a0), -(e.cy + e.r * math.sin(a0)))
            p1 = (e.cx + e.r * math.cos(a1), -(e.cy + e.r * math.sin(a1)))
            large = 1 if abs(e.ende - e.start) % 360 > 180 else 0
            parts.append('<path d="M%g %g A%g %g 0 %d 0 %g %g" %s%s/>'
                         % (p0[0], p0[1], e.r, e.r, large, p1[0], p1[1], line, dash))
        elif isinstance(e, Rechteck):
            parts.append('<rect x="%g" y="%g" width="%g" height="%g" %s%s/>'
                         % (min(e.x1, e.x2), -max(e.y1, e.y2), abs(e.x2 - e.x1), abs(e.y2 - e.y1), line, dash))
        elif isinstance(e, Polylinie):
            pts = " ".join("%g,%g" % (x, -y) for x, y in e.punkte)
            parts.append('<%s points="%s" %s%s/>' % ("polygon" if e.geschlossen else "polyline", pts, line, dash))
        elif isinstance(e, Schraffur):
            pts = " ".join("%g,%g" % (x, -y) for x, y in e.punkte)
            parts.append('<polygon points="%s" fill="#222"/>' % pts)
        elif isinstance(e, Text):
            parts.append('<text x="%g" y="%g" font-size="%g" font-family="sans-serif" fill="#06c">%s</text>'
                         % (e.x, -e.y + e.hoehe, e.hoehe, html.escape(e.inhalt)))
        elif isinstance(e, Verbindungspunkt):
            parts.append('<circle cx="%g" cy="%g" r="0.7" fill="#d22"/><text x="%g" y="%g" font-size="1.8" '
                         'fill="#d22" font-family="sans-serif">%s</text>'
                         % (e.x, -e.y, e.x + 1.0, -e.y - 0.8, html.escape(str(e.inhalt or ""))))
        elif isinstance(e, ElektroMaske):
            parts.append('<rect x="%g" y="%g" width="9" height="5" fill="none" stroke="#2a2" '
                         'stroke-width="0.25" stroke-dasharray="1 1"/>' % (e.x - 9, -e.y - 5))
    parts.append("</svg>")
    return "".join(parts)


def write_preview(out, items):
    rows = []
    for it in items:
        rows.append('<div class="c">%s<div class="n">%s</div><div class="s">%s<br>pins: %s%s</div></div>' % (
            it["svg"], html.escape(it["name"]), html.escape(it["source"]),
            html.escape(", ".join(it["pins"]) or "none"),
            ("<br><i>" + html.escape("; ".join(it["notes"])) + "</i>") if it["notes"] else ""))
    page = ('<!doctype html><meta charset="utf-8"><title>Import preview</title><style>'
            'body{font:13px sans-serif;background:#fafafa}.c{display:inline-block;vertical-align:top;'
            'width:230px;margin:6px;padding:6px;background:#fff;border:1px solid #ccc}'
            '.n{font-weight:bold;margin-top:4px}.s{color:#666;font-size:11px;word-break:break-all}</style>'
            '<h2>Converted symbols: %d</h2><p>Black = geometry, red = pins, green dashes = device mask, '
            'blue = static text. Check each against the IEC shape before using it.</p>%s' % (len(items), "".join(rows)))
    with open(os.path.join(out, "preview.html"), "w", encoding="utf-8") as f:
        f.write(page)


# ---------------------------------------------------------------------- main
def collect(sources):
    files = []
    for s in sources:
        if os.path.isdir(s):
            for d, _dirs, fs in os.walk(s):
                files += [os.path.join(d, f) for f in fs if f.lower().endswith(".elmt")]
        elif s.lower().endswith(".elmt"):
            files.append(s)
    return sorted(files)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--out", default="import_staging")
    ap.add_argument("--scale", type=float, default=0.25, help="mm per source unit (default 0.25)")
    ap.add_argument("--role", default="auto", choices=("auto", "haupt", "hilfs"))
    ap.add_argument("--allow-no-pins", action="store_true", help="also convert parts without connection points")
    ap.add_argument("--limit", type=int, default=0, help="stop after N converted symbols (0 = all)")
    ap.add_argument("--commit", default="", help="commit of the source clone, for credits.json")
    ap.add_argument("--source-name", default="QElectroTech elements (via FaseCAD)")
    ap.add_argument("--licence", default="CC BY 3.0 (see ELEMENTS.LICENSE; no machine-learning use)")
    ap.add_argument("--skip-duplicates", action="store_true",
                    help="do not write symbols that look like ones already in symbols/ (level 'likely')")
    ap.add_argument("--existing", default="", help="library folder to compare with (default: symbols/)")
    ap.add_argument("--base", default="", help="folder the source paths in credits are relative to")
    a = ap.parse_args(argv)

    conv = Converter(a.scale, a.role, a.allow_no_pins)
    os.makedirs(a.out, exist_ok=True)
    credits, preview, skipped, used = [], [], {}, set()
    index = symbol_dupes.load_index(a.existing or None)
    base = a.base or (a.sources[0] if os.path.isdir(a.sources[0]) else os.path.dirname(a.sources[0]))
    for f in collect(a.sources):
        rel = os.path.relpath(f, base).replace("\\", "/")
        try:
            r = conv.convert(f)
        except Skipped as ex:
            skipped.setdefault(str(ex), []).append(rel)
            continue
        except Exception as ex:                      # a bad file must not stop the run
            skipped.setdefault("error: %s" % ex, []).append(rel)
            continue
        similar = symbol_dupes.find_similar(index, [r["name"], r["name_de"]], r["pins"])
        if a.skip_duplicates and any(lv == "likely" for lv, _p in similar):
            skipped.setdefault("already in the library (likely)", []).append("%s -> %s" % (rel, similar[0][1]))
            continue
        sub = os.path.dirname(rel).split("/")[-1] or "root"
        folder = os.path.join(a.out, sub)
        os.makedirs(folder, exist_ok=True)
        fname = vorschlag_dateiname(r["name"])
        n = 2
        while os.path.join(folder, fname).lower() in used:
            fname = vorschlag_dateiname("%s (%d)" % (r["name"], n))
            n += 1
        used.add(os.path.join(folder, fname).lower())
        block_speichern(os.path.join(folder, fname), r["block"])
        credits.append({"symbol": "%s/%s" % (sub, fname), "source": a.source_name, "source_file": rel,
                        "commit": a.commit, "author": r["author"], "licence": a.licence,
                        "element_uuid": r["uuid"], "similar_to": ["%s: %s" % x for x in similar], "changes": "converted to RelayCAD format, scaled %.2f mm/unit"
                        % a.scale, "notes": r["notes"]})
        preview.append({"name": r["name"], "source": rel, "pins": r["pins"],
                        "notes": r["notes"] + (["similar: " + "; ".join("%s %s" % x for x in similar)] if similar else []),
                        "svg": svg_of(r["block"])})
        if a.limit and len(credits) >= a.limit:
            break
    with open(os.path.join(a.out, "credits.json"), "w", encoding="utf-8") as f:
        json.dump(credits, f, indent=1, ensure_ascii=False)
    write_preview(a.out, preview)
    print("converted %d symbols into %s" % (len(credits), a.out))
    for why, files in sorted(skipped.items()):
        print("skipped %4d  %s" % (len(files), why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
