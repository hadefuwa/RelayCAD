# -*- coding: utf-8 -*-
"""
relaycad_skin/lektionen.py - building blocks for tutorials 3 to 20 (BSD-3-Clause).

Lessons 1 and 2 (tutorial.py, tutorial2.py) are written step by step.  The PLC-controls series
(lessons 3 to 20, relaycad_skin/lektionen_plc.py) is built from the pieces in this module:

  * Geraet     one symbol on the sheet: where it goes, how to pick it, how to detect it.  The devices
               of a lesson are laid out in columns; inside a column every device is aligned to the
               one above it, so pins that face each other line up and the red wires draw themselves.
  * Werkbank   collects the steps of one lesson (intro, empty sheet, devices, tools, menus, reports).

Like the other lessons these only watch the program's state, so the user does every step in the
real program; every placing step also has a "place it for me" button.  The engine (ring, card,
polling) is in tutorial.py.
"""

import os
import re

from relaycad.common.i18n import tr
from relaycad.model.blocks import block_laden, symbol_ordner
from relaycad.electrical.logic import E_LINES
from relaycad.model.core import (BlockReferenz, Kabel, Klemme, Koordinatenfeld, Leitung, Querverweis,
                                 Verbindung, Verbindungspunkt)

TOL = 0.6
RASTER = 5.0


def _t(en, de):
    from relaycad_skin.tutorial import _t as t
    return t(en, de)


def sub(text):
    """{menu.projekt.doku} -> the interface word in the current language."""
    return re.sub(r"\{([a-z_0-9.]+)\}", lambda m: tr(m.group(1)), text)


def _p(paar):
    """A text given as (English, German)."""
    return sub(_t(paar[0], paar[1]))


def _r5(v):
    return RASTER * round(v / RASTER)


# ------------------------------------------------------------------ state helpers
def projekt(t):
    return t.app.projekt


def berichte(t):
    p = projekt(t)
    return {b.bericht for b in p.blaetter if b.bericht} if p is not None else set()


def anzahl(t, klasse):
    return sum(1 for e in t._liste() if isinstance(e, klasse))


def _inhalt(t):
    """Number of drawn elements on the sheet, not counting the coordinate grid (a new sheet
    copies the grid from the previous one, which still counts as an empty sheet)."""
    from relaycad.model.core import Koordinatenfeld
    return sum(1 for e in t._liste() if not isinstance(e, Koordinatenfeld))


def wert(block, tag):
    """A device field the user really filled in (the empty form shows the tag itself)."""
    if block is None:
        return ""
    m = block.geraet_maske()
    v = str(block.attribute.get(tag, (m.werte.get(tag, "") if m is not None else ""))).strip()
    return "" if v in ("", tag) else v


