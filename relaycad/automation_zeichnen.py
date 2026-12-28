"""More automation-bridge commands: styled drawing (fills, line weights, aligned and
bold text, images, tables), black-box devices with named pins, sheet layouts with a
title block, project data and the multi-sheet PDF.

Mixed into automation._Bruecke; every command takes the request dict and returns a
dict (see automation.py for the protocol).
"""
import math
import os

from relaycad.model.core import (AttributDefinition, BlockDefinition, BlockReferenz,
                                 Bild, E_DEVICES, E_LINES, Kreis, Layout, Leitung,
                                 Linie, Polylinie, Rechteck, Schraffur, Text, Verbindungspunkt, Viewport,
                                 ZEICHNUNGSFORMATE, schrift_setzen, vp_tags_eindeutig)
from relaycad.model.blocks import block_laden, block_speichern, vorschlag_dateiname
from relaycad.model import titleblock as TB

# English names for the text insertion points
AUSRICHTUNG = {f"{v}_{h}": f"{gv}_{gh}"
               for v, gv in (("top", "oben"), ("middle", "mitte"), ("bottom", "unten"))
               for h, gh in (("left", "links"), ("center", "zentriert"), ("right", "rechts"))}

LINIENTYP = {"solid": "Volllinie (schmal)", "thick": "Volllinie (breit)",
             "dashed": "Strichlinie (verdeckt)", "dashdot": "Strichpunktlinie (Mitte)"}

PIN_STILE = ("none", "dot", "circle", "screw", "rj45", "box")


def _kreis_punkte(cx, cy, r, n=72):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n))
            for k in range(n)]


def _format_name(fmt):
    """'A4' or 'A4 (297x210)' -> key of ZEICHNUNGSFORMATE."""
    f = str(fmt or "").strip().upper()
    for k in ZEICHNUNGSFORMATE:
        if k.upper() == f or k.split(" ")[0].upper() == f:
            return k
    raise ValueError(f"unknown paper format {fmt!r} ({', '.join(ZEICHNUNGSFORMATE)})")


