# -*- coding: utf-8 -*-
"""
relaycad/ui/sperren_ui.py - Project > Sheet locks and Project > Compare sheet with a copy (BSD-3-Clause).
The logic is in relaycad/model/sperren.py.
"""
import os
import socket
import tkinter as tk
from tkinter import ttk, filedialog

from relaycad.common.i18n import tr
from relaycad.model import sperren as SP
from relaycad.ui import meldung as messagebox
from relaycad.ui.schnappschuesse import vergleich_text


def _benutzer():
    return os.environ.get("USERNAME") or os.environ.get("USER") or "user"


class SperrenMixin:
    def _sperre_hinweis(self, pfad):
        """Status line when the sheet just opened is locked by someone else (advice only, never blocks)."""
        try:
            p = self.projekt
            if p is None or not pfad:
                return
            s = SP.fremde_sperre(p.ordner, pfad, _benutzer())
            if s:
                self.status.set(tr("msg.sperr.hinweis", von="%s@%s" % (s["benutzer"], s["rechner"]),
                                   h="%.0f" % s["alter_h"]))
        except Exception:               # a lock file must never keep a sheet from opening
            pass

    def sperren_dialog(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.sperr.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        baum = ttk.Treeview(f, columns=("blatt", "von", "seit"), show="headings", height=12, selectmode="browse")
        for c, w in (("blatt", 220), ("von", 180), ("seit", 160)):
            baum.heading(c, text=tr("dlg.sperr.sp." + c))
            baum.column(c, width=w, anchor="w")
        baum.pack(fill="both", expand=True)
        me, host = _benutzer(), socket.gethostname()

        def fuellen():
            baum.delete(*baum.get_children())
            sp = SP.uebersicht(p.ordner, [b.datei for b in p.blaetter])
            for i, b in enumerate(p.blaetter):
                s = sp.get(b.datei)
                if not s:
                    von, seit = "", ""
                else:
                    von = "%s@%s" % (s["benutzer"], s["rechner"]) + (" *" if SP.eigene(s, me, host) else "")
                    seit = tr("dlg.sperr.alter", h="%.1f" % s["alter_h"]) + (" " + tr("dlg.sperr.veraltet") if s["veraltet"] else "")
                baum.insert("", "end", iid=str(i), values=(p.nummer(i) + " " + b.name, von, seit))

        def gewaehlt():
            sel = baum.selection()
            return p.blaetter[int(sel[0])].datei if sel else None

        def sperren(uebernehmen=False):
            d = gewaehlt()
            if not d:
                return
            try:
                SP.sperren(p.ordner, d, me, host, uebernehmen=uebernehmen)
            except SP.SperrFehler as e:
                if messagebox.askyesno(tr("dlg.sperr.titel"), tr("msg.sperr.belegt", von=str(e)), parent=win):
                    return sperren(True)
            fuellen()

        def freigeben():
            d = gewaehlt()
            if not d:
                return
            try:
                SP.freigeben(p.ordner, d, me, host)
            except SP.SperrFehler as e:
                if messagebox.askyesno(tr("dlg.sperr.titel"), tr("msg.sperr.fremd", von=str(e)), parent=win):
                    SP.freigeben(p.ordner, d, me, host, erzwingen=True)
            fuellen()

        bf = ttk.Frame(f)
        bf.pack(fill="x", pady=(8, 0))
        ttk.Button(bf, text=tr("dlg.sperr.sperren"), command=sperren).pack(side="left", padx=(0, 4))
        ttk.Button(bf, text=tr("dlg.sperr.freigeben"), command=freigeben).pack(side="left")
        ttk.Button(bf, text=tr("dlg.schliessen"), command=win.destroy).pack(side="right")
        fuellen()

    def blatt_mit_kopie_vergleichen(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        if not self._blatt_sichern():
            return
        pf = filedialog.askopenfilename(parent=self.root, filetypes=[("CAD JSON", "*.cadjson"), ("*", "*.*")])
        if not pf:
            return
        diff = SP.blatt_vergleichen(p.blatt_pfad(p.aktiv), pf)
        if diff is None:
            messagebox.showerror(tr("menu.projekt.kopie_vergleich"), tr("msg.sperr.unlesbar"), parent=self.root)
            return
        text = vergleich_text([dict(diff, blatt=p.blaetter[p.aktiv].name, art="geaendert")]
                              if (diff["hinzu"] or diff["weg"] or diff["geaendert"]) else [])
        messagebox.showinfo(tr("menu.projekt.kopie_vergleich"), tr("msg.sperr.kopie_hinweis") + "\n\n" + text,
                            parent=self.root)