# ------------------------------------------------------------------ devices
class Geraet:
    """One symbol of a lesson.  ind = device name, felder = extra fields (TYP ...), spalte = column,
    luecke = distance between this device's top pins and the bottom pins of the device above,
    x / y = fixed position (otherwise worked out by Werkbank.geraete)."""

    def __init__(self, ordner, symbol, ind, typ="", spalte=0, luecke=20.0, x=None, y=None, felder=None,
                 neben=False, ind_tag="IND", groesse=None):
        self.ind_tag = ind_tag             # attribute holding the device name (footprints: DEV)
        self.groesse = groesse             # (width, height) of a footprint without pins
        self.ordner, self.symbol, self.ind = ordner, symbol, ind
        self.felder = dict(felder or {})
        if typ:
            self.felder.setdefault("TYP", typ)
        self.typ = self.felder.get("TYP", "")
        self.spalte, self.luecke = spalte, luecke
        self.x, self.y = x, y
        self.neben = neben                 # start a new column to the right of the previous device
        self.block = None                  # internal block name (read from the symbol file)
        self.pins = []                     # (name, dx, dy, directions)
        self._def = None

    # ---- the symbol file
    def pfad(self):
        return os.path.join(symbol_ordner(), self.ordner, self.symbol + ".relayblock")

    def laden(self, app):
        if self._def is None:
            d = block_laden(self.pfad(), app._dict_zu_element)
            self._def = d
            self.block = d.name
            self.pins = [(e.wert, e.x, e.y, list(e.richtungen or [])) for e in d.elemente
                         if isinstance(e, Verbindungspunkt)]
        return self._def

    def oben(self):
        """(y, [x of the pins on the top row]) in the symbol's own coordinates, or None."""
        ps = [p for p in self.pins if 90 in p[3]] or [p for p in self.pins if not p[3]]
        if not ps:
            return None
        y = max(p[2] for p in ps)
        return y, [p[1] for p in ps if abs(p[2] - y) < 0.1]

    def unten(self):
        ps = [p for p in self.pins if 270 in p[3]]
        if not ps:
            return None
        y = min(p[2] for p in ps)
        return y, [p[1] for p in ps if abs(p[2] - y) < 0.1]

    def rahmen(self):
        """Rough bounding box (x1, y1, x2, y2) in drawing mm, for the ring and the view."""
        if self.groesse:
            return (self.x - self.groesse[0] / 2, self.y - self.groesse[1] / 2,
                    self.x + self.groesse[0] / 2, self.y + self.groesse[1] / 2)
        xs = [p[1] for p in self.pins] or [0.0]
        ys = [p[2] for p in self.pins] or [0.0]
        return (self.x + min(xs) - 8, self.y + min(ys) - 6, self.x + max(xs) + 8, self.y + max(ys) + 6)

    # ---- the sheet
    def da(self, t):
        return self.finden(t) is not None

    def finden(self, t):
        for e in t._liste():
            if (isinstance(e, BlockReferenz) and e.block_name == self.block
                    and abs(e.x - self.x) < TOL and abs(e.y - self.y) < TOL):
                return e
        return None

    def anzahl(self, t):
        return t._anzahl_bloecke(self.block)

    def setzen(self, t):
        """Places this device exactly as the user would (used by the "place it for me" buttons)."""
        a = t.app
        if self.da(t):
            return
        a._warte_auf_blockpunkt = False
        a._block_einfuege_name = None
        a._snapshot()
        d = self.laden(a)
        a.block_bibliothek.setze(d, persistieren=False)
        ref = BlockReferenz(self.x, self.y, d.name, d.elemente, layer=a._block_layer(d.elemente),
                            farbe=a.zeichenfarbe, linientyp=a.linientyp.get(),
                            eig_farbe=a.eigene_farbe.get(), staerke=a._staerke_neu())
        werte = dict(self.felder)
        werte[self.ind_tag] = self.ind
        m = ref.geraet_maske()
        if m is not None:
            m.werte.update(werte)
        try:
            ref.setze_attribute(werte)
        except Exception:
            pass
        a._ziel_liste().append(ref)
        a._einrasten([ref])
        a.redraw()


def anordnen(app, geraete, spalten_x, y_start):
    """Works out x and y of every device that has no fixed position.  Devices of one column are
    stacked top to bottom; a device is shifted sideways so its top pins sit under the bottom pins of
    the device above.  Returns how many pin pairs line up (the wires that will draw themselves)."""
    letzter = {}                           # column -> previous device
    spalte_von_neben = 0
    paare = 0
    for g in geraete:
        g.laden(app)
        if g.neben:
            spalte_von_neben = max(spalte_von_neben, g.spalte)
        if g.x is not None and g.y is not None:
            letzter[g.spalte] = g
            continue
        prev = letzter.get(g.spalte)
        o = g.oben()
        cx = spalten_x[min(g.spalte, len(spalten_x) - 1)]
        if prev is None:
            g.x = cx
            g.y = _r5(y_start - (o[0] if o else 0.0))
        else:
            u = prev.unten()
            if u is not None and o is not None:
                g.x = prev.x + _r5(min(u[1]) - min(o[1]))
                g.y = _r5(prev.y + u[0] - g.luecke - o[0])
                prev_x = {round(prev.x + dx, 1) for dx in u[1]}
                paare += sum(1 for dx in o[1] if round(g.x + dx, 1) in prev_x)
            else:
                g.x = prev.x
                low = min([p[2] for p in prev.pins] or [0.0])
                g.y = _r5(prev.y + low - g.luecke - (o[0] if o else 0.0))
        letzter[g.spalte] = g
    return paare


