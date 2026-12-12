# -*- coding: utf-8 -*-
"""
relaycad/ui/schnappschuesse.py - Project > Snapshots (BSD-3-Clause): save a named state of the project, compare two
states or a state with the project now, and put one back. The logic is in relaycad/model/schnappschuss.py.
"""
import os
import tkinter as tk
from tkinter import ttk, simpledialog

from relaycad.common.i18n import tr
from relaycad.model import schnappschuss as SN
from relaycad.model.project import Projekt, ProjektFehler
from relaycad.ui import meldung as messagebox


def vergleich_text(unterschiede):
    """The comparison as text in the interface language."""
    if not unterschiede:
        return tr("msg.schnapp.gleich")
    z = []
    for u in unterschiede:
        if u["art"] == "neu":
            z.append(tr("msg.schnapp.blatt_neu", blatt=u["blatt"]))
        elif u["art"] == "entfernt":
            z.append(tr("msg.schnapp.blatt_weg", blatt=u["blatt"]))
        else:
            z.append(tr("msg.schnapp.blatt_geaendert", blatt=u["blatt"], a=len(u["hinzu"]), w=len(u["weg"]),
                        g=len(u["geaendert"])))
            for label, key in (("+", "hinzu"), ("-", "weg"), ("~", "geaendert")):
                for s in u[key][:8]:
                    z.append("     %s %s" % (label, s))
                if len(u[key]) > 8:
                    z.append("     %s ... (%d)" % (label, len(u[key])))
    return "\n".join(z)


class SchnappschussMixin:
    def schnappschuesse_dialog(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.schnapp.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        spalten = ("datum", "name", "autor")
        baum = ttk.Treeview(f, columns=spalten, show="headings", height=10, selectmode="extended")
        for c, w in (("datum", 140), ("name", 220), ("autor", 110)):
            baum.heading(c, text=tr("dlg.schnapp." + c))
            baum.column(c, width=w, anchor="w")
        baum.pack(fill="both", expand=True)
        ids = {}

        def fuellen():
            baum.delete(*baum.get_children())
            ids.clear()
            for d in SN.auflisten(p.ordner):
                name = d.get("name", d["id"]) + (" *" if d.get("automatisch") else "")
                iid = baum.insert("", "end", values=(d.get("datum", ""), name, d.get("autor", "")))
                ids[iid] = d["id"]
        fuellen()

        def gewaehlt():
            return [ids[i] for i in baum.selection() if i in ids]

        def speichern():
            if not self._blatt_sichern():
                return
            name = simpledialog.askstring(tr("dlg.schnapp.titel"), tr("dlg.schnapp.name"), parent=win)
            if not name or not name.strip():
                return
            beschr = simpledialog.askstring(tr("dlg.schnapp.titel"), tr("dlg.schnapp.beschreibung"), parent=win) or ""
            try:
                SN.erstellen(p, name, beschr, os.environ.get("USERNAME") or os.environ.get("USER") or "")
            except SN.SchnappschussFehler as e:
                messagebox.showerror(tr("dlg.schnapp.titel"), str(e), parent=win)
                return
            fuellen()
            self.status.set(tr("msg.schnapp.gespeichert", name=name.strip()))

        def vergleichen():
            sel = gewaehlt()
            if not sel or len(sel) > 2:
                messagebox.showinfo(tr("dlg.schnapp.titel"), tr("msg.schnapp.waehlen"), parent=win)
                return
            if not self._blatt_sichern():
                return
            try:
                if len(sel) == 1:
                    ergebnis = SN.vergleichen(p, sel[0], None)
                else:
                    # the older one first
                    a, b = sorted(sel)
                    ergebnis = SN.vergleichen(p, a, b)
            except SN.SchnappschussFehler as e:
                messagebox.showerror(tr("dlg.schnapp.titel"), str(e), parent=win)
                return
            messagebox.showinfo(tr("dlg.schnapp.vergleich"), vergleich_text(ergebnis), parent=win)

        def wiederherstellen():
            sel = gewaehlt()
            if len(sel) != 1:
                messagebox.showinfo(tr("dlg.schnapp.titel"), tr("msg.schnapp.eins"), parent=win)
                return
            if not messagebox.askyesno(tr("dlg.schnapp.titel"), tr("msg.schnapp.sicher"), parent=win):
                return
            if not self._blatt_sichern():
                return
            try:
                SN.wiederherstellen(p, sel[0], os.environ.get("USERNAME") or os.environ.get("USER") or "")
                neu = Projekt.laden(p.projektdatei)
            except (SN.SchnappschussFehler, ProjektFehler) as e:
                messagebox.showerror(tr("dlg.schnapp.titel"), str(e), parent=win)
                return
            # the open project object keeps its identity; take over what the restored file says
            p.blaetter, p.daten, p.doku = neu.blaetter, neu.daten, neu.doku
            p.naechste_id = neu.naechste_id
            p.aktiv = min(max(0, p.aktiv), len(p.blaetter) - 1)
            self._undo_pro_blatt = {}
            self._blatt_laden(p.aktiv)
            self.seitenleiste.aktualisieren()
            fuellen()
            self.status.set(tr("msg.schnapp.zurueck"))

        def loeschen():
            for sid in gewaehlt():
                try:
                    SN.loeschen(p.ordner, sid)
                except SN.SchnappschussFehler:
                    pass
            fuellen()

        leiste = ttk.Frame(f)
        leiste.pack(fill="x", pady=(8, 0))
        for text, cmd in (("dlg.schnapp.speichern", speichern), ("dlg.schnapp.vergleichen", vergleichen),
                          ("dlg.schnapp.wiederherstellen", wiederherstellen), ("dlg.schnapp.loeschen", loeschen)):
            ttk.Button(leiste, text=tr(text), command=cmd).pack(side="left", padx=2)
        ttk.Button(leiste, text=tr("dlg.makro.schliessen"), command=win.destroy).pack(side="right")
        ttk.Label(f, text=tr("dlg.schnapp.hinweis"), wraplength=520, justify="left").pack(anchor="w", pady=(8, 0))