class ZeichnenMixin:
    BEFEHLE = ("draw_hatch", "draw_styled", "draw_table", "draw_image",
               "place_black_box", "setup_sheet_layout", "set_project_data",
               "export_project_pdf", "set_sheet_info", "create_block_variant")

    # ---- block variants ------------------------------------------------
    def create_block_variant(self, r):
        """Drawn elements -> one named variant of a block file (a new block if the file does not exist).
        The drawing itself stays as it is."""
        a = self.app
        name = str(r.get("block") or "").strip()
        variante = str(r.get("variant") or "").strip()
        if not name or not variante:
            raise ValueError("'block' and 'variant' must not be empty")
        liste = a._ziel_liste()
        indices = list(dict.fromkeys(int(i) for i in r.get("indices") or []))
        if not indices or any(not 0 <= i < len(liste) for i in indices):
            raise ValueError("'indices' needs at least one element of list_elements")
        bx, by = float(r["base_x"]), float(r["base_y"])
        els = []
        for i in indices:
            k = a._dict_zu_element(liste[i].to_dict())
            if k is not None:
                k.verschieben(-bx, -by)
                els.append(k)
        for n, pin in enumerate(r.get("pins") or [], 1):
            text = str(pin["name"])
            els.append(Verbindungspunkt(float(pin["x"]) - bx, float(pin["y"]) - by, text, 2.0, 0.0, "Arial",
                                        tag=f"VP{n}", prompt=f"Pin {n}", wert=text, sichtbar=True,
                                        layer="0", farbe="#c29bff", eig_farbe=False, staerke=0.25, radius=0.5))
        tag = str(r.get("tag") or "").strip()
        if tag:                                  # device tag left of the symbol, like the library
            links = min(e.bbox()[0] for e in els)
            els.append(a._dict_zu_element({
                "typ": "maske", "layer": "0", "farbe": "#c29bff", "eig_farbe": False,
                "linientyp": "Volllinie (schmal)", "staerke": None, "x": links - 1.0, "y": 0.0,
                "versatz": {}, "werte": {"IND": tag, "MAN": "MAN", "TYP": "TYP", "PER": "PER"},
                "ausgeblendet": [], "platzhalter": True, "rolle": "haupt", "spiegel": "liste",
                "sp_dx": 0.0, "sp_dy": 0.0}))
        vp_tags_eindeutig(els)

        ordner = str(r.get("folder") or "") or a._block_speicherordner()
        pfad = os.path.join(os.path.abspath(ordner), vorschlag_dateiname(name))
        if os.path.exists(pfad):
            d = block_laden(pfad, a._dict_zu_element)
            if variante in [n for n, _e in d.variante_liste()] and not r.get("replace"):
                raise ValueError(f"variant {variante!r} exists already (replace=true overwrites it)")
            d.variante_hinzufuegen(variante, els)
        else:
            d = BlockDefinition(name, (0.0, 0.0), els, [(variante, els)])
        block_speichern(pfad, d)
        a.block_bibliothek.setze(d, persistieren=False)
        return {"path": pfad, "block": d.name, "variants": [n for n, _e in d.variante_liste()]}

    # ---- styles ------------------------------------------------------
    def _stil(self, r, standard_breite=None):
        """Layer/colour from _kw plus line weight (`width`, mm) and `linetype`."""
        kw = self._kw(r)
        breite = r.get("width", standard_breite)
        if breite is not None:
            kw["staerke"] = float(breite)
        lt = r.get("linetype")
        if lt:
            kw["linientyp"] = LINIENTYP.get(lt, lt)
        return kw

    @staticmethod
    def _schrift(r):
        return schrift_setzen(r.get("font") or "Arial", bool(r.get("bold")))

    def _text_el(self, x, y, inhalt, hoehe, r, align="bottom_left", winkel=0.0, kw=None):
        ep = AUSRICHTUNG.get(align, align)
        return Text(x, y, str(inhalt), hoehe=float(hoehe), winkel=float(winkel),
                    schriftart=self._schrift(r), einfuegepunkt=ep,
                    **(kw if kw is not None else self._kw(r)))

    def _viele(self, els):
        a = self.app
        a._snapshot()
        liste = a._ziel_liste()
        start = len(liste)
        liste.extend(els)
        a.redraw()
        return {"indices": list(range(start, len(liste)))}

    # ---- commands ----------------------------------------------------
    def draw_hatch(self, r):
        """Solid fill (colour `color`) of a polygon `points`, a rectangle `rect`
        [x1, y1, x2, y2] or a circle `circle` [cx, cy, r]. `outline` adds a border
        in `outline_color` with weight `width`."""
        if r.get("points"):
            pts = [tuple(p) for p in r["points"]]
        elif r.get("rect"):
            x1, y1, x2, y2 = r["rect"]
            pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        elif r.get("circle"):
            pts = _kreis_punkte(*r["circle"])
        else:
            raise ValueError("give points, rect or circle")
        if len(pts) < 3:
            raise ValueError("a fill needs at least 3 points")
        kw = self._kw(r)
        els = [Schraffur(pts, "solid", **kw)]
        if r.get("outline"):
            okw = self._stil({**r, "color": r.get("outline_color") or r.get("color")}, 0.35)
            if r.get("circle"):
                els.append(Kreis(*r["circle"], **okw))
            else:
                els.append(Polylinie(pts, True, **okw))
        return self._viele(els)

    def draw_styled(self, r):
        """Several primitives in one undo step, each {"type": "line"|"rect"|"circle"|
        "arc"|"polyline"|"text"|"fill", geometry..., "color", "width", "linetype", "bold",
        "font", "align", "height", "angle"}. A "fill" takes `points`, `rect` or
        `circle` and an optional `outline_color`; items are drawn in list order, so
        later items lie on top (layered panel graphics in one call)."""
        els = []
        for it in r.get("items", []):
            t = it.get("type")
            kw = self._stil(it)
            if t == "line":
                els.append(Linie(it["x1"], it["y1"], it["x2"], it["y2"], **kw))
            elif t == "rect":
                els.append(Rechteck(it["x1"], it["y1"], it["x2"], it["y2"], **kw))
            elif t == "circle":
                els.append(Kreis(it["cx"], it["cy"], it["r"], **kw))
            elif t == "arc":
                from relaycad.model.core import Bogen
                els.append(Bogen(it["cx"], it["cy"], it["r"], it["start"], it["end"], **kw))
            elif t == "polyline":
                els.append(Polylinie([tuple(p) for p in it["points"]],
                                     bool(it.get("closed")), **kw))
            elif t == "text":
                els.append(self._text_el(it["x"], it["y"], it["text"], it.get("height", 3.5),
                                         it, it.get("align", "bottom_left"),
                                         it.get("angle", 0.0), kw))
            elif t == "fill":                   # solid fill, optional outline
                if it.get("points"):
                    pts = [tuple(p) for p in it["points"]]
                elif it.get("rect"):
                    x1, y1, x2, y2 = it["rect"]
                    pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
                elif it.get("circle"):
                    pts = _kreis_punkte(*it["circle"])
                else:
                    raise ValueError("fill needs points, rect or circle")
                els.append(Schraffur(pts, "solid", **self._kw(it)))
                if it.get("outline_color"):
                    okw = self._stil({**it, "color": it["outline_color"]}, 0.35)
                    els.append(Kreis(*it["circle"], **okw) if it.get("circle") and
                               not it.get("points") and not it.get("rect")
                               else Polylinie(pts, True, **okw))
            else:
                raise ValueError(f"unknown item type {t!r}")
        return self._viele(els)

    def draw_table(self, r):
        """Table with its top-left corner at (x, y): `columns` = widths (mm),
        `rows` = list of rows (list of cell texts), `row_height` (mm, or a list per
        row), `text_height`, `header` rows drawn bold, `title` (spans all columns,
        `title_height`), `border_width` / `grid_width` line weights, `padding`."""
        x0, y0 = float(r["x"]), float(r["y"])
        breiten = [float(b) for b in r["columns"]]
        zeilen = r.get("rows", [])
        rh = r.get("row_height", 7.0)
        hoehen = [float(rh[i]) if isinstance(rh, list) else float(rh)
                  for i in range(len(zeilen))]
        th = float(r.get("text_height", 2.5))
        pad = float(r.get("padding", 1.5))
        kopf = int(r.get("header", 1))
        farbe = r.get("color") or "#4a4a4a"
        tfarbe = r.get("text_color") or farbe
        rand = {"farbe": farbe, "eig_farbe": True, "layer": r.get("layer") or "0",
                "staerke": float(r.get("border_width", 0.7)), "linientyp": "Volllinie (breit)"}
        gitter = dict(rand, staerke=float(r.get("grid_width", 0.35)),
                      linientyp="Volllinie (schmal)")
        tkw = {"farbe": tfarbe, "eig_farbe": True, "layer": rand["layer"]}
        gesamt_b = sum(breiten)
        els = []
        y = y0
        if r.get("title"):
            tt = float(r.get("title_height", 12.0))
            els.append(self._text_el(x0 + pad + 1.0, y - tt / 2, r["title"],
                                     float(r.get("title_text_height", 5.0)),
                                     {"bold": r.get("title_bold", False)}, "middle_left", 0, tkw))
            y -= tt
            els.append(Linie(x0, y, x0 + gesamt_b, y, **gitter))
        for i, zeile in enumerate(zeilen):
            h = hoehen[i]
            x = x0
            for k, b in enumerate(breiten):
                text = zeile[k] if k < len(zeile) else ""
                if text:
                    els.append(self._text_el(x + pad, y - h / 2, text, th,
                                             {"bold": i < kopf}, "middle_left", 0, tkw))
                x += b
            y -= h
            if i < len(zeilen) - 1:
                els.append(Linie(x0, y, x0 + gesamt_b, y,
                                 **(rand if i == kopf - 1 and r.get("thick_header_line")
                                    else gitter)))
        # vertical lines (below the title)
        ytop = y0 - (float(r.get("title_height", 12.0)) if r.get("title") else 0.0)
        x = x0
        for b in breiten[:-1]:
            x += b
            els.append(Linie(x, ytop, x, y, **gitter))
        els.append(Rechteck(x0, y, x0 + gesamt_b, y0, **rand))
        res = self._viele(els)
        res["bottom"] = round(y, 3)
        return res

    def draw_image(self, r):
        """Raster image from `path` with its lower-left corner at (x, y), `width` mm
        (height from the aspect ratio, or `height`)."""
        from relaycad.fileio.bild_import import lade_bild
        info = lade_bild(os.path.abspath(r["path"]))
        b = float(r["width"])
        h = float(r.get("height") or b * info["ph"] / float(info["pw"]))
        return self._add(Bild(r["x"], r["y"], b, h, **info, **self._kw(r)))

    # ---- black-box device ------------------------------------------------
    def _pin_glyph(self, stil, px, py, richtung, st):
        """Graphic of a pin; returns elements in local coordinates. The wire attaches
        at (px, py); the glyph lies inside the box (opposite to `richtung`)."""
        dx, dy = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[richtung]
        out = []
        if stil == "circle":                       # open connection circle on the edge
            out.append(Kreis(px - dx * 0.9, py - dy * 0.9, 0.9, **st))
        elif stil == "dot":
            out.append(Schraffur(_kreis_punkte(px, py, 0.5, 24), "solid", **st))
        elif stil in ("screw", "box", "rj45"):
            s = 4.4                                # square terminal on the edge, inside
            cx, cy = px - dx * s / 2, py - dy * s / 2
            out.append(Rechteck(cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2, **st))
            if stil == "screw":
                out.append(Kreis(cx, cy, 1.45, **st))
                out.append(Linie(cx - 0.9, cy, cx + 0.9, cy, **st))
                out.append(Linie(cx, cy - 0.9, cx, cy + 0.9, **st))
                out.append(Rechteck(cx - 1.9, cy - 1.9, cx + 1.9, cy + 1.9, **st))
            elif stil == "rj45":
                w, h = 1.6, 1.4
                out.append(Polylinie([(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + 0.6),
                                      (cx + 0.6, cy + 0.6), (cx + 0.6, cy + h),
                                      (cx - 0.6, cy + h), (cx - 0.6, cy + 0.6),
                                      (cx - w, cy + 0.6)], True, **st))
        return out

    def place_black_box(self, r):
        """Device drawn as a box with named pins (PLC card, power supply, switch, PC ...).
        (x, y) = lower-left corner, `width` x `height` mm. `pins`: [{"name": "A0",
        "x": local x, "y": local y (from the lower-left corner; on an edge),
        "dir": "up"|"down"|"left"|"right" (wire direction), "style": "screw"|"circle"|
        "dot"|"rj45"|"box"|"none", "label": text shown inside (default name),
        "label_angle": 0|90, "label_offset": mm from the pin, "note": second text
        further in (e.g. "Spare"), "note_offset"}]. `texts`: [{"x", "y", "text",
        "height", "align", "bold", "angle"}] in local coordinates. `values`: device
        mask (IND, MAN, TYP, PER); `mask_at` = [x, y] local lower-right corner of the
        mask (default: left of the top-left corner).
        `lines`: extra lines [x1, y1, x2, y2] or polylines [[x, y], ...] and `circles`
        [cx, cy, r] inside the symbol (local). `color` styles the outline and pins,
        `text_color` the texts, `tag_color` the device tag; `hide` lists mask fields
        not to show (e.g. ["MAN", "TYP", "PER"])."""
        a = self.app
        bw, bh = float(r["width"]), float(r["height"])
        farbe = r.get("color") or "#4a4a4a"
        st = {"layer": "0", "farbe": farbe, "eig_farbe": True,
              "linientyp": "Volllinie (schmal)", "staerke": float(r.get("width_line", 0.35))}
        tst = {"layer": "0", "farbe": r.get("text_color") or farbe, "eig_farbe": True}
        els = [Polylinie([(0, 0), (bw, 0), (bw, bh), (0, bh)], True, **st)]
        richt = {"up": 90, "down": 270, "left": 180, "right": 0}
        for n, p in enumerate(r.get("pins", []), 1):
            name = str(p["name"])
            px, py = float(p["x"]), float(p["y"])
            d = richt.get(p.get("dir", "up"))
            if d is None:
                raise ValueError("pin dir must be up/down/left/right")
            stil = p.get("style", "screw")
            if stil not in PIN_STILE:
                raise ValueError(f"pin style must be one of {PIN_STILE}")
            els += self._pin_glyph(stil, px, py, d, st)
            els.append(AttributDefinition_vp(px, py, name, n, d))
            dx, dy = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[d]
            label = p.get("label", name)
            th = float(p.get("label_height", 1.8 if stil == "circle" else 2.0))
            if label:
                off = float(p.get("label_offset", 7.5 if stil in ("screw", "box", "rj45") else 3.6))
                lw = float(p.get("label_angle", 0))
                els.append(Text(px - dx * off, py - dy * off, label, th, lw, "Arial",
                                einfuegepunkt="mitte_zentriert", **tst))
            if p.get("note"):
                off = float(p.get("note_offset", 14.0))
                lw = float(p.get("note_angle", 90))
                ep = "mitte_rechts" if (lw == 90 and dy > 0) else (
                    "mitte_links" if lw == 90 else "mitte_zentriert")
                els.append(Text(px - dx * off, py - dy * off, p["note"], th, lw, "Arial",
                                einfuegepunkt=ep, **tst))
        for t in r.get("texts", []):
            els.append(Text(float(t["x"]), float(t["y"]), str(t["text"]),
                            float(t.get("height", 3.0)), float(t.get("angle", 0.0)),
                            schrift_setzen("Arial", bool(t.get("bold"))),
                            einfuegepunkt=AUSRICHTUNG.get(t.get("align", "middle_center"),
                                                          "mitte_zentriert"),
                            **{**tst, **({"farbe": t["color"]} if t.get("color") else {})}))
        for ln in r.get("lines", []):              # extra graphics inside the box
            if len(ln) == 4:
                els.append(Linie(*[float(v) for v in ln], **st))
            else:
                els.append(Polylinie([tuple(q) for q in ln], False, **st))
        for c in r.get("circles", []):
            els.append(Kreis(*[float(v) for v in c], **st))
        werte = {"IND": "A", "MAN": "MAN", "TYP": "TYP", "PER": "PER"}
        werte.update({k: str(v) for k, v in (r.get("values") or {}).items()})
        mx, my = r.get("mask_at") or (-1.5, bh - 9.0)
        maske = a._dict_zu_element({
            "typ": "maske", "layer": "0", "farbe": r.get("tag_color") or "#c29bff",
            "eig_farbe": bool(r.get("tag_color")),
            "linientyp": "Volllinie (schmal)", "staerke": None, "x": float(mx), "y": float(my),
            "versatz": {}, "werte": werte, "ausgeblendet": list(r.get("hide", [])),
            "platzhalter": False, "rolle": r.get("role", "haupt"),
            "spiegel": "liste", "sp_dx": 0.0, "sp_dy": 0.0})
        els.append(maske)
        name = str(r.get("block_name") or f"BlackBox {werte['IND']} {self._bb_zaehler()}")
        d = BlockDefinition(name, (0.0, 0.0), els)
        a.block_bibliothek.setze(d, persistieren=False)
        a._snapshot()
        ref = BlockReferenz(float(r["x"]), float(r["y"]), d.name, d.elemente,
                            layer=E_DEVICES if E_DEVICES in a.layers else "0",
                            farbe=farbe, eig_farbe=False)
        ref.setze_attribute(werte)
        ref.setze_ausgeblendet(r.get("hide", []))
        a._ziel_liste().append(ref)
        a.redraw()
        return {"index": len(a._ziel_liste()) - 1, "name": d.name, "pins": self._pins(ref)}

    def _bb_zaehler(self):
        n = getattr(self, "_bb_n", 0) + 1
        vorhanden = {getattr(e, "block_name", "") for e in self.app._ziel_liste()}
        while any(v.endswith(f" {n}") and v.startswith("BlackBox") for v in vorhanden):
            n += 1
        self._bb_n = n
        return n

    # ---- sheet layout, title block, project data ---------------------------
    def setup_sheet_layout(self, r):
        """Make the active sheet's first layout a printable page: paper `format`
        (e.g. "A4"), a 1:1 viewport over the whole page showing the model from
        model point `model_origin` (default 0,0 = lower-left paper corner), the
        RelayCAD frame (`frame`, default false) and the title block template
        `title_block` (name in title_blocks/ or a .cadjson path) with its origin at
        `title_block_at` (default: lower-right corner of the frame) and the
        attribute `values` (custom tags; automatic tags are filled from the
        project). Replaces what the layout held before."""
        a = self.app
        fmt = _format_name(r.get("format", "A4"))
        b, h = ZEICHNUNGSFORMATE[fmt]
        if not a.layouts:
            a.layouts.append(Layout("Layout1", fmt))
        lay = a.layouts[0]
        lay.format = fmt
        if r.get("name"):
            lay.name = str(r["name"])
        a._snapshot()
        ox, oy = r.get("model_origin") or (0.0, 0.0)
        els = [Viewport(0.0, 0.0, float(b), float(h), modell_zentrum_x=ox + b / 2.0,
                        modell_zentrum_y=oy + h / 2.0, zoom=1.0, gesperrt=True,
                        layer="0", farbe="#c29bff")]
        if r.get("frame"):
            aussen, innen = TB.frame_rects(b, h)
            els.append(Rechteck(*innen, layer="0", farbe="#4a4a4a", eig_farbe=True,
                                linientyp="Volllinie (breit)", staerke=0.7))
        tb = r.get("title_block")
        ref = None
        if tb:
            p = a.projekt
            pfad = tb if os.path.isfile(str(tb)) else dict(TB.list_templates(
                TB.template_folders(p.ordner if p is not None else None))).get(tb)
            if not pfad:
                raise ValueError(f"title block template {tb!r} not found")
            vorlage = TB.load_template(pfad, a._dict_zu_element)
            name = os.path.splitext(os.path.basename(pfad))[0]
            ref = TB.make_block(name, vorlage, b, h, layer="0")
            if r.get("title_block_at"):
                ref.x, ref.y = (float(v) for v in r["title_block_at"])
            ref.setze_attribute({k: str(v) for k, v in (r.get("values") or {}).items()})
            els.append(ref)
            info = TB.make_info(p, p.aktiv if p is not None else 0, "en", fmt)
            TB.refresh_fields(els, info, a.massstab.get())
        lay.elemente = els
        a.redraw()
        return {"layout": lay.name, "format": fmt,
                "title_block": ref.block_name if ref is not None else None}

    def set_project_data(self, r):
        """Project properties used by title blocks (e.g. {"PROJECT": ...} is the
        project name; keys like "zeichnungsnummer", "gezeichnet", "firma", "revision"
        as in Project > Project properties). `values` is merged into the data."""
        p = self._projekt()
        p.daten.update({str(k): v for k, v in (r.get("values") or {}).items()})
        p.speichern()
        return {"data": p.daten}

    def set_sheet_info(self, r):
        """Sheet properties of sheet `index` (default active): `name`, `description`,
        `location` (installation place), `function` (the "=" aspect), `kind`."""
        p = self._projekt()
        i = int(p.aktiv if r.get("index") is None else r["index"])
        bl = p.blaetter[i]
        if r.get("name") is not None:
            bl.name = str(r["name"])
        if r.get("description") is not None:
            bl.beschreibung = str(r["description"])
        if r.get("location") is not None:
            bl.einbauort = str(r["location"])
        if r.get("function") is not None:
            bl.funktion = str(r["function"]).strip().lstrip("=").strip()
        if r.get("kind") is not None:
            bl.art = str(r["kind"])
        p.speichern()
        self.app._titelfelder_aktualisieren()
        self.app.redraw()
        return {"sheets": self._blattliste(p)}

    def export_project_pdf(self, r):
        """All sheets (or `sheets`, 0-based indices) of the open project into one PDF,
        like Project > Print sheets: cross-references, device references and title
        blocks are computed across the project. `source` "layout" (default) or
        "model"."""
        from relaycad.fileio.pdf import pdf_mehrseitig_erzeugen
        a, p = self.app, self._projekt()
        if not a._blatt_sichern():
            raise ValueError("could not save the current sheet")
        indizes = r.get("sheets") or list(range(len(p.blaetter)))
        kontexte, nicht_lesbar = a._kontexte_vorbereiten([int(i) for i in indizes])
        liste = a._je_layout([(name, ctx) for _i, name, ctx in kontexte])
        quelle = r.get("source", "layout")
        if quelle not in ("model", "layout"):
            raise ValueError("source must be 'model' or 'layout'")
        pdf, uebersprungen = pdf_mehrseitig_erzeugen(
            liste, "modell" if quelle == "model" else "layout",
            bool(r.get("colour", True)), False)
        pfad = os.path.abspath(r["path"])
        with open(pfad, "wb") as f:
            f.write(pdf)
        return {"path": pfad, "pages": len(liste) - len(uebersprungen),
                "skipped": list(uebersprungen) + list(nicht_lesbar)}


def AttributDefinition_vp(x, y, name, n, richtung):
    """Connection point (pin) of a black box."""
    from relaycad.model.core import Verbindungspunkt
    return Verbindungspunkt(x, y, None, 2.0, 0.0, "Arial", tag=f"VP{n}",
                            prompt=f"Pin {n}", wert=name, sichtbar=False,
                            richtungen=[richtung], layer="0", farbe="#c29bff",
                            eig_farbe=True, staerke=0.25)