# ------------------------------------------------------------------ wiring
def netz_ok(elemente, gruppen):
    """True when every group of pins ("K6:13"; "@L1" is a supply arrow) sits on one net and no two
    groups share a net. How the wires run does not matter, only what they connect."""
    from relaycad_skin import drahtnummern
    netze = [set(n["pins"]) | {"@" + p for p in n["pfeile"]} for n in drahtnummern.netze(elemente)]
    belegt = set()
    for gruppe in gruppen:
        nr = next((i for i, n in enumerate(netze) if set(gruppe) <= n), None)
        if nr is None or nr in belegt:
            return False
        belegt.add(nr)
    return True


def leitungen_ziehen(elemente, wege, **stil):
    """Draws the paths (lists of points at right angles) as wires. Where a wire ends on the run of
    another, that one is split there; a junction dot goes where three or more wire ends meet.
    Wires that only cross stay unconnected."""
    r = lambda x, y: (round(x, 2), round(y, 2))
    da = {frozenset((r(l.x1, l.y1), r(l.x2, l.y2))) for l in elemente if isinstance(l, Leitung)}
    for weg in wege:
        for (x1, y1), (x2, y2) in zip(weg, weg[1:]):
            if frozenset((r(x1, y1), r(x2, y2))) not in da:
                elemente.append(Leitung(x1, y1, x2, y2, **stil))
    enden = {r(*p) for l in elemente if isinstance(l, Leitung) for p in ((l.x1, l.y1), (l.x2, l.y2))}
    for x, y in enden:
        for l in [l for l in elemente if isinstance(l, Leitung)]:
            quer = abs(l.y1 - l.y2) < 0.05 and abs(y - l.y1) < 0.05 and min(l.x1, l.x2) + 0.05 < x < max(l.x1, l.x2) - 0.05
            hoch = abs(l.x1 - l.x2) < 0.05 and abs(x - l.x1) < 0.05 and min(l.y1, l.y2) + 0.05 < y < max(l.y1, l.y2) - 0.05
            if quer or hoch:
                rest = Leitung(x, y, l.x2, l.y2, **stil)
                l.x2, l.y2 = x, y
                elemente.append(rest)
    punkte = {r(v.x, v.y) for v in elemente if isinstance(v, Verbindung)}
    arme = {}
    for l in [l for l in elemente if isinstance(l, Leitung)]:
        for a, b in (((l.x1, l.y1), (l.x2, l.y2)), ((l.x2, l.y2), (l.x1, l.y1))):
            richtung = (0 if b[0] > a[0] else 180) if abs(b[0] - a[0]) > abs(b[1] - a[1]) else (90 if b[1] > a[1] else 270)
            arme.setdefault(r(*a), set()).add(richtung)
    for (x, y), richtungen in sorted(arme.items()):
        if len(richtungen) >= 3 and (x, y) not in punkte:
            elemente.append(Verbindung(x, y, arme=sorted(richtungen), punkt=True, **stil))


