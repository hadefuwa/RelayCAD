# -*- coding: utf-8 -*-
"""
relaycad/ui/vorplanung.py - Project > Pre-planning (BSD-3-Clause): a table of the devices you intend to draw,
with their status (open / drawn), CSV import and export, and "Place" which starts inserting the planned symbol.
The logic is in relaycad/electrical/vorplanung.py.
"""
import tkinter as tk
from tkinter import ttk, simpledialog, filedialog

from relaycad.common.i18n import tr
from relaycad.electrical import vorplanung as VP
from relaycad.ui import meldung as messagebox


class VorplanungMixin:
    def vorplanung_dialog(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        if not self._blatt_sichern():
            return
        plan = VP.plan_lesen(p.daten)
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.vorplan.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        spalten = VP.FELDER + ("status",)
        baum = ttk.Treeview(f, columns=spalten, show="headings", height=14, selectmode="browse")
        for c, w in (("ind", 90), ("typ", 150), ("funktion", 220), ("symbol", 180), ("status", 90)):
            baum.heading(c, text=tr("dlg.vorplan." + c))
            baum.column(c, width=w, anchor="w")
        baum.pack(fill="both", expand=True)
        info = tk.StringVar()
        ttk.Label(f, textvariable=info).pack(anchor="w", pady=(4, 0))
        zeilen = []

        def blaetter():
            infos, indizes = self._zeichnungsblaetter_einlesen()
            if infos is None:
                return []
            return [(i, inf.name, inf.elemente) for i, inf in zip(indizes, infos)]

        def fuellen():
            offen, fertig, ungeplant = VP.status(plan, blaetter())
            baum.delete(*baum.get_children())
            zeilen.clear()
            for e in plan:
                zeilen.append(e)
                st = tr("dlg.vorplan.offen") if e in offen else tr("dlg.vorplan.gezeichnet")
                baum.insert("", "end", values=[e[k] for k in VP.FELDER] + [st])
            info.set(tr("msg.vorplan.zusammen", offen=len(offen), fertig=len(fertig), ungeplant=len(ungeplant)))

        def waehl():
            s = baum.selection()
            return baum.index(s[0]) if s else None

        def neu():
            ind = simpledialog.askstring(tr("dlg.vorplan.titel"), tr("dlg.vorplan.zeile"), parent=win)
            e = VP.normalisieren({"ind": ind or ""})
            if e and e["ind"].lower() not in {x["ind"].lower() for x in plan}:
                plan.append(e)
                fuellen()

        def entfernen():
            i = waehl()
            if i is not None:
                del plan[i]
                fuellen()

        def bearbeiten(event):
            i, col = waehl(), baum.identify_column(event.x)
            n = int(col.lstrip("#")) - 1
            if i is None or n >= len(VP.FELDER) or baum.identify_region(event.x, event.y) != "cell":
                return
            feld = VP.FELDER[n]
            neuer = simpledialog.askstring(tr("dlg.vorplan.titel"), tr("dlg.vorplan." + feld), initialvalue=plan[i][feld],
                                           parent=win)
            if neuer is None:
                return
            alt = plan[i][feld]
            plan[i][feld] = neuer.strip()
            if feld == "ind" and VP.normalisieren(plan[i]) is None:
                plan[i][feld] = alt
            fuellen()
        baum.bind("<Double-1>", bearbeiten)

        def importieren():
            pf = filedialog.askopenfilename(parent=win, filetypes=[("CSV", "*.csv *.txt *.tsv")])
            if not pf:
                return
            try:
                with open(pf, encoding="utf-8-sig", errors="replace") as fh:
                    neue = VP.aus_csv(fh.read())
            except OSError as e:
                messagebox.showerror(tr("dlg.vorplan.titel"), str(e), parent=win)
                return
            vorhanden = {x["ind"].lower() for x in plan}
            plan.extend(e for e in neue if e["ind"].lower() not in vorhanden)
            fuellen()

        def exportieren():
            pf = filedialog.asksaveasfilename(parent=win, defaultextension=".csv", filetypes=[("CSV", "*.csv")])
            if pf:
                with open(pf, "w", encoding="utf-8-sig", newline="") as fh:
                    fh.write(VP.nach_csv(plan))

        def platzieren():
            i = waehl()
            if i is None:
                return
            e = plan[i]
            pfad = self._vorplan_symbolpfad(e["symbol"] or e["typ"])
            if not pfad:
                messagebox.showinfo(tr("dlg.vorplan.titel"), tr("msg.vorplan.kein_symbol", ind=e["ind"]), parent=win)
                return
            self._vorplan_speichern(plan)
            win.destroy()
            self.block_aus_datei_einfuegen(pfad)
            self.status.set(tr("msg.vorplan.platzieren", ind=e["ind"]))

        def speichern():
            self._vorplan_speichern(plan)
            win.destroy()

        fuellen()
        leiste = ttk.Frame(f)
        leiste.pack(fill="x", pady=(8, 0))
        for key, cmd in (("neu", neu), ("entf", entfernen), ("import", importieren), ("export", exportieren),
                         ("platz", platzieren)):
            ttk.Button(leiste, text=tr("dlg.vorplan." + key), command=cmd).pack(side="left", padx=(0, 4))
        ttk.Button(leiste, text=tr("dlg.vorplan.ok"), command=speichern).pack(side="right")

    def _vorplan_speichern(self, plan):
        VP.plan_schreiben(self.projekt.daten, plan)
        self.projekt.speichern()

    @staticmethod
    def _vorplan_symbolpfad(name):
        from relaycad.automation import SYMBOL_DIR
        return VP.symbol_pfad(name, SYMBOL_DIR)
