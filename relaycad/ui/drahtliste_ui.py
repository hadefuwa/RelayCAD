# -*- coding: utf-8 -*-
"""
relaycad/ui/drahtliste_ui.py - Project > Wire list with lengths (BSD-3-Clause): every wire of the diagram with colour,
cross-section and an estimated length from the footprints on the panel sheet, and the harness bundles. CSV export.
The logic is in relaycad/electrical/drahtliste.py.
"""
import tkinter as tk
from tkinter import ttk, filedialog

from relaycad.common.i18n import tr
from relaycad.electrical import drahtliste as DR
from relaycad.electrical import fussabdruck as FP
from relaycad.electrical import kennzeichen as KZ
from relaycad.reports import seiten as SEI
from relaycad.ui import meldung as messagebox


class DrahtlisteMixin:
    def drahtliste_dialog(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        if not self._blatt_sichern():
            return
        infos, indizes = self._zeichnungsblaetter_einlesen()
        if infos is None:
            return
        schema, fussabdruecke = [], []
        for i, inf in zip(indizes, infos):
            if self._art_schluessel(p.blaetter[i].art) == "gestell":
                for el in inf.elemente:
                    dev = str(getattr(el, "attribute", {}).get(FP.DEV, "")).strip().lstrip("-") if hasattr(el, "attribute") else ""
                    if dev:
                        x1, y1, x2, y2 = el.bbox()
                        wo = KZ.struktur(el.attribute, self._kz_blatt(i))
                        fussabdruecke.append((dev, wo, ((x1 + x2) / 2.0, (y1 + y2) / 2.0)))
            else:
                schema.append((i, inf.name, inf.elemente))
        if not fussabdruecke:
            messagebox.showinfo(tr("dlg.draht.titel"), tr("msg.draht.kein_layout"), parent=self.root)
        bl = [(k, el) for k, (_i, _n, el) in enumerate(schema)]
        eo = {k: p.blaetter[i].einbauort for k, (i, _n, _e) in enumerate(schema)}
        fkt = {k: p.blaetter[i].funktion for k, (i, _n, _e) in enumerate(schema)}
        netz = SEI.netz_aufbauen(bl, eo, fkt)
        positionen = {}
        for dev, wo, mitte in fussabdruecke:
            namen = netz.namen.passend(dev, wo)
            if len(namen) == 1:          # a footprint that could mean two devices places neither
                positionen[KZ.kurz(namen[0]).lower()] = mitte
        verb = SEI.DL.verbindungsliste(netz, bl, lambda k: k + 1, eo, fkt)
        drahte = DR.drahtliste(verb, positionen)
        baum_d = None
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.draht.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        nb = ttk.Notebook(f)
        nb.pack(fill="both", expand=True)
        t1 = ttk.Frame(nb)
        t2 = ttk.Frame(nb)
        nb.add(t1, text=tr("dlg.draht.drahte"))
        nb.add(t2, text=tr("dlg.draht.baum"))
        cols = ("nr", "von", "nach", "querschnitt", "farbe", "laenge")
        baum_d = ttk.Treeview(t1, columns=cols, show="headings", height=16)
        for c, w in zip(cols, (50, 150, 150, 90, 70, 90)):
            baum_d.heading(c, text=tr("dlg.draht.sp." + c))
            baum_d.column(c, width=w, anchor="w")
        baum_d.pack(fill="both", expand=True)
        for w in drahte:
            baum_d.insert("", "end", values=(w["nr"], w["von"], w["nach"], w["querschnitt"], w["farbe"], w["laenge_mm"]))
        cols2 = ("von", "nach", "anzahl", "summe", "laengste")
        baum_b = ttk.Treeview(t2, columns=cols2, show="headings", height=16)
        for c, w in zip(cols2, (130, 130, 80, 110, 110)):
            baum_b.heading(c, text=tr("dlg.draht.sp." + c))
            baum_b.column(c, width=w, anchor="w")
        baum_b.pack(fill="both", expand=True)
        for g in DR.kabelbaum(drahte):
            baum_b.insert("", "end", values=(g["von"], g["nach"], g["anzahl"], g["summe_mm"], g["laengste_mm"]))
        ohne = sorted({d for w in drahte for d in w["fehlt"]})
        ttk.Label(f, text=tr("msg.draht.hinweis") + (("\n" + tr("msg.draht.ohne", liste=", ".join(ohne))) if ohne else ""),
                  wraplength=560, justify="left").pack(anchor="w", pady=(6, 0))

        def export():
            pf = filedialog.asksaveasfilename(parent=win, defaultextension=".csv", filetypes=[("CSV", "*.csv")])
            if pf:
                with open(pf, "w", encoding="utf-8-sig", newline="") as fh:
                    fh.write(DR.nach_csv(drahte))
        bf = ttk.Frame(f)
        bf.pack(fill="x", pady=(6, 0))
        ttk.Button(bf, text=tr("dlg.draht.export"), command=export).pack(side="left")
        ttk.Button(bf, text=tr("dlg.schliessen"), command=win.destroy).pack(side="right")
