"""Local automation bridge: lets an external process (e.g. the MCP server in
mcp_server/) draw in the running KatieCAD window.

Opt-in: only started with `python main.py --bridge` or KATIECAD_BRIDGE=1.
Listens on 127.0.0.1 only (default port 8765, KATIECAD_BRIDGE_PORT to change).
Protocol: one JSON object per line, {"cmd": "...", ...args}; the reply is one
JSON line {"ok": true, ...} or {"ok": false, "error": "..."}.
All model changes run on the Tk main thread (via root.after polling).
"""
import base64
import io
import json
import math
import os
import queue
import socketserver
import sys
import threading

from katiecad.electrical.logic import anschlusspunkte
from katiecad.model.blocks import block_laden
from katiecad.model.core import (BlockReferenz, Bogen, E_LINES, Kreis, Leitung,
                                 Linie, Polylinie, Querverweis, Rechteck, Text)

SYMBOL_DIR = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "symbols")

PORT = 8765


def Bruecke_json(o):
    """Element data -> JSON-safe (sets/tuples -> lists, unknown objects -> str)."""
    if isinstance(o, dict):
        return {str(k): Bruecke_json(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set, frozenset)):
        werte = [Bruecke_json(v) for v in o]
        return sorted(werte, key=str) if isinstance(o, (set, frozenset)) else werte
    if o is None or isinstance(o, (bool, int, float, str)):
        return o
    return str(o)


