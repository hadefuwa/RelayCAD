# -*- coding: utf-8 -*-
"""
relaycad/ui/uebersetzen.py - Project > Translate texts (BSD-3-Clause): every free text of the project in a table
with one column per language, CSV import/export, and the language a project PDF is printed in.
The logic is in relaycad/model/uebersetzung.py.
"""
import tkinter as tk
from tkinter import ttk, simpledialog, filedialog

from relaycad.common.i18n import tr
from relaycad.model import uebersetzung as UE
from relaycad.ui import meldung as messagebox


class UebersetzenMixin:
    def _projekt_texte_blaetter(self):
        infos, indizes = self._zeichnungsblaetter_einlesen()
        if infos is None:
            return []
        return [(i, inf.name, inf.elemente) for i, inf in zip(indizes, infos)]

    def _projekt_uebersetzen(self, kontexte):
        """Applies the print language of the project to the sheet contexts [(index, name, ctx)] (copies of the
        texts; the drawing stays as it is)."""
        u = UE.lesen(self.projekt.daten) if self.projekt is not None else None
        if not u or not u["druck"]:
            return
        for _i, _n, c in kontexte:
            try:
                c.elemente = UE.uebersetzt(c.elemente, u["tabelle"], u["druck"])
            except Exception:
                pass

    def uebersetzen_dialog(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        if not self._blatt_sichern():
            return
        bl = self._projekt_texte_blaetter()
        u = UE.lesen(p.daten)
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.uebers.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        quellen = [t for t, _n in UE.sammeln(bl)]
        for t in u["tabelle"]:
            if t not in quellen:
                quellen.append(t)
        baum = ttk.Treeview(f, show="headings", height=14, selectmode="browse")
        baum.pack(fill="both", expand=True)
        info = tk.StringVar()
        ttk.Label(f, textvariable=info).pack(anchor="w", pady=(4, 0))
        druck = tk.StringVar(value=u["druck"] or "-")

        def fuellen():
            cols = ["text"] + u["sprachen"]
            baum["columns"] = cols
            for c in cols:
                baum.heading(c, text=tr("dlg.uebers.text") if c == "text" else c)
                baum.column(c, width=260 if c == "text" else 160, anchor="w")
            baum.delete(*baum.get_children())
            for t in quellen:
                baum.insert("", "end", values=[t.replace("\n", " / ")] +
                            [u["tabelle"].get(t, {}).get(s, "").replace("\n", " / ") for s in u["sprachen"]])
            fehl = sum(1 for s in u["sprachen"] for t in quellen if not u["tabelle"].get(t, {}).get(s, "").strip())
            info.set(tr("msg.uebers.zusammen", n=len(quellen), fehlend=fehl))
            cb["values"] = ["-"] + u["sprachen"]

        def sprache_neu():
            s = simpledialog.askstring(tr("dlg.uebers.titel"), tr("dlg.uebers.sprache"), parent=win)
            s = (s or "").strip().lower()
            if s and s not in u["sprachen"]:
                u["sprachen"].append(s)
                fuellen()

        def bearbeiten(event):
            zeile = baum.identify_row(event.y)
            n = int(baum.identify_column(event.x).lstrip("#")) - 1
            if not zeile or n < 1:
                return
            t = quellen[baum.index(zeile)]
            s = u["sprachen"][n - 1]
            neu = simpledialog.askstring(tr("dlg.uebers.titel"), "%s -> %s\n%s" % (t, s, ""),
                                         initialvalue=u["tabelle"].get(t, {}).get(s, ""), parent=win)
            if neu is not None:
                u["tabelle"].setdefault(t, {})[s] = neu.strip()
                fuellen()
        baum.bind("<Double-1>", bearbeiten)

        def importieren():
            pf = filedialog.askopenfilename(parent=win, filetypes=[("CSV", "*.csv *.txt")])
            if not pf:
                return
            try:
                with open(pf, encoding="utf-8-sig", errors="replace") as fh:
                    UE.aus_csv(fh.read(), u)
            except OSError as e:
                messagebox.showerror(tr("dlg.uebers.titel"), str(e), parent=win)
                return
            for t in u["tabelle"]:
                if t not in quellen:
                    quellen.append(t)
            fuellen()

        def exportieren():
            pf = filedialog.asksaveasfilename(parent=win, defaultextension=".csv", filetypes=[("CSV", "*.csv")])
            if pf:
                with open(pf, "w", encoding="utf-8-sig", newline="") as fh:
                    fh.write(UE.nach_csv(bl, u))

        def speichern():
            u["druck"] = "" if druck.get() == "-" else druck.get()
            UE.schreiben(p.daten, u)
            p.speichern()
            win.destroy()

        leiste = ttk.Frame(f)
        leiste.pack(fill="x", pady=(8, 0))
        for key, cmd in (("sprache", sprache_neu), ("import", importieren), ("export", exportieren)):
            ttk.Button(leiste, text=tr("dlg.uebers." + key + "_b"), command=cmd).pack(side="left", padx=(0, 4))
        ttk.Label(leiste, text=tr("dlg.uebers.druck")).pack(side="left", padx=(12, 4))
        cb = ttk.Combobox(leiste, textvariable=druck, state="readonly", width=6)
        cb.pack(side="left")
        ttk.Button(leiste, text=tr("dlg.vorplan.ok"), command=speichern).pack(side="right")
        fuellen()
