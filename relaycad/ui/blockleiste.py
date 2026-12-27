# -*- coding: utf-8 -*-
"""
relaycad/ui/blockleiste.py - the block browser as a bar docked left or right of the drawing
area (BSD-3-Clause).

Same content as the block browser dialog (folders, blocks, preview - the logic is shared,
dialogs.BlockBrowserBasis), arranged from top to bottom so it fits a narrow bar. A double
click or "Insert" starts inserting the block exactly like the dialog does (the user then
clicks the insertion point). The bar stays open while drawing.

Switched on and off with View > Block browser bar (off / left / right) or the button
"Dock as bar" in the dialog. Dragging the header moves the bar to the other side (as does
the ⇄ button); its inner edge changes the width. Side and width are kept in the configuration
("blockleiste_seite", "blockleiste_breite"). The methods of CadApp used are in BlockleisteMixin.
"""

import os
import time
import tkinter as tk
from tkinter import ttk

from relaycad.common import nutzung
from relaycad.common.config import lade_konfiguration, speichere_konfiguration
from relaycad.common.i18n import tr
from relaycad.model.blocks import anzeigename, symbol_ordner, vorschau_geometrie
from relaycad.model.core import FARBEN
from relaycad.ui.dialogs import BlockBrowserBasis, zeichne_block_vorschau
from relaycad.ui.streifen import Streifen
from relaycad.ui.widgets import Tooltip

BREITE_STANDARD = 300
BREITE_MIN = 200
BREITE_MAX = 600
HOEHE_BAUM_STANDARD = 160        # folder tree (pixels)
HOEHE_BAUM_MIN = 50
HOEHE_VORSCHAU_STANDARD = 200
HOEHE_VORSCHAU_MIN = 60
HOEHE_LISTE_MIN = 70             # the block list always keeps at least this much
SEITEN = ("links", "rechts")
SCHNELL_ANZAHL = 8               # quick buttons: the most recent or most used blocks


