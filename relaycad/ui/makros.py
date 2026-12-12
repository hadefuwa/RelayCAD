# -*- coding: utf-8 -*-
"""
relaycad/ui/makros.py - window macros in the Edit menu (BSD-3-Clause).

Edit > Save as macro ...   saves the selected elements as a macro file (relaycad/model/macros.py).
Edit > Insert macro ...    lists the macros of the user and of the project; inserting one puts it on
                           the mouse like a paste, so it is placed with a click and its devices are
                           renumbered (K1 -> K2) by the normal paste.
The logic is in methods that do not open windows (makro_speichern, makro_laden_einfuegen), so it can be
tested without a display; the two dialogs are thin.
"""
import os
import time
import tkinter as tk
from tkinter import ttk, simpledialog

from relaycad.common.config import konfig_ordner
from relaycad.common.i18n import tr
from relaycad.model import macros as MK
from relaycad.ui import meldung as messagebox


class MakroMixin:
    # ---------------------------------------------------------------- folders
    def _makro_ordner(self):
        """[(quelle, ordner)] for the user and for the open project."""
        p = getattr(self, "projekt", None)
        verz = getattr(p, "ordner", None) if p is not None else None
        return [("benutzer", MK.benutzer_ordner(konfig_ordner())), ("projekt", MK.projekt_ordner(verz))]

    def _makro_ziel(self, in_projekt):
        ordner = dict(self._makro_ordner())
        if in_projekt and ordner.get("projekt"):
            return ordner["projekt"]
        return ordner["benutzer"]

    # ---------------------------------------------------------------- logic (no windows)
    def makro_speichern(self, name, in_projekt=False, ueberschreiben=False):
        """Saves the selection as macro `name`; returns the path. Raises MakroFehler."""
        if not self.auswahl:
            raise MK.MakroFehler("nothing selected")
        el = [e.to_dict() for e in self.auswahl]
        basis = self._clipboard_basispunkt if getattr(self, "_clipboard_mit_basis", False) else None
        return MK.speichern(self._makro_ziel(in_projekt), name, el, basis=basis, ueberschreiben=ueberschreiben)

    def makro_laden_einfuegen(self, pfad):
        """Puts the macro on the mouse like a paste (click to place; devices are renumbered)."""
        d = MK.laden(pfad)
        self._clipboard = d["elemente"]
        self._clipboard_basispunkt = d["basis"]
        self._clipboard_mit_basis = d["basis"] is not None
        self._clipboard_zeit = time.time() + 1.0         # a newer copy in another window must not replace it
        self.einfuegen()
        self.status.set(tr("msg.makro.einfuegen", name=d["name"]))
        return d

    # ---------------------------------------------------------------- dialogs
    def makro_speichern_dialog(self):
        if not self.auswahl:
            self.status.set(tr("msg.makro.nichts"))
            return
        name = simpledialog.askstring(tr("dlg.makro.titel"), tr("dlg.makro.name"), parent=self.root)
        if not name or not name.strip():
            return
        ordner = dict(self._makro_ordner())
        in_projekt = False
        if ordner.get("projekt") and messagebox.askyesno(tr("dlg.makro.titel"), tr("dlg.makro.in_projekt"),
                                                         parent=self.root):
            in_projekt = True
        try:
            try:
                pfad = self.makro_speichern(name, in_projekt)
            except MK.MakroFehler as e:
                if str(e) != "exists":
                    raise
                if not messagebox.askyesno(tr("dlg.makro.titel"), tr("msg.makro.existiert", name=name.strip()),
                                           parent=self.root):
                    return
                pfad = self.makro_speichern(name, in_projekt, ueberschreiben=True)
        except MK.MakroFehler as e:
            messagebox.showerror(tr("dlg.makro.titel"), tr("msg.makro.fehler", fehler=str(e)), parent=self.root)
            return
        self.status.set(tr("msg.makro.gespeichert", name=name.strip(), n=len(self.auswahl)))
        return pfad

    def makro_einfuegen_dialog(self):
        eintraege = MK.auflisten(*self._makro_ordner())
        if not eintraege:
            self.status.set(tr("msg.makro.leer"))
            return
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.makro.titel"))
        win.transient(self.root)
        ttk.Label(win, text=tr("dlg.makro.liste")).pack(anchor="w", padx=8, pady=(8, 2))
        lb = tk.Listbox(win, width=56, height=14, exportselection=False)
        lb.pack(fill="both", expand=True, padx=8)

        def fuellen():
            lb.delete(0, "end")
            for m in eintraege:
                lb.insert("end", "%s   (%s, %d)" % (m["name"], tr("dlg.makro." + (
                    "projekt" if m["quelle"] == "projekt" else "benutzer")), m["anzahl"]))
        fuellen()
        if eintraege:
            lb.selection_set(0)

        def gewaehlt():
            s = lb.curselection()
            return eintraege[s[0]] if s else None

        def einfuegen(_e=None):
            m = gewaehlt()
            if m is None:
                return
            win.destroy()
            try:
                self.makro_laden_einfuegen(m["pfad"])
            except MK.MakroFehler as e:
                messagebox.showerror(tr("dlg.makro.titel"), tr("msg.makro.fehler", fehler=str(e)), parent=self.root)

        def loeschen():
            m = gewaehlt()
            if m is None:
                return
            try:
                MK.loeschen(m["pfad"])
            except MK.MakroFehler:
                return
            eintraege.remove(m)
            fuellen()

        lb.bind("<Double-Button-1>", einfuegen)
        leiste = ttk.Frame(win)
        leiste.pack(fill="x", padx=8, pady=8)
        ttk.Button(leiste, text=tr("dlg.makro.einfuegen"), command=einfuegen).pack(side="left")
        ttk.Button(leiste, text=tr("dlg.makro.loeschen"), command=loeschen).pack(side="left", padx=6)
        ttk.Button(leiste, text=tr("dlg.makro.schliessen"), command=win.destroy).pack(side="right")
