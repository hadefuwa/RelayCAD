# -*- coding: utf-8 -*-
"""
relaycad/ui/symbolassistent_ui.py - Blocks > Symbol wizard (BSD-3-Clause).

Pins and the electrical mask are added to the selected drawing (or a rectangle device is drawn from the pin lists);
then the normal "create device block" flow continues: click the base point, name the symbol, save it.
The logic is in relaycad/electrical/symbolassistent.py.
"""
import tkinter as tk
from tkinter import ttk

from relaycad.common.i18n import tr
from relaycad.electrical import symbolassistent as SA


class SymbolAssistentMixin:
    def symbol_assistent(self):
        if self._ist_layout():
            self.status.set(tr("txt.0095"))
            return
        mit_auswahl = bool([e for e in getattr(self, "auswahl", []) if hasattr(e, "bbox")])
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.symass.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=tr("dlg.symass.hinweis"), wraplength=380, justify="left").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))
        var = {s: tk.StringVar() for s in SA.SEITEN}
        for z, s in enumerate(SA.SEITEN, start=1):
            ttk.Label(f, text=tr("dlg.symass." + s)).grid(row=z, column=0, sticky="w", pady=2)
            ttk.Entry(f, textvariable=var[s], width=34).grid(row=z, column=1, sticky="w")
        ind = tk.StringVar(value="-K")
        rollen = {tr("dlg.symass." + r): r for r in ("haupt", "hilfs")}     # shown text -> stored role
        rolle = tk.StringVar(value=tr("dlg.symass.haupt"))
        text = tk.StringVar()
        koerper = tk.StringVar(value="auswahl" if mit_auswahl else "neu")
        ttk.Label(f, text=tr("dlg.symass.ind")).grid(row=5, column=0, sticky="w", pady=2, padx=(0, 8))
        ttk.Entry(f, textvariable=ind, width=8).grid(row=5, column=1, sticky="w")
        ttk.Label(f, text=tr("dlg.symass.rolle")).grid(row=6, column=0, sticky="w", pady=2, padx=(0, 8))
        ttk.Combobox(f, textvariable=rolle, values=tuple(rollen), state="readonly", width=12).grid(
            row=6, column=1, sticky="w")
        ttk.Label(f, text=tr("dlg.symass.text")).grid(row=7, column=0, sticky="w", pady=2)
        ttk.Entry(f, textvariable=text, width=20).grid(row=7, column=1, sticky="w")
        if mit_auswahl:
            ttk.Radiobutton(f, text=tr("dlg.symass.auswahl"), variable=koerper, value="auswahl").grid(
                row=8, column=0, columnspan=2, sticky="w")
        ttk.Radiobutton(f, text=tr("dlg.symass.neu"), variable=koerper, value="neu").grid(
            row=9, column=0, columnspan=2, sticky="w")

        def weiter():
            seiten = {s: SA.namen_lesen(var[s].get()) for s in SA.SEITEN}
            if not any(seiten.values()):
                self.status.set(tr("msg.symass.keine_pins"))
                return
            win.destroy()
            self._symbol_assistent_ausfuehren(seiten, ind.get().strip() or "-K", rollen[rolle.get()], text.get(),
                                              koerper.get() == "auswahl" and mit_auswahl)

        bf = ttk.Frame(f)
        bf.grid(row=10, column=0, columnspan=2, pady=(10, 0), sticky="e")
        ttk.Button(bf, text=tr("dlg.ok"), command=weiter).pack(side="left", padx=4)
        ttk.Button(bf, text=tr("dlg.abbrechen"), command=win.destroy).pack(side="left")

    def _symbol_assistent_ausfuehren(self, seiten, ind, rolle, beschriftung, um_auswahl):
        """Adds pins (and mask, and the body when there is none) to the sheet and starts the block flow."""
        stil = {k: v for k, v in self._layer_daten().items() if k != "staerke"}
        self._snapshot()
        if um_auswahl:
            sel = [e for e in self.auswahl if hasattr(e, "bbox")]
            boxen = [e.bbox() for e in sel]
            bbox = (min(b[0] for b in boxen), min(b[1] for b in boxen),
                    max(b[2] for b in boxen), max(b[3] for b in boxen))
            neu = SA.geraet_um_koerper(bbox, seiten["oben"], seiten["unten"], seiten["links"], seiten["rechts"],
                                       ind, rolle, **stil)
            basis = list(sel)
        else:
            neu = SA.rechteck_geraet(seiten["oben"], seiten["unten"], seiten["links"], seiten["rechts"],
                                     beschriftung, ind, rolle, **stil)
            cw, ch = self.canvas.winfo_width() or 1200, self.canvas.winfo_height() or 700
            mx, my = self.px_to_mm(cw / 2.0, ch / 2.0)
            mx, my = round(mx / 5.0) * 5.0, round(my / 5.0) * 5.0
            for e in neu:
                e.verschieben(mx, my)
            basis = []
        self._ziel_liste().extend(neu)
        self.auswahl = basis + neu
        self.redraw()
        self.block_erzeugen(geraet=True)