class Blockleiste(BlockBrowserBasis, ttk.Frame):
    def __init__(self, parent, app, breite=None, hoehe_baum=None, hoehe_vorschau=None):
        super().__init__(parent, padding=(6, 6))
        self.app = app
        self.hoehe_baum = max(HOEHE_BAUM_MIN, int(hoehe_baum or HOEHE_BAUM_STANDARD))
        self.hoehe_vorschau = max(HOEHE_VORSCHAU_MIN, int(hoehe_vorschau or HOEHE_VORSCHAU_STANDARD))
        self.wurzeln = list(app._block_wurzeln())
        self._lader = app._block_datei_laden
        self._dateien = {}
        self.seite = "rechts"
        self.breite = max(BREITE_MIN, min(BREITE_MAX, int(breite or BREITE_STANDARD)))
        self.configure(width=self.breite)
        self.pack_propagate(False)
        # drag handle between bar and drawing area (a sibling in the main window)
        self.griff = tk.Frame(parent, width=5, cursor="sb_h_double_arrow", bg=FARBEN["bg_mittel"])
        self.griff.bind("<Enter>", lambda e: self.griff.config(bg=FARBEN["cyan"]))
        self.griff.bind("<Leave>", lambda e: self.griff.config(bg=FARBEN["bg_mittel"]))
        self.griff.bind("<B1-Motion>", self._ziehen)
        self.griff.bind("<ButtonRelease-1>", lambda e: self.app._blockleiste_merken())
        self._bauen()
        self._baum_aufbauen()

    # ---------------------------------------------------- widgets
    def _bauen(self):
        kopf = ttk.Frame(self, cursor="fleur")
        kopf.pack(fill=tk.X)
        titel = ttk.Label(kopf, text=tr("dlg.bb.titel"), style="Title.TLabel", cursor="fleur")
        titel.pack(side=tk.LEFT, fill=tk.X, expand=True)
        for w in (kopf, titel):              # drag the header to the other side of the window
            w.bind("<B1-Motion>", self._kopf_ziehen)
        # collapse and "other side" as small buttons at the right end of the header
        self.btn_einklappen = ttk.Button(kopf, text="»", width=3,
                                         command=lambda: self.app.blockleiste_setzen(""))
        self.btn_einklappen.pack(side=tk.RIGHT)
        Tooltip(self.btn_einklappen, tr("dlg.bb.einklappen"))
        self.btn_seite = ttk.Button(kopf, text="⇄", width=3, command=self.app.blockleiste_seite_wechseln)
        self.btn_seite.pack(side=tk.RIGHT, padx=(0, 4))

        self._schnell_bauen()
        self._suche_bauen(self).pack(fill=tk.X, pady=(8, 0))
        ttk.Label(self, text=tr("dlg.bb.ordner"), style="Hint.TLabel").pack(anchor=tk.W, pady=(8, 2))
        self._bf = bf = ttk.Frame(self, height=self.hoehe_baum)
        bf.pack(fill=tk.X)
        bf.pack_propagate(False)                 # the height is set by the splitter below
        self.baum = ttk.Treeview(bf, show="tree", selectmode="browse")
        sb = ttk.Scrollbar(bf, orient=tk.VERTICAL, command=self.baum.yview)
        self.baum.configure(yscrollcommand=sb.set)
        self.baum.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.baum.bind("<<TreeviewSelect>>", lambda e: self._ordner_gewaehlt())
        self._trenner_a = self._trenner_bauen(self, self._baum_hoehe_ziehen)
        self._trenner_a.pack(fill=tk.X, pady=(2, 0))

        ttk.Label(self, text=tr("dlg.bb.dateien"), style="Hint.TLabel").pack(anchor=tk.W, pady=(8, 2))
        unten = ttk.Frame(self)                  # packed before the list: list takes the rest
        unten.pack(side=tk.BOTTOM, fill=tk.X)
        self._trenner_b = self._trenner_bauen(unten, self._vorschau_hoehe_ziehen)
        self._trenner_b.pack(fill=tk.X)
        lf = ttk.Frame(self)
        lf.pack(fill=tk.BOTH, expand=True)
        self.liste = ttk.Treeview(lf, columns=("name",), show="headings", selectmode="browse")
        self.liste.heading("name", text=tr("dlg.block.auswahl.name"))
        self.liste.column("name", width=200, anchor=tk.W)
        sl = ttk.Scrollbar(lf, orient=tk.VERTICAL, command=self.liste.yview)
        self.liste.configure(yscrollcommand=sl.set)
        self.liste.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sl.pack(side=tk.RIGHT, fill=tk.Y)
        self.liste.bind("<<TreeviewSelect>>", lambda e: self._datei_gewaehlt())
        self.liste.bind("<Double-Button-1>", lambda e: self._einfuegen())
        self.liste.bind("<Return>", lambda e: self._einfuegen())

        self.vorschau = tk.Canvas(unten, width=BREITE_STANDARD - 20, height=self.hoehe_vorschau,
                                  highlightthickness=1)
        self.vorschau.pack(fill=tk.X, pady=(8, 0))
        self._vorschau_breite = None
        self.vorschau.bind("<Configure>", self._vorschau_neu)
        self.info = ttk.Label(unten, text="", style="Hint.TLabel", justify=tk.LEFT,
                              wraplength=self.breite - 20)
        self.info.pack(anchor=tk.W, pady=(4, 0))
        knoepfe = ttk.Frame(unten)
        knoepfe.pack(fill=tk.X, pady=(6, 0))
        self.btn_ein = ttk.Button(knoepfe, text=tr("dlg.bb.einfuegen"), command=self._einfuegen)
        self.btn_ein.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 2))
        ttk.Button(knoepfe, text=tr("dlg.bb.ordner_hinzu"), command=self._ordner_hinzu).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(2, 0))
        self.btn_del = None                      # deleting files stays in the dialog

    # ---------------------------------------------------- quick buttons
    def _schnell_bauen(self):
        """A row of small preview buttons above the search field: the blocks this user placed last
        or most often (relaycad.common.nutzung). A click starts inserting the block."""
        kopf = ttk.Frame(self)
        kopf.pack(fill=tk.X, pady=(8, 2))
        modus = lade_konfiguration().get("block_schnell_modus")
        self.schnell_modus = tk.StringVar(value=modus if modus in nutzung.MODI else nutzung.MODI[0])
        for wert in nutzung.MODI:
            ttk.Radiobutton(kopf, text=tr("dlg.bb.schnell_" + wert), value=wert, variable=self.schnell_modus,
                            command=self._schnell_modus_gewaehlt).pack(side=tk.LEFT, padx=(0, 10))
        self._schnell_rahmen = ttk.Frame(self)
        self._schnell_rahmen.pack(fill=tk.X)
        self.schnell_knoepfe = []        # [(canvas, block file)]
        self.schnell_aktualisieren()

    def _schnell_modus_gewaehlt(self):
        cfg = lade_konfiguration()
        cfg["block_schnell_modus"] = self.schnell_modus.get()
        speichere_konfiguration(cfg)
        self.schnell_aktualisieren()

    def _schnell_groesse(self):
        """Edge length of a button so that all of them fit into the width of the bar."""
        return max(18, min(40, (self.breite - 14) // SCHNELL_ANZAHL - 4))

    def schnell_aktualisieren(self):
        Tooltip.alle_schliessen()
        for w in self._schnell_rahmen.winfo_children():
            w.destroy()
        self.schnell_knoepfe = []
        kante = self._schnell_groesse()
        for pf in nutzung.liste(lade_konfiguration(), self.schnell_modus.get(), symbol_ordner(), SCHNELL_ANZAHL):
            try:
                geom = vorschau_geometrie(self._lader(pf))
            except Exception as ex:               # a damaged file of the user's own: no button
                print(f"[RelayCAD] Schnellwahl {pf}: {ex}")
                continue
            c = tk.Canvas(self._schnell_rahmen, width=kante, height=kante, cursor="hand2",
                          highlightthickness=1, highlightbackground=FARBEN["bg_mittel"])
            c.pack(side=tk.LEFT, padx=(0, 2))
            zeichne_block_vorschau(c, dict(geom, texte=[]), kante, kante, rand=3)
            c.bind("<Button-1>", lambda e, p=pf: self.app.block_aus_datei_einfuegen(p))
            c.bind("<Enter>", lambda e, w=c: w.config(highlightbackground=FARBEN["cyan"]), add="+")
            c.bind("<Leave>", lambda e, w=c: w.config(highlightbackground=FARBEN["bg_mittel"]), add="+")
            Tooltip(c, anzeigename(os.path.splitext(os.path.basename(pf))[0]), verzoegerung=300)
            self.schnell_knoepfe.append((c, pf))
        if not self.schnell_knoepfe:
            ttk.Label(self._schnell_rahmen, text=tr("dlg.bb.schnell_leer"), style="Hint.TLabel",
                      wraplength=self.breite - 20, justify=tk.LEFT).pack(anchor=tk.W)

    def block_benutzt(self, pf):
        """A block was placed: count it and show it."""
        cfg = lade_konfiguration()
        nutzung.merken(cfg, nutzung.schluessel(pf, symbol_ordner()), time.time())
        speichere_konfiguration(cfg)
        self.schnell_aktualisieren()

    # ---------------------------------------------------- splitters (heights of the parts)
    def _trenner_bauen(self, eltern, bei_ziehen):
        """A thin bar between two parts of the block browser; dragging it up / down changes the
        height of the part it belongs to (like the handle for the width of the whole bar)."""
        t = tk.Frame(eltern, height=6, cursor="sb_v_double_arrow", bg=FARBEN["bg_mittel"])
        t.bind("<Enter>", lambda e: t.config(bg=FARBEN["cyan"]))
        t.bind("<Leave>", lambda e: t.config(bg=FARBEN["bg_mittel"]))
        t.bind("<ButtonPress-1>", lambda e: setattr(t, "_start", (e.y_root, self.hoehe_baum
                                                                  if bei_ziehen == self._baum_hoehe_ziehen
                                                                  else self.hoehe_vorschau)))
        t.bind("<B1-Motion>", lambda e: bei_ziehen(e, t))
        t.bind("<ButtonRelease-1>", lambda e: self.app._blockleiste_merken())
        return t

    def _max_hoehe(self, ohne):
        """Largest height the part may get: the block list keeps HOEHE_LISTE_MIN."""
        gesamt = self.winfo_height()
        if gesamt < 100:
            return 2000
        rest = gesamt - HOEHE_LISTE_MIN - 260      # header, quick buttons, labels, info text, buttons (about)
        return max(HOEHE_BAUM_MIN, rest - ohne)

    def _baum_hoehe_ziehen(self, ev, t):
        y0, h0 = getattr(t, "_start", (ev.y_root, self.hoehe_baum))
        neu = int(h0 + ev.y_root - y0)                # down = the tree gets taller
        neu = max(HOEHE_BAUM_MIN, min(self._max_hoehe(self.hoehe_vorschau), neu))
        if neu != self.hoehe_baum:
            self.hoehe_baum = neu
            self._bf.configure(height=neu)

    def _vorschau_hoehe_ziehen(self, ev, t):
        y0, h0 = getattr(t, "_start", (ev.y_root, self.hoehe_vorschau))
        neu = int(h0 - (ev.y_root - y0))              # up = the preview gets taller
        neu = max(HOEHE_VORSCHAU_MIN, min(self._max_hoehe(self.hoehe_baum), neu))
        if neu != self.hoehe_vorschau:
            self.hoehe_vorschau = neu
            self.vorschau.configure(height=neu)

    # ---------------------------------------------------- docking
    def andocken(self, seite, vor):
        """Shows the bar on `seite` ("links" / "rechts") next to the drawing area: packed
        before `vor` (the drawing area or the tab bar), the handle between bar and drawing."""
        self.seite = seite
        self.btn_einklappen.configure(text="«" if seite == "links" else "»")   # towards its edge
        self.pack_forget()
        self.griff.pack_forget()
        s = tk.LEFT if seite == "links" else tk.RIGHT
        self.pack(side=s, fill=tk.Y, before=vor)
        self.griff.pack(side=s, fill=tk.Y, before=vor)

    def abdocken(self):
        self.pack_forget()
        self.griff.pack_forget()

    def zerstoeren(self):
        self.griff.destroy()
        self.destroy()

    def _kopf_ziehen(self, ev):
        """Header dragged: the bar docks on the half of the window the mouse is in (it moves
        over while dragging; the widgets are only re-packed, so the drag goes on)."""
        top = self.winfo_toplevel()
        x = ev.x_root - top.winfo_rootx()
        seite = "links" if x < top.winfo_width() / 2 else "rechts"
        if seite != self.seite:
            self.app.blockleiste_setzen(seite)

    def _ziehen(self, ev):
        if self.seite == "links":
            neu = ev.x_root - self.winfo_rootx()
        else:
            neu = self.winfo_rootx() + self.winfo_width() - ev.x_root
        neu = max(BREITE_MIN, min(BREITE_MAX, int(neu)))
        if neu != self.breite:
            kante = self._schnell_groesse()
            self.breite = neu
            self.configure(width=neu)
            self.info.configure(wraplength=neu - 20)
            if self._schnell_groesse() != kante:
                self.schnell_aktualisieren()

    # ---------------------------------------------------- content
    def _vorschau_groesse(self):
        """The preview follows the width of the bar (the dialog uses a fixed size)."""
        w = self.vorschau.winfo_width()
        h = self.vorschau.winfo_height()
        return (w if w > 20 else BREITE_STANDARD - 20), (h if h > 20 else self.hoehe_vorschau)

    def _vorschau_neu(self, ev):
        if (ev.width, ev.height) != self._vorschau_breite:   # size changed: draw the preview to fit
            self._vorschau_breite = (ev.width, ev.height)
            if self._datei():
                self._datei_gewaehlt()

    def wurzeln_pruefen(self):
        """Builds the folder tree anew when the folders changed (another project opened)."""
        neu = list(self.app._block_wurzeln())
        for name, pfad in self.wurzeln:                 # folders added in the bar stay
            if all(os.path.normpath(pfad) != os.path.normpath(p) for _n, p in neu):
                neu.append((name, pfad))
        if neu != self.wurzeln:
            alt = self._ordner()
            self.wurzeln = neu
            self._baum_aufbauen(alt)

    def _ordner_hinzu(self):
        BlockBrowserBasis._ordner_hinzu(self)
        self.app._block_wurzeln_merken(self.wurzeln)

    def _einfuegen(self):
        pf = self._datei()
        if pf:
            self.app.block_aus_datei_einfuegen(pf)


class BlockleisteMixin:
    """Methods of CadApp for the docked block browser."""

    _blockleiste = None
    _blockleiste_streifen = None        # the thin strip shown while the browser is collapsed
    _blockleiste_streifen_seite = None

    def _blockleiste_var(self):
        """Variable of the radio entries View > Block browser bar ("", "links", "rechts")."""
        v = getattr(self, "_blockleiste_seite_var", None)
        if v is None:
            v = self._blockleiste_seite_var = tk.StringVar(value="")
        return v

    def _blockleiste_erlaubt(self):
        """Whether the current workspace tab uses blocks."""
        try:
            return (not self._eplan()) or self._ws_aktiv() in (None, "elektro", "2d")
        except Exception:
            return True

    def _blockleiste_letzte_seite(self):
        bl = self._blockleiste
        seite = bl.seite if bl is not None else self._blockleiste_konfig().get("blockleiste_letzte_seite")
        return seite if seite in SEITEN else "rechts"

    def blockleiste_ausklappen(self):
        self.blockleiste_setzen(self._blockleiste_letzte_seite())

    def _blockleiste_streifen_pflegen(self):
        """The strip stands at the edge of the browser while it is collapsed, and only then."""
        st = self._blockleiste_streifen
        bl = self._blockleiste       # packed, not "mapped": right after docking it is not on screen yet
        if (bl is not None and bl.winfo_manager() == "pack") or not self._blockleiste_erlaubt():
            if st is not None:
                st.pack_forget()
            return
        seite = self._blockleiste_letzte_seite()
        if st is None or seite != self._blockleiste_streifen_seite:
            if st is not None:
                st.destroy()
            st = self._blockleiste_streifen = Streifen(
                self.root, "«" if seite == "rechts" else "»", tr("dlg.bb.ausklappen"),
                self.blockleiste_ausklappen)
            self._blockleiste_streifen_seite = seite
        if st.winfo_manager() != "pack":
            tabs = getattr(self, "_tab_leiste", None)
            st.pack(side=tk.RIGHT if seite == "rechts" else tk.LEFT, fill=tk.Y,
                    before=tabs if tabs is not None else self._zeichenflaeche())

    def blockleiste_arbeitsbereich_anwenden(self):
        """The block browser (electrical symbols, blocks) is shown on the tabs that use blocks;
        on Building and 3D it is closed without forgetting where the user wants it."""
        wunsch = getattr(self, "_blockleiste_wunsch", None)
        if wunsch is None:
            wunsch = self._blockleiste_konfig().get("blockleiste_seite") or ""
        erlaubt = self._blockleiste_erlaubt()
        if erlaubt:
            if wunsch in SEITEN and not self._blockleiste_offen():
                self.blockleiste_setzen(wunsch, merken=False)
        elif self._blockleiste_offen():
            self.blockleiste_setzen("", merken=False)
        self._blockleiste_streifen_pflegen()

    def blockleiste_setzen(self, seite, merken=True):
        """Docks the block browser left / right of the drawing area, "" collapses it. `merken`
        False: only the display changes (workspace tabs), the saved choice stays."""
        seite = seite if seite in SEITEN else ""
        if merken:
            self._blockleiste_wunsch = seite
        bl = self._blockleiste
        if not seite:
            if bl is not None:
                bl.abdocken()
        else:
            if bl is None:
                cfg = self._blockleiste_konfig()
                bl = self._blockleiste = Blockleiste(
                    self.root, self, cfg.get("blockleiste_breite"),
                    cfg.get("blockleiste_hoehe_baum"), cfg.get("blockleiste_hoehe_vorschau"))
            bl.wurzeln_pruefen()
            tabs = getattr(self, "_tab_leiste", None)
            bl.andocken(seite, tabs if tabs is not None else self._zeichenflaeche())
        self._blockleiste_var().set(seite)
        self._blockleiste_streifen_pflegen()
        if merken:
            self._blockleiste_merken()

    def blockleiste_seite_wechseln(self):
        bl = self._blockleiste
        if bl is not None:
            self.blockleiste_setzen("links" if bl.seite == "rechts" else "rechts")

    def _blockleiste_offen(self):
        return self._blockleiste is not None and self._blockleiste.winfo_ismapped()

    def _blockleiste_wiederherstellen(self):
        """At start: the bar as it was when the program was closed."""
        seite = self._blockleiste_konfig().get("blockleiste_seite") or ""
        self._blockleiste_wunsch = seite
        self.blockleiste_arbeitsbereich_anwenden()

    def _blockleiste_wurzeln_pruefen(self):
        if self._blockleiste is not None:
            try:
                self._blockleiste.wurzeln_pruefen()
            except Exception as ex:
                print(f"[RelayCAD] Blockleiste: {ex}")

    @staticmethod
    def _blockleiste_konfig():
        try:
            return lade_konfiguration()
        except Exception:
            return {}

    def _blockleiste_merken(self):
        try:
            cfg = lade_konfiguration()
            cfg["blockleiste_seite"] = self._blockleiste_var().get()
            if self._blockleiste is not None:
                cfg["blockleiste_letzte_seite"] = self._blockleiste.seite
                cfg["blockleiste_breite"] = int(self._blockleiste.breite)
                cfg["blockleiste_hoehe_baum"] = int(self._blockleiste.hoehe_baum)
                cfg["blockleiste_hoehe_vorschau"] = int(self._blockleiste.hoehe_vorschau)
            speichere_konfiguration(cfg)
        except Exception as ex:
            print(f"[RelayCAD] Konfiguration: {ex}")
