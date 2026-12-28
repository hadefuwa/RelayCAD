# -*- coding: utf-8 -*-
"""
relaycad/ui/navigator_ui.py - Project > Navigator (BSD-3-Clause): devices, terminals, cables and connectors of the whole
project in one searchable list; a double click jumps to the symbol. The logic is in relaycad/electrical/navigator.py.
"""
import tkinter as tk
from types import SimpleNamespace
from tkinter import ttk

from relaycad.common.i18n import tr
from relaycad.electrical import navigator as NV


class NavigatorMixin:
    def navigator_dialog(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        if not self._blatt_sichern():
            return
        old = getattr(self, "_navigator_fenster", None)
        if old is not None:
            try:
                old.lift()
                return
            except tk.TclError:
                pass
        win = tk.Toplevel(self.root)
        self._navigator_fenster = win
        win.title(tr("dlg.nav.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        kopf = ttk.Frame(f)
        kopf.pack(fill="x")
        text = tk.StringVar()
        ttk.Entry(kopf, textvariable=text, width=30).pack(side="left", padx=(0, 8))
        arten = {a: tk.BooleanVar(value=True) for a in NV.ARTEN}
        for a in NV.ARTEN:
            ttk.Checkbutton(kopf, text=tr("dlg.nav.art." + a), variable=arten[a]).pack(side="left", padx=2)
        baum = ttk.Treeview(f, columns=("art", "name", "info", "blatt"), show="headings", height=16, selectmode="browse")
        for c, w in (("art", 90), ("name", 160), ("info", 200), ("blatt", 160)):
            baum.heading(c, text=tr("dlg.nav.sp." + c))
            baum.column(c, width=w, anchor="w")
        baum.pack(fill="both", expand=True, pady=(6, 0))
        info = tk.StringVar()
        ttk.Label(f, textvariable=info).pack(anchor="w", pady=(4, 0))
        daten = {"alle": [], "zeilen": []}

        def laden():
            infos, indizes = self._zeichnungsblaetter_einlesen()
            daten["alle"] = NV.eintraege([(i, inf.name, inf.elemente) for i, inf in zip(indizes, infos)],
                                         {i: inf.einbauort for i, inf in zip(indizes, infos)},
                                         {i: inf.funktion for i, inf in zip(indizes, infos)}) if infos else []
            filtern()

        def filtern(*_):
            gewaehlt = tuple(a for a in NV.ARTEN if arten[a].get())
            daten["zeilen"] = NV.suchen(daten["alle"], text.get(), gewaehlt)
            baum.delete(*baum.get_children())
            for i, e in enumerate(daten["zeilen"]):
                baum.insert("", "end", iid=str(i), values=(tr("dlg.nav.art." + e["art"]), e["name"], e["info"],
                                                          e["blatt_name"]))
            info.set(tr("msg.nav.zahl", n=len(daten["zeilen"]), alle=len(daten["alle"])))

        def springen(_e=None):
            sel = baum.selection()
            if sel:
                e = daten["zeilen"][int(sel[0])]
                self._zu_befund(SimpleNamespace(blatt=e["blatt"], x=e["x"], y=e["y"], text=e["name"]))
        text.trace_add("write", filtern)
        for v in arten.values():
            v.trace_add("write", filtern)
        baum.bind("<Double-1>", springen)
        baum.bind("<Return>", springen)
        bf = ttk.Frame(f)
        bf.pack(fill="x", pady=(6, 0))
        ttk.Button(bf, text=tr("dlg.pr.neu"), command=laden).pack(side="left")
        ttk.Button(bf, text=tr("dlg.schliessen"), command=win.destroy).pack(side="right")
        laden()
