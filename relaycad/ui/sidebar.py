# -*- coding: utf-8 -*-
"""
relaycad/ui/sidebar.py - Left sidebar of RelayCAD.

Top:    Undo / Redo
Middle: sheet list of the open project (with numbering)
        or a hint + buttons if no project is open.
Edge:   drag handle to change the width.

The bar contains no domain logic; it only calls methods of CadApp:
    undo, redo, blatt_wechseln(i), blatt_neu, blatt_loeschen,
    blatt_umbenennen(index=None), blatt_verschieben(delta),
    projekt_erstellen, projekt_oeffnen, projekt_drucken,
    sidebar_breite_merken(px)
and reads app.projekt (relaycad.model.project.Projekt or None).
"""

import sys
import tkinter as tk
from tkinter import ttk

from relaycad.common.i18n import tr
from relaycad.model.core import FARBEN
from relaycad.ui.streifen import Streifen
from relaycad.ui.widgets import Tooltip

BREITE_STANDARD = 320
BREITE_MIN = 170
BREITE_MAX = 620


class Seitenleiste(ttk.Frame):
    def __init__(self, parent, app, breite=None):
        super().__init__(parent, padding=(6, 6))
        self.app = app
        self._sync = False          # suppresses selection events
        self._wrap_labels = []
        self.breite = self._begrenzen(breite or BREITE_STANDARD)
        self.configure(width=self.breite)
        self.pack_propagate(False)

        # Drag handle (sibling in the main window)
        self.griff = tk.Frame(parent, width=5, cursor="sb_h_double_arrow",
                              bg=FARBEN["bg_mittel"])
        self.griff.bind("<Enter>", lambda e: self.griff.config(bg=FARBEN["cyan"]))
        self.griff.bind("<Leave>", lambda e: self.griff.config(bg=FARBEN["bg_mittel"]))
        self.griff.bind("<B1-Motion>", self._ziehen)
        self.griff.bind("<ButtonRelease-1>", self._ziehen_ende)
        self.bind("<Configure>", self._umbruch_anpassen)
        self.streifen = None        # the thin strip shown while the bar is collapsed
        self._bauen()

    def einbauen(self):
        """Packs the bar and handle on the left of the main window."""
        self.pack(side=tk.LEFT, fill=tk.Y)
        self.griff.pack(side=tk.LEFT, fill=tk.Y)
        self._sichtbar = True

    # ---------------------------------------------------------
    # Show / hide
    # ---------------------------------------------------------
    def ist_sichtbar(self):
        return getattr(self, "_sichtbar", True)

    def ausblenden(self):
        """Collapses the bar to a thin strip in the same place."""
        if self.streifen is None:
            self.streifen = Streifen(self.master, "\u00BB", tr("sb.ausklappen"),
                                     self.app.seitenleiste_umschalten)
        vor = {"before": self} if self.winfo_manager() == "pack" else {}
        self.streifen.pack(side=tk.LEFT, fill=tk.Y, **vor)
        self.pack_forget()
        self.griff.pack_forget()
        self._sichtbar = False

    def einblenden(self, vor=None):
        """Expands the bar again (on the left, before the drawing area `vor`)."""
        if self.streifen is not None and self.streifen.winfo_manager() == "pack":
            vor = self.streifen
        kw = {"before": vor} if vor is not None else {}
        self.pack(side=tk.LEFT, fill=tk.Y, **kw)
        self.griff.pack(side=tk.LEFT, fill=tk.Y, **kw)
        if self.streifen is not None:
            self.streifen.pack_forget()
        self._sichtbar = True

    def aeusserstes(self):
        """What stands at the left edge: the bar or its strip (for packing something before it)."""
        return self if self.ist_sichtbar() else self.streifen

    # ---------------------------------------------------------
    # Size
    # ---------------------------------------------------------
    def _begrenzen(self, px):
        try:
            fb = self.winfo_toplevel().winfo_width()
            if fb < 300:        # window not shown yet (Tk reports width 1): no upper limit from it
                maximum = BREITE_MAX
            else:
                maximum = max(BREITE_MIN, min(BREITE_MAX, int(fb * 0.6)))
        except Exception:
            maximum = BREITE_MAX
        return max(BREITE_MIN, min(maximum, int(px)))

    def _ziehen(self, event):
        neu = self._begrenzen(event.x_root - self.winfo_rootx())
        if neu != self.breite:
            self.breite = neu
            self.configure(width=neu)

    def _ziehen_ende(self, event=None):
        try:
            self.app.sidebar_breite_merken(self.breite)
        except Exception:
            pass

    def _umbruch_anpassen(self, event=None):
        wl = max(80, self.winfo_width() - 24)
        for lbl in self._wrap_labels:
            try:
                lbl.configure(wraplength=wl)
            except tk.TclError:
                pass

    def _wrap_label(self, parent, **kw):
        lbl = ttk.Label(parent, wraplength=max(80, self.breite - 24),
                        justify=tk.LEFT, **kw)
        self._wrap_labels.append(lbl)
        return lbl

    # ---------------------------------------------------------
    # Construction
    # ---------------------------------------------------------
    def _bauen(self):
        try:
            if getattr(self, "_gt_after", None):
                self.after_cancel(self._gt_after)      # the device list timer of the old build
        except Exception:
            pass
        self._gt_after = None
        self.geraete_tree = None
        for w in self.winfo_children():
            w.destroy()
        self._wrap_labels = []
        app = self.app

        self._undo_ok = False
        self._redo_ok = False
        # --- Undo / Redo ---
        zeile = ttk.Frame(self)
        zeile.pack(fill=tk.X)
        self.btn_einklappen = ttk.Button(zeile, text="\u00AB", width=2,
                                         command=lambda: app.seitenleiste_umschalten())
        self.btn_einklappen.pack(side=tk.LEFT, padx=(0, 4))
        Tooltip(self.btn_einklappen, tr("sb.einklappen"))
        self.btn_undo = ttk.Button(zeile, text=tr("sb.undo"), command=app.undo)
        self.btn_undo.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 2))
        self.btn_redo = ttk.Button(zeile, text=tr("sb.redo"), command=app.redo)
        self.btn_redo.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(2, 0))

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)

        # --- Project header ---
        ttk.Label(self, text=tr("sb.projekt"),
                  style="Title.TLabel").pack(anchor=tk.W)
        self.lbl_projekt = self._wrap_label(self, text="", style="Hint.TLabel")
        self.lbl_projekt.pack(anchor=tk.W, pady=(0, 6))

        # --- Without project ---
        self.f_leer = ttk.Frame(self)
        self._wrap_label(self.f_leer, text=tr("sb.kein_projekt")).pack(
            anchor=tk.W, pady=(0, 8))
        ttk.Button(self.f_leer, text=tr("sb.projekt_erstellen"),
                   command=app.projekt_erstellen).pack(fill=tk.X, pady=2)
        ttk.Button(self.f_leer, text=tr("sb.projekt_oeffnen"),
                   command=app.projekt_oeffnen).pack(fill=tk.X, pady=2)

        # --- With project: sheet list ---
        self.f_blaetter = ttk.Frame(self)
        ttk.Label(self.f_blaetter, text=tr("sb.blaetter"),
                  style="Title.TLabel").pack(anchor=tk.W, pady=(0, 3))

        tf = ttk.Frame(self.f_blaetter)
        tf.pack(fill=tk.BOTH, expand=True)
        self.tree = ttk.Treeview(tf, columns=("nr", "name", "art", "ort"),
                                 show="headings", selectmode="extended")
        self.tree.heading("nr", text=tr("sb.spalte_nr"))
        self.tree.heading("name", text=tr("sb.spalte_name"))
        self.tree.column("nr", width=40, anchor=tk.CENTER, stretch=False)
        self.tree.heading("art", text=tr("sb.spalte_art"))
        self.tree.heading("ort", text=tr("sb.spalte_ort"))
        self.tree.column("name", width=84, anchor=tk.W)
        self.tree.column("art", width=104, anchor=tk.W)
        self.tree.column("ort", width=56, anchor=tk.CENTER)
        if not app._eplan():            # classic style: the original three columns
            self.tree.configure(displaycolumns=("nr", "name", "ort"))
        sb = ttk.Scrollbar(tf, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self._gewaehlt)
        self.tree.bind("<Double-Button-1>", self._doppelklick)
        self.tree.bind("<Button-3>", self._kontextmenue)
        if sys.platform == "darwin":     # Mac: right click = Button-2 / Ctrl+click
            self.tree.bind("<Button-2>", self._kontextmenue)
            self.tree.bind("<Control-Button-1>", self._kontextmenue)
        self.tree.bind("<F2>", lambda e: app.blatt_umbenennen())

        bz = ttk.Frame(self.f_blaetter)
        bz.pack(fill=tk.X, pady=(6, 0))
        for text, cmd in (("+", app.blatt_neu),
                          ("2\u00d7", app.blatt_duplizieren),
                          ("\u2212", app.blatt_loeschen),
                          ("\u25B2", lambda: app.blatt_verschieben(-1)),
                          ("\u25BC", lambda: app.blatt_verschieben(+1)),
                          ("Eig", app.blatt_umbenennen)):
            ttk.Button(bz, text=text, width=3, padding=(2, 3),
                       command=cmd).pack(side=tk.LEFT, expand=True,
                                         fill=tk.X, padx=1)
        ttk.Button(self.f_blaetter, text=tr("sb.drucken"),
                   command=app.projekt_drucken).pack(fill=tk.X, pady=(6, 0))
        ttk.Label(self.f_blaetter, text=tr("sb.ansicht_beim_wechsel")).pack(anchor=tk.W, pady=(8, 0))
        for wert, schl in (("gespeichert", "sb.ansicht_gespeichert"), ("modell", "sb.ansicht_modell"),
                           ("layout", "sb.ansicht_layout")):
            ttk.Radiobutton(self.f_blaetter, text=tr(schl), value=wert, variable=app.blatt_ansicht,
                            command=app.blatt_ansicht_speichern).pack(anchor=tk.W)
        self._wrap_label(self.f_blaetter, text=tr("sb.hinweis"),
                         style="Hint.TLabel").pack(anchor=tk.W, pady=(6, 0))

        # --- Device navigator (EPLAN style): the devices of the open sheet, click to find one ---
        self._geraete_sig = None
        if app._eplan():
            gf = ttk.Frame(self.f_blaetter)
            gf.pack(fill=tk.X, pady=(8, 0))
            kopf = ttk.Frame(gf)
            kopf.pack(fill=tk.X)
            ttk.Label(kopf, text=tr("sb.geraete"), style="Title.TLabel").pack(side=tk.LEFT)
            ttk.Button(kopf, text="↻", width=2, padding=(2, 0),
                       command=self.geraete_aktualisieren).pack(side=tk.RIGHT)
            gt = ttk.Frame(gf)
            gt.pack(fill=tk.X, pady=(3, 0))
            self.geraete_tree = ttk.Treeview(gt, columns=("ind", "typ"), show="headings",
                                             height=6, selectmode="browse")
            self.geraete_tree.heading("ind", text=tr("sb.geraete.ind"))
            self.geraete_tree.heading("typ", text=tr("sb.geraete.typ"))
            self.geraete_tree.column("ind", width=70, anchor=tk.W)
            self.geraete_tree.column("typ", width=140, anchor=tk.W)
            gs = ttk.Scrollbar(gt, orient=tk.VERTICAL, command=self.geraete_tree.yview)
            self.geraete_tree.configure(yscrollcommand=gs.set)
            self.geraete_tree.pack(side=tk.LEFT, fill=tk.X, expand=True)
            gs.pack(side=tk.RIGHT, fill=tk.Y)
            self._geraete_el = {}
            self.geraete_tree.bind("<Double-Button-1>", self._geraet_gewaehlt)
            self.geraete_tree.bind("<Return>", self._geraet_gewaehlt)
            self._wrap_label(gf, text=tr("sb.geraete.hinweis"),
                             style="Hint.TLabel").pack(anchor=tk.W, pady=(3, 0))
            self._geraete_takt()

        self.aktualisieren()

    def neu_beschriften(self):
        """After a language change: rebuild everything."""
        self._bauen()

    # ---------------------------------------------------------
    # State
    # ---------------------------------------------------------
    def undo_redo_setzen(self, undo_ok, redo_ok):
        self._undo_ok, self._redo_ok = bool(undo_ok), bool(redo_ok)
        self.btn_undo.state(["!disabled"] if undo_ok else ["disabled"])
        self.btn_redo.state(["!disabled"] if redo_ok else ["disabled"])

    # ---------------------------------------------------------
    # Device navigator
    # ---------------------------------------------------------
    def _geraete_takt(self):
        """Keeps the device list current (cheap: only redraws the list when it changed)."""
        try:
            if not self.winfo_exists() or getattr(self, "geraete_tree", None) is None:
                return
            self.geraete_aktualisieren()
            self._gt_after = self.after(1500, self._geraete_takt)
        except tk.TclError:
            pass

    def geraete_aktualisieren(self):
        tree = getattr(self, "geraete_tree", None)
        if tree is None:
            return
        try:
            liste = self.app.geraete_liste()
        except Exception:
            liste = []
        sig = tuple((i, t, id(e)) for i, t, e in liste)
        if sig == self._geraete_sig:
            return
        self._geraete_sig = sig
        self._geraete_el = {}
        tree.delete(*tree.get_children())
        lang = any(i.startswith(("=", "+")) for i, _t, _e in liste)     # full designations need more room
        tree.column("ind", width=130 if lang else 70)
        for n, (ind, typ, el) in enumerate(liste):
            iid = str(n)
            self._geraete_el[iid] = el
            tree.insert("", "end", iid=iid, values=(ind, typ))

    def _geraet_gewaehlt(self, event=None):
        tree = getattr(self, "geraete_tree", None)
        if tree is None:
            return
        sel = tree.selection()
        if sel and sel[0] in self._geraete_el:
            self.app.geraet_anzeigen(self._geraete_el[sel[0]])

    @staticmethod
    def _art(b):
        """Sheet type shown in the list: the chosen type, or the default for drawing sheets
        (report sheets - parts list, cable plan ... - show nothing)."""
        if b.art:
            return b.art
        return "" if b.bericht else tr("rep.art.zeichnung")

    @staticmethod
    def _blattname(b, gesperrt):
        """Sheet name for the list; a lock mark in front when a colleague holds a fresh lock on the sheet."""
        return ("\U0001F512 " if b.datei in gesperrt else "") + b.name

    def _gesperrte_blaetter(self, p):
        """Files of the sheets that someone else has locked (fresh locks only); empty when there are none or on any error."""
        try:
            import os, socket
            from relaycad.model import sperren as SP
            me = os.environ.get("USERNAME") or os.environ.get("USER") or "user"
            host = socket.gethostname()
            sp = SP.uebersicht(p.ordner, [b.datei for b in p.blaetter])
            return {d for d, s in sp.items() if s and not s["veraltet"] and not SP.eigene(s, me, host)}
        except Exception:
            return set()

    def aktualisieren(self):
        """Update the sheet list from app.projekt.

        With an unchanged row count rows are ONLY relabelled (not rebuilt) -
        otherwise double clicks get lost, because the first click already
        triggers a sheet change."""
        p = self.app.projekt
        self._sync = True
        try:
            if p is None:
                for item in self.tree.get_children():
                    self.tree.delete(item)
                self.lbl_projekt.config(text="")
                self.f_blaetter.pack_forget()
                if not self.f_leer.winfo_ismapped():
                    self.f_leer.pack(fill=tk.X)
                return
            self.f_leer.pack_forget()
            if not self.f_blaetter.winfo_ismapped():
                self.f_blaetter.pack(fill=tk.BOTH, expand=True)
            self.lbl_projekt.config(text=p.name)
            vorhanden = self.tree.get_children()
            # header rows (like EPLAN's location structure) wherever the location changes;
            # the sheet order itself is never changed
            gesperrt = self._gesperrte_blaetter(p)
            eplan = self.app._eplan()
            sig = (eplan,) + tuple(b.einbauort for b in p.blaetter)
            mit_kopf = eplan and any(sig[1:])
            vorhanden_blaetter = [i for i in vorhanden if i.isdigit()]
            if len(vorhanden_blaetter) != len(p.blaetter) or getattr(self, "_ort_sig", None) != sig:
                for item in vorhanden:
                    self.tree.delete(item)
                letzter, k = "", 0
                for i, b in enumerate(p.blaetter):
                    if mit_kopf and b.einbauort != letzter:
                        self.tree.insert("", "end", iid="h%d" % k, tags=("kopf",),
                                         values=("", "▾ " + (b.einbauort or "–"), "", ""))
                        k += 1
                    letzter = b.einbauort
                    self.tree.insert("", "end", iid=str(i),
                                     values=(p.nummer(i), self._blattname(b, gesperrt), self._art(b), b.einbauort))
                try:
                    self.tree.tag_configure("kopf", foreground=FARBEN["cyan"])
                except Exception:
                    pass
                self._ort_sig = sig
            else:
                for i, b in enumerate(p.blaetter):
                    self.tree.item(str(i), values=(p.nummer(i), self._blattname(b, gesperrt), self._art(b), b.einbauort))
            if p.blaetter and 0 <= p.aktiv < len(p.blaetter):
                if len(self.tree.selection()) <= 1 and \
                        self.tree.selection() != (str(p.aktiv),):
                    self.tree.selection_set(str(p.aktiv))
                self.tree.focus(str(p.aktiv))
                self.tree.see(str(p.aktiv))
        finally:
            self._sync = False

    # ---------------------------------------------------------
    # Events
    # ---------------------------------------------------------
    def _gewaehlt(self, event=None):
        if self._sync:
            return
        sel = [i for i in self.tree.selection() if i.isdigit()]     # header rows are no sheets
        if len(sel) != 1:
            return                      # several sheets selected: no switching
        index = int(sel[0])
        p = self.app.projekt
        if p is None or index == p.aktiv:
            return
        if not self.app.blatt_wechseln(index):
            self.aktualisieren()        # Reset selection

    def auswahl_indizes(self):
        """Sorted sheet indices of all selected rows."""
        try:
            return sorted(int(i) for i in self.tree.selection() if i.isdigit())
        except ValueError:
            return []

    def auswahl_setzen(self, indizes):
        """Selects several rows (without switching the sheet)."""
        self._sync = True
        try:
            self.tree.selection_set([str(i) for i in indizes])
        finally:
            self._sync = False

    def _zeile_unter(self, event):
        iid = self.tree.identify_row(event.y)
        return int(iid) if iid and iid.isdigit() else None

    def _doppelklick(self, event):
        idx = self._zeile_unter(event)
        if idx is not None:
            self.app.blatt_umbenennen(idx)

    def _kontextmenue(self, event):
        idx = self._zeile_unter(event)
        p = self.app.projekt
        if idx is None or p is None:
            return
        mehrfach = str(idx) in self.tree.selection() and len(self.tree.selection()) > 1

        def dort(befehl):
            """The sheet under the pointer becomes the current one when an action is chosen
            (not already on the right click: "open in new window" must leave it alone)."""
            def f():
                if mehrfach or idx == p.aktiv or self.app.blatt_wechseln(idx):
                    befehl()
            return f
        m = tk.Menu(self, tearoff=0, bg=FARBEN["bg_mittel"], fg=FARBEN["cyan"],
                    activebackground=FARBEN["cyan"],
                    activeforeground=FARBEN["bg_dunkel"])
        if not mehrfach:
            m.add_command(label=tr("sb.kontext.neuer_tab"),
                          command=lambda: self.app.blatt_in_neuem_tab(idx))
            m.add_command(label=tr("sb.kontext.neues_fenster"),
                          command=lambda: self.app.blatt_in_neuem_fenster(idx))
            m.add_separator()
        m.add_command(label=tr("sb.kontext.umbenennen"),
                      command=dort(lambda: self.app.blatt_umbenennen()))
        m.add_command(label=tr("sb.kontext.neu"), command=dort(self.app.blatt_neu))
        m.add_command(label=tr("sb.kontext.duplizieren"),
                      command=dort(self.app.blatt_duplizieren))
        m.add_separator()
        m.add_command(label=tr("sb.kontext.hoch"),
                      command=dort(lambda: self.app.blatt_verschieben(-1)))
        m.add_command(label=tr("sb.kontext.runter"),
                      command=dort(lambda: self.app.blatt_verschieben(+1)))
        m.add_separator()
        m.add_command(label=tr("sb.kontext.loeschen"),
                      command=dort(self.app.blatt_loeschen))
        try:
            m.tk_popup(event.x_root, event.y_root)
        finally:
            m.grab_release()
