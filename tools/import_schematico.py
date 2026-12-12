# -*- coding: utf-8 -*-
"""Converter: Schematico symbol tables (TypeScript) -> RelayCAD blocks (.relayblock).

    python tools/import_schematico.py <Schematico>/src/model/StandardIecSymbols.ts [more .ts files]
        --out import_staging --commit 994201e [--skip-duplicates]

Schematico (MIT, "Copyright (c) 2026 Schematico contributors") defines its symbols as TypeScript
objects: id, German name, category, device-letter prefix, pins (x, y, direction) and an SVG
fragment on an 8-unit grid. This script reads those literals as text (it does not run any code of
theirs), converts the SVG fragment to our elements and writes, like tools/import_elmt.py, a STAGING
folder with the blocks, credits.json and preview.html. Nothing goes into symbols/ by itself.

8 source units = 2.5 mm (a 48-unit symbol becomes 15 mm, our usual pin distance), y is flipped,
pins keep their grid, the block is centred on its pins, a device mask with the prefix as IND is
added. The block name stays German as in Schematico (our library stores German names and shows the
file name, taken from the id, in other languages).

Only the hand-coded symbols of the three files are meant to be used. Schematico's catalogue
folder holds imported manufacturer/CAD data of unclear origin: do not point this tool at it.
"""
import argparse
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import symbol_dupes  # noqa: E402
from import_elmt import DASH, STYLE, W, Converter, grid_origin, snap, svg_of, write_preview  # noqa: E402
from relaycad.model.blocks import block_speichern, vorschlag_dateiname  # noqa: E402
from relaycad.model.core import (BlockDefinition, Bogen, ElektroMaske, Kreis, Linie, Polylinie,  # noqa: E402
                                 Rechteck, Schraffur, Text, Verbindungspunkt, vp_tags_eindeutig)

K = 2.5 / 8.0
DIRS = {"top": 90, "bottom": 270, "left": 180, "right": 0}
ANCHOR = {"start": "unten_links", "middle": "unten_zentriert", "end": "unten_rechts"}


# ---------------------------------------------------------------------- reading the TypeScript
def _skip_string(s, i):
    q = s[i]
    i += 1
    while i < len(s):
        if s[i] == "\\":
            i += 2
            continue
        if s[i] == q:
            return i + 1
        i += 1
    return i


def _match(s, i, open_c, close_c):
    """Index after the bracket that closes the one at s[i], ignoring strings and comments."""
    depth = 0
    while i < len(s):
        c = s[i]
        if c in "'\"`":
            i = _skip_string(s, i)
            continue
        if s.startswith("//", i):
            i = s.find("\n", i)
            i = len(s) if i < 0 else i
            continue
        if s.startswith("/*", i):
            i = s.find("*/", i) + 2
            continue
        if c == open_c:
            depth += 1
        elif c == close_c:
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return -1


def objects(text):
    """The top-level { ... } objects of every exported array in the file."""
    out = []
    for m in re.finditer(r"export const \w+\s*:\s*SymbolDefinition\[\]\s*=\s*\[", text):
        start = m.end() - 1
        end = _match(text, start, "[", "]")
        i = start + 1
        while i < end:
            c = text[i]
            if c in "'\"`":
                i = _skip_string(text, i)
            elif text.startswith("//", i):
                i = text.find("\n", i)
                i = end if i < 0 else i
            elif text.startswith("/*", i):
                i = text.find("*/", i) + 2
            elif c == "{":
                j = _match(text, i, "{", "}")
                out.append(text[i:j])
                i = j
            else:
                i += 1
    return out


def _field(src, key, kind="str"):
    m = re.search(r"\b%s:\s*(?:'([^']*)'|\"([^\"]*)\"|(-?[\d.]+))" % key, src)
    if not m:
        return None
    v = m.group(1) if m.group(1) is not None else (m.group(2) if m.group(2) is not None else m.group(3))
    return float(v) if kind == "num" else v


