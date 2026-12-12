# -*- coding: utf-8 -*-
"""
relaycad/ui/katalog_ui.py - Project > Choose catalogue part (BSD-3-Clause): pick a part of the parts catalogue for the
selected device; TYP and MAN of its mask are filled in (the order number follows through the catalogue). The logic is in
relaycad/electrical/katalogdatei.py.
"""
import tkinter as tk
from tkinter import ttk

from relaycad.common.i18n import tr
from relaycad.electrical import fussabdruck as FP
from relaycad.electrical import katalogdatei as KD


class KatalogMixin:
    def katalogteil_waehlen(self):
        p = self.projekt
        kat = list(p.daten.get("bauteile", [])) if p is not None else []
        ziele = [el for el in self.auswahl if hasattr(el, "geraet_maske") or hasattr(el, "werte")]
        if not ziele:
            self.status.set(tr("msg.kat.auswahl"))
            return
        ziel = ziele[0]
        if not kat:
            self.status.set(tr("msg.kat.leer"))
            return
        en = de = ""
        if hasattr(ziel, "block_name"):
            de = ziel.block_name
            en = FP.deutsch_zu_englisch().get(de, "")
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.kat.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        suche = tk.StringVar()
        ttk.Entry(f, textvariable=suche, width=40).pack(anchor="w")
        baum = ttk.Treeview(f, columns=("typ", "hersteller", "bestellnr", "beschreibung"), show="headings", height=12,
                            selectmode="browse")
        for c, w in (("typ", 120), ("hersteller", 110), ("bestellnr", 120), ("beschreibung", 240)):
            baum.heading(c, text=c.upper() if c == "typ" else tr("dlg.kat.sp." + c))
            baum.column(c, width=w, anchor="w")
        baum.pack(fill="both", expand=True, pady=(6, 0))
        liste = []

        def fuellen(*_):
            liste[:] = KD.waehlbar(kat, en, de, suche.get())
            baum.delete(*baum.get_children())
            for e in liste:
                baum.insert("", "end", values=(e["typ"], e["hersteller"], e["bestellnr"], e["beschreibung"]))

        def waehlen(_e=None):
            sel = baum.selection()
            if not sel:
                return
            e = liste[baum.index(sel[0])]
            self._snapshot()
            n = 0
            for z in ziele:
                if KD.anwenden(z, e):
                    n += 1
            self.redraw()
            win.destroy()
            self.status.set(tr("msg.kat.gesetzt", typ=e["typ"], n=n))
        suche.trace_add("write", fuellen)
        baum.bind("<Double-1>", waehlen)
        bf = ttk.Frame(f)
        bf.pack(fill="x", pady=(6, 0))
        ttk.Button(bf, text=tr("dlg.kat.waehlen"), command=waehlen).pack(side="left")
        ttk.Button(bf, text=tr("dlg.schliessen"), command=win.destroy).pack(side="right")
        fuellen()