# ------------------------------------------------------------------ the step collector
class Werkbank:
    def __init__(self, t):
        self.t = t
        self.a = t.app
        self.s = []
        self.alle = []                      # every device of the current sheet of the lesson
        self.vorige = []                    # devices of earlier sheets of the lesson
        self._ansicht = None                # (y_min, y_max, x_mitte) once devices are laid out
        # the lessons are laid out for A4; on a taller sheet everything moves up by the difference
        groesse = getattr(self.a, "_blatt_groesse", None)
        self.dy = _r5(max(0.0, groesse()[1] - 210.0)) if groesse else 0.0

    # ---- small helpers
    def weiter(self, label=None):
        return [(label or _t("Next", "Weiter"), "weiter")]

    def fertig_knopf(self):
        return [(_t("Finish", "Fertig"), "ende")]

    def add(self, **st):
        self.s.append(st)
        return st

    def ansicht(self):
        """Fits every device of the lesson into the drawing area."""
        t, a = self.t, self.a
        if not self.alle:
            return
        x1 = min(g.rahmen()[0] for g in self.alle)
        y1 = min(g.rahmen()[1] for g in self.alle)
        x2 = max(g.rahmen()[2] for g in self.alle)
        y2 = max(g.rahmen()[3] for g in self.alle)
        try:
            a.canvas.update_idletasks()
            cw = a.canvas.winfo_width() or 900
            ch = a.canvas.winfo_height() or 600
            zoom = min(ch * 0.8 / max(y2 - y1, 20.0), cw * 0.55 / max(x2 - x1, 20.0), 8.0)
            a.view["zoom"] = zoom
            a.view["ox"] = cw * 0.4 - (x1 + x2) / 2 * zoom
            a.view["oy"] = ch * 0.1 + y2 * zoom
            a.redraw()
        except Exception as ex:
            print(f"[RelayCAD] Lektion: Ansicht: {ex}")

    # ---- generic steps
    def intro(self, titel, text, knopf=None):
        self.add(titel=_p(titel), text=_p(text),
                 knoepfe=[(_p(knopf) if knopf else _t("Let's go", "Los geht's"), "weiter"),
                          (_t("Not now", "Nicht jetzt"), "ende")])

    def info(self, titel, text, ziel=None, vorher=None, knopf=None):
        self.add(titel=_p(titel), text=_p(text) if not callable(text) else text, ziel=ziel, vorher=vorher,
                 knoepfe=self.weiter(_p(knopf) if knopf else None))

    def leer(self):
        t = self.t
        self.add(titel=_t("Start with an empty sheet", "Mit einem leeren Blatt beginnen"),
                 text=_t("This drawing already has content. Open File > New for a blank drawing, or "
                         "Project > New sheet to add a sheet to your project.",
                         "Diese Zeichnung ist nicht leer. Öffne Datei > Neu für eine leere Zeichnung "
                         "oder Projekt > Neues Blatt, um ein Blatt zum Projekt hinzuzufügen."),
                 ziel=lambda: t._rect_menue(0),
                 nur_wenn=lambda: _inhalt(t) > 0,
                 fertig=lambda: _inhalt(t) == 0)

    def blatt(self, name_en, name_de):
        """The lesson draws on its own sheet of the running project. An empty drawing sheet (the one
        lesson 3 left behind, or a new project's first sheet) is used as it is; otherwise the user
        adds a sheet with the + button under the sheet list."""
        t = self.t
        z = {"n0": 0}

        def n_blaetter():
            p = projekt(t)
            return sum(1 for b in p.blaetter if not getattr(b, "bericht", False)) if p is not None else 0

        def aktiv_ok():
            p = projekt(t)
            if p is None or not p.blaetter or not (0 <= p.aktiv < len(p.blaetter)):
                return False
            return not getattr(p.blaetter[p.aktiv], "bericht", False) and _inhalt(t) == 0

        name = _t(name_en, name_de)
        self.add(titel=_t("A sheet for this lesson", "Ein Blatt für diese Lektion"),
                 text=_t("Every lesson adds to the same project. Press the + button under the sheet list "
                         "(or Project > New sheet) to add a sheet for this lesson, then press F2 and call it "
                         "\"%s\"." % name,
                         "Jede Lektion ergänzt dasselbe Projekt. Klicke den Knopf + unter der Blattliste "
                         "(oder Projekt > Neues Blatt), um ein Blatt für diese Lektion anzulegen, drücke dann "
                         "F2 und nenne es \"%s\"." % name),
                 ziel=lambda: t._rect_baum(),
                 nur_wenn=lambda: not aktiv_ok(),
                 vorher=lambda: z.update(n0=n_blaetter()),
                 fertig=lambda: aktiv_ok() and n_blaetter() > z["n0"],
                 knoepfe=[(_t("Skip this step", "Schritt überspringen"), "weiter")])

    def neues_blatt(self, name_en, name_de):
        """The lesson continues on a second sheet: the devices placed so far stay where they are, the
        view is refitted to the devices that follow."""
        self.vorige.extend(self.alle)
        self.alle = []
        self.blatt(name_en, name_de)

    def reiter(self, ws="elektro", text=None):
        """Click the workspace tab that holds the tools of the lesson (skipped when it is already
        selected, on the All tab and in the Classic interface style)."""
        self.add(**self.t.schritt_reiter(ws, text=_p(text) if text else None))

    def blockleiste(self):
        t, a = self.t, self.a
        self.reiter("elektro", ("Click the {tb.ws.elektro} tab. Its toolbar, the {menu.elektro} menu and the "
                                "symbol bar are what this lesson uses.",
                                "Klicke den Reiter {tb.ws.elektro}. Seine Werkzeugleiste, das Menü "
                                "{menu.elektro} und die Symbolleiste braucht diese Lektion."))
        self.add(titel=_t("Open the symbol bar", "Symbolleiste öffnen"),
                 text=_t("Symbols live in a bar beside the drawing. Click View, then Block browser bar, "
                         "then Dock right.",
                         "Die Symbole liegen in einer Leiste neben der Zeichnung. Klicke Ansicht, dann "
                         "Blockleiste, dann Rechts andocken."),
                 ziel=lambda: t._rect_menue(4),
                 nur_wenn=lambda: not a._blockleiste_offen(),
                 fertig=lambda: a._blockleiste_offen())

    def projekt(self):
        t = self.t
        self.add(titel=_t("Create a project", "Projekt anlegen"),
                 text=_t("This lesson needs a project. Choose Project > %s, name it, pick a folder and "
                         "press OK." % tr("menu.projekt.erstellen"),
                         "Diese Lektion braucht ein Projekt. Wähle Projekt > %s, vergib einen Namen, "
                         "wähle einen Ordner und bestätige mit OK." % tr("menu.projekt.erstellen")),
                 ziel=lambda: t._rect_menue(1),
                 nur_wenn=lambda: projekt(t) is None,
                 fertig=lambda: projekt(t) is not None)

    def werkzeug(self, titel, text, key, hinweis=None, ziel=None):
        t, a = self.t, self.a
        self.add(titel=_p(titel), text=_p(text), dialog_text=_p(hinweis) if hinweis else None,
                 ziel=ziel or (lambda: t._rect_werkzeug(key)),
                 fertig=lambda: a.aktives_werkzeug.get() == key)

    def auswahl(self):
        t, a = self.t, self.a
        self.add(titel=_t("Back to the Select tool", "Zurück zum Auswahl-Werkzeug"),
                 text=_t("Press Esc, or click the Select tool (the arrow at the far left of the toolbar).",
                         "Drücke Esc oder klicke das Auswahl-Werkzeug (der Pfeil ganz links in der "
                         "Werkzeugleiste)."),
                 ziel=lambda: t._rect_werkzeug("auswahl"),
                 fertig=lambda: a.aktives_werkzeug.get() == "auswahl")

    def menue(self, titel, text, index, fertig, hinweis=None, ueberspringen=False, dialog=None):
        t = self.t
        knoepfe = [(_t("Skip this step", "Schritt überspringen"), "weiter")] if ueberspringen else None
        self.add(titel=_p(titel), text=_p(text) if not callable(text) else text,
                 dialog_text=_p(dialog) if dialog else None,
                 ziel=lambda: t._rect_menue(index), fertig=fertig, hinweis=hinweis, knoepfe=knoepfe)

    def zaehlen(self, titel, text, klasse, n, ziel=None, hinweis=None, dialog=None, key=None):
        """Waits until n elements of this class are on the sheet (terminals, cables ...)."""
        t, a = self.t, self.a
        z = {"n0": 0}
        self.add(titel=_p(titel), text=_p(text), dialog_text=_p(dialog) if dialog else None,
                 ziel=ziel or (lambda: t._rect_werkzeug(key) if key else None),
                 vorher=lambda: z.update(n0=anzahl(t, klasse)),
                 fertig=lambda: anzahl(t, klasse) >= z["n0"] + n,
                 hinweis=hinweis,
                 knoepfe=[(_t("Skip this step", "Schritt überspringen"), "weiter")])

    def drahtschritt(self, titel, text, n, von_bis, ziel_key="leitung"):
        """Wires that do not draw themselves: the user picks the Wire tool and joins pins."""
        t, a = self.t, self.a
        z = {"n0": 0}
        x1, y1, x2, y2 = von_bis
        y1, y2 = y1 + self.dy, y2 + self.dy
        self.add(titel=_p(titel), text=_p(text),
                 ziel=lambda: (t._rect_mm(x1, y1, x2, y2, pad=14) if a.aktives_werkzeug.get() == ziel_key
                               else t._rect_werkzeug(ziel_key)),
                 vorher=lambda: z.update(n0=t._anzahl_leitungen()),
                 fertig=lambda: t._anzahl_leitungen() >= z["n0"] + n,
                 knoepfe=[(_t("Skip this step", "Schritt überspringen"), "weiter")])

    def bericht(self, schluessel, titel=None, zusatz=None):
        """Project > Create / update documentation with the given report types ticked."""
        t = self.t
        namen = ", ".join("\"%s\"" % tr("rep." + k) for k in schluessel)
        gewuenscht = set(schluessel)

        def hinweis():
            b = berichte(t)
            if b and not gewuenscht <= b:
                fehlt = ", ".join("\"%s\"" % tr("rep." + k) for k in schluessel if k not in b)
                return _t("Not ticked yet: %s. Open the window again and tick it." % fehlt,
                          "Noch nicht angehakt: %s. Öffne das Fenster erneut und hake es an." % fehlt)
            return ""

        self.add(titel=_p(titel) if titel else _t("Create the report", "Den Bericht erzeugen"),
                 text=_t("Choose Project > %s, tick %s%s and press %s."
                         % (tr("menu.projekt.doku"), namen,
                            (" (%s)" % zusatz[0]) if zusatz else "", tr("dlg.doku.erzeugen")),
                         "Wähle Projekt > %s, hake %s an%s und drücke %s."
                         % (tr("menu.projekt.doku"), namen,
                            (" (%s)" % zusatz[1]) if zusatz else "", tr("dlg.doku.erzeugen"))),
                 ziel=lambda: t._rect_menue(1),
                 fertig=lambda: gewuenscht <= berichte(t),
                 hinweis=hinweis,
                 knoepfe=[(_t("Skip this step", "Schritt überspringen"), "weiter")])

    def felder(self, g, tags, titel, text):
        """Double-click a device and fill in fields."""
        t = self.t
        self.add(titel=_p(titel), text=_p(text),
                 dialog_text=_t("Fill in %s, then press OK." % ", ".join(tags),
                                "Fülle %s aus und bestätige mit OK." % ", ".join(tags)),
                 ziel=lambda: t._rect_mm(*g.rahmen(), pad=4),
                 fertig=lambda: all(wert(g.finden(t), tag) for tag in tags),
                 knoepfe=[(_t("Skip this step", "Schritt überspringen"), "weiter")])

    def pfeile(self, titel, text, liste, dialog):
        """Supply arrows: liste = [(text, x, y, direction in degrees)], marked as external.  A
        function instead of the list is asked when needed (None: nothing to do)."""
        t, a = self.t, self.a
        if callable(liste):
            orte, dy = liste, 0.0
        else:
            orte, dy = (lambda: liste), self.dy

        def da(name):
            return any(isinstance(e, Querverweis) and e.text.strip().upper() == name and e.extern
                       for e in t._liste())

        def setzen():
            a._snapshot()
            daten = a._layer_daten_fuer(E_LINES)
            daten["eig_farbe"], daten["staerke"] = True, None
            for name, x, y, richtung in orte() or []:
                if not da(name):
                    a._ziel_liste().append(Querverweis(x, y + dy, name, "ankommend", richtung,
                                                       extern=True, **daten))
            a.redraw()

        self.add(titel=_p(titel), text=_p(text), dialog_text=_p(dialog),
                 ziel=lambda: t._rect_menue("menu.elektro"),
                 nur_wenn=lambda: not all(da(n) for n, *_r in orte() or []),
                 fertig=lambda: all(da(n) for n, *_r in orte() or []),
                 knoepfe=[(_t("Place them for me", "Für mich platzieren"), setzen),
                          (_t("Skip this step", "Schritt überspringen"), "weiter")])

    def netz(self, titel, text, gruppen, wege):
        """A wiring step: done when the pins of every group are connected, however the wires run.
        gruppen and wege may be functions, for pins whose place the user chose (None: skip)."""
        t, a = self.t, self.a
        dy = self.dy
        if not callable(gruppen):
            fest_g, gruppen = gruppen, lambda: fest_g
        if not callable(wege):
            fest_w, wege = [[(x, y + dy) for x, y in weg] for weg in wege], None
        orte = wege or (lambda: fest_w)

        def fertig():
            g = gruppen()
            return g is not None and netz_ok(t._liste(), g)

        def rahmen():
            p = [p for weg in orte() or [] for p in weg]
            if not p:
                return None
            return t._rect_mm(min(x for x, _y in p), min(y for _x, y in p),
                              max(x for x, _y in p), max(y for _x, y in p), pad=4)

        def ziehen():
            a._snapshot()
            leitungen_ziehen(a._ziel_liste(), orte() or [], layer=a._elektro_layer(E_LINES))
            a.redraw()

        self.add(titel=_p(titel), text=_p(text),
                 ziel=rahmen,
                 nur_wenn=lambda: gruppen() is not None and not fertig(),
                 fertig=fertig,
                 knoepfe=[(_t("Draw these wires for me", "Leitungen für mich ziehen"), ziehen),
                          (_t("Skip this step", "Schritt überspringen"), "weiter")])

    def ende(self, titel, text, naechste=None):
        t = self.t
        knoepfe = []
        if naechste:
            from relaycad_skin.lektionen_plc import KURZNAMEN
            nm = KURZNAMEN.get(naechste)
            if nm:
                knoepfe.append((_p(nm), lambda: t.lektion_starten(naechste)))
        knoepfe.append((_t("Finish", "Fertig"), "ende"))
        self.add(titel=_p(titel), text=_p(text), knoepfe=knoepfe)

    # ---- devices
    def geraete(self, liste, spalten_x=(60.0,), y_start=160.0, titel=None, draehte=True):
        """Pick and place steps for every device (two steps each), then a note on the wires that drew
        themselves.  The first device of the lesson also fits the view."""
        t, a = self.t, self.a
        erste = not self.alle
        paare = anordnen(a, liste, list(spalten_x), y_start)
        self.alle.extend(liste)
        bestand = list(liste)
        for i, g in enumerate(liste):
            self.add(**self._waehlen(g, bestand, vorher=(self.ansicht if (erste and i == 0) else None)))
            self.add(**self._setzen(g))
        if draehte and paare:
            def bbox():                      # read late: the devices may still move up
                return (min(g.rahmen()[0] for g in liste), min(g.rahmen()[1] for g in liste),
                        max(g.rahmen()[2] for g in liste), max(g.rahmen()[3] for g in liste))
            basis = {"n": 0}

            def text():
                n = t._anzahl_leitungen()
                return _t("%d red wire(s) are on the sheet, none drawn by hand. When two pins sit "
                          "directly above each other and face each other, the wire appears by itself. "
                          "Line symbols up and the wires follow." % n,
                          "%d rote Leitung(en) sind auf dem Blatt, keine von Hand gezeichnet. Liegen zwei "
                          "Anschlüsse genau übereinander und zeigen zueinander, erscheint die Leitung "
                          "von selbst. Richte Symbole aus, dann folgen die Leitungen." % n)

            self.add(titel=_t("Wires appeared by themselves", "Die Leitungen erscheinen von selbst"),
                     text=text, ziel=lambda: t._rect_mm(*bbox(), pad=6),
                     vorher=lambda: basis.update(n=t._anzahl_leitungen()),
                     knoepfe=self.weiter())

    def _waehlen(self, g, gruppe, vorher=None):
        t, a = self.t, self.a

        def alle_setzen():
            for x in gruppe:
                x.setzen(t)

        return dict(
            titel=_t("Choose %s (%s)" % (g.symbol, g.ind), "Symbol wählen: %s (%s)" % (g.symbol, g.ind)),
            text=_t("In the symbol bar open the folder \"%s\" and double-click \"%s\"."
                    % (g.ordner, g.symbol),
                    "Öffne in der Symbolleiste den Ordner \"%s\" und doppelklicke auf \"%s\"."
                    % (g.ordner, g.symbol)),
            ziel=t._rect_blockleiste,
            vorher=vorher,
            nur_wenn=lambda: not g.da(t),
            fertig=lambda: g.da(t) or t._wartet_auf(g.block),
            hinweis=lambda: (_t("That is a different symbol. Press Esc and pick \"%s\"." % g.symbol,
                                "Das ist ein anderes Symbol. Esc drücken und \"%s\" wählen." % g.symbol)
                             if a._warte_auf_blockpunkt and a._block_einfuege_name != g.block else ""),
            knoepfe=[(_t("Place it for me", "Für mich platzieren"), lambda: g.setzen(t)),
                     (_t("Place all for me", "Alle für mich platzieren"), alle_setzen)])

    def _setzen(self, g):
        t, a = self.t, self.a
        z = {"n0": 0}

        def vorher():
            z["n0"] = g.anzahl(t)

        def fertig():
            return g.da(t) or g.anzahl(t) > z["n0"]

        def pruefen():
            if g.da(t):
                return True
            a.undo()
            t._hinweis = _t("That landed off target, so wires would not connect. I undid it. Pick the "
                            "symbol again and click inside the yellow ring.",
                            "Das lag daneben, die Leitungen würden sich nicht verbinden. Rückgängig "
                            "gemacht. Wähle das Symbol erneut und klicke in den gelben Ring.")
            return False

        feld = tr("dlg.feld." + g.ind_tag)
        if feld == "dlg.feld." + g.ind_tag:          # no translated name (footprints: DEV)
            feld = g.ind_tag
        zusatz_en = (" and %s as %s" % (g.typ, tr("dlg.feld.TYP"))) if g.typ else ""
        zusatz_de = (", %s als %s" % (g.typ, tr("dlg.feld.TYP"))) if g.typ else ""
        return dict(
            titel=_t("Place %s" % g.ind, "%s platzieren" % g.ind),
            text=_t("Click inside the yellow ring. The grid snaps you to the exact spot.",
                    "Klicke in den gelben Ring. Das Raster rastet auf den genauen Punkt ein."),
            dialog_text=_t("Type %s as %s%s, then press OK." % (g.ind, feld, zusatz_en),
                           "Trage %s als %s ein%s und bestätige mit OK." % (g.ind, feld, zusatz_de)),
            ziel=lambda: t._rect_punkt(g.x, g.y),
            nur_wenn=lambda: not g.da(t),
            vorher=vorher, fertig=fertig, pruefen=pruefen, zurueck=-1)


def schritte_fuer(t, nr):
    """The steps of lesson nr (3..20)."""
    from relaycad_skin import lektionen_plc
    w = Werkbank(t)
    lektionen_plc.LEKTIONEN[nr](w)
    for g in w.vorige + w.alle:
        g.y += w.dy
    return w.s
