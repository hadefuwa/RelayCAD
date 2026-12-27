# -*- coding: utf-8 -*-
"""
relaycad_skin/tutorial.py - guided tours for RelayCAD (BSD-3-Clause).

Help > Tutorial 1: first circuit, Help > Tutorial 2: sheets and parts list (lesson 2
lives in tutorial2.py).  A pulsing yellow ring marks where to click and a dark callout with
yellow buttons says what to do.  Nothing is simulated: the user does every step in the real program,
and the tour watches the program's own state (symbol bar open, placement started, block placed,
wires drawn) to know when to move on.

The ring and the callout are borderless pop-up windows (like tooltips), so they sit above dialogs
and never swallow clicks on the thing they point at (the ring is four thin bars, not a pane).
Texts exist in English and German; Spanish and French show English.

Part of the skin: nothing under relaycad/ is edited. anwenden() adds the Help entry by wrapping
CadApp._build_menu (which also runs again after a language change). The tour also offers itself
once, the first time RelayCAD starts (see _erststart).
"""

import sys
import tkinter as tk
import tkinter.font as tkfont

from relaycad.common.i18n import SPRACHE
from relaycad.model.core import BlockReferenz, Leitung, Verbindung
from relaycad_skin import menuring

GELB = "#ffd400"
GELB_DUNKEL = "#e0a800"
TINTE = "#1f2330"              # text and buttons on the yellow cards, card outline
TINTE_HELL = "#3a4157"
GEDAEMPFT = "#5c4a00"
WARNUNG = "#8a1c00"
RING = 4                       # ring thickness in pixels
TAKT = 250                     # polling interval (ms)
KARTE_BREITE = 340

# Where the first circuit goes (mm); pins of the 3-pole symbols are 15 mm apart
SPALTE_X = 60.0
GERAETE = (
    # block name inside the file, file folder/name shown in the symbol bar, IND, TYP, y (mm)
    {"block": "Leitungsschutz 3pol", "ordner": "03 Protection", "symbol": "Circuit breaker 3-pole",
     "ind": "Q1", "typ": "C16", "y": 160.0},
    {"block": "3 Schließer", "ordner": "02 Contacts and switches", "symbol": "NO contact 3-pole",
     "ind": "K1", "typ": "", "y": 110.0},
    {"block": "Motor 3pol", "ordner": "05 Motors and drives", "symbol": "Motor 3 phase",
     "ind": "M1", "typ": "0.75 kW", "y": 60.0},
)


def _t(en, de):
    return de if SPRACHE["aktuell"] == "de" else en


def _reiter_name(ws):
    """The label of a workspace tab in the current language."""
    from relaycad.common.i18n import tr
    return tr("tb.ws." + ws)