def parse_object(obj):
    head_end = obj.find("pins:")
    if head_end < 0:
        raise ValueError("no pins")
    head = obj[:head_end]
    sym = {k: _field(head, k) for k in ("id", "name", "category", "standard", "defaultBmkPrefix")}
    sym["description"] = _field(obj, "description")
    if not sym["id"]:
        raise ValueError("no id")
    b0 = obj.find("[", head_end)
    b1 = _match(obj, b0, "[", "]")
    pins = []
    for pm in re.finditer(r"\{[^{}]*\}", obj[b0:b1]):
        p = pm.group(0)
        x, y = _field(p, "x", "num"), _field(p, "y", "num")
        if x is None or y is None:
            raise ValueError("pin without position")
        pins.append({"name": _field(p, "name") or _field(p, "id") or "", "x": x, "y": y,
                     "dir": _field(p, "direction") or "top"})
    m = re.search(r"svgContent:\s*`(.*?)`", obj, re.S)
    if not m:
        raise ValueError("no svgContent")
    if "${" in m.group(1):
        raise ValueError("svgContent is computed")
    ip = re.search(r"insertionPoint:\s*\{\s*x:\s*(-?[\d.]+)\s*,\s*y:\s*(-?[\d.]+)", obj)
    if not pins and ip:                       # installation plan symbol: one wall connection point
        pins = [{"name": "1", "x": float(ip.group(1)), "y": float(ip.group(2)), "dir": "top", "added": True}]
    sym["pins"], sym["svg"] = pins, m.group(1)
    return sym


# ---------------------------------------------------------------------- SVG -> elements
def _num(e, key, default=0.0):
    try:
        return float(e.get(key, default))
    except (TypeError, ValueError):
        return float(default)


def _filled(e, inherited="none"):
    f = e.get("fill", inherited)
    return f not in ("none", "transparent", "white", "#fff", "#ffffff")


def _path_points(d, notes):
    """Absolute path commands M L A Q T Z -> list of subpaths [(points, closed, single_arc)]."""
    toks = re.findall(r"[MLAQTZmlaqtz]|-?\d*\.?\d+(?:e-?\d+)?", d)
    subs, cur, closed, i, pos, last_ctrl = [], [], False, 0, (0.0, 0.0), None
    arcs = []
    other = 0                                  # segments that are not arcs in this subpath

    def flush():
        nonlocal cur, closed, arcs, other
        if len(cur) >= 2:
            subs.append((cur, closed, arcs if len(arcs) == 1 and other == 0 else []))
        cur, closed, arcs, other = [], False, [], 0
    cmd = None
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                closed = True
                flush()
            continue

        def take(n):
            nonlocal i
            v = [float(x) for x in toks[i:i + n]]
            i += n
            return v
        if cmd in ("M", "m"):
            flush()
            x, y = take(2)
            pos = (x, y) if cmd == "M" else (pos[0] + x, pos[1] + y)
            cur = [pos]
            cmd = "L" if cmd == "M" else "l"
        elif cmd in ("L", "l"):
            x, y = take(2)
            pos = (x, y) if cmd == "L" else (pos[0] + x, pos[1] + y)
            cur.append(pos)
            other += 1
        elif cmd in ("A", "a"):
            rx, ry, rot, large, sweep, x, y = take(7)
            end = (x, y) if cmd == "A" else (pos[0] + x, pos[1] + y)
            arcs.append((pos, end, rx, ry, rot, int(large), int(sweep)))
            cur.extend(_arc_points(pos, end, rx, ry, rot, int(large), int(sweep)))
            pos = end
        elif cmd in ("Q", "q"):
            cx, cy, x, y = take(4)
            c = (cx, cy) if cmd == "Q" else (pos[0] + cx, pos[1] + cy)
            end = (x, y) if cmd == "Q" else (pos[0] + x, pos[1] + y)
            other += 1
            for s in range(1, 9):
                u = s / 8.0
                cur.append(((1 - u) ** 2 * pos[0] + 2 * (1 - u) * u * c[0] + u * u * end[0],
                            (1 - u) ** 2 * pos[1] + 2 * (1 - u) * u * c[1] + u * u * end[1]))
            last_ctrl, pos = c, end
        elif cmd in ("T", "t"):
            x, y = take(2)
            end = (x, y) if cmd == "T" else (pos[0] + x, pos[1] + y)
            c = (2 * pos[0] - last_ctrl[0], 2 * pos[1] - last_ctrl[1]) if last_ctrl else pos
            other += 1
            for s in range(1, 9):
                u = s / 8.0
                cur.append(((1 - u) ** 2 * pos[0] + 2 * (1 - u) * u * c[0] + u * u * end[0],
                            (1 - u) ** 2 * pos[1] + 2 * (1 - u) * u * c[1] + u * u * end[1]))
            last_ctrl, pos = c, end
        else:
            notes.append("path command %s not handled" % cmd)
            break
    flush()
    return subs