class _Bruecke:
    def __init__(self, app):
        self.app = app
        self.q = queue.Queue()
        self.befehle = {
            "ping": self.ping,
            "info": self.info,
            "draw_line": self.draw_line,
            "draw_circle": self.draw_circle,
            "draw_rectangle": self.draw_rectangle,
            "draw_arc": self.draw_arc,
            "draw_polyline": self.draw_polyline,
            "draw_text": self.draw_text,
            "list_symbols": self.list_symbols,
            "place_symbol": self.place_symbol,
            "get_pins": self.get_pins,
            "draw_wire": self.draw_wire,
            "draw_cross_reference": self.draw_cross_reference,
            "list_elements": self.list_elements,
            "delete_elements": self.delete_elements,
            "undo": self.undo,
            "zoom_extents": self.zoom_extents,
            "screenshot": self.screenshot,
            "export_pdf": self.export_pdf,
            "save_drawing": self.save_drawing,
            "create_project": self.create_project,
            "list_sheets": self.list_sheets,
            "add_sheet": self.add_sheet,
            "switch_sheet": self.switch_sheet,
            "save_project": self.save_project,
            "place_terminal": self.place_terminal,
            "open_project": self.open_project,
            "place_cable": self.place_cable,
            "add_coordinate_frame": self.add_coordinate_frame,
            "number_wires": self.number_wires,
            "list_nets": self.list_nets,
            "zone_at": self.zone_at,
            "move_element": self.move_element,
            "rotate_element": self.rotate_element,
            "mirror_element": self.mirror_element,
            "set_symbol_values": self.set_symbol_values,
            "get_element": self.get_element,
            "find_elements": self.find_elements,
            "open_drawing": self.open_drawing,
            "list_menu": self.list_menu,
            "invoke_menu": self.invoke_menu,
            "set_view": self.set_view,
            "close_dialogs": self.close_dialogs,
            "press_button": self.press_button,
        }

    # ---- main-thread pump -------------------------------------------
    def pumpe(self):
        # Reschedule first: a command may open a modal dialog whose nested event
        # loop keeps running the pump, so later commands (screenshot, close) still work.
        self.app.root.after(30, self.pumpe)
        try:
            while True:
                req, antwort = self.q.get_nowait()
                try:
                    fn = self.befehle.get(req.get("cmd"))
                    if fn is None:
                        raise ValueError(f"unknown cmd {req.get('cmd')!r}")
                    res = fn(req)
                    antwort.put({"ok": True, **(res or {})})
                except Exception as e:
                    antwort.put({"ok": False, "error": f"{type(e).__name__}: {e}"})
        except queue.Empty:
            pass

    def aufrufen(self, req, timeout=30):
        antwort = queue.Queue()
        self.q.put((req, antwort))
        try:
            return antwort.get(timeout=timeout)
        except queue.Empty:
            return {"ok": False, "error": "timeout waiting for the UI thread"}

    # ---- helpers -----------------------------------------------------
    def _add(self, el):
        self.app._snapshot()
        self.app._ziel_liste().append(el)
        self.app.redraw()
        return {"index": len(self.app._ziel_liste()) - 1}

    def _kw(self, r):
        kw = self.app._layer_daten()
        if r.get("layer"):
            if r["layer"] not in self.app.layers:
                raise ValueError(f"layer {r['layer']!r} does not exist")
            kw["layer"] = r["layer"]
            if not kw.get("eig_farbe"):
                kw["farbe"] = self.app.layers[r["layer"]].farbe
        if r.get("color"):
            kw["farbe"] = r["color"]
            kw["eig_farbe"] = True
        return kw

    # ---- commands ----------------------------------------------------
    def ping(self, r):
        return {"pong": True}

    def info(self, r):
        a = self.app
        return {"elements": len(a._ziel_liste()),
                "layers": list(a.layers.keys()),
                "active_layer": a.aktiver_layer.get(),
                "unit": a.einheit.get()}

    def draw_line(self, r):
        return self._add(Linie(r["x1"], r["y1"], r["x2"], r["y2"], **self._kw(r)))

    def draw_circle(self, r):
        return self._add(Kreis(r["cx"], r["cy"], r["r"], **self._kw(r)))

    def draw_rectangle(self, r):
        return self._add(Rechteck(r["x1"], r["y1"], r["x2"], r["y2"], **self._kw(r)))

    def draw_arc(self, r):
        return self._add(Bogen(r["cx"], r["cy"], r["r"], r["start"], r["end"],
                               **self._kw(r)))

    def draw_polyline(self, r):
        pts = [tuple(p) for p in r["points"]]
        if len(pts) < 2:
            raise ValueError("need at least 2 points")
        return self._add(Polylinie(pts, bool(r.get("closed", False)), **self._kw(r)))

    def draw_text(self, r):
        return self._add(Text(r["x"], r["y"], r["text"],
                              hoehe=r.get("height", 3.5),
                              winkel=r.get("angle", 0.0), **self._kw(r)))

    def _symbol_pfad(self, name):
        """'Category/Name' or just 'Name' (case-insensitive) -> file path."""
        einfach = lambda s: " ".join(s.split()).lower()   # some file names have double spaces
        name = einfach(name.replace("\\", "/"))
        if name.endswith(".katieblock"):
            name = name[:-len(".katieblock")]
        treffer = []
        for kat in sorted(os.listdir(SYMBOL_DIR)):
            kdir = os.path.join(SYMBOL_DIR, kat)
            if not os.path.isdir(kdir):
                continue
            for f in sorted(os.listdir(kdir)):
                if not f.endswith(".katieblock"):
                    continue
                stem = f[:-len(".katieblock")]
                if name in (einfach(stem), einfach(f"{kat}/{stem}")):
                    treffer.append(os.path.join(kdir, f))
        if not treffer:
            raise ValueError(f"symbol {name!r} not found (see list_symbols)")
        if len(treffer) > 1:
            raise ValueError(f"symbol name {name!r} is ambiguous; use 'Category/Name'")
        return treffer[0]

    def list_symbols(self, r):
        out = []
        flt = (r.get("category") or "").lower()
        for kat in sorted(os.listdir(SYMBOL_DIR)):
            kdir = os.path.join(SYMBOL_DIR, kat)
            if not os.path.isdir(kdir) or (flt and flt not in kat.lower()):
                continue
            names = [f[:-len(".katieblock")] for f in sorted(os.listdir(kdir))
                     if f.endswith(".katieblock")]
            out.append({"category": kat, "symbols": names})
        return {"categories": out}

    def _pins(self, ref):
        return [{"name": a.name, "x": round(a.x, 3), "y": round(a.y, 3)}
                for a in anschlusspunkte([ref])]

    def place_symbol(self, r):
        a = self.app
        d = block_laden(self._symbol_pfad(r["name"]), a._dict_zu_element)
        a.block_bibliothek.setze(d, persistieren=False)
        a._snapshot()
        ref = BlockReferenz(r["x"], r["y"], d.name, d.elemente,
                            skalierung=r.get("scale", 1.0),
                            winkel=r.get("rotation", 0.0),
                            gespiegelt=bool(r.get("mirrored", False)),
                            layer=a._block_layer(d.elemente),
                            farbe=a.zeichenfarbe,
                            linientyp=a.linientyp.get(),
                            eig_farbe=a.eigene_farbe.get(),
                            staerke=a._staerke_neu())
        werte = r.get("values") or {}
        m = ref.geraet_maske()
        if m is not None:
            for k, v in werte.items():
                if k in m.werte:
                    m.werte[k] = str(v)
            # default like a drawing engineer would: coil alone, contacts elsewhere
            spiegel = r.get("mirror") or ("list" if m.spiegel == "unten" else None)
            if spiegel:
                # contact mirror of relays/devices: list | right | below
                art = {"list": "liste", "right": "rechts", "below": "unten"}.get(spiegel)
                if art is None:
                    raise ValueError("mirror must be 'list', 'right' or 'below'")
                m.spiegel = art
        ref.setze_attribute(werte)
        a._ziel_liste().append(ref)
        a.redraw()
        return {"index": len(a._ziel_liste()) - 1, "name": d.name,
                "pins": self._pins(ref)}

    def get_pins(self, r):
        liste = self.app._ziel_liste()
        el = liste[int(r["index"])]
        if not isinstance(el, BlockReferenz):
            raise ValueError("element is not a placed symbol")
        return {"pins": self._pins(el)}

    def draw_wire(self, r):
        pts = [tuple(p) for p in r["points"]]
        if len(pts) < 2:
            raise ValueError("need at least 2 points")
        a = self.app
        a._snapshot()
        layer = a._elektro_layer(E_LINES)
        liste = a._ziel_liste()
        for p, q in zip(pts, pts[1:]):
            liste.append(Leitung(p[0], p[1], q[0], q[1], layer=layer))
        a.redraw()
        return {"segments": len(pts) - 1}

    def draw_cross_reference(self, r):
        """Off-sheet connector arrow, as created by the app's cross-reference tool."""
        richtung = {"right": 0, "up": 90, "left": 180, "down": 270}.get(r.get("direction", "down"))
        if richtung is None:
            raise ValueError("direction must be 'right', 'up', 'left' or 'down'")
        a = self.app
        daten = a._layer_daten_fuer(E_LINES)
        if "Schrift" in a.layers:
            daten["farbe"] = a.layers["Schrift"].farbe
        daten["eig_farbe"] = True
        daten["staerke"] = None
        q = Querverweis(r["x"], r["y"], str(r["text"]),
                        "ankommend" if r.get("incoming", True) else "abgehend", richtung,
                        extern=bool(r.get("external", False)), **daten)
        res = self._add(q)
        res["tip"] = [round(v, 3) for v in q.spitze_punkt()]
        res["base"] = [round(v, 3) for v in q.basis_punkt()]
        return res

    def list_elements(self, r):
        out = []
        for i, el in enumerate(self.app._ziel_liste()):
            d = {"index": i, "type": el.typ, "layer": el.layer}
            if isinstance(el, BlockReferenz):
                d["name"] = el.block_name
            try:
                d["bbox"] = [round(v, 3) for v in el.bbox()]
            except Exception:
                pass
            out.append(d)
        return {"elements": out}

    def delete_elements(self, r):
        liste = self.app._ziel_liste()
        idx = sorted(set(int(i) for i in r["indices"]), reverse=True)
        if any(i < 0 or i >= len(liste) for i in idx):
            raise ValueError("index out of range")
        self.app._snapshot()
        for i in idx:
            del liste[i]
        self.app.redraw()
        return {"deleted": len(idx)}

    def undo(self, r):
        self.app.undo()
        return {}

    def zoom_extents(self, r):
        self.app.zoom_grenzen()
        return {}

    # ---- editing placed elements ------------------------------------
    def _element(self, r):
        liste = self.app._ziel_liste()
        i = int(r["index"])
        if not 0 <= i < len(liste):
            raise ValueError(f"index {i} out of range (0..{len(liste) - 1}; see list_elements)")
        return liste[i]

    @staticmethod
    def _bezugspunkt(el):
        """Insertion point if the element has one, else the bbox centre."""
        if isinstance(getattr(el, "x", None), (int, float)) and \
                isinstance(getattr(el, "y", None), (int, float)):
            return float(el.x), float(el.y)
        x1, y1, x2, y2 = el.bbox()
        return (x1 + x2) / 2.0, (y1 + y2) / 2.0

    def _geaendert(self, el):
        if isinstance(el, BlockReferenz):
            el._cache = None                       # resolved children are cached
        self.app.redraw()
        return {"element": self._beschreiben(el, self.app._ziel_liste().index(el))}

    def move_element(self, r):
        el = self._element(r)
        if r.get("x") is not None or r.get("y") is not None:
            bx, by = self._bezugspunkt(el)
            dx = float(r["x"]) - bx if r.get("x") is not None else 0.0
            dy = float(r["y"]) - by if r.get("y") is not None else 0.0
        else:
            dx, dy = float(r.get("dx", 0.0)), float(r.get("dy", 0.0))
        self.app._snapshot()
        el.verschieben(dx, dy)
        return self._geaendert(el)

    def rotate_element(self, r):
        el = self._element(r)
        cx, cy = self._bezugspunkt(el)
        if r.get("cx") is not None:
            cx = float(r["cx"])
        if r.get("cy") is not None:
            cy = float(r["cy"])
        self.app._snapshot()
        el.drehen(cx, cy, -float(r["angle"]))      # app: positive = clockwise; here CCW
        return self._geaendert(el)

    def mirror_element(self, r):
        el = self._element(r)
        self.app._snapshot()
        if isinstance(el, BlockReferenz):
            el.gespiegelt = not el.gespiegelt          # about the symbol's own vertical axis
        elif hasattr(el, "spiegeln"):
            cx, cy = self._bezugspunkt(el)
            if r.get("axis", "vertical") == "horizontal":
                el.spiegeln(cx, cy, cx + 1.0, cy)
            else:
                el.spiegeln(cx, cy, cx, cy + 1.0)
        else:
            raise ValueError(f"a {el.typ} cannot be mirrored")
        return self._geaendert(el)

    def set_symbol_values(self, r):
        el = self._element(r)
        werte = {str(k): "" if v is None else str(v) for k, v in (r.get("values") or {}).items()}
        if isinstance(el, BlockReferenz):
            m = el.geraet_maske()
            bekannt = {ad.tag for ad in el.attribut_definitionen()} | \
                (set(m.werte) if m is not None else set())
        elif isinstance(getattr(el, "werte", None), dict):            # mask, terminal, cable
            m, bekannt = None, set(el.werte)
        else:
            raise ValueError(f"a {el.typ} has no values to set")
        unbekannt = sorted(set(werte) - bekannt)
        if unbekannt:
            raise ValueError(f"unknown fields {unbekannt}; this element has {sorted(bekannt)}")
        self.app._snapshot()
        # New dicts instead of in-place edits: the undo snapshot shares these dicts
        # (shallow to_dict), so mutating them would change the snapshot as well.
        if isinstance(el, BlockReferenz):
            if m is not None:
                m.werte = {**m.werte, **{k: v for k, v in werte.items() if k in m.werte}}
            el.attribute = dict(el.attribute)
            el.setze_attribute(werte)
        else:
            el.werte = {**el.werte, **werte}
        return self._geaendert(el)

    # ---- inspecting elements ------------------------------------------
    def _beschreiben(self, el, index, voll=False):
        d = {"index": index, "type": el.typ, "layer": el.layer}
        try:
            d["bbox"] = [round(v, 3) for v in el.bbox()]
        except Exception:
            pass
        if isinstance(el, BlockReferenz):
            m = el.geraet_maske()
            d.update({"name": el.block_name, "x": el.x, "y": el.y, "rotation": el.winkel,
                      "scale": el.skalierung, "mirrored": el.gespiegelt})
            if m is not None:
                d["values"] = {t: str(el.attribute.get(t, m.werte.get(t, ""))) for t in m.FELDER}
                d["role"] = {"haupt": "main", "hilfs": "auxiliary"}.get(m.rolle, m.rolle)
                d["contact_mirror"] = {"liste": "list", "rechts": "right",
                                       "unten": "below"}.get(m.spiegel, m.spiegel)
            if voll:
                d["attributes"] = dict(el.attribute)
                d["pins"] = self._pins(el)
                d["references"] = [list(o) for o in getattr(el, "refs", [])]
        else:
            if voll:
                daten = el.to_dict()
                daten.pop("elemente", None)
                d["properties"] = Bruecke_json(daten)
            if hasattr(el, "werte") and isinstance(el.werte, dict):
                d["values"] = dict(el.werte)
            if hasattr(el, "anschluss_oben"):
                d["top"] = [round(v, 3) for v in el.anschluss_oben()]
                d["bottom"] = [round(v, 3) for v in el.anschluss_unten()]
            if isinstance(el, Querverweis):
                d["base"] = [round(v, 3) for v in el.basis_punkt()]
                d["tip"] = [round(v, 3) for v in el.spitze_punkt()]
            if el.typ == "kabel":
                d["crossings"] = [round(v, 3) for v in getattr(el, "kreuzungen", []) or []]
        return d

    def get_element(self, r):
        el = self._element(r)
        return {"element": self._beschreiben(el, int(r["index"]), voll=True)}

    def find_elements(self, r):
        typ = (r.get("type") or "").lower()
        name = (r.get("name") or "").lower()
        ind = (r.get("ind") or "").strip().lower()
        out = []
        for i, el in enumerate(self.app._ziel_liste()):
            if typ and el.typ != typ:
                continue
            if name and name not in str(getattr(el, "block_name", "")).lower():
                continue
            if ind:
                kennung = ""
                if isinstance(el, BlockReferenz):
                    kennung = str(el.attribute.get("IND", ""))
                elif isinstance(getattr(el, "werte", None), dict):
                    kennung = str(el.werte.get("IND") or el.werte.get("CAB") or "")
                if kennung.strip().lower().lstrip("-") != ind.lstrip("-"):
                    continue
            out.append(self._beschreiben(el, i))
        return {"elements": out}

    # ---- wire numbers -------------------------------------------------------
    DRAHT_LAYER = "WIRE_NO"

    def _netze(self):
        """Nets of the current sheet: wire segments joined where their ends meet, at
        junctions, and THROUGH terminals (a wire number continues across a terminal).
        -> list of {"segmente": [Leitung], "pins": ["-K1:A1", ...], "pfeile": [text]}"""
        from katiecad.electrical.logic import verbindungspunkte
        from katiecad.model.core import Klemme, Verbindung
        liste = self.app._ziel_liste()
        par = {}

        def f(a):
            par.setdefault(a, a)
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a

        def u(a, b):
            par[f(a)] = f(b)

        R = lambda x, y: (round(x, 2), round(y, 2))
        segmente = [e for e in liste if isinstance(e, Leitung)]
        for s in segmente:
            u(R(s.x1, s.y1), R(s.x2, s.y2))
        for e in liste:
            if isinstance(e, Klemme):
                u(R(*e.anschluss_oben()), R(*e.anschluss_unten()))
            elif isinstance(e, Verbindung):
                arme = [R(ax, ay) for ax, ay, _d in e.anschluesse()]
                for p in arme[1:]:
                    u(arme[0], p)
        pins, pfeile = {}, {}
        for e in liste:
            if isinstance(e, BlockReferenz):
                ind = str(e.attribute.get("IND", "")).strip()
                for vp in verbindungspunkte([e]):
                    pins.setdefault(f(R(vp.x, vp.y)), []).append(f"{ind}:{vp.wert}")
            elif isinstance(e, Querverweis) and e.text.strip():
                for p in (e.basis_punkt(), e.spitze_punkt()):
                    pfeile.setdefault(f(R(*p)), []).append(e.text.strip())
        netze = {}
        for s in segmente:
            n = netze.setdefault(f(R(s.x1, s.y1)), {"segmente": [], "pins": [], "pfeile": []})
            n["segmente"].append(s)
        for wurzel, n in netze.items():
            n["pins"] = sorted(set(pins.get(wurzel, [])))
            n["pfeile"] = sorted(set(pfeile.get(wurzel, [])))
        return list(netze.values())

    def number_wires(self, r):
        """EPLAN-style wire numbers: one name per net, shown on its wire segments.
        Name priority: `names` keyed by a pin ("-PLC1:Q0.0") > cross-reference arrow text
        on the net > automatic numbers from `start`. Replaces earlier wire numbers."""
        from katiecad.model.core import Layer
        a = self.app
        namen = {str(k).strip(): str(v) for k, v in (r.get("names") or {}).items()}
        start = int(r.get("start", 1))
        min_len = float(r.get("min_length", 12.0))
        h = float(r.get("height", 2.0))
        netze = self._netze()
        if not netze:
            raise ValueError("no wires on this sheet")
        bekannt = {p for n in netze for p in n["pins"]}
        fehlt = sorted(k for k in namen if k not in bekannt)
        if fehlt:
            raise ValueError(f"pins not found on this sheet: {fehlt} (format '-IND:pin')")
        a._snapshot()
        if self.DRAHT_LAYER not in a.layers:
            a.layers[self.DRAHT_LAYER] = Layer(self.DRAHT_LAYER, "#4d4d4d", 0.25)
            try:
                a.layer_cb.config(values=list(a.layers.keys()))
            except Exception:
                pass
        liste = a._ziel_liste()
        liste[:] = [e for e in liste if not (isinstance(e, Text) and e.layer == self.DRAHT_LAYER)]
        vergeben = set(namen.values())
        naechste = start
        ergebnis = []
        # stable order: top-left first, like reading the sheet
        netze.sort(key=lambda n: (-max(max(s.y1, s.y2) for s in n["segmente"]),
                                  min(min(s.x1, s.x2) for s in n["segmente"])))
        for n in netze:
            name = next((namen[p] for p in n["pins"] if p in namen), None)
            if name is None and n["pfeile"]:
                name = n["pfeile"][0]
            if name is None:
                while str(naechste) in vergeben:
                    naechste += 1
                name = str(naechste)
                vergeben.add(name)
                naechste += 1
            segs = [s for s in n["segmente"]
                    if math.hypot(s.x2 - s.x1, s.y2 - s.y1) >= min_len] or \
                [max(n["segmente"], key=lambda s: math.hypot(s.x2 - s.x1, s.y2 - s.y1))]
            for s in segs:
                mx, my = (s.x1 + s.x2) / 2.0, (s.y1 + s.y2) / 2.0
                senkrecht = abs(s.x2 - s.x1) < abs(s.y2 - s.y1)
                t = Text(mx + (0.8 if senkrecht else 0.0), my + (0.0 if senkrecht else 0.8),
                         name, hoehe=h, winkel=90.0 if senkrecht else 0.0,
                         einfuegepunkt="oben_zentriert" if senkrecht else "unten_zentriert",
                         layer=self.DRAHT_LAYER, farbe=a.layers[self.DRAHT_LAYER].farbe)
                liste.append(t)
            ergebnis.append({"name": name, "pins": n["pins"], "arrows": n["pfeile"],
                             "labels": len(segs)})
        a.redraw()
        return {"nets": ergebnis}

    def list_nets(self, r):
        return {"nets": [{"pins": n["pins"], "arrows": n["pfeile"], "segments": len(n["segmente"])}
                         for n in self._netze()]}

    # ---- coordinate frame -------------------------------------------------
    def add_coordinate_frame(self, r):
        """Zone grid of the sheet (like the app's coordinate-field tool): column numbers
        along the top, row letters down the left. References then name the zone."""
        from katiecad.model.core import Koordinatenfeld
        a = self.app
        spalten, zeilen = int(r.get("columns", 20)), int(r.get("rows", 12))
        if not 1 <= spalten <= 99 or not 1 <= zeilen <= 26:
            raise ValueError("columns must be 1..99 and rows 1..26")
        if any(getattr(e, "typ", "") == "koordinatenfeld" for e in a._ziel_liste()) \
                and not r.get("replace"):
            raise ValueError("this sheet already has a coordinate frame (replace=true to swap it)")
        a._snapshot()
        if r.get("replace"):
            a._ziel_liste()[:] = [e for e in a._ziel_liste()
                                   if getattr(e, "typ", "") != "koordinatenfeld"]
        daten = a._layer_daten()
        daten["staerke"] = None
        kf = Koordinatenfeld(float(r["x"]), float(r["y"]), breite=float(r["width"]),
                             hoehe=float(r["height"]), spalten=spalten, zeilen=zeilen, **daten)
        a._ziel_liste().append(kf)
        a.redraw()
        return {"index": len(a._ziel_liste()) - 1, "cells": kf.zellen_rect(),
                "column_width": round((kf.zellen_rect()[2] - kf.zellen_rect()[0]) / spalten, 3),
                "row_height": round((kf.zellen_rect()[3] - kf.zellen_rect()[1]) / zeilen, 3)}

    def zone_at(self, r):
        """Zone ("row-column", e.g. "J-15") of a point on the current sheet, or ""."""
        for e in self.app._ziel_liste():
            if getattr(e, "typ", "") == "koordinatenfeld":
                z = e.zone(float(r["x"]), float(r["y"]))
                if z:
                    spalte, _, zeile = z.partition("/")
                    return {"zone": f"{zeile}-{spalte}"}
        return {"zone": ""}

    # ---- cables -----------------------------------------------------------
    def place_cable(self, r):
        """Cable line from (x, y) to the right (like the electrical toolbar's cable tool);
        vertical wires crossing it get core markings automatically."""
        from katiecad.model.core import E_CABLE, Kabel
        a = self.app
        laenge = float(r.get("length", 40.0))
        if laenge < 1.0:
            raise ValueError("length must be at least 1 mm")
        werte = {k: str(r[f]) for k, f in (("CAB", "cab"), ("MAN", "man"), ("TYP", "typ"))
                 if r.get(f)}
        daten = a._layer_daten_fuer(E_CABLE)
        daten["staerke"] = None
        a._snapshot()
        kb = Kabel(float(r["x"]), float(r["y"]), werte, laenge=laenge, **daten)
        a._ziel_liste().append(kb)
        a.redraw()
        return {"element": self._beschreiben(kb, len(a._ziel_liste()) - 1, voll=True)}

    def open_project(self, r):
        a = self.app
        pfad = os.path.abspath(r["path"])
        if not os.path.isfile(pfad):
            raise ValueError(f"{pfad} does not exist")
        from katiecad.model.project import Projekt, ProjektFehler
        try:
            Projekt.laden(pfad)                    # fail here, not in a modal message box
        except ProjektFehler as e:
            raise ValueError(f"not a valid project file ({e})")
        neuer_tab = a._tabs_da() and not a._tab_unberuehrt()
        if not neuer_tab and (a._dirty or a.projekt is not None):
            raise ValueError("save/close the open drawing or project first")
        if not a.projekt_aus_datei_oeffnen(pfad, neuer_tab=neuer_tab):
            raise ValueError("the project could not be opened")
        return {"sheets": self._blattliste(a.projekt)}

    # ---- projects and sheets (the app's own project functions, without dialogs) ----
    def _projekt(self):
        p = self.app.projekt
        if p is None:
            raise ValueError("no project open (create_project first)")
        return p

    def _blattdaten(self, r):
        """Sheet content: a copied .cadjson drawing or an empty sheet."""
        a = self.app
        quelle = r.get("from_drawing")
        if not quelle:
            return a._leere_zeichnung_daten(einstellungen_uebernehmen=False)
        import json as _json
        with open(os.path.abspath(quelle), "r", encoding="utf-8") as f:
            daten = _json.load(f)
        if not a._daten_gueltig(daten):
            raise ValueError(f"{quelle} is not a drawing file")
        return daten

    def create_project(self, r):
        from katiecad.model.project import Projekt
        a = self.app
        if a.projekt is not None:
            raise ValueError("a project is already open")
        basis = os.path.abspath(r["folder"])
        daten = self._blattdaten(r)
        neuer_tab = a._tabs_da() and not a._tab_unberuehrt()
        if not neuer_tab and a._dirty:
            raise ValueError("the open drawing has unsaved changes - save it first")
        p = Projekt.erstellen(r["name"], basis)           # <folder>/<name>/
        b = p.blatt_hinzufuegen(r.get("sheet_name") or "Sheet 1")
        a._json_atomar_schreiben(p.blatt_pfad(b), daten)
        p.speichern()
        if neuer_tab:
            a.tab_neu()
        a.projekt = p
        a._einpolig_sync()
        a._undo_pro_blatt = {}
        a._blatt_laden(0)
        p.speichern()
        return {"project": p.projektdatei, "sheets": self._blattliste(p)}

    @staticmethod
    def _blattliste(p):
        return [{"index": i, "number": p.nummer(i), "name": b.name, "file": b.datei,
                 "active": i == p.aktiv} for i, b in enumerate(p.blaetter)]

    def list_sheets(self, r):
        return {"sheets": self._blattliste(self._projekt())}

    def add_sheet(self, r):
        a, p = self.app, self._projekt()
        daten = self._blattdaten(r)
        if not a._blatt_sichern():
            raise ValueError("could not save the current sheet")
        a._stacks_merken(p.blatt_pfad(p.aktiv))
        aktiv_blatt = p.blaetter[p.aktiv]
        b = p.blatt_hinzufuegen(r.get("name") or None)           # appended
        a._json_atomar_schreiben(p.blatt_pfad(b), daten)
        ziel = r.get("position")
        if ziel is not None:
            ziel = max(0, min(int(ziel), len(p.blaetter) - 1))
            i = p.blaetter.index(b)
            while i > ziel:
                i = p.blatt_verschieben(i, -1)
        p.aktiv = p.blaetter.index(aktiv_blatt)
        p.speichern()
        a._blatt_laden(p.blaetter.index(b))
        p.speichern()
        return {"sheets": self._blattliste(p)}

    def switch_sheet(self, r):
        a, p = self.app, self._projekt()
        i = int(r["index"])
        if not 0 <= i < len(p.blaetter):
            raise ValueError(f"sheet index {i} out of range (0..{len(p.blaetter) - 1})")
        if not a.blatt_wechseln(i):
            raise ValueError("could not switch the sheet")
        return {"sheets": self._blattliste(p)}

    def save_project(self, r):
        self._projekt()
        if not self.app.projekt_speichern():
            raise ValueError("saving the project failed")
        return {"project": self.app.projekt.projektdatei}

    def place_terminal(self, r):
        """Terminal (like the electrical toolbar's terminal tool); snaps into a wire
        that runs through (x, y)."""
        from katiecad.model.core import E_CLAMPS, Klemme
        a = self.app
        werte = {"IND": r.get("strip", "-X1"), "NUM": str(r.get("number", "1"))}
        daten = a._layer_daten_fuer(E_CLAMPS)
        daten["staerke"] = None
        kl = Klemme(r["x"], r["y"], werte,
                    darstellung="kasten" if r.get("style") == "box" else "kreis", **daten)
        a._snapshot()
        a._ziel_liste().append(kl)
        eingerastet = a._einrasten([kl])
        a.redraw()
        return {"index": len(a._ziel_liste()) - 1, "snapped_into_wire": bool(eingerastet),
                "top": [round(v, 3) for v in kl.anschluss_oben()],
                "bottom": [round(v, 3) for v in kl.anschluss_unten()]}

    def save_drawing(self, r):
        """Save the open single drawing as .cadjson, like File > Save as (no dialog)."""
        a = self.app
        if a.projekt is not None:
            raise ValueError("a project is open - projects are saved with Project > Save")
        pfad = os.path.abspath(r["path"])
        if not pfad.lower().endswith(".cadjson"):
            pfad += ".cadjson"
        if os.path.exists(pfad) and not r.get("overwrite") and pfad != a._datei_pfad:
            raise ValueError(f"{pfad} exists - pass overwrite=true to replace it")
        if not os.path.isdir(os.path.dirname(pfad)):
            raise ValueError(f"folder does not exist: {os.path.dirname(pfad)}")
        daten = a._zeichnung_daten()
        a._json_atomar_schreiben(pfad, daten)          # atomic; keeps a .bak
        a._mark_clean()
        a._datei_pfad = pfad
        a._update_titel()
        a.status.set(f"Saved: {pfad}")
        return {"path": pfad, "bytes": os.path.getsize(pfad),
                "elements": len(daten.get("elemente", []))}

    def open_drawing(self, r):
        """Open a .cadjson drawing; in a new tab when the current one has content."""
        import json as _json
        a = self.app
        pfad = os.path.abspath(r["path"])
        with open(pfad, "r", encoding="utf-8") as f:
            daten = _json.load(f)                      # fail here, not in a modal box
        if not a._daten_gueltig(daten):
            raise ValueError(f"{pfad} is not a drawing file")
        if a._tabs_da() and not a._tab_unberuehrt():
            a.tab_neu()
        elif a._dirty:
            raise ValueError("the open drawing has unsaved changes - save it first")
        a._einzeldatei_laden(pfad)
        a.zoom_grenzen()
        return {"path": pfad, "elements": len(a.elemente)}

    def export_pdf(self, r):
        from katiecad.fileio.pdf import pdf_erzeugen
        pfad = os.path.abspath(r["path"])
        quelle = r.get("source", "model")
        if quelle not in ("model", "layout"):
            raise ValueError("source must be 'model' or 'layout'")
        daten = pdf_erzeugen(self.app, "modell" if quelle == "model" else "layout",
                             bool(r.get("colour", True)), bool(r.get("frame", False)))
        with open(pfad, "wb") as f:
            f.write(daten)
        return {"path": pfad, "bytes": len(daten)}

    # ---- menus, views, dialogs (no mouse: everything runs inside the app) ----
    def _menues(self):
        """[(label, tk.Menu)] of the menu bar."""
        leiste = getattr(self.app, "_menuleiste", None)
        if leiste is not None and getattr(leiste, "_eintraege", None):
            return [(w.cget("text"), m) for w, m in leiste._eintraege]
        bar = self.app.root.nametowidget(self.app.root.cget("menu"))
        return [(bar.entrycget(i, "label"), bar.nametowidget(bar.entrycget(i, "menu")))
                for i in range(bar.index("end") + 1) if bar.type(i) == "cascade"]

    @staticmethod
    def _norm(text):
        """Label for matching: no '...', no radio/check marks, single spaces, lower case."""
        s = str(text).replace("…", "").replace("...", "").replace("&", "")
        s = s.strip().lstrip("●○✓• ")
        return " ".join(s.split()).lower()

    def _eintraege(self, menu):
        ende = menu.index("end")
        for i in range(0 if ende is None else ende + 1):
            typ = menu.type(i)
            if typ in ("separator", "tearoff"):
                continue
            yield i, typ, menu.entrycget(i, "label")

    def list_menu(self, r):
        out = []

        def lauf(menu, pfad, tiefe):
            for i, typ, label in self._eintraege(menu):
                p = f"{pfad}/{label}"
                if typ == "cascade":
                    if tiefe < 4:
                        lauf(menu.nametowidget(menu.entrycget(i, "menu")), p, tiefe + 1)
                else:
                    out.append({"path": p, "state": menu.entrycget(i, "state")})

        for label, menu in self._menues():
            lauf(menu, label, 0)
        return {"items": out}

    def invoke_menu(self, r):
        teile = [self._norm(t) for t in str(r["path"]).split("/") if t.strip()]
        if len(teile) < 2:
            raise ValueError("path needs at least 'Menu/Item', e.g. 'Help/About'")
        menu = next((m for l, m in self._menues() if self._norm(l) == teile[0]), None)
        if menu is None:
            raise ValueError(f"no menu {teile[0]!r}")
        for n, teil in enumerate(teile[1:], 1):
            treffer = [(i, typ) for i, typ, l in self._eintraege(menu)
                       if self._norm(l) == teil]
            if not treffer:
                raise ValueError(f"no entry {teil!r} under {'/'.join(teile[:n])!r}")
            i, typ = treffer[0]
            if typ == "cascade":
                menu = menu.nametowidget(menu.entrycget(i, "menu"))
                continue
            if n != len(teile) - 1:
                raise ValueError(f"{teil!r} is not a sub menu")
            if menu.entrycget(i, "state") == "disabled":
                raise ValueError(f"{teil!r} is disabled")
            # deferred: a dialog's modal loop must not block this reply
            self.app.root.after(10, lambda m=menu, i=i: m.invoke(i))
            return {"invoked": str(r["path"])}
        raise ValueError(f"{r['path']!r} names a sub menu, not an entry")

    def set_view(self, r):
        a = self.app
        ansicht = r["view"]
        if ansicht in ("model", "layout"):
            if a.ansicht3d_aktiv():
                a.ansicht3d_umschalten()
            if ansicht == "model":
                a.ansicht.set("modell")
            else:
                n = int(r.get("layout", 0))
                if not 0 <= n < len(a.layouts):
                    raise ValueError(f"layout index {n} out of range (0..{len(a.layouts) - 1})")
                a.ansicht.set(f"layout:{n}")
            a.ansicht_wechseln()
        elif ansicht == "3d":
            if a._ist_layout():                     # 3D belongs to the model view
                a.ansicht.set("modell")
                a.ansicht_wechseln()
            if not a.ansicht3d_aktiv():
                a.ansicht3d_umschalten()
        else:
            raise ValueError("view must be 'model', 'layout' or '3d'")
        return {"view": ansicht}

    def _knoepfe(self, w=None):
        """All widgets with a text and an invoke() (buttons), depth first."""
        w = w or self.app.root
        for k in w.winfo_children():
            try:
                if hasattr(k, "invoke") and k.cget("text"):
                    yield k
            except Exception:
                pass
            yield from self._knoepfe(k)

    def press_button(self, r):
        ziel = self._norm(r["text"])
        treffer = [k for k in self._knoepfe() if self._norm(k.cget("text")) == ziel]
        if not treffer:
            raise ValueError(f"no button {r['text']!r}")
        k = treffer[int(r.get("nth", 0))]
        self.app.root.after(10, k.invoke)          # deferred, like invoke_menu
        return {"pressed": k.cget("text"), "matches": len(treffer)}

    def close_dialogs(self, r):
        tk = sys.modules["tkinter"]
        n = 0
        for w in list(self.app.root.winfo_children()):
            if isinstance(w, tk.Toplevel):
                try:
                    w.destroy()
                    n += 1
                except Exception:
                    pass
        leiste = getattr(self.app, "_menuleiste", None)
        if leiste is not None:
            leiste.schliessen()
        return {"closed": n}

    def _kivy_bild(self):
        """Whole app window from Kivy's framebuffer: no raising, no focus change."""
        import tempfile
        from kivy.core.window import Window
        from PIL import Image
        self.app.root.update()
        pfad = Window.screenshot(name=os.path.join(tempfile.gettempdir(),
                                                   "katiecad_bridge.png"))
        try:
            with Image.open(pfad) as img:
                return img.convert("RGB")
        finally:
            try:
                os.remove(pfad)
            except OSError:
                pass

    def screenshot(self, r):
        if getattr(sys.modules.get("tkinter"), "KT_SCHICHT", False):
            img = self._kivy_bild()
            if not r.get("window"):
                c, root = self.app.canvas, self.app.root
                f = img.width / max(1, root.winfo_width())
                x, y = c.winfo_rootx() - root.winfo_rootx(), c.winfo_rooty() - root.winfo_rooty()
                # the framebuffer also holds the app's own title bar above the root widget
                y += max(0.0, img.height / f - root.winfo_height())
                img = img.crop((round(x * f), round(y * f),
                                round((x + c.winfo_width()) * f),
                                round((y + c.winfo_height()) * f)))
            buf = io.BytesIO()
            img.save(buf, "PNG")
            return {"png_base64": base64.b64encode(buf.getvalue()).decode()}
        return self._screenshot_tk(r)

    def _screenshot_tk(self, r):
        """Tk interface: screen grab (raises the window briefly)."""
        from PIL import ImageGrab
        c = self.app.root if r.get("window") else self.app.canvas
        root = self.app.root
        root.deiconify()
        root.lift()
        root.attributes("-topmost", True)      # screen grab needs it on top
        root.update()
        try:
            x, y = c.winfo_rootx(), c.winfo_rooty()
            img = ImageGrab.grab(bbox=(x, y, x + c.winfo_width(),
                                       y + c.winfo_height()))
        finally:
            root.attributes("-topmost", False)
        buf = io.BytesIO()
        img.save(buf, "PNG")
        return {"png_base64": base64.b64encode(buf.getvalue()).decode()}


def starten(app, port=PORT):
    bruecke = _Bruecke(app)

    class Handler(socketserver.StreamRequestHandler):
        def handle(self):
            for zeile in self.rfile:
                zeile = zeile.strip()
                if not zeile:
                    continue
                try:
                    req = json.loads(zeile)
                    res = bruecke.aufrufen(req)
                except Exception as e:
                    res = {"ok": False, "error": f"bad request: {e}"}
                self.wfile.write((json.dumps(res) + "\n").encode())

    class Server(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
        daemon_threads = True

    srv = Server(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    app.root.after(30, bruecke.pumpe)
    print(f"[KatieCAD] automation bridge on 127.0.0.1:{port}")
    return srv