class Tutorial:
    def __init__(self, app, lektion=1):
        self.app = app
        self.lektion = lektion
        self.root = app.root
        self._schritte = []
        self._angezeigt = []
        self._nr = -1
        self._after = None
        self._balken = []
        self._karte = None
        self._karte_inhalt = None
        self._puls = False
        self._ring_an = False
        self._hinweis = ""
        self._karte_pos = None         # where the user dragged the card (None = automatic)
        self._manuell = set()        # steps reached with Back: no auto-advance, Next button
        self._zaehler = 0             # number of this device's blocks when the place step began
        self._laeuft = False
        try:
            f = tkfont.nametofont("TkDefaultFont")
            self._f = f
            self._fb = f.copy()
            self._fb.configure(weight="bold")
        except Exception:
            self._f = self._fb = None

    # ------------------------------------------------------------ public
    def starten(self):
        if self._laeuft:
            return
        self._laeuft = True
        self._schritte = self._schritte_bauen()
        # Fixed for the whole tour so "Step n of N" does not shift when an optional step
        # (blank drawing, symbol bar) stops applying
        self._angezeigt = [st for st in self._schritte
                           if st.get("nur_wenn") is None or st["nur_wenn"]()]
        self._nr = -1
        self._weiter()
        self._takt()

    def beenden(self):
        self._laeuft = False
        if self._after is not None:
            try:
                self.root.after_cancel(self._after)
            except Exception:
                pass
            self._after = None
        for w in self._balken + ([self._karte] if self._karte is not None else []):
            try:
                w.destroy()
            except Exception:
                pass
        self._balken = []
        self._karte = None
        menuring.loeschen(getattr(self.app, "_menuleiste", None))
        if getattr(self.app, "_tutorial", None) is self:
            self.app._tutorial = None

    # ------------------------------------------------------------ state helpers
    def _liste(self):
        return self.app._ziel_liste()

    def _anzahl_bloecke(self, name):
        return sum(1 for e in self._liste() if isinstance(e, BlockReferenz) and e.block_name == name)

    def _anzahl_leitungen(self):
        # a wire routed by the Wire tool is several wires joined by corner junctions: it counts once
        liste = self._liste()
        leit = [e for e in liste if isinstance(e, Leitung)]
        ecken = [e for e in liste if isinstance(e, Verbindung) and not e.punkt and len(e.arme) == 2]
        abzweige = [e for e in liste if isinstance(e, Verbindung) and e.punkt and len(e.arme) == 3]
        if not ecken and not abzweige:
            return len(leit)
        n = len(leit)
        eltern = list(range(n + len(ecken)))

        def finde(i):
            while eltern[i] != i:
                eltern[i] = eltern[eltern[i]]
                i = eltern[i]
            return i

        enden = {}
        for i, l in enumerate(leit):
            for p in ((l.x1, l.y1), (l.x2, l.y2)):
                enden.setdefault((round(p[0], 3), round(p[1], 3)), []).append(i)
        for j, v in enumerate(ecken):
            for (ax, ay, _d) in v.anschluesse():
                enden.setdefault((round(ax, 3), round(ay, 3)), []).append(n + j)
        for knoten in enden.values():
            ecke_idx = [k for k in knoten if k >= n]
            if ecke_idx:                       # only corners join pieces (two wires meeting at a pin stay two)
                for k in knoten:
                    eltern[finde(k)] = finde(ecke_idx[0])
        for v in abzweige:                             # a T-piece: two of its three pieces are one wire
            punkte = [(v.x, v.y)] + [(x, y) for x, y, _d in v.anschluesse()]
            hier = [i for i, l in enumerate(leit)
                    if any(abs(x - px) < 1e-3 and abs(y - py) < 1e-3
                           for x, y in ((l.x1, l.y1), (l.x2, l.y2)) for px, py in punkte)]
            for i in hier[1:]:
                if finde(i) != finde(hier[0]):
                    eltern[finde(i)] = finde(hier[0])
                    break
        return len({finde(i) for i in range(n)})

    def _wartet_auf(self, name):
        return bool(self.app._warte_auf_blockpunkt) and self.app._block_einfuege_name == name

    def _fremde_fenster(self):
        """Open dialogs (windows with a title bar) that are not ours."""
        eigene = set(self._balken)
        if self._karte is not None:
            eigene.add(self._karte)
        out = []
        for w in self.root.winfo_children():
            if not isinstance(w, tk.Toplevel) or w in eigene:
                continue
            try:
                if w.winfo_viewable() and not w.wm_overrideredirect():
                    out.append(w)
            except Exception:
                pass
        return out

    # ------------------------------------------------------------ geometry
    @staticmethod
    def _rect(w):
        return (w.winfo_rootx(), w.winfo_rooty(), max(w.winfo_width(), 8), max(w.winfo_height(), 8))

    def _rect_menue(self, index):
        ml = getattr(self.app, "_menuleiste", None)
        if ml is None:
            return None
        try:
            if isinstance(index, str):          # a menu name: the menus differ per workspace tab
                from relaycad.common.i18n import tr
                mb = self.app._menubar
                labels = [mb.entrycget(i, "label") for i in range(mb.index("end") + 1)]
                if tr(index) not in labels:
                    return None
                index = labels.index(tr(index))
            return self._rect(ml._eintraege[index][0])
        except Exception:
            return None

    def _rect_werkzeug(self, key):
        """Toolbar button of a drawing tool (None if the bar is hidden). The tab that holds the
        button is selected first."""
        try:
            if key == "auswahl":
                return self._rect_auswahl()
            if self.app.arbeitsbereich_fuer_werkzeug(key):      # show the tab that holds the button
                self.app.root.update_idletasks()
            b = self.app._wz_knoepfe[key]
            return self._rect(b) if b.winfo_ismapped() else None
        except Exception:
            return None

    def _rect_auswahl(self):
        """The Select arrow. Every workspace bar has its own copy at the far left; only the one
        on the 2D bar is registered, so look at the bar of the tab that is showing."""
        a = self.app
        try:
            from relaycad.ui.toolbar_dock import LEISTEN_ATTR, WS_LEISTE
            ws = a._ws_aktiv()
            bar = getattr(a, LEISTEN_ATTR[WS_LEISTE[ws]]) if ws else a._wz_knoepfe["auswahl"].master
            for c in bar.winfo_children():
                if c.winfo_class() in ("TButton", "TCheckbutton", "TRadiobutton", "Button",
                                       "Checkbutton", "Radiobutton") and c.winfo_ismapped():
                    return self._rect(c)
        except Exception:
            pass
        return None

    def _eplan(self):
        try:
            return bool(self.app._eplan())
        except Exception:
            return False

    def _rect_tab(self, ws):
        """One of the workspace tabs ("2d", "elektro", "bau", "3d", "alle"); None when there is
        no tab strip (Classic interface style)."""
        try:
            from relaycad.ui.toolbar_dock import WS_REIHE
            rahmen = self.app._ws_leiste
            if not (self._eplan() and rahmen.winfo_ismapped()):
                return None
            return self._rect(rahmen.winfo_children()[(WS_REIHE + ("alle",)).index(ws)])
        except Exception:
            return None

    def _rect_tabs(self):
        """The whole tab strip."""
        try:
            rahmen = self.app._ws_leiste
            return self._rect(rahmen) if self._eplan() and rahmen.winfo_ismapped() else None
        except Exception:
            return None

    def _rect_blockstreifen(self):
        """The arrow on the strip of the collapsed block browser."""
        try:
            st = self.app._blockleiste_streifen
            return self._rect(st.knopf) if st is not None and st.winfo_ismapped() else None
        except Exception:
            return None

    def _rect_blockleiste(self):
        """The block browser. It is closed on the Building and 3D tabs, so those are left for
        the Electrical schematic tab first."""
        a = self.app
        try:
            if self._eplan() and a._ws_aktiv() in ("bau", "3d"):
                a.arbeitsbereich_setzen("elektro")
                a.root.update_idletasks()
            bl = a._blockleiste
            return self._rect(bl) if bl is not None and bl.winfo_ismapped() else None
        except Exception:
            return None

    def schritt_reiter(self, ws="elektro", titel=None, text=None):
        """A step that waits until the tab ws is selected (the All tab counts: it shows every
        bar). Skipped in the Classic interface style and when the tab is already selected."""
        a = self.app
        return dict(
            titel=titel or _t("Click the %s tab" % _reiter_name(ws), "Reiter %s anklicken" % _reiter_name(ws)),
            text=text or _t("Click the %s tab. Its toolbar holds the tools you need next." % _reiter_name(ws),
                            "Klicke den Reiter %s. Seine Werkzeugleiste enthält die Werkzeuge, die du als "
                            "Nächstes brauchst." % _reiter_name(ws)),
            ziel=lambda: self._rect_tab(ws),
            nur_wenn=lambda: self._eplan() and a._ws_aktiv() not in (None, ws),
            fertig=lambda: a._ws_aktiv() in (None, ws))

    def _rect_baum(self):
        """The sheet list in the side bar."""
        try:
            sl = self.app.seitenleiste
            return self._rect(sl.tree) if sl.ist_sichtbar() else None
        except Exception:
            return None

    def _rect_punkt(self, x_mm, y_mm, r=16):
        c = self.app.canvas
        px, py = self.app.mm_to_px(x_mm, y_mm)
        return (int(c.winfo_rootx() + px - r), int(c.winfo_rooty() + py - r), 2 * r, 2 * r)

    def _rect_mm(self, x1, y1, x2, y2, pad=10):
        c = self.app.canvas
        ax, ay = self.app.mm_to_px(x1, y1)
        bx, by = self.app.mm_to_px(x2, y2)
        x, y = c.winfo_rootx() + min(ax, bx) - pad, c.winfo_rooty() + min(ay, by) - pad
        return (int(x), int(y), int(abs(bx - ax) + 2 * pad), int(abs(by - ay) + 2 * pad))

    def _ansicht_einrichten(self, y_min=35.0, y_max=175.0, x_mitte=65.0):
        """Shows y_min..y_max mm (lesson 1: 35..175) around x_mitte so every target of the tour is
        on screen."""
        a = self.app
        try:
            a.canvas.update_idletasks()
            cw = a.canvas.winfo_width() or 900
            ch = a.canvas.winfo_height() or 600
            zoom = min(ch * 0.86 / (y_max - y_min), cw * 0.8 / 80.0)
            a.view["zoom"] = zoom
            a.view["ox"] = cw / 2 - x_mitte * zoom
            a.view["oy"] = ch * 0.07 + y_max * zoom
            a.redraw()
        except Exception as ex:
            print(f"[RelayCAD] Tutorial: view: {ex}")

    # ------------------------------------------------------------ steps
    def _schritte_bauen(self):
        if self.lektion == 2:
            from relaycad_skin import tutorial2
            return tutorial2.schritte(self)
        if self.lektion >= 3:
            from relaycad_skin import lektionen
            return lektionen.schritte_fuer(self, self.lektion)
        a = self.app
        s = []

        s.append(dict(
            titel=_t("Draw your first circuit", "Dein erster Stromlaufplan"),
            text=_t("In about ten minutes you will draw a motor starter: a breaker, a contactor and a "
                    "motor. Yellow rings show where to click. The tour waits for you, so take your time.",
                    "In etwa zehn Minuten zeichnest du einen Motorstarter: Leitungsschutzschalter, "
                    "Schütz und Motor. Gelbe Ringe zeigen, wo du klicken sollst. Die Tour wartet auf dich."),
            knoepfe=[(_t("Let's go", "Los geht's"), "weiter"), (_t("Not now", "Nicht jetzt"), "ende")]))

        s.append(dict(
            titel=_t("Start with an empty drawing", "Mit leerer Zeichnung beginnen"),
            text=_t("This drawing already has content. Open File > New for a blank one.",
                    "Diese Zeichnung ist nicht leer. Öffne Datei > Neu für eine leere."),
            ziel=lambda: self._rect_menue(0),
            nur_wenn=lambda: len(self._liste()) > 0,
            fertig=lambda: len(self._liste()) == 0))

        s.append(dict(
            titel=_t("The tabs above the toolbars", "Die Reiter über den Werkzeugleisten"),
            text=_t("These tabs switch workspace: 2D drawing, Electrical schematic, Building, 3D. Each tab "
                    "shows only its own toolbar, and the menus and side panels follow it: the Electrical "
                    "menu and the symbol bar belong to Electrical schematic, the 3D menu to 3D. This tour "
                    "works on the Electrical schematic tab.",
                    "Diese Reiter wechseln den Arbeitsbereich: 2D-Zeichnung, Schaltplan, Gebäude, 3D. Jeder "
                    "Reiter zeigt nur seine eigene Werkzeugleiste, und Menüs und Seitenleisten folgen ihm: "
                    "das Menü Elektro und die Symbolleiste gehören zum Schaltplan, das Menü 3D zu 3D. "
                    "Diese Tour arbeitet im Reiter Schaltplan."),
            ziel=self._rect_tabs,
            nur_wenn=self._eplan,
            knoepfe=[(_t("Next", "Weiter"), "weiter")]))

        s.append(self.schritt_reiter("elektro"))

        s.append(dict(
            titel=_t("Open the symbol bar", "Symbolleiste öffnen"),
            text=_t("Symbols live in a bar beside the drawing. It is collapsed to a thin strip at the edge: click "
                "the arrow on the strip to expand it.",
                "Die Symbole liegen in einer Leiste neben der Zeichnung. Sie ist zu einem schmalen Streifen "
                "am Rand eingeklappt: Klicke den Pfeil auf dem Streifen, um sie auszuklappen."),
            ziel=lambda: self._rect_blockstreifen() or self._rect_menue(4),
            nur_wenn=lambda: not a._blockleiste_offen(),
            fertig=lambda: a._blockleiste_offen()))

        for i, g in enumerate(GERAETE):
            s.append(self._schritt_waehlen(i, g))
            s.append(self._schritt_setzen(i, g))
            if i == 1:
                s.append(self._schritt_draehte(60, 110, 145, 3))
            if i == 2:
                s.append(self._schritt_draehte(60, 60, 95, 6))

        s.append(dict(
            titel=_t("That's a motor starter", "Das ist ein Motorstarter"),
            text=_t("Six wires, none drawn by hand.\n\n"
                    "Press Ctrl+S to save. Lesson 2 builds on this: a project with sheets, the supply "
                    "L1, L2, L3 across the top, your own breaker and motor, a table of contents and a "
                    "parts list. Help > Keyboard shortcuts (F1) lists every key.",
                    "Sechs Leitungen, keine davon von Hand gezeichnet.\n\n"
                    "Strg+S speichert. Lektion 2 baut darauf auf: ein Projekt mit Blättern, das Netz "
                    "L1, L2, L3 oben über die Seite, dein eigener Schutzschalter und Motor, ein "
                    "Inhaltsverzeichnis und eine Stückliste. Hilfe > Tastenkürzel (F1) zeigt alle Tasten."),
            knoepfe=[(_t("Lesson 2: sheets, supply, parts list", "Lektion 2: Blätter, Netz, Stückliste"),
                      lambda: self.lektion_starten(2)),
                     (_t("Finish", "Fertig"), "ende")]))
        return s

    def _schritt_waehlen(self, i, g):
        a = self.app
        return dict(
            titel=_t("Choose %s (%s)" % (g["symbol"], g["ind"]),
                     "Symbol wählen: %s (%s)" % (g["symbol"], g["ind"])),
            text=_t("In the symbol bar open the folder \"%s\" and double-click \"%s\"."
                    % (g["ordner"], g["symbol"]),
                    "Öffne in der Symbolleiste den Ordner \"%s\" und doppelklicke auf \"%s\"."
                    % (g["ordner"], g["symbol"])),
            ziel=self._rect_blockleiste,
            vorher=(self._ansicht_einrichten if i == 0 else None),
            fertig=lambda: self._wartet_auf(g["block"]),
            hinweis=lambda: (_t("That is a different symbol. Press Esc and pick \"%s\"." % g["symbol"],
                                "Das ist ein anderes Symbol. Esc drücken und \"%s\" wählen." % g["symbol"])
                             if a._warte_auf_blockpunkt and a._block_einfuege_name != g["block"] else ""))

    def _schritt_setzen(self, i, g):
        a = self.app
        zustand = {"n0": 0}

        def vorher():
            zustand["n0"] = self._anzahl_bloecke(g["block"])

        def fertig():
            return self._anzahl_bloecke(g["block"]) > zustand["n0"]

        def pruefen():
            """Called when the symbol is placed: it must sit exactly on the target or the pins
            will not meet the next symbol's pins."""
            blocks = [e for e in self._liste() if isinstance(e, BlockReferenz) and e.block_name == g["block"]]
            b = blocks[-1]
            if abs(b.x - SPALTE_X) > 0.5 or abs(b.y - g["y"]) > 0.5:
                a.undo()
                self._hinweis = _t("That landed off target, so wires would not connect. I undid it. "
                                   "Pick the symbol again and click inside the yellow ring.",
                                   "Das lag daneben, die Leitungen würden sich nicht verbinden. "
                                   "Rückgängig gemacht. Wähle das Symbol erneut und klicke in den gelben Ring.")
                return False
            return True

        return dict(
            titel=_t("Place %s" % g["ind"], "%s platzieren" % g["ind"]),
            text=_t("Click inside the yellow ring. The grid snaps you to the exact spot.",
                    "Klicke in den gelben Ring. Das Raster rastet auf den genauen Punkt ein."),
            dialog_text=_t("Type %s in the Device tag field%s, then press OK."
                           % (g["ind"], (" and %s in the Type field" % g["typ"]) if g["typ"] else ""),
                           "Trage %s im Feld Gerätekennzeichen ein%s und bestätige mit OK."
                           % (g["ind"], (", %s im Feld Typ" % g["typ"]) if g["typ"] else "")),
            ziel=lambda: self._rect_punkt(SPALTE_X, g["y"]),
            vorher=vorher, fertig=fertig, pruefen=pruefen, zurueck=-1)

    def _schritt_draehte(self, x, y_unten, y_oben, n):
        a = self.app
        return dict(
            titel=_t("Wires appeared by themselves", "Die Leitungen erscheinen von selbst"),
            text=_t("When two pins sit directly above each other and face each other, the red wire is "
                    "drawn for you. Line symbols up and the wires follow.",
                    "Liegen zwei Anschlüsse genau übereinander und zeigen zueinander, zeichnet das "
                    "Programm die rote Leitung selbst. Richte Symbole aus, dann folgen die Leitungen."),
            ziel=lambda: self._rect_mm(x, y_unten, x + 10, y_oben, pad=14),
            fertig=lambda: self._anzahl_leitungen() >= n,
            knoepfe=[(_t("Next", "Weiter"), "weiter")], warte_auf_knopf=True)

    # ------------------------------------------------------------ engine
    def _weiter(self, delta=1):
        self._nr += delta
        self._hinweis = ""
        richtung = -1 if delta < 0 else 1
        while 0 <= self._nr < len(self._schritte):
            st = self._schritte[self._nr]
            nw = st.get("nur_wenn")
            if nw is not None and not nw():
                self._nr += richtung
                continue
            break
        if not (0 <= self._nr < len(self._schritte)):
            if richtung < 0:                       # nothing earlier: stay on the first step
                self._nr = 0
                while self._nr < len(self._schritte) - 1 and self._schritte[self._nr].get("nur_wenn") \
                        and not self._schritte[self._nr]["nur_wenn"]():
                    self._nr += 1
            else:
                self.beenden()
                return
        st = self._schritte[self._nr]
        if richtung < 0 and delta == -1 and getattr(self, "_per_zurueck", False):
            self._manuell.add(self._nr)
        self._per_zurueck = False
        if st.get("vorher"):
            st["vorher"]()
        self._karte_zeigen(st)

    def _aktion(self, name):
        if name == "ende":
            self.beenden()
        elif name == "weiter":
            self._weiter()
        elif name == "zurueck":
            self._per_zurueck = True
            self._weiter(-1)
        elif callable(name):
            try:
                name()
            except Exception as ex:
                print(f"[RelayCAD] Tutorial-Aktion: {ex}")

    def lektion_starten(self, nr):
        """Ends this tour and starts lesson nr (after the button was handled)."""
        app = self.app
        self.root.after(60, lambda: tutorial_starten(app, nr))

    @staticmethod
    def _text_von(st, key):
        """A step text may be a function, so it can follow what the user has done."""
        v = st.get(key)
        return v() if callable(v) else v

    def _takt(self):
        self._after = None
        if not self._laeuft:
            return
        try:
            self._tick()
        except tk.TclError:
            self.beenden()
            return
        except Exception as ex:
            print(f"[RelayCAD] Tutorial: {ex}")
        if self._laeuft:
            self._after = self.root.after(TAKT, self._takt)

    def _tick(self):
        if not (0 <= self._nr < len(self._schritte)):
            return
        st = self._schritte[self._nr]
        self._overlay_pruefen(st)
        fertig = st.get("fertig")
        if fertig is not None and self._nr not in self._manuell and fertig():
            if st.get("warte_auf_knopf"):
                pass                       # shown as satisfied, the user presses Next
            else:
                prf = st.get("pruefen")
                if prf is not None and not prf():
                    meldung = self._hinweis          # set by pruefen(); survives the step change
                    self._weiter(st.get("zurueck", -1))
                    self._hinweis = meldung
                    return
                self._weiter()
                return
        dlg = self._fremde_fenster()
        self._dialog_freigeben(dlg)
        hint = self._hinweis
        if st.get("hinweis"):
            h = st["hinweis"]()
            hint = h or hint
        text = self._text_von(st, "text")
        if dlg and st.get("dialog_text"):
            text = self._text_von(st, "dialog_text")
        self._karte_text_setzen(st, text, hint)
        # ring
        ziel = st.get("ziel")
        rect = None
        if ziel is not None and not (dlg and st.get("dialog_text")):
            try:
                rect = ziel()
            except Exception:
                rect = None
        self._ring_setzen(rect)
        # an open menu: frame the entry the text names, and keep the card off the drop-down
        menue = menuring.zeichnen(getattr(self.app, "_menuleiste", None), text,
                                  GELB if self._puls else GELB_DUNKEL)
        self._karte_platzieren(rect, dlg if menue is None else list(dlg) + [menue])
        self._nach_oben()

    def _dialog_freigeben(self, dlg):
        """A modal dialog grabs the mouse, so the card could not be dragged out of its way.
        During a tour the dialog gives the grab up; the card stays clickable."""
        try:
            g = self.root.grab_current()
            if g is not None and g.winfo_toplevel() in dlg:
                g.grab_release()
        except Exception:
            pass

    # ------------------------------------------------------------ drawing the overlay
    @staticmethod
    def _lebt(w):
        try:
            return bool(w is not None and w.winfo_exists())
        except Exception:
            return False

    def _overlay_pruefen(self, st):
        """Rebuild ring and card if something closed them from outside (e.g. a command that
        destroys every pop-up window)."""
        if self._balken and not all(self._lebt(b) for b in self._balken):
            self._balken = []                               # _ring_setzen creates them again
        if not self._lebt(self._karte):
            self._karte = None
            self._karte_zeigen(st)

    def _ring_setzen(self, rect):
        if not self._balken:
            for _ in range(4):
                w = tk.Toplevel(self.root)
                w.wm_overrideredirect(True)
                w.configure(bg=GELB)
                w.withdraw()
                self._balken.append(w)
        self._puls = not self._puls
        farbe = GELB if self._puls else GELB_DUNKEL
        self._ring_an = rect is not None
        if rect is None:
            for w in self._balken:
                w.withdraw()
            return
        x, y, w_, h = rect
        t = RING
        teile = ((x - t, y - t, w_ + 2 * t, t), (x - t, y + h, w_ + 2 * t, t),
                 (x - t, y, t, h), (x + w_, y, t, h))
        for w, (gx, gy, gw, gh) in zip(self._balken, teile):
            w.configure(bg=farbe)
            w.wm_geometry("%dx%d+%d+%d" % (gw, gh, gx, gy))
            w.deiconify()

    def _fortschritt(self):
        """(number of this step, number of steps) counting only the steps that apply."""
        st = self._schritte[self._nr]
        liste = self._angezeigt
        nr = liste.index(st) + 1 if st in liste else len(liste)
        return nr, len(liste)

    def _karte_zeigen(self, st):
        if self._karte is not None:
            try:
                self._karte.destroy()
            except Exception:
                pass
        k = tk.Toplevel(self.root)
        k.wm_overrideredirect(True)
        k.configure(bg=TINTE)
        innen = tk.Frame(k, bg=GELB)
        innen.pack(padx=2, pady=2)
        nr, gesamt = self._fortschritt()
        tk.Label(innen, text=_t("Step %d of %d  (drag this card to move it)" % (nr, gesamt),
                                "Schritt %d von %d  (Karte ziehen zum Verschieben)" % (nr, gesamt)),
                 bg=GELB, fg=GEDAEMPFT, anchor="w", font=self._f).pack(fill="x", padx=14, pady=(10, 0))
        titel = tk.Label(innen, text=st["titel"], bg=GELB, fg=TINTE, anchor="w", justify="left",
                         wraplength=KARTE_BREITE, font=self._fb)
        titel.pack(fill="x", padx=14, pady=(2, 4))
        text = tk.Label(innen, text=self._text_von(st, "text"), bg=GELB, fg=TINTE, anchor="w",
                        justify="left", wraplength=KARTE_BREITE, font=self._f)
        text.pack(fill="x", padx=14)
        hint = tk.Label(innen, text="", bg=GELB, fg=WARNUNG, anchor="w", justify="left",
                        wraplength=KARTE_BREITE, font=self._fb)
        hint.pack(fill="x", padx=14, pady=(6, 0))
        reihe = tk.Frame(innen, bg=GELB)
        reihe.pack(fill="x", padx=14, pady=(10, 12))
        for label, aktion in (st.get("knoepfe") or []):
            if aktion == "weiter" and self._nr in self._manuell:
                label = _t("Next", "Weiter")          # reached with Back: nothing to skip
            tk.Button(reihe, text=label, bg=TINTE, fg=GELB, activebackground=TINTE_HELL,
                      activeforeground=GELB, bd=0, padx=14, pady=5, font=self._fb,
                      command=lambda a=aktion: self._aktion(a)).pack(side="left", padx=(0, 8))
        # reached with Back: the step is not auto-completed, so offer Next
        if self._nr in self._manuell and not any(a == "weiter" for _l, a in (st.get("knoepfe") or [])):
            tk.Button(reihe, text=_t("Next", "Weiter"), bg=TINTE, fg=GELB, activebackground=TINTE_HELL,
                      activeforeground=GELB, bd=0, padx=14, pady=5, font=self._fb,
                      command=lambda: self._aktion("weiter")).pack(side="left", padx=(0, 8))
        # Back: only when an earlier step exists
        if self._angezeigt and st in self._angezeigt and self._angezeigt.index(st) > 0:
            tk.Button(reihe, text=_t("Back", "Zurück"), bg=GELB, fg=TINTE, activebackground=GELB_DUNKEL,
                      activeforeground=TINTE, bd=1, relief="solid", padx=12, pady=4, font=self._fb,
                      command=lambda: self._aktion("zurueck")).pack(side="left", padx=(0, 8))
        # the tour can always be left
        ende = tk.Label(reihe, text=_t("Quit tour", "Tour beenden"), bg=GELB, fg=GEDAEMPFT,
                        cursor="hand2", font=self._f)
        ende.pack(side="right")
        ende.bind("<Button-1>", lambda e: self.beenden())
        # drag the card anywhere (by its text, not the buttons); it then stays where it was put
        zug = {}

        def _druecken(e):
            zug["dx"], zug["dy"] = e.x_root - k.winfo_x(), e.y_root - k.winfo_y()

        def _ziehen(e):
            if "dx" not in zug:
                return
            x, y = e.x_root - zug["dx"], e.y_root - zug["dy"]
            self._karte_pos = (x, y)
            k.wm_geometry("+%d+%d" % (x, y))

        for w in (k, innen, reihe) + tuple(c for c in innen.winfo_children() if isinstance(c, tk.Label)):
            try:
                w.bind("<ButtonPress-1>", _druecken, add="+")
                w.bind("<B1-Motion>", _ziehen, add="+")
                if isinstance(w, tk.Label) and w is not ende:
                    w.configure(cursor="fleur")
            except Exception:
                pass
        self._karte = k
        self._karte_inhalt = (titel, text, hint)
        self._karte_gesetzt = (self._text_von(st, "text"), "")

    def _karte_text_setzen(self, st, text, hint):
        if self._karte_inhalt is None or self._karte_gesetzt == (text, hint):
            return
        _titel, t, h = self._karte_inhalt
        t.configure(text=text)
        h.configure(text=hint)
        self._karte_gesetzt = (text, hint)

    def _karte_platzieren(self, rect, dlg):
        k = self._karte
        if k is None:
            return
        if getattr(self, "_karte_pos", None):          # the user moved it: leave it there
            k.wm_geometry("+%d+%d" % self._karte_pos)
            return
        k.update_idletasks()
        kw, kh = k.winfo_reqwidth(), k.winfo_reqheight()
        fx, fy = self.root.winfo_rootx(), self.root.winfo_rooty()
        fw, fh = self.root.winfo_width(), self.root.winfo_height()

        def passt(x, y):
            return x >= fx + 6 and y >= fy + 6 and x + kw <= fx + fw - 6 and y + kh <= fy + fh - 6

        def schneidet(x, y, r):
            return not (x + kw <= r[0] or x >= r[0] + r[2] or y + kh <= r[1] or y >= r[1] + r[3])

        sperr = []
        if rect is not None:
            sperr.append((rect[0] - RING, rect[1] - RING, rect[2] + 2 * RING, rect[3] + 2 * RING))
        for d in dlg:
            try:
                sperr.append(d if isinstance(d, tuple) else self._rect(d))
            except Exception:
                pass
        anker = sperr[0] if sperr else None
        # open menu dropdowns must stay clickable too
        menues = []

        def _menues_sammeln(w):
            try:
                for c in w.winfo_children():
                    if c.winfo_class() == "Menu" and c.winfo_ismapped():
                        menues.append((c.winfo_rootx(), c.winfo_rooty(), c.winfo_width(), c.winfo_height()))
                    _menues_sammeln(c)
            except Exception:
                pass
        _menues_sammeln(self.root)
        sperr.extend(menues)
        if anker is None:           # nothing to point at: right of centre, clear of the drawing
            x = min(fx + int(fw * 0.62) - kw // 2, fx + fw - kw - 6)
            y = fy + (fh - kh) // 2
        else:
            ax, ay, aw, ah = anker
            frei = []
            kandidaten =[(ax + aw + 16, ay), (ax - kw - 16, ay), (ax, ay + ah + 16),
                          (ax, ay - kh - 16), (ax + aw + 16, ay + ah - kh), (ax - kw - 16, ay + ah - kh)]
            if menues or dlg:           # beside everything that must stay visible, if need be
                rechts = max(r[0] + r[2] for r in sperr) + 16      # outside the app window
                links = min(r[0] for r in sperr) - kw - 16
                sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
                oben = max(fy, 0)
                for cx, cy in ((rechts, ay), (rechts, oben), (links, ay), (links, oben)):
                    if cx >= 0 and cx + kw <= sw and 0 <= cy and cy + kh <= sh:
                        frei.append((cx, cy))
                kandidaten.extend(frei)         # last resort: outside the app window
            x, y = kandidaten[0]
            for cx, cy in kandidaten:
                if (passt(cx, cy) or (cx, cy) in frei) and not any(schneidet(cx, cy, r) for r in sperr):
                    x, y = cx, cy
                    break
            else:
                x = min(max(x, fx + 6), fx + fw - kw - 6)
                y = min(max(y, fy + 6), fy + fh - kh - 6)
        k.wm_geometry("+%d+%d" % (x, y))

    def _nach_oben(self):
        # lifting re-attaches a window, so a hidden ring must not be lifted
        for w in (self._balken if self._ring_an else []) + ([self._karte] if self._karte is not None else []):
            try:
                w.lift()
            except Exception:
                pass


def tutorial_starten(app, lektion=1):
    """Entry point of Help > Tutorial 1 / 2."""
    t = getattr(app, "_tutorial", None)
    if t is not None:
        t.beenden()
    app._tutorial = Tutorial(app, lektion)
    app._tutorial.starten()


MENUE_TEXT = {
    1: {"en": "Tutorial 1: first circuit",
        "de": "Tutorial 1: erster Stromlaufplan"},
    2: {"en": "Tutorial 2: sheets and parts list",
        "de": "Tutorial 2: Blätter und Stückliste"},
}


def _menue_text(nr):
    d = MENUE_TEXT[nr]
    return d.get(SPRACHE["aktuell"], d["en"])


def _serie_menue(app, hilfe, index, serie=1):
    """Help > Tutorials: one sub-menu per track. Series 1 is the PLC controls series (tutorials 3
    to 21, with tutorials 1 and 2 in front), series 2 the CAD tools series (tutorials 22 to 30)."""
    from relaycad_skin import lektionen_plc as L
    from relaycad_skin import lektionen_cad as C
    from relaycad_skin import lektionen_neu as N
    spuren = L.SPUREN if serie == 1 else (C.SPUREN if serie == 2 else N.SPUREN)
    de = SPRACHE["aktuell"] == "de"
    stil = {}
    for k in ("bg", "fg", "activebackground", "activeforeground"):
        try:
            stil[k] = hilfe.cget(k)
        except Exception:
            pass
    haupt = tk.Menu(hilfe, tearoff=0, **stil)
    for i, (titel, nrn) in enumerate(spuren):
        sub = tk.Menu(haupt, tearoff=0, **stil)
        if i == 0 and serie == 1:       # tutorials 1 and 2 open the first track
            nrn = (1, 2) + tuple(nrn)
        for nr in nrn:
            text = _menue_text(nr) if nr in MENUE_TEXT else L.MENUE[nr][1 if de else 0]
            sub.add_command(label=text, command=lambda n=nr: tutorial_starten(app, n))
        haupt.add_cascade(label=titel[1 if de else 0], menu=sub)
    if serie == 1:
        name = "Tutorials: SPS-Steuerungen" if de else "Tutorials: PLC controls series"
    elif serie == 3:
        name = "Tutorials: neue Funktionen" if de else "Tutorials: new features series"
    else:
        name = "Tutorials: CAD-Werkzeuge" if de else "Tutorials: CAD tools series"
    hilfe.insert_cascade(index, label=name, menu=haupt)


ERSTSTART_SCHLUESSEL = "relaycad_tour_gesehen"
ERSTSTART_VERZOEGERUNG = 1500          # ms after start-up, so the window is up first


def _erststart(app):
    """Starts the tour once, the first time RelayCAD runs. The flag is set when the offer is
    shown, so it never comes back by itself (Help > Tutorial always works). Skipped when the
    program was started to open a file, or when something is already open."""
    from relaycad.common.config import lade_konfiguration, speichere_konfiguration
    try:
        cfg = lade_konfiguration()
        if cfg.get(ERSTSTART_SCHLUESSEL):
            return
        if any(a and not a.startswith("-") for a in sys.argv[1:]):
            return
        if app._ziel_liste() or getattr(app, "_tutorial", None) is not None:
            return
        cfg[ERSTSTART_SCHLUESSEL] = True
        speichere_konfiguration(cfg)
    except Exception as ex:
        print(f"[RelayCAD] Tutorial-Erststart: {ex}")
        return
    tutorial_starten(app)


def anwenden(app_modul):
    """Adds the two tutorials at the top of the Help menu and the one-time offer of lesson 1 at
    the first start."""
    cls = app_modul.CadApp
    original = cls._build_menu
    original_init = cls.__init__

    def __init__(self, *a, **kw):
        original_init(self, *a, **kw)
        try:
            self.root.after(ERSTSTART_VERZOEGERUNG, lambda: _erststart(self))
        except Exception as ex:
            print(f"[RelayCAD] Tutorial-Erststart: {ex}")

    cls.__init__ = __init__

    def _build_menu(self):
        original(self)
        try:
            mb = self._menubar
            letzter = mb.index("end")
            hilfe = mb.nametowidget(mb.entrycget(letzter, "menu"))
            _serie_menue(self, hilfe, 0, 1)
            _serie_menue(self, hilfe, 1, 2)
            _serie_menue(self, hilfe, 2, 3)
            hilfe.insert_separator(2)
        except Exception as ex:
            print(f"[RelayCAD] Tutorial-Menue: {ex}")

    cls._build_menu = _build_menu
