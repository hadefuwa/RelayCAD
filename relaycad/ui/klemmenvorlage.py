# -*- coding: utf-8 -*-
"""
relaycad/ui/klemmenvorlage.py - Project > Terminal strip from template (BSD-3-Clause): choose a template (or save the
selected terminals as one), name the strip, add reserve terminals, and the strip is placed on the sheet.
The logic is in relaycad/electrical/klemmenleiste.py.
"""
import tkinter as tk
from tkinter import ttk, simpledialog

from relaycad.common.i18n import tr
from relaycad.electrical import klemmenleiste as KL
from relaycad.model.core import Klemme, E_CLAMPS
from relaycad.ui import meldung as messagebox


class KlemmenvorlageMixin:
    def klemmenvorlage_dialog(self):
        if self._ist_layout():
            self.status.set(tr("txt.0095"))
            return
        daten = self.projekt.daten if self.projekt is not None else {}
        alle = KL.vorlagen(daten)
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.kvorl.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        name = tk.StringVar(value=next(iter(alle)))
        ind = tk.StringVar(value="-X1")
        res = tk.IntVar(value=0)
        ab = tk.StringVar(value="")
        vorschau = tk.StringVar()
        for z, (key, w) in enumerate((("vorlage", None), ("leiste", ind), ("reserve", res), ("nummer", ab))):
            ttk.Label(f, text=tr("dlg.kvorl." + key)).grid(row=z, column=0, sticky="w", pady=2)
        cb = ttk.Combobox(f, textvariable=name, values=list(alle), state="readonly", width=24)
        cb.grid(row=0, column=1, sticky="w")
        ttk.Entry(f, textvariable=ind, width=12).grid(row=1, column=1, sticky="w")
        ttk.Spinbox(f, from_=0, to=50, textvariable=res, width=6).grid(row=2, column=1, sticky="w")
        ttk.Entry(f, textvariable=ab, width=6).grid(row=3, column=1, sticky="w")
        ttk.Label(f, textvariable=vorschau, wraplength=360).grid(row=4, column=0, columnspan=2, sticky="w", pady=6)

        def zeigen(*_):
            e = alle.get(name.get(), [])
            vorschau.set(" | ".join((KL.eintrag(x)[0] or "-") + (" (" + KL.eintrag(x)[1] + ")" if KL.eintrag(x)[1] else "")
                                    for x in e))
        cb.bind("<<ComboboxSelected>>", zeigen)
        zeigen()

        def platzieren():
            try:
                start = int(ab.get()) if ab.get().strip() else None
                zus = max(0, int(res.get()))
            except ValueError:
                messagebox.showerror(tr("dlg.kvorl.titel"), tr("msg.kvorl.zahl"), parent=win)
                return
            liste = self._ziel_liste()
            y = 0.0
            for el in liste:
                try:
                    y = max(y, el.bbox()[3])
                except Exception:
                    pass
            klemmen = KL.leiste_erzeugen(alle[name.get()], ind.get().strip(), 0.0, y + 30.0,
                                         abstand=Klemme.KASTEN_B, darstellung="kasten", reserve_dazu=zus,
                                         nummer_ab=start)
            self._snapshot()
            daten = self._layer_daten_fuer(E_CLAMPS)
            daten["staerke"] = None
            for k in klemmen:
                for a, v in daten.items():
                    setattr(k, a, v)
            liste.extend(klemmen)
            self.redraw()
            win.destroy()
            self.status.set(tr("msg.kvorl.fertig", n=len(klemmen), ind=ind.get().strip()))

        def speichern_als():
            if self.projekt is None:
                self.status.set(tr("msg.projekt.kein_projekt"))
                return
            sel = [k for k in self.auswahl if isinstance(k, Klemme)]
            if not sel:
                messagebox.showinfo(tr("dlg.kvorl.titel"), tr("msg.kvorl.auswahl"), parent=win)
                return
            n = simpledialog.askstring(tr("dlg.kvorl.titel"), tr("dlg.kvorl.name"), parent=win)
            if not n or not n.strip():
                return
            KL.vorlage_speichern(self.projekt.daten, n, KL.vorlage_aus_leiste(sel))
            self.projekt.speichern()
            alle.clear()
            alle.update(KL.vorlagen(self.projekt.daten))
            cb["values"] = list(alle)
            name.set(n.strip())
            zeigen()

        zub = tk.BooleanVar(value=bool(daten.get(KL.ZUBEHOER)))

        def zubehoer_merken():
            if self.projekt is None:
                zub.set(False)
                self.status.set(tr("msg.projekt.kein_projekt"))
                return
            self.projekt.daten[KL.ZUBEHOER] = bool(zub.get())
            self.projekt.speichern()
        ttk.Checkbutton(f, text=tr("dlg.kvorl.zubehoer"), variable=zub, command=zubehoer_merken).grid(
            row=5, column=0, columnspan=2, sticky="w")

        leiste = ttk.Frame(f)
        leiste.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        ttk.Button(leiste, text=tr("dlg.kvorl.platzieren"), command=platzieren).pack(side="left", padx=(0, 4))
        ttk.Button(leiste, text=tr("dlg.kvorl.speichern"), command=speichern_als).pack(side="left")

    def klemmen_stapeln(self):
        """Project > Stack selected terminals: the selected terminals become the levels of one multi-level terminal
        (bottom one first, sorted by position), same strip and number."""
        if self._ist_layout():
            self.status.set(tr("txt.0095"))
            return
        sel = [k for k in getattr(self, "auswahl", []) if isinstance(k, Klemme)]
        if len(sel) < 2:
            self.status.set(tr("msg.stapel.auswahl"))
            return
        sel.sort(key=lambda k: (k.y, k.x))
        if len(sel) > Klemme.EBENEN_MAX:
            self.status.set(tr("msg.stapel.zuviele", n=Klemme.EBENEN_MAX))
            return
        self._snapshot()
        n = KL.ebenen_setzen(sel, len(sel))
        self.redraw()
        self.status.set(tr("msg.stapel.fertig", n=n, ind=sel[0].werte.get("IND", ""), num=sel[0].werte.get("NUM", "")))