def _arc_center(p0, p1, rx, ry, phi, large, sweep):
    """SVG endpoint arc -> (cx, cy, rx, ry, theta1, dtheta) in SVG coordinates (radians)."""
    x1, y1 = p0
    x2, y2 = p1
    if rx == 0 or ry == 0 or p0 == p1:
        return None
    rx, ry = abs(rx), abs(ry)
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    dx, dy = (x1 - x2) / 2.0, (y1 - y2) / 2.0
    x1p, y1p = c * dx + s * dy, -s * dx + c * dy
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0.0, num / den)) * (-1 if large == sweep else 1)
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = c * cxp - s * cyp + (x1 + x2) / 2.0
    cy = s * cxp + c * cyp + (y1 + y2) / 2.0

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a
    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi
    return cx, cy, rx, ry, t1, dt


def _arc_points(p0, p1, rx, ry, rot, large, sweep, n=12):
    g = _arc_center(p0, p1, rx, ry, rot, large, sweep)
    if not g:
        return [p1]
    cx, cy, rx, ry, t1, dt = g
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = []
    for i in range(1, max(2, int(n * abs(dt) / (math.pi / 2))) + 1):
        t = t1 + dt * i / max(2, int(n * abs(dt) / (math.pi / 2)))
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + c * x - s * y, cy + s * x + c * y))
    pts[-1] = p1
    return pts


def convert_svg(svg, notes):
    root = ET.fromstring('<svg xmlns:x="x">%s</svg>' % svg)
    out = []

    def P(x, y):
        return (x * K, -y * K)

    def walk(parent, inherited_fill="none", inherited_dash=False):
        for e in parent:
            tag = e.tag.split("}")[-1]
            fill = e.get("fill", inherited_fill)
            dash = bool(e.get("stroke-dasharray")) or inherited_dash
            kw = DASH if dash else STYLE
            filled = fill not in ("none", "transparent")
            if tag == "g":
                walk(e, fill, dash)
            elif tag == "line":
                a, b = P(_num(e, "x1"), _num(e, "y1")), P(_num(e, "x2"), _num(e, "y2"))
                if a != b:
                    out.append(Linie(a[0], a[1], b[0], b[1], staerke=W, **kw))
            elif tag == "rect":
                x, y, w, h = _num(e, "x"), _num(e, "y"), _num(e, "width"), _num(e, "height")
                a, b = P(x, y), P(x + w, y + h)
                if filled and fill != "white":
                    out.append(Schraffur([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])],
                                         muster="solid", staerke=None, **STYLE))
                else:
                    out.append(Rechteck(a[0], a[1], b[0], b[1], staerke=W, **kw))
                if _num(e, "rx") > 0:
                    notes.append("rounded corners drawn square")
            elif tag == "circle":
                c = P(_num(e, "cx"), _num(e, "cy"))
                r = _num(e, "r") * K
                if filled and fill not in ("white", "none"):
                    out.append(Schraffur([(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
                                          for a in range(0, 360, 20)], muster="solid", staerke=None, **STYLE))
                else:
                    out.append(Kreis(c[0], c[1], r, staerke=W, **kw))
            elif tag == "ellipse":
                c = P(_num(e, "cx"), _num(e, "cy"))
                rx, ry = _num(e, "rx") * K, _num(e, "ry") * K
                pts = [(c[0] + rx * math.cos(math.radians(a)), c[1] + ry * math.sin(math.radians(a)))
                       for a in range(0, 360, 10)]
                if abs(rx - ry) < 1e-6:
                    out.append(Kreis(c[0], c[1], rx, staerke=W, **kw))
                else:
                    out.append(Polylinie(pts, geschlossen=True, staerke=W, **kw))
            elif tag in ("polygon", "polyline"):
                nums = [float(v) for v in re.findall(r"-?\d*\.?\d+", e.get("points", ""))]
                pts = [P(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]
                if len(pts) < 2:
                    continue
                if tag == "polygon" and filled and fill != "white":
                    out.append(Schraffur(pts, muster="solid", staerke=None, **STYLE))
                else:
                    out.append(Polylinie(pts, geschlossen=(tag == "polygon"), staerke=W, **kw))
            elif tag == "path":
                for pts, closed, arc in _path_points(e.get("d", ""), notes):
                    if arc:                                   # a single circular arc: keep it an arc
                        p0, p1, rx, ry, rot, large, sweep = arc[0]
                        g = _arc_center(p0, p1, rx, ry, rot, large, sweep)
                        if g and abs(g[2] - g[3]) < 1e-6 and not filled:
                            cx, cy, r, _ry, t1, dt = g
                            a0 = math.degrees(t1)
                            a1 = math.degrees(t1 + dt)
                            # y flips: angles change sign; a clockwise arc is counter-clockwise reversed
                            s0, s1 = -a0, -a1
                            start, end = (s1, s0) if dt > 0 else (s0, s1)
                            c = P(cx, cy)
                            out.append(Bogen(c[0], c[1], r * K, start % 360.0,
                                             start % 360.0 + (end - start) % 360.0, staerke=W, **kw))
                            continue
                    pp = [P(x, y) for x, y in pts]
                    if filled and closed and len(pp) >= 3 and fill != "white":
                        out.append(Schraffur(pp, muster="solid", staerke=None, **STYLE))
                    else:
                        out.append(Polylinie(pp, geschlossen=closed, staerke=W, **kw))
            elif tag == "text":
                txt = "".join(e.itertext()).strip()
                if txt:
                    p = P(_num(e, "x"), _num(e, "y"))
                    size = _num(e, "font-size", 8) * K
                    out.append(Text(p[0], p[1], txt, round(max(1.5, size), 1), 0.0, "Arial",
                                    ANCHOR.get(e.get("text-anchor", "start"), "unten_links"),
                                    staerke=None, **STYLE))
            else:
                notes.append("unknown element <%s> skipped" % tag)
    walk(root)
    return out


# ---------------------------------------------------------------------- one symbol
def english_name(sym_id):
    s = re.sub(r"^inst_", "installation ", sym_id)
    return re.sub(r"\s+", " ", s.replace("_", " ")).strip().capitalize()


def convert(sym):
    notes = []
    if any(p.get("added") for p in sym["pins"]):
        notes.append("pin added at the insertion point (the source has none)")
    el = convert_svg(sym["svg"], notes)
    if not el:
        raise ValueError("no geometry")
    pins = [(P_(p["x"], p["y"]), p["name"], DIRS.get(p["dir"], 90)) for p in sym["pins"]]
    if not pins:
        raise ValueError("no pins")
    ox, oy = grid_origin([p[0][0] for p in pins]), grid_origin([p[0][1] for p in pins])
    Converter._shift(el, -ox, -oy)
    for (p, name, ang) in pins:
        el.append(Verbindungspunkt(p[0] - ox, p[1] - oy, name, 2.0, 0.0, "Arial", None, tag="VP",
                                   prompt="Pin " + name, wert=name, sichtbar=True, radius=0.5,
                                   richtungen=[ang], text_dx=0.0, staerke=0.25, **STYLE))
    geo_xs = [getattr(x, a) for x in el for a in ("x1", "x2", "cx") if hasattr(x, a)
              and not isinstance(x, Verbindungspunkt)]
    mx = snap(min(geo_xs or [0.0]) - 1.5, 0.5)
    sid = sym["id"].lower()
    role = "hilfs" if ("contact" in sid and "coil" not in sid) else "haupt"
    ind = sym.get("defaultBmkPrefix") or "IND"
    el.append(ElektroMaske(mx, 0.0, {"IND": ind, "MAN": "MAN", "TYP": "TYP", "PER": "PER"},
                           rolle=role, staerke=None, **STYLE))
    vp_tags_eindeutig(el)
    if any(abs(round(v / 2.5) * 2.5 - v) > 0.01 for p, _n, _a in pins for v in (p[0] - ox, p[1] - oy)):
        notes.append("pin off the 2.5 mm grid")
    name_de = sym.get("name") or english_name(sym["id"])
    return {"name": english_name(sym["id"]), "name_de": name_de,
            "block": BlockDefinition(name_de, (0.0, 0.0), el),
            "pins": [n for _p, n, _a in pins], "notes": sorted(set(notes))}


def P_(x, y):
    return (x * K, -y * K)


# ---------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+", help="StandardIecSymbols.ts, InstallationSymbols.ts, symbols.ts")
    ap.add_argument("--out", default="import_staging")
    ap.add_argument("--commit", default="")
    ap.add_argument("--skip-categories", default="connections,structure",
                    help="comma list of Schematico categories not to convert (default: connections,structure; "
                         "they are Schematico's wire-routing helpers: corners, T-pieces, potential arrows)")
    ap.add_argument("--skip-duplicates", action="store_true")
    ap.add_argument("--existing", default="")
    ap.add_argument("--base", default="", help="folder the source paths in credits are relative to")
    a = ap.parse_args(argv)

    os.makedirs(a.out, exist_ok=True)
    index = symbol_dupes.load_index(a.existing or None)
    skip_cats = {c.strip() for c in a.skip_categories.split(",") if c.strip()}
    credits, preview, skipped, used, seen = [], [], {}, set(), set()
    for f in a.files:
        text = open(f, encoding="utf-8").read()
        rel = os.path.relpath(f, a.base).replace("\\", "/") if a.base else os.path.basename(f)
        for obj in objects(text):
            try:
                sym = parse_object(obj)
                r = convert(sym)
            except Exception as ex:
                m = re.search(r"\bid:\s*'([^']+)'", obj)
                skipped.setdefault("error: %s" % ex, []).append("%s:%s" % (rel, m.group(1) if m else "?"))
                continue
            if (sym.get("category") or "") in skip_cats:
                skipped.setdefault("category skipped (%s)" % sym["category"], []).append(sym["id"])
                continue
            if sym["id"] in seen:
                skipped.setdefault("same id in an earlier file", []).append(sym["id"])
                continue
            seen.add(sym["id"])
            similar = symbol_dupes.find_similar(index, [r["name"], r["name_de"]], r["pins"])
            if a.skip_duplicates and any(lv == "likely" for lv, _p in similar):
                skipped.setdefault("already in the library (likely)", []).append("%s -> %s" % (sym["id"], similar[0][1]))
                continue
            sub = sym.get("category") or "misc"
            folder = os.path.join(a.out, sub)
            os.makedirs(folder, exist_ok=True)
            fname = vorschlag_dateiname(r["name"])
            n = 2
            while os.path.join(folder, fname).lower() in used:
                fname = vorschlag_dateiname("%s (%d)" % (r["name"], n))
                n += 1
            used.add(os.path.join(folder, fname).lower())
            block_speichern(os.path.join(folder, fname), r["block"])
            credits.append({"symbol": "%s/%s" % (sub, fname), "source": "Schematico", "source_file": rel,
                            "source_id": sym["id"], "commit": a.commit,
                            "author": "Copyright (c) 2026 Schematico contributors", "licence": "MIT",
                            "standard_claimed": sym.get("standard"), "name_de": r["name_de"],
                            "similar_to": ["%s: %s" % x for x in similar],
                            "changes": "SVG converted to RelayCAD elements, scaled 2.5 mm per 8 units",
                            "notes": r["notes"]})
            preview.append({"name": r["name"], "source": "%s:%s" % (rel, sym["id"]), "pins": r["pins"],
                            "notes": r["notes"] + (["similar: " + "; ".join("%s %s" % x for x in similar)]
                                                   if similar else []),
                            "svg": svg_of(r["block"])})
    with open(os.path.join(a.out, "credits.json"), "w", encoding="utf-8") as fh:
        json.dump(credits, fh, indent=1, ensure_ascii=False)
    write_preview(a.out, preview)
    print("converted %d symbols into %s" % (len(credits), a.out))
    for why, items in sorted(skipped.items()):
        print("skipped %4d  %s%s" % (len(items), why, ("  e.g. " + ", ".join(items[:3])) if len(items) else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
